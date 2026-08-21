"""
SCMD Auto Live - Clean Code Audit Backup Utility
Packs the entire codebase into a clean, audited .zip archive without cache, venv, or temporary files.
"""

import os
import sys
import zipfile
from datetime import datetime
from pathlib import Path

# Force UTF-8 stdout if possible on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Directories to strictly exclude from the audit package
EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".audit",
    ".gemini",
    ".idea",
    ".vscode",
    "scmd_auto_live.egg-info",
    "build",
    "dist",
    "htmlcov",
    ".coverage",
    ".tmp",
    "videos",  # Exclude raw video asset folders
}

# File extensions and patterns to strictly exclude (including heavy video/media formats)
EXCLUDE_EXTS = {
    # Bytecode and logs
    ".pyc",
    ".pyo",
    ".pyd",
    ".log",
    ".tmp",
    ".DS_Store",
    # Heavy Video formats
    ".mp4",
    ".mov",
    ".avi",
    ".mkv",
    ".webm",
    ".flv",
    ".wmv",
    ".m4v",
    ".ts",
    # Heavy media / archives
    ".zip",
    ".tar",
    ".gz",
    ".7z",
    ".rar",
}

def create_clean_backup(output_dir: Path = None) -> Path:
    root_dir = Path(__file__).resolve().parent.parent
    if output_dir is None:
        output_dir = root_dir.parent  # Place backup outside project folder or in root

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"scmd_auto_live_AUDIT_CLEAN_{timestamp}.zip"
    zip_path = output_dir / zip_filename

    total_files = 0
    total_bytes = 0

    print(f"📦 Đang tạo bản backup sạch tại: {zip_path}")

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for current_path, dirs, files in os.walk(root_dir):
            current_p = Path(current_path)

            # Filter out excluded directories in-place so os.walk does not traverse them
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith(".")]

            for file in files:
                file_p = current_p / file
                
                # Check extension
                if file_p.suffix in EXCLUDE_EXTS or file.endswith("~") or file.startswith("."):
                    continue

                rel_path = file_p.relative_to(root_dir)

                # Skip any archive files themselves
                if rel_path.name.endswith(".zip") or rel_path.name.endswith(".tar.gz"):
                    continue

                try:
                    zipf.write(file_p, arcname=str(rel_path))
                    total_files += 1
                    total_bytes += file_p.stat().st_size
                except Exception as e:
                    print(f"⚠️ Bỏ qua file do lỗi đọc: {rel_path} ({e})")

    size_mb = total_bytes / (1024 * 1024)
    print(f"✅ HOÀN TẤT BACKUP AUDIT!")
    print(f"   - File lưu: {zip_path}")
    print(f"   - Tổng số file đóng gói: {total_files}")
    print(f"   - Dung lượng giải nén: {size_mb:.2f} MB")
    print(f"   - Dung lượng file nén: {zip_path.stat().st_size / (1024 * 1024):.2f} MB")
    return zip_path

if __name__ == "__main__":
    create_clean_backup()
