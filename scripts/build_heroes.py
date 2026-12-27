"""从带透明通道的 WebP 母版重建终端帧和 GIF 预览。仅构建时需 Pillow >= 10。"""
import json

from PIL import Image, ImageSequence

from build_assets import ASSETS, ROOT, pack_frames

FPS = 24


def build(name):
    frames = []
    gifs = []
    with Image.open(ROOT / "source" / "heroes" / f"{name}.webp") as src:
        width = 144
        height = round(width * src.height / src.width / 2) * 2
        for frame in ImageSequence.Iterator(src):
            rgba = frame.convert("RGBA")
            frames.append(rgba.resize((width, height), Image.Resampling.LANCZOS).tobytes())
            # GIF 只有一档透明度，单独保留调色板末项。
            gif = rgba.convert("RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT)
            gif.paste(255, mask=rgba.getchannel("A").point(lambda p: 255 if p < 85 else 0))
            gif.info["transparency"] = 255
            gifs.append(gif)

    durations = [10 * (round((i + 1) * 100 / FPS) - round(i * 100 / FPS))
                 for i in range(len(gifs))]
    gifs[0].save(ROOT / "docs" / f"{name}.gif", save_all=True, append_images=gifs[1:],
                 disposal=2, loop=0, duration=durations, transparency=255, optimize=False)
    dest = ASSETS / "heroes" / "terminal" / name
    return dict(pack_frames(frames, width, height, dest), count=len(frames), fps=FPS)


def main():
    index = {key: build(key) for key in ("doom", "thor", "steve")}
    path = ASSETS / "heroes" / "terminal" / "index.json"
    path.write_text(json.dumps(index, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
