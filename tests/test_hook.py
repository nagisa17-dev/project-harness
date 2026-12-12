# 격리된 디렉터리에서 세션별 하네스 감지 동작을 검증한다.
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HOOK = Path(__file__).resolve().parents[1] / "hooks" / "harness_check.py"


class HarnessHookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "workspace"
        self.root.mkdir()
        self.env = os.environ.copy()
        self.env.update({
            "HARNESS_PROJECTS_ROOT": str(self.root),
            "HARNESS_STATE_DIR": str(Path(self.temp.name) / "state"),
            "HARNESS_CATEGORIES": "apps,services",
        })

    def run_hook(self, mode, payload):
        result = subprocess.run(
            [sys.executable, str(HOOK), mode],
            input=json.dumps(payload), text=True, capture_output=True, env=self.env, check=True,
        )
        return json.loads(result.stdout) if result.stdout else None

    def touch_project(self, relative):
        path = self.root / relative / "main.py"
        path.parent.mkdir(parents=True)
        path.write_text("pass\n", encoding="utf-8")
        self.run_hook("collect", {"session_id": "session", "tool_input": {"file_path": str(path)}})
        return path.parent

    def test_direct_and_category_projects_are_reported_once_per_session(self):
        first = self.touch_project("tool")
        second = self.touch_project("apps/demo")
        result = self.run_hook("check", {"session_id": "session"})
        self.assertEqual(result["decision"], "block")
        self.assertIn(str(first), result["reason"])
        self.assertIn(str(second), result["reason"])
        self.assertIsNone(self.run_hook("check", {"session_id": "session"}))

    def test_opt_out_and_existing_instructions_are_skipped(self):
        first = self.touch_project("one")
        second = self.touch_project("two")
        (first / ".no-harness").touch()
        (second / "CLAUDE.md").touch()
        self.assertIsNone(self.run_hook("check", {"session_id": "session"}))

    def test_recursion_guard_does_not_consume_pending_prompt(self):
        self.touch_project("one")
        self.assertIsNone(self.run_hook("check", {"session_id": "session", "stop_hook_active": True}))
        self.assertEqual(self.run_hook("check", {"session_id": "session"})["decision"], "block")

    def test_file_outside_root_is_ignored(self):
        outside = Path(self.temp.name) / "outside.py"
        outside.write_text("pass\n", encoding="utf-8")
        self.run_hook("collect", {"session_id": "../../session", "tool_input": {"file_path": str(outside)}})
        self.assertIsNone(self.run_hook("check", {"session_id": "../../session"}))

    def test_missing_configuration_is_silent(self):
        self.env.pop("HARNESS_PROJECTS_ROOT")
        self.assertIsNone(self.run_hook("check", {"session_id": "session"}))


if __name__ == "__main__":
    unittest.main()
