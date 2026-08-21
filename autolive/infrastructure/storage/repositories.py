"""
Repository Implementations for SQLite Storage: Sessions, Catalog, Orders Ledger, and Event Store.
"""

import json
import sqlite3
from typing import Optional, List, Dict, Any, Tuple

from autolive.domain.models import (
    LiveProduct,
    ProductVariant,
    ProductContent,
    ProductScript,
    ProductMetrics,
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.events.normalized_event import NormalizedEvent
from autolive.domain.actions.action_decision import ActionDecision
from autolive.infrastructure.storage.database import SqliteDatabaseManager


class SqliteSessionRepository:
    """
    Persists and restores Live Streaming Sessions, Product States, and Timeline Segments.
    """

    def __init__(self, db: SqliteDatabaseManager):
        self.db = db

    def save_session(
        self,
        session_id: str,
        status: str = "IDLE",
        started_at: Optional[str] = None,
        ended_at: Optional[str] = None,
        total_revenue_vnd: Optional[int] = None,
        total_orders_paid: Optional[int] = None,
        operating_mode: Optional[str] = None,
    ) -> None:
        query = """
        INSERT INTO live_sessions (
            session_id, status, started_at, ended_at, total_revenue_vnd, total_orders_paid, operating_mode
        ) VALUES (?, ?, ?, ?, COALESCE(?, 0), COALESCE(?, 0), COALESCE(?, 'AUTONOMOUS'))
        ON CONFLICT(session_id) DO UPDATE SET
            status = excluded.status,
            started_at = COALESCE(excluded.started_at, live_sessions.started_at),
            ended_at = COALESCE(excluded.ended_at, live_sessions.ended_at),
            total_revenue_vnd = CASE WHEN ? IS NOT NULL THEN ? ELSE live_sessions.total_revenue_vnd END,
            total_orders_paid = CASE WHEN ? IS NOT NULL THEN ? ELSE live_sessions.total_orders_paid END,
            operating_mode = COALESCE(excluded.operating_mode, live_sessions.operating_mode);
        """
        with self.db.transaction() as conn:
            conn.execute(query, (
                session_id, status, started_at, ended_at, total_revenue_vnd, total_orders_paid, operating_mode,
                total_revenue_vnd, total_revenue_vnd,
                total_orders_paid, total_orders_paid,
            ))

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute("SELECT * FROM live_sessions WHERE session_id = ?;", (session_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def get_latest_session(self) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute("SELECT * FROM live_sessions ORDER BY created_at DESC LIMIT 1;")
        row = cur.fetchone()
        return dict(row) if row else None

    def save_session_product_state(
        self,
        session_id: str,
        product_id: str,
        lifecycle_state: str,
        presentation_state: str,
        commerce_state: str,
        inventory_state: str,
        queue_order: int = 0,
        active_discount_percent: float = 0.0,
        impressions: int = 0,
        pitch_duration_s: float = 0.0,
        orders_paid: int = 0,
        revenue_vnd: int = 0,
    ) -> None:
        query = """
        INSERT INTO session_product_state (
            session_id, product_id, lifecycle_state, presentation_state, commerce_state, inventory_state,
            queue_order, active_discount_percent, impressions, pitch_duration_s, orders_paid, revenue_vnd, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(session_id, product_id) DO UPDATE SET
            lifecycle_state = excluded.lifecycle_state,
            presentation_state = excluded.presentation_state,
            commerce_state = excluded.commerce_state,
            inventory_state = excluded.inventory_state,
            queue_order = excluded.queue_order,
            active_discount_percent = excluded.active_discount_percent,
            impressions = excluded.impressions,
            pitch_duration_s = excluded.pitch_duration_s,
            orders_paid = excluded.orders_paid,
            revenue_vnd = excluded.revenue_vnd,
            updated_at = CURRENT_TIMESTAMP;
        """
        with self.db.transaction() as conn:
            conn.execute(query, (
                session_id, product_id, lifecycle_state, presentation_state, commerce_state, inventory_state,
                queue_order, float(active_discount_percent), impressions, pitch_duration_s, orders_paid, revenue_vnd
            ))

    def get_session_product_states(self, session_id: str) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute(
            "SELECT * FROM session_product_state WHERE session_id = ? ORDER BY queue_order ASC;",
            (session_id,)
        )
        return [dict(r) for r in cur.fetchall()]

    def save_timeline_segments(
        self,
        session_id: str,
        product_id: str,
        segments: List[Dict[str, Any]],
    ) -> None:
        query = """
        INSERT INTO session_timeline_segments (
            session_id, product_id, segment_index, title, script_vietnamese,
            prompt_video_gen, duration_s, video_url, broll_layout, upload_state, obs_scene_name, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(session_id, product_id, segment_index) DO UPDATE SET
            title = excluded.title,
            script_vietnamese = excluded.script_vietnamese,
            prompt_video_gen = excluded.prompt_video_gen,
            duration_s = excluded.duration_s,
            video_url = excluded.video_url,
            broll_layout = excluded.broll_layout,
            upload_state = excluded.upload_state,
            obs_scene_name = excluded.obs_scene_name,
            updated_at = CURRENT_TIMESTAMP;
        """
        with self.db.transaction() as conn:
            for s in segments:
                conn.execute(query, (
                    session_id,
                    product_id,
                    int(s.get("segment_index", 1)),
                    s.get("title", ""),
                    s.get("script_vietnamese") or s.get("script_text", ""),
                    s.get("prompt_video_gen", ""),
                    float(s.get("duration_s", 0.0)),
                    s.get("video_url", ""),
                    s.get("broll_layout", "FULL_SCREEN"),
                    s.get("upload_state", "READY"),
                    s.get("obs_scene_name", "SCENE_MAIN"),
                ))

    def get_timeline_segments(self, session_id: str, product_id: str) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute(
            "SELECT * FROM session_timeline_segments WHERE session_id = ? AND product_id = ? ORDER BY segment_index ASC;",
            (session_id, product_id)
        )
        return [dict(r) for r in cur.fetchall()]


class SqliteCatalogRepository:
    """
    Persists and queries master catalog products and SKU variants.
    """

    def __init__(self, db: SqliteDatabaseManager):
        self.db = db

    def save_product(self, product: LiveProduct) -> None:
        """
        Atomically upserts product details and all child variant records.
        """
        features_json = ""
        if product.script:
            features_json = json.dumps({
                "hook_script": product.script.hook_script,
                "feature_script": product.script.feature_script,
                "tryon_script": product.script.tryon_script,
                "fomo_cta_script": product.script.fomo_cta_script,
                "key_selling_points": product.script.key_selling_points,
            }, ensure_ascii=False)

        thumbnail = product.content.thumbnail_url if product.content else ""

        prod_query = """
        INSERT INTO catalog_products (
            product_id, name, category, base_price_vnd, floor_price_vnd, thumbnail_url, features_text, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(product_id) DO UPDATE SET
            name = excluded.name,
            category = excluded.category,
            base_price_vnd = excluded.base_price_vnd,
            floor_price_vnd = excluded.floor_price_vnd,
            thumbnail_url = excluded.thumbnail_url,
            features_text = excluded.features_text,
            updated_at = CURRENT_TIMESTAMP;
        """

        var_query = """
        INSERT INTO product_variants (
            sku_id, product_id, sku_code, variant_name, price_vnd, discount_price_vnd, stock, reserved_stock, size, color, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(sku_id) DO UPDATE SET
            product_id = excluded.product_id,
            sku_code = excluded.sku_code,
            variant_name = excluded.variant_name,
            price_vnd = excluded.price_vnd,
            discount_price_vnd = excluded.discount_price_vnd,
            stock = excluded.stock,
            reserved_stock = excluded.reserved_stock,
            size = excluded.size,
            color = excluded.color,
            updated_at = CURRENT_TIMESTAMP;
        """

        with self.db.transaction() as conn:
            conn.execute(prod_query, (
                product.product_id,
                product.name,
                product.category,
                int(product.base_price_vnd),
                int(product.floor_price_vnd),
                thumbnail,
                features_json,
            ))

            for v in product.variants:
                disc_price = int(v.discount_price_vnd) if v.discount_price_vnd is not None else int(v.price_vnd)
                conn.execute(var_query, (
                    v.sku_id,
                    product.product_id,
                    v.sku_code,
                    v.variant_name,
                    int(v.price_vnd),
                    disc_price,
                    int(v.stock),
                    int(v.reserved_stock),
                    v.size,
                    v.color,
                ))

    def get_product(self, product_id: str) -> Optional[LiveProduct]:
        conn = self.db.get_connection()
        p_cur = conn.execute("SELECT * FROM catalog_products WHERE product_id = ?;", (product_id,))
        p_row = p_cur.fetchone()
        if not p_row:
            return None

        v_cur = conn.execute("SELECT * FROM product_variants WHERE product_id = ?;", (product_id,))
        v_rows = v_cur.fetchall()

        variants = []
        for v in v_rows:
            variants.append(
                ProductVariant(
                    sku_id=v["sku_id"],
                    sku_code=v["sku_code"] or v["sku_id"],
                    variant_name=v["variant_name"],
                    price_vnd=int(v["price_vnd"]),
                    discount_price_vnd=int(v["discount_price_vnd"]) if v["discount_price_vnd"] is not None else None,
                    stock=int(v["stock"]),
                    reserved_stock=int(v["reserved_stock"]),
                    size=v["size"] or "",
                    color=v["color"] or "",
                )
            )

        script_obj = None
        if p_row["features_text"]:
            try:
                parsed = json.loads(p_row["features_text"])
                if isinstance(parsed, dict) and "hook_script" in parsed:
                    script_obj = ProductScript(
                        hook_script=parsed.get("hook_script", ""),
                        feature_script=parsed.get("feature_script", ""),
                        tryon_script=parsed.get("tryon_script", ""),
                        fomo_cta_script=parsed.get("fomo_cta_script", ""),
                        key_selling_points=parsed.get("key_selling_points", []),
                    )
                elif isinstance(parsed, list):
                    script_obj = ProductScript(
                        hook_script="",
                        feature_script="",
                        tryon_script="",
                        fomo_cta_script="",
                        key_selling_points=parsed,
                    )
            except Exception:
                script_obj = ProductScript(
                    hook_script="",
                    feature_script="",
                    tryon_script="",
                    fomo_cta_script="",
                    key_selling_points=[p_row["features_text"]],
                )

        return LiveProduct(
            product_id=p_row["product_id"],
            name=p_row["name"],
            category=p_row["category"] or "Thời Trang",
            base_price_vnd=int(p_row["base_price_vnd"]),
            floor_price_vnd=int(p_row["floor_price_vnd"]),
            variants=variants,
            content=ProductContent(thumbnail_url=p_row["thumbnail_url"] or ""),
            script=script_obj,
        )

    def get_all_products(self) -> List[LiveProduct]:
        conn = self.db.get_connection()
        p_cur = conn.execute("SELECT product_id FROM catalog_products ORDER BY created_at ASC;")
        prod_ids = [r["product_id"] for r in p_cur.fetchall()]

        products = []
        for pid in prod_ids:
            p = self.get_product(pid)
            if p:
                products.append(p)
        return products

    def update_variant_stock(self, sku_id: str, new_stock: int) -> bool:
        if new_stock < 0:
            raise ValueError(f"Tồn kho không được âm (nhận: {new_stock}).")

        with self.db.transaction() as conn:
            cur = conn.execute(
                "UPDATE product_variants SET stock = ?, updated_at = CURRENT_TIMESTAMP WHERE sku_id = ?;",
                (new_stock, sku_id)
            )
            return cur.rowcount > 0

    def decrement_variant_stock(self, sku_id: str, quantity: int) -> bool:
        if quantity <= 0:
            raise ValueError(f"Số lượng trừ kho phải lớn hơn 0 (nhận: {quantity}).")

        with self.db.transaction() as conn:
            cur = conn.execute("SELECT stock FROM product_variants WHERE sku_id = ?;", (sku_id,))
            row = cur.fetchone()
            if not row:
                return False
            curr_stock = int(row["stock"])
            if curr_stock < quantity:
                return False

            conn.execute(
                "UPDATE product_variants SET stock = stock - ?, updated_at = CURRENT_TIMESTAMP WHERE sku_id = ?;",
                (quantity, sku_id)
            )
            return True

    def delete_product(self, product_id: str) -> bool:
        with self.db.transaction() as conn:
            cur = conn.execute("DELETE FROM catalog_products WHERE product_id = ?;", (product_id,))
            return cur.rowcount > 0


class SqliteOrderLedgerRepository:
    """
    Manages immutable order entries, idempotency enforcement, and financial reconciliation.
    """

    def __init__(self, db: SqliteDatabaseManager):
        self.db = db

    def record_order(
        self,
        order_id: str,
        session_id: Optional[str],
        product_id: str,
        sku_id: Optional[str],
        user_id: str,
        user_name: str,
        quantity: int,
        unit_price_vnd: int,
        total_amount_vnd: int,
        order_status: str = "PAID",
        source: str = "SIMULATION",
        reconciliation_status: str = "UNRECONCILED",
    ) -> bool:
        """
        Inserts an order record.
        Raises sqlite3.IntegrityError if order_id already exists (Strict Idempotency).
        """
        query = """
        INSERT INTO orders_ledger (
            order_id, session_id, product_id, sku_id, user_id, user_name,
            quantity, unit_price_vnd, total_amount_vnd, order_status, source, reconciliation_status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction() as conn:
            conn.execute(query, (
                order_id,
                session_id,
                product_id,
                sku_id,
                user_id,
                user_name,
                int(quantity),
                int(unit_price_vnd),
                int(total_amount_vnd),
                order_status,
                source,
                reconciliation_status,
            ))
            return True

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute("SELECT * FROM orders_ledger WHERE order_id = ?;", (order_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def get_orders_for_session(self, session_id: str) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute(
            "SELECT * FROM orders_ledger WHERE session_id = ? ORDER BY created_at ASC;",
            (session_id,)
        )
        return [dict(r) for r in cur.fetchall()]

    def get_orders_for_product(self, product_id: str) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute(
            "SELECT * FROM orders_ledger WHERE product_id = ? ORDER BY created_at ASC;",
            (product_id,)
        )
        return [dict(r) for r in cur.fetchall()]

    def update_reconciliation_status(self, order_id: str, reconciliation_status: str) -> bool:
        with self.db.transaction() as conn:
            cur = conn.execute(
                "UPDATE orders_ledger SET reconciliation_status = ? WHERE order_id = ?;",
                (reconciliation_status, order_id)
            )
            return cur.rowcount > 0

    def get_total_session_revenue_and_orders(self, session_id: str) -> Tuple[int, int]:
        conn = self.db.get_connection()
        cur = conn.execute(
            """
            SELECT COALESCE(SUM(total_amount_vnd), 0) as total_rev, COUNT(order_id) as total_cnt
            FROM orders_ledger
            WHERE session_id = ? AND order_status = 'PAID';
            """,
            (session_id,)
        )
        row = cur.fetchone()
        if row:
            return int(row["total_rev"]), int(row["total_cnt"])
        return 0, 0


class SqliteEventStore:
    """
    Appends and queries immutable Normalized Events and Action Decisions for audits and replays.
    """

    def __init__(self, db: SqliteDatabaseManager):
        self.db = db

    def record_event(self, event: NormalizedEvent, session_id: Optional[str] = None) -> None:
        payload_str = json.dumps(event.payload, ensure_ascii=False)
        corr_id = event.trace_context.correlation_id if event.trace_context else ""

        query = """
        INSERT INTO events_audit_log (
            event_id, session_id, event_type, source_type, correlation_id, payload_json, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction() as conn:
            conn.execute(query, (
                event.event_id,
                session_id,
                event.event_type.value if hasattr(event.event_type, "value") else str(event.event_type),
                event.source.value if hasattr(event.source, "value") else str(event.source),
                corr_id,
                payload_str,
                str(event.occurred_at),
            ))

    def get_events_for_session(self, session_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        cur = conn.execute(
            "SELECT * FROM events_audit_log WHERE session_id = ? ORDER BY created_at ASC LIMIT ?;",
            (session_id, limit)
        )
        rows = cur.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            try:
                d["payload"] = json.loads(d["payload_json"])
            except Exception:
                d["payload"] = d["payload_json"]
            results.append(d)
        return results

    def record_action_decision(
        self,
        action_id: str,
        session_id: Optional[str],
        action_type: str,
        target_sku: Optional[str],
        policy_decision: str,
        operator_approved: bool = True,
        execution_status: str = "COMPLETED",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        details_str = json.dumps(details or {}, ensure_ascii=False)
        query = """
        INSERT INTO system_action_audit_log (
            action_id, session_id, action_type, target_sku, policy_decision,
            operator_approved, execution_status, details_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction() as conn:
            conn.execute(query, (
                action_id,
                session_id,
                action_type,
                target_sku,
                policy_decision,
                1 if operator_approved else 0,
                execution_status,
                details_str,
            ))

    def get_action_audit_logs(self, session_id: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        if session_id:
            cur = conn.execute(
                "SELECT * FROM system_action_audit_log WHERE session_id = ? ORDER BY created_at ASC LIMIT ?;",
                (session_id, limit)
            )
        else:
            cur = conn.execute(
                "SELECT * FROM system_action_audit_log ORDER BY created_at ASC LIMIT ?;",
                (limit,)
            )
        rows = cur.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            try:
                d["details"] = json.loads(d["details_json"])
            except Exception:
                d["details"] = d["details_json"]
            results.append(d)
        return results
