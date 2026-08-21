"""
Unit Tests for System Activity Diary (Nhật Ký Hoạt Động Hệ Thống).
Verifies recording of operator clicks, user interactions, AI responses,
triple-persistence (Human-Readable Log, Machine JSONL, SQLite WAL DB), and REST API queries.
"""

import asyncio
import json
from pathlib import Path
import tempfile
import unittest

from autolive.infrastructure.activity_logger import (
    SystemActivityDiary,
    record_system_activity,
)
from autolive.infrastructure.storage.database import SqliteDatabaseManager
from autolive.app.main import handle_http_request


class TestActivityDiary(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_dir = Path(self.temp_dir.name) / "logs"
        self.db_path = str(Path(self.temp_dir.name) / "autolive_test.db")

        # Initialize SQLite with schema
        self.db = SqliteDatabaseManager(self.db_path)
        self.db.initialize_schema()

        # Initialize Activity Diary with isolated temp dir and database
        SystemActivityDiary._instance = None
        self.diary = SystemActivityDiary.get_instance(
            log_dir=str(self.log_dir),
            db_manager=self.db,
        )

    def tearDown(self):
        SystemActivityDiary._instance = None
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass

    def test_record_operator_pin_and_triple_persistence(self):
        """Test recording an operator pin click and verify text log, JSONL, and SQLite persistence."""
        entry = self.diary.record_activity(
            actor="SHOP_OWNER",
            action_type="PIN_PRODUCT",
            user_action_label="Chủ shop bấm Ghim Áo Polo (SKU_POLO_01)",
            system_reaction="Đạo diễn AI chấp thuận -> Hiển thị Highlight Top-Right (194.000đ)",
            payload={"product_id": "SKU_POLO_01"},
            state_mutation={"pinned_product_id": "SKU_POLO_01", "selling_price_vnd": 194000},
            http_status=200,
        )

        self.assertIsNotNone(entry.entry_id)
        self.assertEqual(entry.actor, "SHOP_OWNER")
        self.assertEqual(entry.action_type, "PIN_PRODUCT")

        # 1. Verify Human-Readable Text Log
        log_files = list(self.log_dir.glob("activity_diary_*.log"))
        self.assertTrue(len(log_files) > 0, "Human readable log file must exist.")
        with open(log_files[0], "r", encoding="utf-8") as f:
            text_content = f.read()

        self.assertIn("👤 [CHỦ SHOP] Thao tác: Chủ shop bấm Ghim Áo Polo", text_content)
        self.assertIn("🤖 Phản hồi: Đạo diễn AI chấp thuận", text_content)
        self.assertIn("SKU_POLO_01", text_content)

        # 2. Verify JSONL Log
        jsonl_file = self.log_dir / "activity_diary_latest.jsonl"
        self.assertTrue(jsonl_file.exists(), "JSONL log file must exist.")
        with open(jsonl_file, "r", encoding="utf-8") as f:
            lines = f.readlines()

        self.assertEqual(len(lines), 1)
        data = json.loads(lines[0])
        self.assertEqual(data["entry_id"], entry.entry_id)
        self.assertEqual(data["action_type"], "PIN_PRODUCT")

        # 3. Verify SQLite Database Record
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM operator_activity_diary WHERE entry_id = ?", (entry.entry_id,))
        row = cursor.fetchone()
        self.assertIsNotNone(row, "Entry must be saved into SQLite database.")
        self.assertEqual(row["actor"], "SHOP_OWNER")
        self.assertEqual(row["action_type"], "PIN_PRODUCT")
        self.assertIn("Áo Polo", row["user_action_label"])
        cursor.close()

    def test_query_recent_activities_filtering(self):
        """Test retrieving recent activities with actor and action filters."""
        self.diary.record_activity(
            actor="SHOP_OWNER",
            action_type="FLASH_SALE",
            user_action_label="Kích hoạt Flash Sale -30%",
            system_reaction="AI áp dụng giá ưu đãi",
        )
        self.diary.record_activity(
            actor="VIEWER",
            action_type="SIMULATE_ORDER",
            user_action_label="Khách mua 1 Áo Polo",
            system_reaction="Đã trừ kho 1",
        )
        self.diary.record_activity(
            actor="SHOP_OWNER",
            action_type="EMERGENCY_STOP",
            user_action_label="Dừng khẩn cấp",
            system_reaction="Đã ngắt toàn bộ âm thanh",
        )

        # Query all
        all_acts = self.diary.get_recent_activities(limit=10)
        self.assertEqual(len(all_acts), 3)

        # Query by actor SHOP_OWNER
        owner_acts = self.diary.get_recent_activities(actor="SHOP_OWNER")
        self.assertEqual(len(owner_acts), 2)

        # Query by action_type SIMULATE_ORDER
        order_acts = self.diary.get_recent_activities(action_type="SIMULATE_ORDER")
        self.assertEqual(len(order_acts), 1)
        self.assertEqual(order_acts[0]["actor"], "VIEWER")

    async def test_rest_api_activity_diary_endpoints(self):
        """Test GET /api/activity/diary and POST /api/activity/diary/record."""
        # 1. Post client interaction
        post_payload = {
            "actor": "SHOP_OWNER",
            "action_type": "SWITCH_MC_POS",
            "user_action_label": "Chủ shop bấm Đổi Góc MC -> Góc Trái",
            "system_reaction": "MC Ảo đổi góc sang Góc Trái",
            "payload": {"position": "BOTTOM_LEFT"},
        }
        status, mime, body = await handle_http_request(
            "/api/activity/diary/record",
            "POST",
            json.dumps(post_payload).encode("utf-8")
        )
        self.assertEqual(status, 200)
        res_data = json.loads(body.decode("utf-8"))
        self.assertEqual(res_data["status"], "success")
        self.assertIn("entry_id", res_data)

        # 2. Get activity diary list
        status, mime, body = await handle_http_request(
            "/api/activity/diary?limit=10",
            "GET",
            b""
        )
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertTrue(len(data["activities"]) >= 1)
        self.assertEqual(data["activities"][0]["action_type"], "SWITCH_MC_POS")


if __name__ == "__main__":
    unittest.main()
