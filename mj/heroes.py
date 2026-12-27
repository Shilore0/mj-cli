"""独立命令的静音终端播放器。"""
import argparse
import math
import random
import sys
from pathlib import Path

from . import __version__, manifest, term
from .paths import assets_dir

_TABLE = Path(__file__).with_name("commands.txt").read_text(encoding="utf-8")
COMMANDS = dict(line.split() for line in _TABLE.splitlines() if line.strip())
LABELS = {"doom": "毁灭博士", "steve": "美国队长", "thor": "雷神", "random": "复联随机彩蛋"}


def main(name, argv):
    target = COMMANDS[name]
    parser = argparse.ArgumentParser(prog=name, description=f"播放{LABELS[target]}（静音）")
    parser.add_argument("--pick-only", action="store_true", help="仅输出本次选中的角色")
    parser.add_argument("-n", "--repeat", type=int, default=1, help="播放次数")
    parser.add_argument("--fps", type=float, help="每秒帧数")
    parser.add_argument("--size", type=int, help="最大宽度（最小 18 列）")
    parser.add_argument("--theme", choices=("dark", "light"), default="dark")
    parser.add_argument("--force", action="store_true", help="重定向时也播放")
    parser.add_argument("--version", action="version", version=f"{name} {__version__}")
    args = parser.parse_args(argv)
    invalid_fps = args.fps is not None and (not math.isfinite(args.fps) or args.fps <= 0)
    if invalid_fps or args.repeat < 1 or (args.size is not None and args.size < 1):
        parser.error("次数、帧率和宽度必须为正数")
    stages = {}
    try:
        for _ in range(args.repeat):
            key = random.choice(("doom", "thor", "steve")) if target == "random" else target
            if args.pick_only:
                print(key, LABELS[key], sep="\t")
            elif not sys.stdout.isatty() and not args.force:
                print(name.upper())
            else:
                if key not in stages:
                    entry, blob = manifest.load_terminal(assets_dir() / "heroes", key, args.theme)
                    stages[key] = (term.TerminalStage(entry, blob, theme=args.theme), entry["fps"])
                stage, fps = stages[key]
                stage.play(width=args.size, fps=args.fps or fps)
    except BrokenPipeError:
        from .cli import silence_stdout
        silence_stdout()
    except (manifest.AssetError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0
