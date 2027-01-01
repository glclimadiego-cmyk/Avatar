"""Pacchetto per montare un corso su un'altra macchina Linux (solo montaggio: niente voci da generare, niente chiavi).

  CORSO=<corso> python3 pipeline/pacchetto_montaggio.py <cartella di uscita>

Prima servono, qui: voce, prepara, schemi_a_pezzi, timeline. Nel pacchetto entra solo quello che il montaggio legge,
cosi' sull'altra macchina bastano python3 e ffmpeg e le immagini sono identiche (caratteri compresi).
Contiene la voce di Diego e schermate interne: solo in cartelle private, da cancellare a fine lavoro."""
import hashlib
import json
import re
import sys
import tarfile
import io
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import course_render as cr  # noqa: E402

FONT = ["/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"]
MONTA = r'''#!/bin/bash
# Uso: ./monta.sh [processi]   (predefinito: tutti i processori). Non usa la rete a parte apt/pip.
set -euo pipefail
cd "$(dirname "$0")"; export CORSO=__CORSO__ SOLO_MONTAGGIO=1 LAVORI="${1:-$(nproc --all)}" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
[ -d output/pose_personaggio ] || mkdir -p output/pose_personaggio
for c in ffmpeg ffprobe python3; do command -v $c >/dev/null || { echo "MANCA $c (sudo apt-get install -y ffmpeg python3 python3-venv)"; exit 1; }; done
for f in font/*; do d="$(python3 -c "import json;print(json.load(open('font.json'))['$(basename "$f")'])")"
  [ -f "$d" ] || { mkdir -p "$(dirname "$d")" && cp "$f" "$d"; } || { echo "serve sudo per copiare $d"; exit 1; }; done
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip -q install numpy pillow fonttools
for m in output/$CORSO/voce/*.mp3; do ffmpeg -nostdin -y -v error -i "$m" -ar 48000 -ac 1 "${m%.mp3}.wav"; done
[ -f output/pose_personaggio/.pronte ] || { .venv/bin/python pipeline/course_render.py pose && touch output/pose_personaggio/.pronte; }
t0=$(date +%s.%N)
.venv/bin/python pipeline/course_render.py capitoli
t1=$(date +%s.%N)
mkdir -p risultati; cp output/$CORSO/capitoli/capitolo_*.mp4 output/$CORSO/capitoli/capitolo_*.srt risultati/
{ echo "corso $CORSO"; echo "processori $(nproc --all), processi $LAVORI"; grep -m1 'model name' /proc/cpuinfo || true
  python3 -c "print('montaggio secondi', round($t1-$t0,1))"; cat /etc/os-release | head -1; ffmpeg -version | head -1; } | tee risultati/tempi.txt
(cd risultati; sha256sum capitolo_* > SHA256SUMS.txt); echo FATTO
'''


def main(dest):
    dest = Path(dest); dest.mkdir(parents=True, exist_ok=True)
    R, O = cr.ROOT, cr.OUT
    tl = json.loads((O / "timeline.json").read_text())
    files = {R / "pipeline" / f"{m}.py" for m in ("course_render", "render", "allinea", "providers", "graphics", "sprites")}
    files |= {cr.CORSO / "course.json", O / "timeline.json", O / "geometria.json"}
    files |= {f for d in ("slide", "pezzi") for f in (O / d).rglob("*") if f.is_file() and f.suffix in (".png", ".json")}
    for s in tl:
        files.add(O / "voce" / f"{s['n']:02d}.mp3")
        for nome in re.findall(r"(?:pc|tel)-[\w-]+", s.get("secondaria") or ""):
            files.add(cr.find_shot(nome))
    files |= set(cr.CLIPS.glob("*.webm"))      # le pose si scompongono sull'altra macchina (39 MB invece di 340)
    base = f"montaggio-{cr.NOME_CORSO}"; tar = dest / f"{base}.tar"
    with tarfile.open(tar, "w") as a:
        for f in sorted(files):
            a.add(f, arcname=f"{base}/{f.relative_to(R)}")
        for f in FONT:
            a.add(f, arcname=f"{base}/font/{Path(f).name}")
        for nome, testo, modo in (("monta.sh", MONTA.replace("__CORSO__", cr.NOME_CORSO), 0o755),
                                  ("font.json", json.dumps({Path(f).name: f for f in FONT}), 0o644)):
            b = testo.encode(); i = tarfile.TarInfo(f"{base}/{nome}"); i.size = len(b); i.mode = modo; a.addfile(i, io.BytesIO(b))
    d = tar.read_bytes(); righe = [f"{hashlib.sha256(d).hexdigest()}  {tar.name}"]
    for k in range(0, len(d), 4_900_000):
        p = dest / f"{tar.name}.{k // 4_900_000 + 1:03d}"; p.write_bytes(d[k:k + 4_900_000])
        righe.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}")
    (dest / "SHA256SUMS.txt").write_text("\n".join(righe) + "\n")
    print(tar, round(len(d) / 1e6, 1), "MB,", len(righe) - 1, "pezzi")


if __name__ == "__main__":
    main(sys.argv[1])
