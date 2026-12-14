"""用独立暂存区测试提交检查，不修改源仓库、用户钩子或全局配置。"""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "project-development-standard" / "scripts"
WORK = "feature/20261214-new-device-login"


def run(path, *command):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return subprocess.run(command, cwd=path, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, timeout=10)


class NamingTest(unittest.TestCase):
    def test_calendar_and_terms(self):
        for name, expected in [
            (WORK, 0), ("fix/20240229-oauth-v2-client", 0), ("feature_online", 0),
            ("fix/20260229-login", 1), ("fix/20260231-login", 1),
            ("feature/20261214--login", 1), ("feature/20261214-login--retry", 1),
            ("feature/20261214-login-", 1), ("feature/20261214-login-final", 1),
            ("feature/20261214-20261020", 1), ("docs/20261214-login", 1),
        ]:
            with self.subTest(name=name):
                result = run(ROOT, sys.executable, "-B", SCRIPTS / "check_branch_name.py", name)
                self.assertEqual(result.returncode, expected, result.stdout)


class ChangeCheckTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "--quiet", "--template=")
        self.git("symbolic-ref", "HEAD", "refs/heads/" + WORK)

    def git(self, *args):
        result = run(self.repo, "git", *args)
        self.assertEqual(result.returncode, 0, result.stdout)
        return result.stdout.strip()

    def inspect(self, expected, *args, root=None):
        result = run(root or self.repo, sys.executable, "-B", SCRIPTS / "check_changes.py", *args)
        self.assertEqual(result.returncode, expected, result.stdout)
        return result.stdout

    def test_only_index_is_checked_and_content_is_not_logged(self):
        file = self.repo / "example.md"
        file.write_text("clean\n", encoding="utf-8")
        self.git("add", "example.md")
        file.write_text("not-for-ci-output   \n", encoding="utf-8")
        self.inspect(0, "--staged", "--strict")
        self.git("add", "example.md")
        file.write_text("clean\n", encoding="utf-8")
        before = self.git("ls-files", "--stage")
        self.assertIn("[告警]", self.inspect(0, "--staged"))
        self.assertNotIn("not-for-ci-output", self.inspect(1, "--staged", "--strict"))
        self.assertEqual(before, self.git("ls-files", "--stage"))

    def test_protected_branch_wins_over_legacy_exemption(self):
        self.git("symbolic-ref", "HEAD", "refs/heads/feature_online")
        self.assertIn("[告警]", self.inspect(0, "--staged"))
        self.inspect(1, "--staged", "--strict", "--legacy", "feature_online")
        self.git("symbolic-ref", "HEAD", "refs/heads/custom-production")
        self.inspect(1, "--staged", "--strict", "--protected", "custom-production",
                     "--legacy", "custom-production")

    def test_branch_error_does_not_echo_untrusted_input(self):
        self.git("symbolic-ref", "HEAD", "refs/heads/feature/20261214-Private_Label")
        self.assertNotIn("Private_Label", self.inspect(1, "--staged", "--strict"))

    def test_legacy_name_does_not_disable_diff_check(self):
        self.git("symbolic-ref", "HEAD", "refs/heads/old_name")
        self.inspect(1, "--staged", "--strict")
        self.inspect(0, "--staged", "--strict", "--legacy", "old_name")
        (self.repo / "example.md").write_text("bad   \n", encoding="utf-8")
        self.git("add", "example.md")
        self.inspect(1, "--staged", "--strict", "--legacy", "old_name")

    def test_ci_rejects_missing_inputs(self):
        args = ("--ci", "0" * 40, "1" * 40)
        self.inspect(2, *args, "--strict")
        self.inspect(2, *args, "--branch", WORK, "--strict")
        self.assertIn("[未完成]", self.inspect(0, *args, "--branch", WORK))
        self.inspect(2, "--staged", "--branch", WORK)

    def test_ci_uses_explicit_source_not_checkout_name(self):
        # 只读已有提交，不在临时库中创建提交。源码压缩包可能没有 Git 历史。
        head = run(ROOT, "git", "rev-parse", "--verify", "HEAD")
        if head.returncode:
            self.skipTest("没有可用的 Git 提交")
        sha = head.stdout.strip()
        args = ("--ci", sha, sha, "--strict", "--branch")
        self.inspect(0, *args, WORK, root=ROOT)
        self.inspect(1, *args, "feature_online", root=ROOT)


if __name__ == "__main__":
    unittest.main()
