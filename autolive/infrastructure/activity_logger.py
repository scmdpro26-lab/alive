"""
SCMD Auto Live - Master System Activity Diary (Nhật Ký Hoạt Động Hệ Thống).
Records detailed operator clicks, user interactions, and corresponding AI Director/System reactions.
Supports Triple-Persistence: Formatted Text Log, Machine JSONL, and SQLite WAL Database.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
import json
import logging
import os
from pathlib import Path
import threading
import time
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


@dataclass
class ActivityEntry:
    entry_id: str
    timestamp: str  # ISO-8601
    time_display: str  # HH:MM:SS DD/MM/YYYY
    actor: str  # SHOP_OWNER, AI_DIRECTOR, VIEWER, TIMELINE_ENGINE, SYSTEM
    action_type: str  # PIN_PRODUCT, FLASH_SALE, EMERGENCY_STOP, etc.
    user_action_label: str  # Friendly Vietnamese description
    system_reaction: str  # Friendly Vietnamese description of system reaction
    payload: Dict[str, Any] = field(default_factory=dict)
    state_mutation: Dict[str, Any] = field(default_factory=dict)
    http_status: int = 200


class SystemActivityDiary:
    """
    Singleton Manager for System Activity Diary.
    Records operator clicks and system responses across disk files and SQLite database.
    """
    _instance = None
    _lock = threading.RLock()

    @classmethod
    def get_instance(cls, log_dir: Optional[str] = None, db_manager: Optional[Any] = None) -> "SystemActivityDiary":
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls(log_dir=log_dir, db_manager=db_manager)
            return cls._instance

    def __init__(self, log_dir: Optional[str] = None, db_manager: Optional[Any] = None):
        if not log_dir:
            base_dir = Path(__file__).resolve().parent.parent.parent
            self.log_path = base_dir / "logs"
        else:
            self.log_path = Path(log_dir)

        self.log_path.mkdir(parents=True, exist_ok=True)
        self.db_manager = db_manager
        self._memory_cache: List[ActivityEntry] = []
        self._file_lock = threading.RLock()

    def set_db_manager(self, db_manager: Any) -> None:
        self.db_manager = db_manager

    def record_activity(
        self,
        actor: str,
        action_type: str,
        user_action_label: str,
        system_reaction: str,
        payload: Optional[Dict[str, Any]] = None,
        state_mutation: Optional[Dict[str, Any]] = None,
        http_status: int = 200,
    ) -> ActivityEntry:
        """
        Records an interaction between user/operator and system.
        Persists to:
        1. Formatted human-readable text log: logs/activity_diary_YYYYMMDD.log
        2. Machine JSONL log: logs/activity_diary_latest.jsonl
        3. SQLite Database: operator_activity_diary table
        """
        now = datetime.now()
        timestamp_iso = now.isoformat()
        time_display = now.strftime("%H:%M:%S %d/%m/%Y")
        entry_id = f"act_{int(time.time() * 1000)}_{os.urandom(2).hex()}"

        payload = payload or {}
        state_mutation = state_mutation or {}

        entry = ActivityEntry(
            entry_id=entry_id,
            timestamp=timestamp_iso,
            time_display=time_display,
            actor=actor,
            action_type=action_type,
            user_action_label=user_action_label,
            system_reaction=system_reaction,
            payload=payload,
            state_mutation=state_mutation,
            http_status=http_status,
        )

        with self._file_lock:
            # 1. In-memory cache (keep last 500 entries)
            self._memory_cache.insert(0, entry)
            if len(self._memory_cache) > 500:
                self._memory_cache.pop()

            # 2. Write to Human-Readable Log
            day_str = now.strftime("%Y%m%d")
            human_log_file = self.log_path / f"activity_diary_{day_str}.log"
            try:
                with open(human_log_file, "a", encoding="utf-8") as f:
                    actor_icon = {
                        "SHOP_OWNER": "👤 [CHỦ SHOP]",
                        "AI_DIRECTOR": "🤖 [ĐẠO DIỄN AI]",
                        "VIEWER": "👩 [KHÁCH XEM LIVE]",
                        "TIMELINE_ENGINE": "⏰ [KỊCH BẢN NỀN]",
                        "SYSTEM": "⚙️ [HỆ THỐNG]",
                    }.get(actor, f"[{actor}]")

                    f.write(f"[{time_display}] {actor_icon} Thao tác: {user_action_label} (Action: {action_type})\n")
                    f.write(f"  └── 🤖 Phản hồi: {system_reaction} (HTTP {http_status})\n")
                    if payload:
                        payload_clean = json.dumps(payload, ensure_ascii=False)
                        f.write(f"  └── 📦 Tham số: {payload_clean}\n")
                    if state_mutation:
                        mutation_clean = json.dumps(state_mutation, ensure_ascii=False)
                        f.write(f"  └── 📊 Biến động trạng thái: {mutation_clean}\n")
                    f.write("\n")
            except Exception as e:
                logger.warning(f"Failed to write human-readable activity log: {e}")

            # 3. Write to Machine JSONL Log
            jsonl_file = self.log_path / "activity_diary_latest.jsonl"
            try:
                with open(jsonl_file, "a", encoding="utf-8") as f:
                    f.write(json.dumps(asdict(entry), ensure_ascii=False) + "\n")
            except Exception as e:
                logger.warning(f"Failed to write JSONL activity log: {e}")

        # 4. Write to SQLite Database if available
        if self.db_manager:
            try:
                conn = self.db_manager.get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO operator_activity_diary (
                        entry_id, timestamp, actor, action_type,
                        user_action_label, system_reaction,
                        payload_json, state_mutation_json, http_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        entry.entry_id,
                        entry.timestamp,
                        entry.actor,
                        entry.action_type,
                        entry.user_action_label,
                        entry.system_reaction,
                        json.dumps(entry.payload, ensure_ascii=False),
                        json.dumps(entry.state_mutation, ensure_ascii=False),
                        entry.http_status,
                    ),
                )
                cursor.close()
            except Exception as e:
                logger.debug(f"Could not persist activity log to SQLite (non-fatal): {e}")

        return entry

    def get_recent_activities(
        self,
        limit: int = 50,
        actor: Optional[str] = None,
        action_type: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieves recent activity entries with optional filters.
        """
        # Try database first if initialized
        if self.db_manager:
            try:
                conn = self.db_manager.get_connection()
                cursor = conn.cursor()
                query = "SELECT * FROM operator_activity_diary"
                params: List[Any] = []
                clauses: List[str] = []

                if actor:
                    clauses.append("actor = ?")
                    params.append(actor)
                if action_type:
                    clauses.append("action_type = ?")
                    params.append(action_type)

                if clauses:
                    query += " WHERE " + " AND ".join(clauses)
                query += " ORDER BY id DESC LIMIT ?"
                params.append(limit)

                cursor.execute(query, params)
                rows = cursor.fetchall()
                results = []
                for row in rows:
                    r = dict(row)
                    results.append({
                        "entry_id": r.get("entry_id", ""),
                        "timestamp": r.get("timestamp", ""),
                        "actor": r.get("actor", ""),
                        "action_type": r.get("action_type", ""),
                        "user_action_label": r.get("user_action_label", ""),
                        "system_reaction": r.get("system_reaction", ""),
                        "payload": json.loads(r.get("payload_json", "{}")),
                        "state_mutation": json.loads(r.get("state_mutation_json", "{}")),
                        "http_status": r.get("http_status", 200),
                    })
                cursor.close()
                if results:
                    return results
            except Exception:
                pass

        # Fallback to in-memory cache
        with self._file_lock:
            filtered = list(self._memory_cache)
            if actor:
                filtered = [e for e in filtered if e.actor == actor]
            if action_type:
                filtered = [e for e in filtered if e.action_type == action_type]
            return [asdict(e) for e in filtered[:limit]]


# Global convenience helper
def record_system_activity(
    actor: str,
    action_type: str,
    user_action_label: str,
    system_reaction: str,
    payload: Optional[Dict[str, Any]] = None,
    state_mutation: Optional[Dict[str, Any]] = None,
    http_status: int = 200,
) -> ActivityEntry:
    """Convenience functional wrapper to record system activities."""
    diary = SystemActivityDiary.get_instance()
    return diary.record_activity(
        actor=actor,
        action_type=action_type,
        user_action_label=user_action_label,
        system_reaction=system_reaction,
        payload=payload,
        state_mutation=state_mutation,
        http_status=http_status,
    )
