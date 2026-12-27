"""只用假播放器和内存管道，不要求声卡或音频服务。"""
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import Mock, patch

from mj import audio, cli, term

ROOT = Path(__file__).resolve().parents[1]
WAV = ROOT / "assets/hang.wav"


def fake(code):
    return sys.executable, ["-c", code, "{file}"]


class AudioTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"MJ_AUDIO_CMD": "", "MJ_AS": "mj", "MJ_ASSETS": ""})
        env.start()
        self.addCleanup(env.stop)

    def test_no_player_or_file(self):
        with patch.object(audio, "players", return_value=[]), redirect_stderr(io.StringIO()) as err:
            with audio.Sound(WAV):
                pass
            self.assertIn("未找到", err.getvalue())
            self.assertEqual(audio.Sound(None).test(), 1)
            self.assertIn("缺少", err.getvalue())

    def test_silent_means_no_probe(self):
        with patch.object(audio, "players") as probe, audio.Sound(None, enabled=False):
            probe.assert_not_called()

    def test_background_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "started"
            bad = fake("import sys; sys.stderr.write('device offline'); sys.exit(2)")
            good = fake(f"from pathlib import Path; Path({str(marker)!r}).touch()")
            with patch.object(audio, "players", return_value=[bad, good]), redirect_stderr(io.StringIO()) as err:
                with audio.Sound(WAV) as sound:
                    sound._thread.join(3)
                self.assertTrue(marker.exists())
                self.assertIn("device offline", err.getvalue())
                self.assertEqual(sound.selected, sys.executable)

    def test_cancel_does_not_retry(self):
        with patch.object(audio, "players", return_value=[
            fake("import time; time.sleep(30)"), fake("raise AssertionError")]):
            start = time.monotonic()
            with audio.Sound(WAV) as sound:
                time.sleep(0.06)
            self.assertFalse(sound._thread.is_alive())
            self.assertFalse(sound.failures)
            self.assertLess(time.monotonic() - start, 3)

    def test_failed_override_is_exclusive(self):
        with patch.dict(os.environ, {"MJ_AUDIO_CMD": str(ROOT / "no-such-player")}), \
                redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["--test-audio"]), 1)
            self.assertIn("no-such-player", err.getvalue())

    @unittest.skipUnless(os.name == "posix", "shell fixture")
    def test_ffplay_zero_exit_with_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ffplay"
            path.write_text("#!/bin/sh\necho 'audio open failed' >&2\nexit 0\n")
            path.chmod(0o755)
            with patch.dict(os.environ, {"PATH": tmp}), redirect_stderr(io.StringIO()) as err:
                self.assertEqual(cli.main(["--test-audio"]), 1)
                self.assertIn("audio open failed", err.getvalue())

    @unittest.skipUnless(os.name == "posix", "shell fixture")
    def test_ffplay_info_is_not_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ffplay"
            path.write_text("#!/bin/sh\necho 'SDL disk audio driver' >&2\nexit 0\n")
            path.chmod(0o755)
            with patch.dict(os.environ, {"PATH": tmp}), redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["--test-audio"]), 0)

    def test_winsound_lifetime(self):
        win = Mock(SND_FILENAME=1, SND_NODEFAULT=2, SND_ASYNC=4, SND_PURGE=8)
        with patch.object(audio, "_winsound", return_value=win), redirect_stdout(io.StringIO()):
            with audio.Sound(WAV) as sound:
                sound._thread.join(2)
                win.PlaySound.assert_called_with(str(WAV), 7)
            win.PlaySound.assert_called_with(None, 8)
            self.assertEqual(audio.Sound(WAV).test(), 0)
            win.PlaySound.assert_called_with(str(WAV), 3)

    def test_doctor_never_plays(self):
        with patch.dict(os.environ, {"SSH_CONNECTION": "test", "MJ_AUDIO_CMD": sys.executable}), \
                patch.object(audio.subprocess, "Popen") as spawn, redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["--doctor"]), 0)
            spawn.assert_not_called()
            for token in ("SSH", "hang.wav", "pose.wav", "--ssh-audio"):
                self.assertIn(token, out.getvalue())

    def test_ssh_wav_matches_animation(self):
        for key in ("hang", "pose"):
            result = subprocess.run(
                [sys.executable, str(ROOT / "bin/mj"), key, "--ssh-audio", "--fps", "1000"],
                env=dict(os.environ, MJ_AUDIO_CMD="must-not-run"), capture_output=True,
                check=True, timeout=5)
            self.assertEqual(result.stdout, (ROOT / f"assets/{key}.wav").read_bytes())
            self.assertTrue(result.stderr.startswith(term.ENTER_ALT.encode()))
            self.assertTrue(result.stderr.endswith(term.LEAVE_ALT.encode()))

    def test_bad_modes_are_rejected(self):
        with redirect_stderr(io.StringIO()), patch("sys.stdout.isatty", return_value=True):
            for args in (["--ssh-audio"], ["--ssh-audio", "--repeat", "2"],
                         ["--test-audio", "--no-audio"], ["--doctor", "--window"]):
                with self.assertRaises(SystemExit) as error:
                    cli.main(args)
                self.assertEqual(error.exception.code, 2)
