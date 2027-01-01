"""Ricava output/clip_pack/clips_alfa/*.webm dalle anteprime versionate (figura su grigio uniforme #8a8f99).

Serve quando la macchina e' nuova e gli originali su verde non ci sono piu': nessuna spesa su fal.ai.
Uso: python3 pipeline/recupera_clip.py
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "output/clip_pack/anteprime", ROOT / "output/clip_pack/clips_alfa"
W, H = 1920, 1080


def alfa(bgr, bg):
    d = np.abs(bgr.astype(np.float32) - bg).max(axis=2)
    d = cv2.GaussianBlur(d, (3, 3), 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats((d < 9).astype(np.uint8), connectivity=4)
    bordo = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    fondo = np.zeros((H, W), np.uint8)
    for i in range(1, n):  # sfondo esterno, piu' i vuoti tra braccia e corpo (grandi e perfettamente grigi)
        m = None
        if i in bordo:
            m = lab == i
        elif st[i, cv2.CC_STAT_AREA] > 350:
            k = lab == i
            if np.abs(bgr[k].astype(np.float32).mean(0) - bg).max() < 3 and d[k].mean() < 3.5:
                m = k
        if m is not None:
            fondo[m] = 1
    fig = 1 - fondo
    n, lab, st, _ = cv2.connectedComponentsWithStats(fig, connectivity=8)
    if n > 1:  # solo la figura, via i granelli
        fig = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    dentro = cv2.erode(fig, np.ones((3, 3), np.uint8), iterations=2)
    # colore interno piu' vicino, per stimare la trasparenza sul bordo
    _, idx = cv2.distanceTransformWithLabels(1 - dentro, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(dentro)
    tab = np.zeros((idx.max() + 1, 3), np.float32)
    tab[idx[ys, xs]] = bgr[ys, xs]
    F = tab[idx]
    C = bgr.astype(np.float32)
    num, den = ((C - bg) * (F - bg)).sum(2), ((F - bg) ** 2).sum(2) + 1e-3
    a = np.clip(num / den, 0, 1) * fig
    a = np.where(den < 900, fig.astype(np.float32), a)  # interno troppo simile al grigio: bordo netto
    a[dentro == 1] = 1
    col = np.where((dentro == 1)[..., None], C, F)
    return np.dstack([col, a * 255]).clip(0, 255).astype(np.uint8)


def main():
    DST.mkdir(parents=True, exist_ok=True)
    for f in sorted(SRC.glob("*.mp4")):
        cap = cv2.VideoCapture(str(f))
        out = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", "25", "-i", "-",
                                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "5M", "-auto-alt-ref", "0", "-row-mt", "1", "-cpu-used", "3",
                                "-an", str(DST / (f.stem + ".webm"))], stdin=subprocess.PIPE)
        n = 0
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            bg = np.median(np.concatenate([fr[:40].reshape(-1, 3), fr[:, :40].reshape(-1, 3)]), axis=0).astype(np.float32)
            out.stdin.write(alfa(fr, bg).tobytes()); n += 1
        out.stdin.close()
        if out.wait():
            sys.exit(f"errore {f.stem}")
        print("ricavata", f.stem, n, "fotogrammi", flush=True)


if __name__ == "__main__":
    main()
