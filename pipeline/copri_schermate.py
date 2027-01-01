"""Copre o sfuma parti di schermata indicate dal LEGGIMI del pacchetto, sia in Screenshot_App sia dentro la presentazione.

Le zone stanno in course.json -> "coperture": {"pc-20-…": [["bianco"|"sfuma", x0, y0, x1, y1], …]} (frazioni 0-1).
Uso: CORSO=<corso> python3 pipeline/copri_schermate.py   (una volta sola, prima di «prepara»)
"""
import io
import json
import os
import sys
from pathlib import Path

import numpy as np
import pptx
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "corsi" / os.environ["CORSO"]
MAT = BASE / "materiale"


def copri(im, zone):
    im = im.convert("RGB")
    for modo, *r in zone:
        b = tuple(int(round(v * (im.width if i % 2 == 0 else im.height))) for i, v in enumerate(r))
        if modo == "bianco":
            ImageDraw.Draw(im).rectangle(b, fill=im.getpixel((min(b[2] + 3, im.width - 1), (b[1] + b[3]) // 2)))
        else:
            z = im.crop(b)
            piccolo = z.resize((max(1, z.width // 22), max(1, z.height // 22)), Image.BOX)
            im.paste(piccolo.resize(z.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)), b)
    return im


def main():
    zone = json.loads((BASE / "course.json").read_text()).get("coperture") or {}
    fatto = MAT / ".coperte"
    if not zone or fatto.exists():
        return
    mini = lambda im: np.asarray(im.convert("L").resize((64, 64))).astype(int)
    firme = {}
    for nome in zone:
        f = next((MAT / "Screenshot_App").glob(nome + ".png"))
        firme[nome] = (f, mini(Image.open(f)))
    f = next(MAT.glob("Slide_*.pptx"))
    p = pptx.Presentation(f)
    conta = dict.fromkeys(zone, 0)
    visti = set()
    for sl in p.slides:
        for sh in sl.shapes:
            if sh.shape_type != 13:
                continue
            part = sl.part.related_part(sh._element.blipFill.blip.rEmbed)
            if part.partname in visti:
                continue
            im = Image.open(io.BytesIO(part.blob))
            m = mini(im)
            for nome, (_, sig) in firme.items():
                if np.abs(m - sig).mean() < 1.5:
                    o = io.BytesIO(); copri(im, zone[nome]).save(o, im.format or "PNG", **({"quality": 95} if im.format == "JPEG" else {}))
                    part._blob = o.getvalue(); conta[nome] += 1; visti.add(part.partname)
                    break
    p.save(f)
    for nome, (g, _) in firme.items():
        copri(Image.open(g), zone[nome]).save(g)
    print("coperte", conta)
    if not all(conta.values()):
        sys.exit("schermata non trovata nella presentazione")
    fatto.write_text("ok")


if __name__ == "__main__":
    main()
