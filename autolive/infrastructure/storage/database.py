"""
Embedded SQLite Database Manager with WAL Mode, Foreign Key Invariants, and Transaction Management.
"""

import os
import sqlite3
import threading
from contextlib import contextmanager
from typing import Optional, Generator, Any, List, Dict, Tuple


class SqliteDatabaseManager:
    """
    Manages embedded SQLite database connections, WAL configuration,
    schema initialization, and ACID transactions.
    """

    def __init__(self, db_path: str = "data/autolive.db"):
        self.db_path = db_path
        self._is_memory = (db_path == ":memory:" or db_path.startswith("file::memory:"))
        self._lock = threading.RLock()
        self._local = threading.local()
        self._all_conns: List[sqlite3.Connection] = []

        if not self._is_memory:
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

    def _create_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.db_path,
            timeout=5.0,
            check_same_thread=False,
            isolation_level=None  # Managed explicitly in transactions
        )
        conn.row_factory = sqlite3.Row

        # Configure High-Performance & Safety PRAGMAs
        with self._lock:
            cursor = conn.cursor()
            if not self._is_memory:
                cursor.execute("PRAGMA journal_mode = WAL;")
            cursor.execute("PRAGMA foreign_keys = ON;")
            cursor.execute("PRAGMA synchronous = NORMAL;")
            cursor.execute("PRAGMA busy_timeout = 5000;")
            cursor.close()
            self._all_conns.append(conn)

        return conn

    def get_connection(self) -> sqlite3.Connection:
        """
        Returns a thread-local SQLite connection instance.
        """
        if self._is_memory:
            # For :memory: databases, reuse a single master connection per manager
            if not hasattr(self, "_memory_conn") or self._memory_conn is None:
                self._memory_conn = self._create_connection()
            return self._memory_conn

        if not hasattr(self._local, "conn") or self._local.conn is None:
            self._local.conn = self._create_connection()
        return self._local.conn

    @contextmanager
    def transaction(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Context manager for atomic ACID transactions with automatic commit and rollback.
        """
        conn = self.get_connection()
        with self._lock:
            is_nested = conn.in_transaction
            if not is_nested:
                conn.execute("BEGIN IMMEDIATE;")
            try:
                yield conn
                if not is_nested and conn.in_transaction:
                    conn.execute("COMMIT;")
            except Exception:
                if not is_nested and conn.in_transaction:
                    conn.execute("ROLLBACK;")
                raise

    def initialize_schema(self) -> None:
        """
        Initializes the full 8-table relational schema with strict data invariants and foreign keys.
        """
        schema_sql = """
        -- 1. Live Streaming Sessions
        CREATE TABLE IF NOT EXISTS live_sessions (
            session_id TEXT PRIMARY KEY,
            status TEXT NOT NULL DEFAULT 'IDLE',
            started_at TEXT,
            ended_at TEXT,
            total_revenue_vnd INTEGER DEFAULT 0 CHECK(total_revenue_vnd >= 0),
            total_orders_paid INTEGER DEFAULT 0 CHECK(total_orders_paid >= 0),
            operating_mode TEXT DEFAULT 'AUTONOMOUS',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        -- 2. Master Catalog Products
        CREATE TABLE IF NOT EXISTS catalog_products (
            product_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT DEFAULT 'Chung',
            base_price_vnd INTEGER NOT NULL CHECK(base_price_vnd >= 0),
            floor_price_vnd INTEGER NOT NULL CHECK(floor_price_vnd >= 0),
            thumbnail_url TEXT,
            features_text TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        -- 3. SKU Variants & Quantities
        CREATE TABLE IF NOT EXISTS product_variants (
            sku_id TEXT PRIMARY KEY,
            product_id TEXT NOT NULL,
            sku_code TEXT,
            variant_name TEXT NOT NULL,
            price_vnd INTEGER NOT NULL CHECK(price_vnd >= 0),
            discount_price_vnd INTEGER NOT NULL CHECK(discount_price_vnd >= 0),
            stock INTEGER NOT NULL CHECK(stock >= 0),
            reserved_stock INTEGER DEFAULT 0 CHECK(reserved_stock >= 0),
            size TEXT,
            color TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES catalog_products(product_id) ON DELETE CASCADE
        );

        -- 4. Session Multi-Dimensional Product States & Funnel Metrics
        CREATE TABLE IF NOT EXISTS session_product_state (
            session_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            lifecycle_state TEXT DEFAULT 'QUEUED',
            presentation_state TEXT DEFAULT 'UNPINNED',
            commerce_state TEXT DEFAULT 'STANDARD_PRICE',
            inventory_state TEXT DEFAULT 'IN_STOCK',
            queue_order INTEGER DEFAULT 0,
            active_discount_percent REAL DEFAULT 0.0 CHECK(active_discount_percent >= 0.0 AND active_discount_percent <= 100.0),
            impressions INTEGER DEFAULT 0 CHECK(impressions >= 0),
            pitch_duration_s REAL DEFAULT 0.0 CHECK(pitch_duration_s >= 0.0),
            orders_paid INTEGER DEFAULT 0 CHECK(orders_paid >= 0),
            revenue_vnd INTEGER DEFAULT 0 CHECK(revenue_vnd >= 0),
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(session_id, product_id),
            FOREIGN KEY(session_id) REFERENCES live_sessions(session_id) ON DELETE CASCADE,
            FOREIGN KEY(product_id) REFERENCES catalog_products(product_id) ON DELETE CASCADE
        );

        -- 5. Session 4-Phase Timeline Segments & Video Scripts
        CREATE TABLE IF NOT EXISTS session_timeline_segments (
            session_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            segment_index INTEGER NOT NULL,
            title TEXT NOT NULL,
            script_vietnamese TEXT,
            prompt_video_gen TEXT,
            duration_s REAL DEFAULT 0.0 CHECK(duration_s >= 0.0),
            video_url TEXT,
            broll_layout TEXT DEFAULT 'FULL_SCREEN',
            upload_state TEXT DEFAULT 'READY',
            obs_scene_name TEXT DEFAULT 'SCENE_MAIN',
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(session_id, product_id, segment_index),
            FOREIGN KEY(session_id) REFERENCES live_sessions(session_id) ON DELETE CASCADE,
            FOREIGN KEY(product_id) REFERENCES catalog_products(product_id) ON DELETE CASCADE
        );

        -- 6. Orders Ledger & Financial Reconciliation
        CREATE TABLE IF NOT EXISTS orders_ledger (
            order_id TEXT PRIMARY KEY,
            session_id TEXT,
            product_id TEXT NOT NULL,
            sku_id TEXT,
            user_id TEXT,
            user_name TEXT,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_price_vnd INTEGER NOT NULL CHECK(unit_price_vnd >= 0),
            total_amount_vnd INTEGER NOT NULL CHECK(total_amount_vnd >= 0),
            order_status TEXT NOT NULL DEFAULT 'PAID',
            source TEXT DEFAULT 'SIMULATION',
            reconciliation_status TEXT DEFAULT 'UNRECONCILED',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(session_id) REFERENCES live_sessions(session_id),
            FOREIGN KEY(product_id) REFERENCES catalog_products(product_id)
        );

        -- 7. Immutable Events Audit Store
        CREATE TABLE IF NOT EXISTS events_audit_log (
            event_id TEXT PRIMARY KEY,
            session_id TEXT,
            event_type TEXT NOT NULL,
            source_type TEXT NOT NULL,
            correlation_id TEXT,
            payload_json TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        -- 8. Governance & Policy System Action Audit Trail
        CREATE TABLE IF NOT EXISTS system_action_audit_log (
            action_id TEXT PRIMARY KEY,
            session_id TEXT,
            action_type TEXT NOT NULL,
            target_sku TEXT,
            policy_decision TEXT,
            operator_approved INTEGER DEFAULT 1,
            execution_status TEXT NOT NULL DEFAULT 'COMPLETED',
            details_json TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        -- 9. Operator & System Activity Diary (Chủ Shop & AI Response Real-Time Audit)
        CREATE TABLE IF NOT EXISTS operator_activity_diary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_id TEXT UNIQUE NOT NULL,
            timestamp TEXT NOT NULL,
            actor TEXT NOT NULL DEFAULT 'SHOP_OWNER',
            action_type TEXT NOT NULL,
            user_action_label TEXT NOT NULL,
            system_reaction TEXT NOT NULL,
            payload_json TEXT,
            state_mutation_json TEXT,
            http_status INTEGER DEFAULT 200,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        -- Indexes for High-Speed Lookups and Audits
        CREATE INDEX IF NOT EXISTS idx_product_variants_product ON product_variants(product_id);
        CREATE INDEX IF NOT EXISTS idx_orders_ledger_session ON orders_ledger(session_id);
        CREATE INDEX IF NOT EXISTS idx_orders_ledger_product ON orders_ledger(product_id);
        CREATE INDEX IF NOT EXISTS idx_events_audit_session ON events_audit_log(session_id);
        CREATE INDEX IF NOT EXISTS idx_events_audit_type ON events_audit_log(event_type);
        CREATE INDEX IF NOT EXISTS idx_system_action_session ON system_action_audit_log(session_id);
        CREATE INDEX IF NOT EXISTS idx_activity_diary_timestamp ON operator_activity_diary(timestamp);
        CREATE INDEX IF NOT EXISTS idx_activity_diary_actor ON operator_activity_diary(actor);
        CREATE INDEX IF NOT EXISTS idx_activity_diary_action ON operator_activity_diary(action_type);
        """
        conn = self.get_connection()
        with self._lock:
            conn.executescript(schema_sql)

    def close(self) -> None:
        """Closes all active database connections."""
        with self._lock:
            for c in self._all_conns:
                try:
                    c.close()
                except Exception:
                    pass
            self._all_conns.clear()

            if hasattr(self, "_memory_conn") and self._memory_conn:
                try:
                    self._memory_conn.close()
                except Exception:
                    pass
                self._memory_conn = None

            if hasattr(self._local, "conn") and self._local.conn:
                try:
                    self._local.conn.close()
                except Exception:
                    pass
                self._local.conn = None
