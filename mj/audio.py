"""非阻塞播放本机 WAV。播放器故障不影响动画和终端恢复。"""
from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import wave
from pathlib import Path

CANDIDATES = [
    ("pw-play", ["{file}"]),
    ("paplay", ["{file}"]),
    ("aplay", ["-q", "{file}"]),
    ("ffplay", ["-nodisp", "-autoexit", "-loglevel", "error", "{file}"]),
    ("mpv", ["--no-video", "--msg-level=all=error", "{file}"]),
    ("play", ["-q", "{file}"]),
    ("cvlc", ["--play-and-exit", "--quiet", "{file}"]),
    ("afplay", ["{file}"]),
]
WINSOUND = "winsound"
SSH_NOTE = "SSH 默认在远端主机播放。要在客户端听到声音，请参照远端 mj --doctor 输出的示例。"


def is_ssh():
    return any(os.environ.get(k) for k in ("SSH_CONNECTION", "SSH_CLIENT", "SSH_TTY"))


def _winsound():
    if sys.platform == "win32":
        try:
            import winsound
            return winsound
        except ImportError:
            pass
    return None


def players():
    """显式指定的播放器是唯一目标，避免失败后意外切换输出设备。"""
    override = os.environ.get("MJ_AUDIO_CMD")
    if override:
        yield override, ["{file}"]
        return
    if _winsound() is not None:
        yield WINSOUND, []
    for name, args in CANDIDATES:
        path = shutil.which(name)
        if path:
            yield path, args


def find_player():
    return next(players(), None)


def _stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=0.3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


class Sound:
    """在工作线程中尝试候选播放器。退出动画后不再启动下一项。"""

    def __init__(self, wav: Path | None, enabled: bool = True):
        self.wav = wav
        self.enabled = enabled
        self.failures = []
        self.selected = None
        self._stop = threading.Event()
        self._thread = None
        self._win = None

    def _external(self, command, template, timeout):
        args = [part.format(file=str(self.wav)) for part in template]
        # 文件避免子进程因 stderr 管道填满而阻塞。仅显示结尾的可打印字符。
        with tempfile.TemporaryFile() as log:
            proc = subprocess.Popen([command, *args], stdin=subprocess.DEVNULL,
                                    stdout=subprocess.DEVNULL, stderr=log,
                                    start_new_session=True)
            try:
                deadline = time.monotonic() + timeout
                while proc.poll() is None:
                    if self._stop.wait(0.025):
                        return None
                    if time.monotonic() >= deadline:
                        return "播放超时"
            finally:
                _stop(proc)
            log.seek(max(0, log.tell() - 2048))
            raw = log.read(2048).decode("utf-8", "replace").strip()
            # ffplay 即使打开音频设备失败也可能返回 0。
            failed = any(msg in raw.lower() for msg in (
                "audio open failed", "failed to open file", "could not initialize sdl",
                "couldn't open audio device", "failed to open audio device",
                "invalid data found when processing input",
            ))
            if proc.returncode or (Path(command).stem.lower() == "ffplay" and failed):
                detail = " ".join(raw.split())[-240:]
                return "".join(c for c in detail if c.isprintable()) or f"退出码 {proc.returncode}"
        return None

    def _play(self, synchronous=False):
        if not self.wav or not self.wav.is_file():
            self.failures.append(f"缺少 WAV 文件 {self.wav}")
            return
        for command, args in players():
            if self._stop.is_set():
                return
            try:
                if command == WINSOUND and not args:
                    win = _winsound()
                    flags = win.SND_FILENAME | win.SND_NODEFAULT
                    win.PlaySound(str(self.wav), flags if synchronous else flags | win.SND_ASYNC)
                    if not synchronous:
                        self._win = win
                else:
                    error = self._external(command, args, timeout=7)
                    if error:
                        self.failures.append(f"{Path(command).name} — {error}")
                        continue
                self.selected = command
                return
            except (RuntimeError, OSError) as exc:
                self.failures.append(f"{Path(command).name} — {exc}")
        if not self.failures:
            self.failures.append("未找到音频播放器，可安装 ffplay 或指定 MJ_AUDIO_CMD")

    def report(self):
        for failure in self.failures:
            print(f"mj 音频：{failure}", file=sys.stderr)
        if self.failures and self.selected:
            print(f"mj 音频：已改用 {self.selected}", file=sys.stderr)

    def test(self):
        self._play(synchronous=True)
        self.report()
        if not self.selected:
            return 1
        print(f"播放器已完成：{self.selected}。实际可听性取决于输出设备和音量。")
        return 0

    def __enter__(self):
        if self.enabled:
            self._thread = threading.Thread(target=self._play, daemon=True)
            self._thread.start()
        return self

    def __exit__(self, *exc_info):
        if self._thread:
            self._stop.set()
            self._thread.join()
        if self._win:
            try:
                self._win.PlaySound(None, self._win.SND_PURGE)
            except (RuntimeError, OSError):
                pass
        self.report()


def doctor(base, items):
    """只读检查，不能据此断言扬声器可听。"""
    print("运行环境：", sys.platform, "SSH 会话" if is_ssh() else "本机会话")
    if is_ssh():
        print(SSH_NOTE)
    launcher = Path(sys.argv[0]).absolute()
    if launcher.name not in ("mj", "MJ"):
        launcher = Path(__file__).resolve().parents[1] / "bin/mj"
    remote = shlex.join([str(launcher), "hang", "--ssh-audio"])
    print(f"客户端示例：ssh -T 主机 {shlex.quote(remote)} | "
          "ffplay -nodisp -autoexit -loglevel error -probesize 32 -i -")
    print("复联命令仅有动画，以下检查针对 mj / MJ。")
    choices = [cmd for cmd, _ in players()]
    print("播放器候选（未试播）：", " → ".join(choices) or "无")
    ok = bool(choices)
    if os.environ.get("MJ_AUDIO_CMD") and not shutil.which(choices[0]):
        print("MJ_AUDIO_CMD 未指向可执行文件")
        ok = False
    if sys.platform.startswith("linux"):
        runtime = Path(os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}")
        for label, socket in (("PipeWire", "pipewire-0"), ("PulseAudio", "pulse/native")):
            print(f"{label} 默认套接字：", "存在" if (runtime / socket).is_socket() else "未发现")
        outputs = list(Path("/dev/snd").glob("pcm*p"))
        print("ALSA 播放设备：", ", ".join(p.name for p in sorted(outputs)) or "未发现")
        if os.environ.get("PULSE_SERVER"):
            print("已指定 PULSE_SERVER，实际输出可能在其他主机。")
    for item in items:
        path = base / item["wav"]
        try:
            with wave.open(str(path), "rb") as track:
                if not track.getnframes() or not track.readframes(1):
                    raise wave.Error("空音轨")
                print(f"{path.name}  {track.getframerate()} Hz  {track.getnchannels()} 声道")
        except (OSError, wave.Error, EOFError) as exc:
            print(f"{path.name} 无法读取 {exc}")
            ok = False
    print("运行 mj --test-audio 试播。若仍听不到，请检查系统静音、音量及输出设备。")
    return 0 if ok else 1
