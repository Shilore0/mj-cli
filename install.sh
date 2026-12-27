#!/usr/bin/env bash
# 把 mj / MJ 及复联彩蛋 装进 PATH。默认软链到 ~/.local/bin（改代码即时生效，不复制文件）。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${MJ_BIN_DIR:-$HOME/.local/bin}"

command -v python3 >/dev/null 2>&1 || { echo "需要 python3（>= 3.8）"; exit 1; }
python3 - <<'PY' || { echo "需要 Python 3.8 或更新版本"; exit 1; }
import sys
sys.exit(0 if sys.version_info >= (3, 8) else 1)
PY

chmod +x "$ROOT/bin/mj"
mkdir -p "$TARGET_DIR"

commands=(mj MJ)
while read -r name effect; do
  commands+=("$name")
done < "$ROOT/mj/commands.txt"
for name in "${commands[@]}"; do
  dest="$TARGET_DIR/$name"
  if [[ -L "$dest" && "$(readlink "$dest")" == "$ROOT/bin/mj" ]]; then
    continue
  fi
  if [[ -e "$dest" || -L "$dest" ]] || { [[ "$TARGET_DIR" == "$HOME/.local/bin" ]] && command -v "$name" >/dev/null; }; then
    echo "跳过已有命令 $name，避免覆盖。可用 MJ_BIN_DIR 指定独立目录并调整 PATH。" >&2
    continue
  fi
  ln -sT "$ROOT/bin/mj" "$dest"
  echo "  $dest -> $ROOT/bin/mj"
done

case ":$PATH:" in
  *":$TARGET_DIR:"*) ;;
  *)
    echo
    echo "注意：$TARGET_DIR 不在 PATH 里，先把它加进去："
    echo "  echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc && source ~/.bashrc"
    ;;
esac

echo
echo "试试 mj、MJ 或独立命令 doom、rdj、thor、steve、avengers。"
