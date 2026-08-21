"""
Unit Tests for SQLite Persistence Layer: Schema Initialization, WAL PRAGMAs,
ACID Transactions, Idempotency, Repository Invariants, and Audit Logging.
"""

import os
import sqlite3
import tempfile
import pytest

from autolive.domain.models import (
    LiveProduct,
    ProductVariant,
    ProductContent,
    ProductScript,
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.events.event_types import EventType, EventSourceType
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.infrastructure.storage.database import SqliteDatabaseManager
from autolive.infrastructure.storage.repositories import (
    SqliteSessionRepository,
    SqliteCatalogRepository,
    SqliteOrderLedgerRepository,
    SqliteEventStore,
)
from autolive.app.lifecycle import SystemContainer


class TestSqlitePersistence:

    @pytest.fixture
    def temp_db(self):
        """Creates a fresh temporary SQLite database file for isolation."""
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
            db_path = os.path.join(tmpdir, "test_autolive.db")
            db = SqliteDatabaseManager(db_path=db_path)
            db.initialize_schema()
            yield db, db_path
            db.close()

    @pytest.fixture
    def memory_db(self):
        """Creates a fast in-memory SQLite database manager."""
        db = SqliteDatabaseManager(db_path=":memory:")
        db.initialize_schema()
        yield db
        db.close()

    def test_schema_initialization_and_pragmas(self, temp_db):
        """Validates that all 8 tables exist and PRAGMAs are properly enabled."""
        db, _ = temp_db
        conn = db.get_connection()

        # Check PRAGMAs
        fk = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        assert fk == 1, "PRAGMA foreign_keys must be ON (1)"

        busy_to = conn.execute("PRAGMA busy_timeout;").fetchone()[0]
        assert busy_to >= 5000, "PRAGMA busy_timeout must be >= 5000"

        # Check Table Existence
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = {row[0] for row in cur.fetchall()}

        expected_tables = {
            "live_sessions",
            "catalog_products",
            "product_variants",
            "session_product_state",
            "session_timeline_segments",
            "orders_ledger",
            "events_audit_log",
            "system_action_audit_log",
        }
        assert expected_tables.issubset(tables), f"Missing tables: {expected_tables - tables}"

    def test_transaction_atomic_rollback(self, temp_db):
        """Validates that exceptions inside transaction() roll back all changes."""
        db, _ = temp_db
        catalog_repo = SqliteCatalogRepository(db)

        prod = LiveProduct(
            product_id="SKU_TX_TEST",
            name="Sản Phẩm Test TX",
            category="Test",
            base_price_vnd=200000,
            floor_price_vnd=100000,
            variants=[
                ProductVariant(sku_id="SKU_TX_V1", sku_code="TX-V1", variant_name="V1", price_vnd=200000, stock=10)
            ],
        )
        catalog_repo.save_product(prod)
        assert catalog_repo.get_product("SKU_TX_TEST") is not None

        # Execute transaction that fails on second statement
        with pytest.raises(RuntimeError, match="Simulated crash during transaction"):
            with db.transaction() as conn:
                conn.execute(
                    "UPDATE product_variants SET stock = 999 WHERE sku_id = 'SKU_TX_V1';"
                )
                raise RuntimeError("Simulated crash during transaction")

        # Verify stock was rolled back to original 10
        restored = catalog_repo.get_product("SKU_TX_TEST")
        assert restored.variants[0].stock == 10

    def test_orders_ledger_pk_idempotency(self, memory_db):
        """Validates that recording an existing order_id raises sqlite3.IntegrityError."""
        db = memory_db
        order_repo = SqliteOrderLedgerRepository(db)
        catalog_repo = SqliteCatalogRepository(db)

        # Setup catalog product for foreign key
        prod = LiveProduct(
            product_id="SKU_ORDER_TEST",
            name="Sản Phẩm Test Order",
            category="Test",
            base_price_vnd=300000,
            floor_price_vnd=150000,
            variants=[
                ProductVariant(sku_id="SKU_ORD_V1", sku_code="ORD-1", variant_name="V1", price_vnd=300000, stock=50)
            ],
        )
        catalog_repo.save_product(prod)

        # First insert succeeds
        res1 = order_repo.record_order(
            order_id="ORD_1001",
            session_id=None,
            product_id="SKU_ORDER_TEST",
            sku_id="SKU_ORD_V1",
            user_id="user_abc",
            user_name="Nguyễn Văn A",
            quantity=2,
            unit_price_vnd=300000,
            total_amount_vnd=600000,
        )
        assert res1 is True

        # Duplicate insert must fail with IntegrityError
        with pytest.raises(sqlite3.IntegrityError):
            order_repo.record_order(
                order_id="ORD_1001",
                session_id=None,
                product_id="SKU_ORDER_TEST",
                sku_id="SKU_ORD_V1",
                user_id="user_abc",
                user_name="Nguyễn Văn A",
                quantity=2,
                unit_price_vnd=300000,
                total_amount_vnd=600000,
            )

    def test_price_and_stock_non_negative_invariants(self, memory_db):
        """Validates SQL CHECK constraints on monetary values and inventory stocks."""
        db = memory_db
        conn = db.get_connection()

        # Negative base price must fail CHECK constraint
        with pytest.raises(sqlite3.IntegrityError):
            with db.transaction() as conn:
                conn.execute(
                    "INSERT INTO catalog_products (product_id, name, base_price_vnd, floor_price_vnd) VALUES (?, ?, ?, ?);",
                    ("SKU_NEG_PRICE", "Áo Test", -100, 50)
                )

        # Negative stock must fail CHECK constraint
        with pytest.raises(sqlite3.IntegrityError):
            with db.transaction() as conn:
                conn.execute(
                    "INSERT INTO catalog_products (product_id, name, base_price_vnd, floor_price_vnd) VALUES (?, ?, ?, ?);",
                    ("SKU_VALID_PROD", "Áo Test", 100000, 50000)
                )
                conn.execute(
                    "INSERT INTO product_variants (sku_id, product_id, variant_name, price_vnd, discount_price_vnd, stock) VALUES (?, ?, ?, ?, ?, ?);",
                    ("VAR_NEG_STOCK", "SKU_VALID_PROD", "Var 1", 100000, 100000, -5)
                )

    def test_catalog_repository_crud_and_stock_management(self, memory_db):
        """Tests full catalog saving, querying, and atomic stock decrementing."""
        db = memory_db
        repo = SqliteCatalogRepository(db)

        prod = LiveProduct(
            product_id="SKU_JEAN_PERSIST",
            name="Quần Jean Co Giãn",
            category="Thời Trang Nam",
            base_price_vnd=400000,
            floor_price_vnd=250000,
            variants=[
                ProductVariant(sku_id="SKU_J_30", sku_code="J30", variant_name="Size 30", price_vnd=400000, discount_price_vnd=300000, stock=20),
                ProductVariant(sku_id="SKU_J_32", sku_code="J32", variant_name="Size 32", price_vnd=400000, discount_price_vnd=300000, stock=15),
            ],
            script=ProductScript(
                hook_script="Hook Jean",
                feature_script="Feature Jean",
                tryon_script="Tryon Jean",
                fomo_cta_script="CTA Jean",
                key_selling_points=["Co giãn 4 chiều", "Vải Denim"],
            ),
            content=ProductContent(thumbnail_url="/assets/jean.jpg"),
        )
        repo.save_product(prod)

        fetched = repo.get_product("SKU_JEAN_PERSIST")
        assert fetched is not None
        assert fetched.name == "Quần Jean Co Giãn"
        assert len(fetched.variants) == 2
        assert fetched.variants[0].stock == 20
        assert fetched.content.thumbnail_url == "/assets/jean.jpg"
        assert "Co giãn 4 chiều" in fetched.script.key_selling_points

        # Decrement stock
        success = repo.decrement_variant_stock("SKU_J_30", 5)
        assert success is True
        fetched_after = repo.get_product("SKU_JEAN_PERSIST")
        assert fetched_after.variants[0].stock == 15

        # Decrement more than available must fail safely
        fail = repo.decrement_variant_stock("SKU_J_30", 999)
        assert fail is False
        assert repo.get_product("SKU_JEAN_PERSIST").variants[0].stock == 15

    def test_session_repository_lifecycle_and_timeline_segments(self, memory_db):
        """Tests session state and 4-segment timeline persistence."""
        db = memory_db
        session_repo = SqliteSessionRepository(db)
        catalog_repo = SqliteCatalogRepository(db)

        # Setup catalog product first
        prod = LiveProduct(
            product_id="SKU_SHOW_P1",
            name="Váy Nữ Thiết Kế",
            category="Thời Trang",
            base_price_vnd=500000,
            floor_price_vnd=300000,
            variants=[ProductVariant("SKU_V_M", "VM", "Váy Size M", price_vnd=500000, stock=10)],
        )
        catalog_repo.save_product(prod)

        # Save session
        session_repo.save_session(
            session_id="SESSION_LIVE_2026",
            status="ACTIVE",
            started_at="2026-08-19T10:00:00Z",
            total_revenue_vnd=1500000,
            total_orders_paid=3,
        )
        sess = session_repo.get_session("SESSION_LIVE_2026")
        assert sess["status"] == "ACTIVE"
        assert sess["total_revenue_vnd"] == 1500000

        # Save timeline segments
        segments = [
            {"segment_index": 1, "title": "Hook", "script_vietnamese": "Chào mừng quý khách!", "duration_s": 5.0, "video_url": "/v1.mp4"},
            {"segment_index": 2, "title": "Body B-Roll", "script_vietnamese": "Chất lụa cao cấp", "duration_s": 8.0, "video_url": "/v2.mp4"},
            {"segment_index": 3, "title": "Model Tryon", "script_vietnamese": "Lên form cực chuẩn", "duration_s": 7.0, "video_url": "/v3.mp4"},
            {"segment_index": 4, "title": "CTA Sale", "script_vietnamese": "Chốt đơn ngay!", "duration_s": 6.0, "video_url": "/v4.mp4"},
        ]
        session_repo.save_timeline_segments("SESSION_LIVE_2026", "SKU_SHOW_P1", segments)

        fetched_segs = session_repo.get_timeline_segments("SESSION_LIVE_2026", "SKU_SHOW_P1")
        assert len(fetched_segs) == 4
        assert fetched_segs[0]["title"] == "Hook"
        assert fetched_segs[3]["duration_s"] == 6.0

    def test_event_store_and_system_action_audit_logging(self, memory_db):
        """Tests logging and retrieval of immutable NormalizedEvent and ActionDecision audit logs."""
        db = memory_db
        store = SqliteEventStore(db)

        # Record NormalizedEvent
        event = NormalizedEvent.create(
            event_type=EventType.COMMENT,
            source=EventSourceType.TIKTOK,
            payload={"user_id": "u123", "user_name": "Minh", "text": "Shop ơi áo polo có size L không?"},
            event_id="evt_audit_001",
        )
        store.record_event(event, session_id="SESSION_AUDIT_TEST")

        events = store.get_events_for_session("SESSION_AUDIT_TEST")
        assert len(events) == 1
        assert events[0]["event_id"] == "evt_audit_001"
        assert events[0]["payload"]["text"] == "Shop ơi áo polo có size L không?"

        # Record ActionDecision Audit Log
        store.record_action_decision(
            action_id="act_flash_001",
            session_id="SESSION_AUDIT_TEST",
            action_type="APPLY_FLASH_SALE",
            target_sku="SKU_POLO_01",
            policy_decision="ALLOW",
            operator_approved=True,
            execution_status="COMPLETED",
            details={"discount_percent": 35, "new_price_vnd": 194350},
        )

        logs = store.get_action_audit_logs(session_id="SESSION_AUDIT_TEST")
        assert len(logs) == 1
        assert logs[0]["action_id"] == "act_flash_001"
        assert logs[0]["details"]["discount_percent"] == 35

    def test_system_container_persistence_across_restarts(self, temp_db):
        """Simulates system restart and verifies catalog and metrics persistence without data loss."""
        db_inst, db_path = temp_db
        db_inst.close()

        # 1. First system lifecycle instance
        sys1 = SystemContainer(db_path=db_path)
        assert len(sys1.catalog_repo.get_all_products()) >= 3

        # Modify a product variant stock in first lifecycle
        sys1.catalog_repo.update_variant_stock("SKU_P_L", 42)
        sys1.session_repo.save_session(
            session_id=sys1.state.show_id,
            status="ENDED",
            total_revenue_vnd=2500000,
            total_orders_paid=10,
        )
        sys1.db.close()

        # 2. Simulate server restart: Instantiate second SystemContainer with same DB
        sys2 = SystemContainer(db_path=db_path)

        # Verify stock was persisted and loaded
        polo_prod = sys2.catalog_repo.get_product("SKU_POLO_01")
        var_l = next((v for v in polo_prod.variants if v.sku_id == "SKU_P_L"), None)
        assert var_l is not None
        assert var_l.stock == 42, f"Expected stock 42 after restart, got {var_l.stock}"

        # Verify session state persistence
        saved_sess = sys2.session_repo.get_session(sys1.state.show_id)
        assert saved_sess["total_revenue_vnd"] == 2500000
        assert saved_sess["total_orders_paid"] == 10
        sys2.db.close()
