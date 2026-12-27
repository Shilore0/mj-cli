"""独立命令的静音终端播放器。"""
import argparse
import math
import sys

from . import __version__, manifest, term
from .paths import assets_dir

COMMANDS = ("doom", "rdj", "thor")


def main(name, argv):
    parser = argparse.ArgumentParser(prog=name, description=f"播放 {name.upper()} 动态字标（静音）")
    parser.add_argument("-n", "--repeat", type=int, default=1, help="播放次数")
    parser.add_argument("--fps", type=float, default=15, help="每秒帧数")
    parser.add_argument("--size", type=int, help="最大宽度（最小 18 列）")
    parser.add_argument("--theme", choices=("dark", "light"), default="dark")
    parser.add_argument("--force", action="store_true", help="重定向时也播放")
    parser.add_argument("--version", action="version", version=f"{name} {__version__}")
    args = parser.parse_args(argv)
    if args.repeat < 1 or not math.isfinite(args.fps) or args.fps <= 0 or (args.size is not None and args.size < 1):
        parser.error("次数、帧率和宽度必须为正数")
    if not sys.stdout.isatty() and not args.force:
        for _ in range(args.repeat):
            print(name.upper())
        return 0
    try:
        entry, blob = manifest.load_terminal(assets_dir() / "titles", name, args.theme)
        stage = term.TerminalStage(entry, blob, theme=args.theme)
        for _ in range(args.repeat):
            stage.play(width=args.size, fps=args.fps)
    except BrokenPipeError:
        from .cli import silence_stdout
        silence_stdout()
    except (manifest.AssetError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0
