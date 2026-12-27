"""生成原创动态字标及预览。仅构建时需要 ffmpeg。"""
import json
import math
import subprocess

from build_assets import ASSETS, ROOT, pack_frames

FONT = {
    "D": [30, 17, 17, 17, 17, 17, 30],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "J": [31, 4, 4, 4, 4, 20, 8],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "H": [17, 17, 17, 31, 17, 17, 17],
}
COLORS = {"doom": (62, 245, 154), "rdj": (255, 155, 44), "thor": (67, 191, 255)}
W, H = 108, 56


def frame(name, t):
    pixels = bytearray(W * H * 4)

    def dot(x, y, rgb, size):
        for row in range(max(y, 0), min(y + size, H)):
            for col in range(max(x, 0), min(x + size, W)):
                i = (row * W + col) * 4
                pixels[i:i+4] = bytes((*rgb, 255))

    color = COLORS[name]
    for i, letter in enumerate(name.upper()):
        x = (W - 24 * len(name) + 4) // 2 + i * 24
        y = 14
        if name == "doom":
            x += (-1 if i < 2 else 1) * max(0, 10-t)**2 // 3
        elif name == "rdj":
            y -= round(9 * math.sin(math.pi * min(12, max(0, t-i*4)) / 12))
        else:
            y += max(0, 8-t)**2 // 2
        for r, bits in enumerate(FONT[letter]):
            for c in range(5):
                if bits & (16 >> c):
                    u, v = x + c*4, y + r*4
                    shine = abs(u + v//2 - (t-9)*8) < 6
                    rgb = tuple(int(k * (1-r/14)) for k in color)
                    dot(u, v+2, tuple(k//3 for k in color), 4)
                    dot(u, v, (255, 105, 123) if shine else rgb, 4)
    for x in range(0, min(W//2-6, 3*t)):
        for u in (W//2+x, W//2-x):
            dot(u, 49, color, 1)
    if name == "thor" and t in (8, 9, 13, 22):
        for y in range(H):
            dot(52 + (y*2+t)%13 - y//6, y, (224, 249, 255), 2)
    return bytes(pixels)


def main():
    base = ASSETS / "titles"
    index = {}
    for name in COLORS:
        frames = [frame(name, t) for t in range(30)]
        themes = dict(pack_frames(frames, W, H, base / "terminal" / name))
        index[name] = dict(themes, count=len(frames))
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
            "-s", f"{W}x{H}", "-r", "15", "-i", "-", "-vf",
            "scale=432:224:flags=neighbor,split[a][b];[a]palettegen[p];[b][p]paletteuse",
            str(ROOT / "docs" / f"{name}.gif")
        ], input=b"".join(frames), check=True)
    (base / "terminal/index.json").write_text(json.dumps(index), encoding="utf-8")


if __name__ == "__main__":
    main()
