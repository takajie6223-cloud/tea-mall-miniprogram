# -*- coding: utf-8 -*-
"""把 vibe_images/ 里 ImageGen 产物压缩成 jpg 放进 miniprogram/src/static/img/。
方形图 560px、横幅 750px,q60 —— 20 张合计控制在 ~800KB,给代码留足 2MB 包余量。"""
import sys
from pathlib import Path

from PIL import Image

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("vibe_images")
DST = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("miniprogram/src/static/img")
DST.mkdir(parents=True, exist_ok=True)

PREFIXES = ["g01", "g02", "g03", "g04", "g05", "g06", "g07", "g08", "g09", "g10", "g11", "g12",
            "cat_green", "cat_black", "cat_oolong", "cat_puer", "cat_white", "cat_flower",
            "banner1", "banner2"]

total = 0
for p in PREFIXES:
    cands = sorted(SRC.glob(p + "_*.png"))
    if not cands:
        print("missing:", p)
        continue
    img = Image.open(cands[-1]).convert("RGB")
    w = 750 if p.startswith("banner") else 560
    h = int(img.height * w / img.width) if p.startswith("banner") else w
    if not p.startswith("banner"):  # 方形图居中裁切
        side = min(img.width, img.height)
        img = img.crop(((img.width - side) // 2, (img.height - side) // 2,
                        (img.width + side) // 2, (img.height + side) // 2))
    img = img.resize((w, h), Image.LANCZOS)
    out = DST / f"{p}.jpg"
    img.save(out, "JPEG", quality=60, optimize=True)
    total += out.stat().st_size
    print(p, f"{out.stat().st_size // 1024}KB")
print("TOTAL", f"{total // 1024}KB")
