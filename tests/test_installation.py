# 문서에 실린 설치 명령과 훅 설정 예제를 임시 공간에서 검증한다.
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
README = (REPO / "README.md").read_text(encoding="utf-8")


class InstallationTests(unittest.TestCase):
    def test_skill_install_example_rejects_unset_and_existing_target(self):
        script = re.search(r"```sh\n(.*?)\n```", README, re.DOTALL).group(1)
        env = os.environ.copy()
        env.pop("WORKSPACE", None)
        missing = subprocess.run(["sh", "-c", script], cwd=REPO, env=env, capture_output=True)
        self.assertNotEqual(missing.returncode, 0)
        with tempfile.TemporaryDirectory() as temporary:
            env["WORKSPACE"] = temporary
            first = subprocess.run(["sh", "-c", script], cwd=REPO, env=env, capture_output=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            target = Path(temporary) / ".claude/skills/project-harness/SKILL.md"
            self.assertTrue(target.exists())
            self.assertEqual((target.parent / "LICENSE").read_bytes(), (REPO / "LICENSE").read_bytes())
            target.write_text("existing", encoding="utf-8")
            second = subprocess.run(["sh", "-c", script], cwd=REPO, env=env, capture_output=True)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), "existing")

    def test_hook_example_is_valid_json(self):
        settings = re.search(r"```json\n(.*?)\n```", README, re.DOTALL).group(1)
        config = json.loads(settings)
        self.assertIn("PostToolUse", config["hooks"])
        self.assertIn("Stop", config["hooks"])
