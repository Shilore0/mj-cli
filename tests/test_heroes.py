import os
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path

from mj import manifest, term, heroes

ROOT = Path(__file__).resolve().parents[1]


class Heroes(unittest.TestCase):
    def test_shared_effects(self):
        for command, expected in (("rdj", "doom"), ("喵喵锤", "thor"),
                                  ("桃总", "steve"), ("avengers", "random")):
            self.assertEqual(heroes.COMMANDS[command], expected)
        self.assertEqual(set(heroes.COMMANDS.values()), set(heroes.LABELS))

    def test_missing_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MJ_AS="doom", MJ_ASSETS=tmp)
            result = subprocess.run([os.sys.executable, str(ROOT / "bin/mj"), "--force"],
                                    env=env, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn(b"Traceback", result.stderr)

    def test_frames(self):
        for name in ("doom", "thor", "steve"):
            for theme in ("light", "dark"):
                entry, data = manifest.load_terminal(ROOT / "assets/heroes", name, theme)
                self.assertGreater(entry["count"], 30)
                self.assertEqual(entry["fps"], 24)
                self.assertEqual([b["width"] for b in entry["buckets"]], [18, 26, 36, 50, 68])
                for b in entry["buckets"]:
                    frames = [zlib.decompress(data[i:i+n]).decode()
                              for i, n in zip(b["offsets"], b["lengths"])]
                    self.assertEqual(len(frames), entry["count"])
                    self.assertGreater(len(set(frames)), 10)
                    self.assertTrue(all(len(f.split("\n")) == b["rows"] for f in frames))

    @unittest.skipUnless(os.name == "posix", "Linux installers")
    def test_install(self):
        with tempfile.TemporaryDirectory() as folder:
            env = dict(os.environ, MJ_BIN_DIR=folder, PATH=folder + ":" + os.environ["PATH"])
            env.pop("MJ_AS", None)

            def run(*args, check=True):
                return subprocess.run(args, cwd=ROOT, env=env, capture_output=True,
                                      text=True, check=check, timeout=10)

            run("./install.sh", "--current-dir")
            run("./install.sh", "--current-dir")
            for name in heroes.COMMANDS:
                self.assertEqual(run(name).stdout.strip(), name.upper())
                self.assertIn(name, run(name, "--help").stdout)
                effect = run(name, "--pick-only").stdout.split()[0]
                if heroes.COMMANDS[name] == "random":
                    self.assertIn(effect, ("doom", "thor", "steve"))
                else:
                    self.assertEqual(effect, heroes.COMMANDS[name])
                self.assertTrue((ROOT / "bin" / (name + ".cmd")).is_file())
                self.assertEqual(run(name, "--fps", "nan", check=False).returncode, 2)
                out = run(name, "--force", "--fps", "500", "--theme", "light",
                          "--size", "26", "-n", "2").stdout
                self.assertEqual(out.count(term.ENTER_ALT), 2)
                self.assertTrue(out.endswith(term.LEAVE_ALT))
                self.assertEqual(run("mj", name, check=False).returncode, 2)
            for name in ("mj", "MJ"):
                self.assertIn("hang", run(name, "hang", "--pick-only").stdout)
            run("./uninstall.sh", "--current-dir")
            self.assertFalse(list(Path(folder).iterdir()))
            existing = Path(folder) / "doom"
            existing.write_text("keep")
            other = Path(folder) / "thor"
            other.symlink_to("missing")
            run("./install.sh", "--current-dir")
            run("./uninstall.sh", "--current-dir")
            self.assertEqual(existing.read_text(), "keep")
            self.assertTrue(other.is_symlink())
