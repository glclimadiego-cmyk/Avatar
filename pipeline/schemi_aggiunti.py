#!/usr/bin/env python3
"""Schemi in più per le parti «teoriche» di un corso (commi, termini, chi decide cosa), dove il pacchetto
mostra una schermata che non c'entra con quello che la voce sta spiegando.

Le parole vengono dal parlato della scena (riassunte, mai aggiunte). Ogni schema entra nella scena quando la voce
arriva alla frase «da» (e, se c'è, esce alla frase «a») e compare a pezzi come gli altri schemi.

    CORSO=<corso> python3 pipeline/schemi_aggiunti.py     # legge materiale/Schemi_aggiunti/schemi.json

schemi.json: [{"scena": 9, "da": "frase esatta del parlato", "a": "…", "nome": "nuovo-09-…", "titolo": "…",
               "tipo": "lista|passi|due", "colonne": 2, "voci": [[icona, titolo, testo], …],
               "due": [{"titolo": "…", "colore": "verde|rosso|ambra", "righe": ["…"]}, …], "nota": "…", "nota_rossa": true}]
Scrive i sorgenti HTML in materiale/Schemi_aggiunti/sorgenti_html e l'elenco delle entrate in materiale/Schemi_aggiunti/entrate.json
(nel materiale riservato, fuori dal repository: le frasi di aggancio vengono dal copione)
("schemi_aggiunti"); poi si fotografano a pezzi con  SRC=Schemi_aggiunti node pipeline/schemi_a_pezzi.js
"""
import html
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORSO = os.environ.get("CORSO") or sys.exit("manca CORSO")
BASE = ROOT / "corsi" / CORSO
DIR = BASE / "materiale" / "Schemi_aggiunti"

CSS = """*{box-sizing:border-box}body{margin:0;width:860px;height:559px;background:#fffdf7;font-family:"Segoe UI","Noto Sans",Arial,sans-serif;color:#2a2a2a;display:flex;flex-direction:column;justify-content:center;padding:16px 24px;overflow:hidden;font-size:var(--s,22px)}
h2{font-size:1.45em;margin:0 0 .45em;color:#b06a00;line-height:1.15}
.griglia{display:grid;gap:.45em}.riga{display:flex;gap:.3em;align-items:stretch}
.carta{background:#fff;border:3px solid #e8c77a;border-radius:18px;padding:.4em .7em;box-shadow:0 4px 0 #f1e2ba;line-height:1.25}
.carta b{font-size:1em}.carta .t{display:block;font-size:.78em;color:#6b5a36;margin-top:.15em}.ico{font-size:1.25em;margin-right:.25em}
.passo{flex:1;min-width:0;text-align:center;background:#fff;border:3px solid #e8c77a;border-radius:18px;padding:.45em .4em;box-shadow:0 4px 0 #f1e2ba;line-height:1.2}
.passo .ico{display:block;font-size:1.7em;margin:0 0 .15em}.passo b{display:block;font-size:.92em}.passo .t{display:block;font-size:.72em;color:#6b5a36;margin-top:.2em}
.fr{align-self:center;font-size:1.6em;color:#b06a00;font-weight:800}
.col{flex:1;min-width:0;background:#fff;border:3px solid #e8c77a;border-radius:18px;padding:.5em .7em;box-shadow:0 4px 0 #f1e2ba;line-height:1.3}
.col .h{display:inline-block;border-radius:999px;padding:.15em .7em;font-weight:800;margin-bottom:.35em;font-size:.95em}
.col ul{margin:0;padding-left:1.1em;font-size:.86em}.col li{margin:.18em 0}
.verde{border-color:#8cc9a8;background:#f1faf5}.verde .h{background:#e0f2ea;color:#1F6F54}
.rosso{border-color:#e08a8a;background:#fff3f3}.rosso .h{background:#fde7e7;color:#c62828}
.ambra .h{background:#fff1d6;color:#8a5a00}
.nota{margin-top:.55em;font-size:.78em;color:#6b5a36}.nota.r{color:#c62828;font-weight:700}"""

FIT = """<script>(function(){let s=24;const b=document.body;const ok=()=>b.scrollHeight<=559&&b.scrollWidth<=860&&[...document.querySelectorAll('.carta,.passo,.col')].every(e=>e.scrollWidth<=e.clientWidth+1);
while(s>11){b.style.setProperty('--s',s+'px');if(ok())break;s-=0.5;}})();</script>"""

e = lambda t: html.escape(str(t), quote=False)


def corpo(sch):
    out = [f"<h2>{e(sch['titolo'])}</h2>"]
    tipo = sch.get("tipo", "lista")
    if tipo == "lista":
        cols = sch.get("colonne", 1)
        out.append(f'<div class="griglia" style="grid-template-columns:repeat({cols},1fr)">')
        for ico, tit, txt in sch["voci"]:
            out.append(f'<div class="carta"><span class="ico">{ico}</span><b>{e(tit)}</b>' + (f'<span class="t">{e(txt)}</span>' if txt else "") + "</div>")
        out.append("</div>")
    elif tipo == "passi":
        out.append('<div class="riga">')
        for i, (ico, tit, txt) in enumerate(sch["voci"]):
            if i:
                out.append('<div class="fr">›</div>')
            out.append(f'<div class="passo"><span class="ico">{ico}</span><b>{e(tit)}</b>' + (f'<span class="t">{e(txt)}</span>' if txt else "") + "</div>")
        out.append("</div>")
    elif tipo == "due":
        out.append('<div class="riga" style="gap:.6em">')
        for c in sch["due"]:
            righe = "".join(f"<li>{e(r)}</li>" for r in c["righe"])
            out.append(f'<div class="col {c.get("colore", "ambra")}"><span class="h">{e(c["titolo"])}</span><ul>{righe}</ul></div>')
        out.append("</div>")
    if sch.get("nota"):
        out.append(f'<div class="nota{" r" if sch.get("nota_rossa") else ""}">{e(sch["nota"])}</div>')
    return "".join(out)


def main():
    spec = json.loads((DIR / "schemi.json").read_text())
    src = DIR / "sorgenti_html"
    src.mkdir(parents=True, exist_ok=True)
    for f in src.glob("*.html"):
        f.unlink()
    sys.path.insert(0, str(ROOT / "pipeline"))
    os.environ["CORSO"] = CORSO
    import course_render as cr
    parlato = {int(s["Scena"]): s["Testo pronunciato"] for s in cr.storyboard()}
    entrate, errori = {}, []
    for sch in spec:
        n = sch["scena"]
        for k in ("da", "a"):
            if sch.get(k) and sch[k] not in parlato[n]:
                errori.append(f"scena {n}: frase «{sch[k]}» non trovata nel parlato")
        (src / f"{sch['nome']}.html").write_text(
            f'<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{corpo(sch)}{FIT}</body></html>')
        entrate.setdefault(str(n), []).append({"nome": sch["nome"], "da": sch["da"], "a": sch.get("a")})
    if errori:
        sys.exit("\n".join(errori))
    (BASE / "materiale" / "Schemi_aggiunti" / "entrate.json").write_text(json.dumps(entrate, ensure_ascii=False, indent=2))
    print(len(spec), "schemi in", len(entrate), "scene")


if __name__ == "__main__":
    main()
