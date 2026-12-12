#!/usr/bin/env python3
# 세션에서 변경한 새 프로젝트의 하네스 구성을 확인하는 선택적 훅이다.
import hashlib
import json
import os
from pathlib import Path
import sys
import time


SOURCE_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".sh", ".go", ".rs", ".rb", ".swift", ".java", ".c", ".cpp"}
SKIP_DIRECTORIES = {"node_modules", "venv", "__pycache__", "tmp", "temp", "scratch", "docs", "assets", "archive"}
MARKERS = ("docs/harness", "MASTER_PLAN.md", "CLAUDE.md", "AGENTS.md", ".no-harness")


def project_root(file_path, root, categories):
    try:
        parts = Path(file_path).resolve().relative_to(root).parts
    except (ValueError, OSError):
        return None
    if len(parts) < 2 or parts[0].startswith("."):
        return None
    if parts[0] in categories:
        if len(parts) < 3 or parts[1].startswith("."):
            return None
        return root / parts[0] / parts[1]
    return root / parts[0]


def needs_harness(project, max_age_hours):
    name = project.name.lower()
    if name.startswith(".") or name in SKIP_DIRECTORIES:
        return False
    if any(part in name for part in (".bak", ".backup", ".old", ".tmp")):
        return False
    if not project.is_dir() or any((project / marker).exists() for marker in MARKERS):
        return False
    info = project.stat()
    created = getattr(info, "st_birthtime", info.st_mtime)
    if time.time() - created > max_age_hours * 3600:
        return False
    for _, directories, files in os.walk(project):
        directories[:] = [d for d in directories if not d.startswith(".") and d not in SKIP_DIRECTORIES]
        if any(Path(name).suffix.lower() in SOURCE_EXTENSIONS for name in files):
            return True
    return False


def main():
    try:
        root_value = os.environ["HARNESS_PROJECTS_ROOT"]
        if not Path(root_value).is_absolute():
            return
        root = Path(root_value).resolve()
        categories = {name.strip() for name in os.environ.get("HARNESS_CATEGORIES", "").split(",") if name.strip()}
        max_age = float(os.environ.get("HARNESS_NEW_DIR_MAX_AGE_H", "24"))
        data = json.load(sys.stdin)
        session_id = str(data.get("session_id") or "nosession")
        session_key = hashlib.sha256(session_id.encode()).hexdigest()
        cache_dir = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
        state_dir = Path(os.environ.get("HARNESS_STATE_DIR") or cache_dir / "project-harness")
        state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        touched_path = state_dir / f"{session_key}.touched"
        prompted_path = state_dir / f"{session_key}.prompted"
        mode = sys.argv[1] if len(sys.argv) > 1 else "check"
        if mode == "collect":
            file_path = (data.get("tool_input") or {}).get("file_path")
            if file_path and project_root(file_path, root, categories):
                with touched_path.open("a", encoding="utf-8") as stream:
                    stream.write(str(Path(file_path).resolve()) + "\n")
            return
        if mode != "check" or data.get("stop_hook_active") or not touched_path.exists():
            return
        touched = touched_path.read_text(encoding="utf-8").splitlines()
        prompted = set(prompted_path.read_text(encoding="utf-8").splitlines()) if prompted_path.exists() else set()
        roots = {project_root(path, root, categories) for path in touched}
        hits = sorted(str(path) for path in roots if path and str(path) not in prompted and needs_harness(path, max_age))
        if hits:
            with prompted_path.open("a", encoding="utf-8") as stream:
                stream.write("\n".join(hits) + "\n")
            reason = "New projects may need a project harness: " + ", ".join(hits)
            reason += ". Use the project-harness skill if appropriate, or add .no-harness to opt out."
            print(json.dumps({"decision": "block", "reason": reason}))
    except (KeyError, ValueError, TypeError, OSError, json.JSONDecodeError):
        return


if __name__ == "__main__":
    main()
