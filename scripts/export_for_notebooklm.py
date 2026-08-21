#!/usr/bin/env python3
"""
SCMD Auto Live - NotebookLM Codebase Exporter & Bundler
Extracts, structures, and bundles the entire codebase into clean, token-efficient Markdown sources
specifically formatted for Google NotebookLM (RAG context).
"""

import os
import sys
from pathlib import Path
from typing import List, Set

ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "docs" / "notebooklm"

IGNORE_DIRS: Set[str] = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    "logs",
    "dist",
    "build",
    ".audit",
    "scmd_auto_live.egg-info",
    "data",
    "scratch",
    "assets",
}

IGNORE_EXTENSIONS: Set[str] = {
    ".pyc", ".pyo", ".pyd", ".db", ".wal", ".shm",
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".webm", ".avi", ".mov",
    ".zip", ".tar.gz", ".rar", ".7z", ".ico", ".svg", ".ttf", ".woff", ".woff2"
}


def should_include(file_path: Path) -> bool:
    for part in file_path.parts:
        if part in IGNORE_DIRS:
            return False
    if file_path.suffix.lower() in IGNORE_EXTENSIONS:
        return False
    if file_path.name.startswith("."):
        if file_path.name not in [".gitignore", ".cursorrules"]:
            return False
    return True


def read_file_safely(file_path: Path) -> str:
    try:
        return file_path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"# Error reading file: {e}"


def get_lang(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    mapping = {
        ".py": "python",
        ".js": "javascript",
        ".html": "html",
        ".css": "css",
        ".json": "json",
        ".md": "markdown",
        ".bat": "batch",
        ".sh": "bash",
        ".toml": "toml",
        ".txt": "text",
        ".gitignore": "gitignore",
    }
    return mapping.get(ext, "")


def generate_file_markdown(file_path: Path, relative_to: Path) -> str:
    rel_path = file_path.relative_to(relative_to).as_posix()
    content = read_file_safely(file_path)
    lang = get_lang(file_path)
    lines_count = len(content.splitlines())
    
    return (
        f"\n\n{'='*70}\n"
        f"### FILE: `{rel_path}` ({lines_count} lines)\n"
        f"{'='*70}\n\n"
        f"```{lang}\n"
        f"{content}\n"
        f"```\n"
    )


def bundle_category(title: str, description: str, files: List[Path], output_file: Path):
    output_file.parent.mkdir(parents=True, exist_ok=True)
    header = [
        f"# {title}",
        f"",
        f"> **Description:** {description}",
        f"> **Total Files:** {len(files)}",
        f"> **Generated For:** Google NotebookLM AI Knowledge Base",
        f"",
        f"## 📑 Mục Lục Các File (Table of Files):",
    ]
    
    for f in files:
        rel = f.relative_to(ROOT_DIR).as_posix()
        header.append(f"- `{rel}`")
    
    body = []
    for f in files:
        body.append(generate_file_markdown(f, ROOT_DIR))
        
    full_content = "\n".join(header) + "\n" + "".join(body)
    output_file.write_text(full_content, encoding="utf-8")
    size_mb = len(full_content.encode("utf-8")) / (1024 * 1024)
    print(f"  [+] Created: {output_file.name} ({len(files)} files, {size_mb:.2f} MB)")


def main():
    print("=" * 70)
    print("  SCMD AUTO LIVE - NOTEBOOKLM CODEBASE EXPORTER")
    print("=" * 70)
    
    all_files = []
    for root, dirs, filenames in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in filenames:
            fpath = Path(root) / fname
            if should_include(fpath):
                all_files.append(fpath)

    # Categorize files
    docs_files = []
    backend_core = []
    api_infra = []
    frontend_ui = []
    test_files = []

    for f in sorted(all_files):
        rel = f.relative_to(ROOT_DIR).as_posix()
        if rel.startswith("docs/") or f.suffix == ".md" or f.name in ["pyproject.toml", "requirements.txt", "KHOI_CHAY_LIVE.bat", ".gitignore"]:
            docs_files.append(f)
        elif rel.startswith("autolive/brain/") or rel.startswith("autolive/director/") or rel.startswith("autolive/domain/") or rel.startswith("autolive/engines/"):
            backend_core.append(f)
        elif rel.startswith("autolive/"):
            api_infra.append(f)
        elif rel.startswith("ui/"):
            frontend_ui.append(f)
        elif rel.startswith("tests/"):
            test_files.append(f)
        else:
            docs_files.append(f)

    # 1. Module Bundles
    bundle_category(
        "SCMD Auto Live - 01 Architecture & Specifications",
        "Tài liệu kiến trúc tổng thể, quy chuẩn triết lý, đặc tả hệ thống, hướng dẫn sử dụng và cấu hình.",
        docs_files,
        OUTPUT_DIR / "01_ARCHITECTURE_AND_DOCS.md"
    )

    bundle_category(
        "SCMD Auto Live - 02 Core Backend Brain & Engines",
        "Bộ não AI (Brain, Intent, Policy Engine), Sales Director, Audio Director, và các Engine điều phối Livestream.",
        backend_core,
        OUTPUT_DIR / "02_CORE_BACKEND_BRAIN_ENGINES.md"
    )

    bundle_category(
        "SCMD Auto Live - 03 API, Execution & Integrations",
        "Tầng API REST/WebSocket, Gateway thực thi, OBS WebSocket Adapter, TikTok Shop Scraper & TTS Provider.",
        api_infra,
        OUTPUT_DIR / "03_API_INTEGRATIONS_EXECUTION.md"
    )

    bundle_category(
        "SCMD Auto Live - 04 Frontend Studio & OBS 9:16 Overlay",
        "Giao diện Studio điều khiển, MC 3D Canvas Renderer (Bay lượn & Nhào lộn 360), Audio Engine, và Layout Resolver.",
        frontend_ui,
        OUTPUT_DIR / "04_FRONTEND_STUDIO_OBS_OVERLAY.md"
    )

    bundle_category(
        "SCMD Auto Live - 05 Full Verification & Test Suite",
        "Toàn bộ 399 bài kiểm thử đơn vị, kiểm thử tích hợp và kịch bản mô phỏng Golden Scenarios.",
        test_files,
        OUTPUT_DIR / "05_FULL_TEST_SUITE_AND_SCENARIOS.md"
    )

    # 2. Master All-In-One Bundle
    master_files = docs_files + backend_core + api_infra + frontend_ui + test_files
    bundle_category(
        "SCMD Auto Live - MASTER COMPLETE CODEBASE (All-In-One)",
        "Toàn bộ mã nguồn, tài liệu, giao diện và bộ kiểm thử của dự án SCMD Auto Live v5.0 trong 1 file Markdown duy nhất.",
        master_files,
        OUTPUT_DIR / "SCMD_AUTO_LIVE_ALL_IN_ONE.md"
    )

    print("\n" + "=" * 70)
    print(f"  [SUCCESS] All files exported to: {OUTPUT_DIR}")
    print(f"  Total code files packaged: {len(master_files)}")
    print("=" * 70)


if __name__ == "__main__":
    main()
