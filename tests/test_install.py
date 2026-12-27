"""用临时前缀执行完整 Linux 安装流程，不触碰宿主机的 /opt 或 sudo。"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name == "posix" and shutil.which("git"), "Linux + Git")
class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.repo = self.base / "source tree"
        self.system = self.base / "opt/mj-cli"
        self.commands = self.base / "usr/local/bin"
        self.local = self.base / "user bin"
        self.repo.mkdir()
        for name in ("install.sh", "update.sh", "uninstall.sh", "LICENSE",
                     "THIRD_PARTY_NOTICES.md", "README.md", "scripts/linux_install.py",
                     "bin/mj", "mj/commands.txt", "mj/cli.py", "assets/manifest.json",
                     "assets/terminal/index.json", "assets/heroes/terminal/index.json"):
            dest = self.repo / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(ROOT / name, dest)
        # 只改测试副本的固定路径。模拟 sudo 重新执行，确保测试不会调用真 sudo。
        helper = self.repo / "scripts/linux_install.py"
        code = helper.read_text(encoding="utf-8")
        for value in ("/opt/mj-cli", "/usr/local/bin", "/usr/bin"):
            code = code.replace(f'Path("{value}")', f'Path("{self.base}{value}")')
        code = code.replace("os.geteuid() != 0", 'not os.getenv("TEST_ROOT")')
        helper.write_text(code, encoding="utf-8")
        sudo = self.base / "sudo"
        sudo.write_text('#!/bin/sh\nset -eu\ntest "$1" = --\nshift\n'
                        'echo sudo >> "$HOME/log"\nexport TEST_ROOT=1\nexec "$@"\n')
        sudo.chmod(0o755)
        self.env = dict(HOME=str(self.base), PATH=f"{self.base}:{os.environ['PATH']}",
                        MJ_BIN_DIR=str(self.local), LANG="C.UTF-8",
                        GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="test",
                        GIT_AUTHOR_EMAIL="test@example.invalid",
                        GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.invalid")

    def call(self, *cmd, check=True):
        return subprocess.run(cmd, env=self.env, cwd=self.base, capture_output=True,
                              text=True, timeout=15, check=check)

    def git(self, *args):
        self.call("git", "-C", self.repo, *args)

    def test_system_lifecycle_after_checkout_removed(self):
        self.git("init")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.git("add", ".")
        self.git("commit", "-m", "initial")
        self.call(self.repo / "install.sh")
        self.assertEqual((self.base / "log").read_text(), "sudo\n")
        for name in ("install.sh", "uninstall.sh", "update.sh"):
            self.assertTrue(os.access(self.system / name, os.X_OK))
        self.assertFalse((self.system / ".git").exists())
        self.assertEqual((self.commands / "rdj").resolve(), self.system / "bin/mj")
        (self.repo / "README.md").write_text("new")
        table = self.repo / "mj/commands.txt"
        table.write_text(table.read_text().replace("rdj doom", "newname doom"))
        self.git("commit", "-am", "upgrade")
        mirror = self.base / "mirror.git"
        self.call("git", "clone", "--bare", self.repo, mirror)
        shutil.rmtree(self.repo)
        self.env["MJ_UPDATE_REMOTE"] = str(mirror)
        self.call(self.system / "update.sh", "--check")
        self.assertEqual((self.base / "log").read_text(), "sudo\n")
        self.call(self.system / "update.sh")
        self.assertEqual((self.system / "README.md").read_text(), "new")
        self.assertFalse((self.commands / "rdj").is_symlink())
        self.assertTrue((self.commands / "newname").is_symlink())
        self.call(self.system / "install.sh")
        replaced = self.commands / "doom"
        replaced.unlink()
        replaced.symlink_to("another-tool")
        self.call(self.system / "uninstall.sh")
        self.assertFalse(self.system.exists())
        self.assertEqual(list(self.commands.iterdir()), [replaced])
        self.assertEqual(os.readlink(replaced), "another-tool")

    def test_detect_current_dir_with_system_copy(self):
        self.call(self.repo / "install.sh")
        self.call(self.repo / "install.sh", "--current-dir")
        self.call(self.repo / "uninstall.sh")
        self.assertTrue((self.repo / "bin/mj").exists())
        self.assertFalse(list(self.local.iterdir()))
        self.assertTrue((self.commands / "mj").is_symlink())
        self.call(self.repo / "uninstall.sh")
        self.assertFalse(self.system.exists())
        self.assertFalse(list(self.commands.iterdir()))
        self.assertTrue((self.repo / "bin/mj").exists())

    def test_preserve_foreign_directory(self):
        self.system.mkdir(parents=True)
        keep = self.system / "other"
        keep.write_text("keep")
        for script in ("install.sh", "uninstall.sh"):
            self.assertNotEqual(self.call(self.repo / script, "--system", check=False).returncode, 0)
            self.assertEqual(keep.read_text(), "keep")

    def test_sudo_refusal_does_not_change_install_mode(self):
        (self.base / "sudo").write_text("#!/bin/sh\nexit 1\n")
        result = self.call(self.repo / "install.sh", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.system.exists())
        self.assertFalse(self.local.exists())

    def test_incomplete_copy_preserves_installed_version(self):
        self.call(self.repo / "install.sh")
        (self.repo / "assets/manifest.json").unlink()
        self.assertNotEqual(self.call(self.repo / "install.sh", check=False).returncode, 0)
        self.assertTrue((self.system / "assets/manifest.json").exists())
        self.assertTrue((self.commands / "mj").exists())

    def test_current_dir_update_stays_local(self):
        self.git("init")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.git("add", ".")
        self.git("commit", "-m", "initial")
        clone = self.base / "checkout"
        self.call("git", "clone", self.repo, clone)
        self.call(clone / "install.sh", "--current-dir")
        (self.repo / "README.md").write_text("new")
        self.git("commit", "-am", "upgrade")
        self.call(clone / "update.sh")
        self.assertFalse((self.base / "log").exists())
        self.assertEqual((clone / "README.md").read_text(), "new")
        self.assertEqual((self.local / "mj").resolve(), clone / "bin/mj")
