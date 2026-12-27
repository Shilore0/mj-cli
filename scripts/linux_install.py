"""Linux 源码安装。系统副本独立于 Git 工作树，当前目录安装只管理软链。"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SYSTEM = Path("/opt/mj-cli")
SYSTEM_BIN = Path("/usr/local/bin")
UPSTREAM = "https://github.com/Shilore0/mj-cli.git"
MARKER = ".mj-cli-install"
MAGIC = "mj-cli:system:v1"
SCRIPTS = ("install.sh", "uninstall.sh", "update.sh")
FILES = (*SCRIPTS, "scripts/linux_install.py", "bin/mj", "README.md",
         "LICENSE", "THIRD_PARTY_NOTICES.md")


def revision(root):
    if root == SYSTEM:
        return installed_revision()
    if (root / ".git").exists() and shutil.which("git"):
        return git(root, "rev-parse", "HEAD")
    return "unknown"


def installed_revision():
    marker = SYSTEM / MARKER
    if SYSTEM.is_symlink() or marker.is_symlink() or not marker.is_file():
        raise ValueError(f"{SYSTEM} 缺少可信的安装标记，已保留原目录")
    lines = marker.read_text(encoding="utf-8").splitlines()
    if len(lines) != 2 or lines[0] != MAGIC or not re.fullmatch(r"unknown|[a-f0-9]{40,64}", lines[1]):
        raise ValueError(f"{SYSTEM} 的安装标记不匹配，未操作")
    return lines[1]


def commands(root):
    names = ["mj", "MJ"]
    for line in (root / "mj/commands.txt").read_text(encoding="utf-8").splitlines():
        name, _ = line.split()
        if not name.isalnum() or name in names:
            raise ValueError(f"无效的命令名 {name!r}")
        names.append(name)
    return names


def owned_links(directory, root):
    """遍历实际链接，包含旧版本已撤下的别名。保留同名文件和改指别处的链接。"""
    if not directory.is_dir():
        return set()
    return {p for p in directory.iterdir()
            if p.is_symlink() and os.readlink(p) == str(root / "bin/mj")}


def remove_links(paths, root):
    for path in paths:
        if path.is_symlink() and os.readlink(path) == str(root / "bin/mj"):
            path.unlink()


def link_commands(root, directory):
    names = commands(root)
    directory.mkdir(parents=True, exist_ok=True)
    previous = owned_links(directory, root)
    added = []
    try:
        for name in names:
            dest = directory / name
            if dest in previous:
                continue
            # 不抢占已有命令。自选的 MJ_BIN_DIR 可以作为独立的命令目录。
            conflict = (root == SYSTEM and (Path("/usr/bin") / name).exists()) or (
                root != SYSTEM and not os.getenv("MJ_BIN_DIR") and shutil.which(name))
            if conflict or os.path.lexists(dest):
                print(f"跳过已有命令 {name}", file=sys.stderr)
                continue
            dest.symlink_to(root / "bin/mj")
            added.append(dest)
        remove_links({p for p in previous if p.name not in names}, root)
    except BaseException:
        remove_links(added, root)
        raise
    print(f"命令目录 {directory}，共 {len(owned_links(directory, root))} 个链接")


def stage_copy(source, dest, rev):
    if not re.fullmatch(r"unknown|[a-f0-9]{40,64}", rev):
        raise ValueError("无效的版本标识")
    for rel in FILES:
        src = source / rel
        if src.is_symlink() or not src.is_file():
            raise ValueError(f"缺少常规文件 {src}")
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
        target.chmod(0o755 if rel in SCRIPTS or rel == "bin/mj" else 0o644)
    for folder in ("mj", "assets"):
        src = source / folder
        if src.is_symlink() or not src.is_dir():
            raise ValueError(f"无效目录 {src}")
        for item in src.rglob("*"):
            if item.is_symlink():
                raise ValueError(f"不复制符号链接 {item}")
            if item.is_dir() or "__pycache__" in item.parts or item.suffix in (".pyc", ".pyo"):
                continue
            if not item.is_file():
                raise ValueError(f"无效文件 {item}")
            target = dest / item.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(item, target)
            target.chmod(0o644)
    commands(dest)
    for rel in ("mj/cli.py", "assets/manifest.json", "assets/terminal/index.json",
                "assets/heroes/terminal/index.json"):
        if not (dest / rel).is_file():
            raise ValueError(f"缺少运行文件 {rel}")
    (dest / MARKER).write_text(f"{MAGIC}\n{rev}\n", encoding="utf-8")


def system_action(action, source, rev):
    # 只让 sudo 接管系统目录操作，密码提示和凭据缓存由 sudo 自身处理。
    if os.geteuid() != 0:
        if not shutil.which("sudo"):
            raise ValueError("系统安装需要 sudo，或用 ./install.sh --current-dir 安装到当前目录")
        subprocess.run(["sudo", "--", "/usr/bin/python3", "-I", str(Path(__file__).resolve()),
                        action, "--system", "--source", str(source), "--revision", rev],
                       check=True)
        return
    if os.path.lexists(SYSTEM):
        installed_revision()
    if action == "uninstall":
        remove_links(owned_links(SYSTEM_BIN, SYSTEM), SYSTEM)
        if SYSTEM.exists():
            shutil.rmtree(SYSTEM)
        print(f"已卸载 {SYSTEM}")
        return

    os.umask(0o022)
    SYSTEM.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=SYSTEM.parent, prefix=".mj-cli-") as tmp:
        new, old = Path(tmp) / "new", Path(tmp) / "old"
        stage_copy(source, new, rev)
        if SYSTEM.exists():
            SYSTEM.rename(old)
        try:
            new.rename(SYSTEM)
            link_commands(SYSTEM, SYSTEM_BIN)
        except BaseException:
            if SYSTEM.exists():
                SYSTEM.rename(new)
            if old.exists():
                old.rename(SYSTEM)
            raise
    print(f"已安装到 {SYSTEM}。后续运行 {SYSTEM}/update.sh 或 {SYSTEM}/uninstall.sh")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def update(system, directory, args):
    branch = os.environ.get("MJ_UPDATE_BRANCH", "main")
    remote = os.environ.get("MJ_UPDATE_REMOTE", UPSTREAM if system else "origin")
    git(ROOT, "check-ref-format", "--branch", branch)
    if system:
        current = installed_revision()
        ref = f"refs/heads/{branch}"
        latest = git(ROOT, "ls-remote", "--exit-code", "--refs", "--", remote, ref).split()[0]
        print(f"已装 {current[:12]}，远端 {latest[:12]}", flush=True)
        if args.check or (current == latest and not args.force):
            return
        with tempfile.TemporaryDirectory(prefix="mj-update-") as tmp:
            git(ROOT, "clone", "--quiet", "--depth=1", "--single-branch", "--branch",
                branch, "--", remote, tmp)
            if revision(Path(tmp)) != latest:
                raise ValueError("检查后远端提交发生变化，请重试")
            system_action("install", Path(tmp), latest)
        return

    if not (ROOT / ".git").exists():
        raise ValueError("当前目录缺少 Git 仓库，请下载新版后运行 ./install.sh --current-dir")
    git(ROOT, "fetch", "--quiet", "--", remote, f"refs/heads/{branch}")
    ahead, behind = git(ROOT, "rev-list", "--left-right", "--count", "HEAD...FETCH_HEAD").split()
    print(f"本地领先 {ahead} 个提交，落后 {behind} 个提交")
    if args.check:
        return
    if args.force:
        git(ROOT, "reset", "--hard", "FETCH_HEAD")
    elif behind != "0":
        if git(ROOT, "status", "--porcelain", "--untracked-files=no"):
            raise ValueError("请先提交或暂存本地改动")
        git(ROOT, "merge", "--ff-only", "FETCH_HEAD")
    link_commands(ROOT, directory)


def use_system(args, directory):
    if ROOT == SYSTEM or args.system:
        return True
    if args.current_dir:
        return False
    if args.action == "install":
        return True
    if owned_links(directory, ROOT):
        return False
    return (SYSTEM / MARKER).exists() or bool(owned_links(SYSTEM_BIN, SYSTEM))


def main():
    if sys.argv[1:2] not in (["install"], ["uninstall"], ["update"]):
        sys.exit("请使用 install.sh、uninstall.sh 或 update.sh")
    action = sys.argv[1]
    parser = argparse.ArgumentParser(prog=f"./{action}.sh")
    parser.set_defaults(action=action)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--current-dir", "--local", action="store_true", help="保留源码，只管理用户命令")
    modes.add_argument("--system", action="store_true", help="管理 /opt/mj-cli 系统副本（默认安装方式）")
    parser.add_argument("--source", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--revision", help=argparse.SUPPRESS)
    if action == "update":
        parser.add_argument("--check", action="store_true", help="只检查更新")
        parser.add_argument("--force", action="store_true", help="强制刷新，当前目录模式会丢弃本地修改")
    if action == "uninstall":
        parser.add_argument("--purge", action="store_true", help="兼容旧参数，不再改写 Shell 配置")
    args = parser.parse_args(sys.argv[2:])
    if sys.version_info < (3, 8):
        parser.error("需要 Python 3.8 或更新版本")
    directory = Path(os.environ.get("MJ_BIN_DIR") or Path.home() / ".local/bin").absolute()
    if args.current_dir and ROOT == SYSTEM:
        parser.error("请在源码目录中使用 --current-dir")
    system = use_system(args, directory)
    if args.action == "update":
        update(system, directory, args)
    elif system:
        rev = args.revision or (revision(ROOT) if args.action == "install" else "unknown")
        system_action(args.action, args.source or ROOT, rev)
    elif args.action == "uninstall":
        remove_links(owned_links(directory, ROOT), ROOT)
        print(f"已清理当前目录的命令链接，保留 {ROOT}")
    else:
        launcher = ROOT / "bin/mj"
        launcher.chmod(launcher.stat().st_mode | 0o111)
        link_commands(ROOT, directory)
        if str(directory) not in os.get_exec_path():
            print(f"请将 {directory} 加入 PATH")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"mj-cli 操作失败：{error}")
