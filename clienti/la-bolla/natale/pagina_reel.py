#!/usr/bin/env python3
"""Pagina di approvazione dei reel di La Bolla (copertina, data, descrizioni IG/FB)."""
import datetime as dt
import html
import pathlib
import re
import sys

import yaml

RADICE = pathlib.Path(__file__).resolve().parents[3]
PIANI = RADICE / "clienti/la-bolla/piani"
OUT = pathlib.Path(sys.argv[1])
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MESI = ["", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre"]


def cover(src: str) -> str:
    n = pathlib.Path(src).stem
    m = re.match(r"(\d+)\)", n)
    return f"img/reel-{m.group(1) if m else n.replace('A-', 'A')}.jpg"


reel = []
for f in sorted(PIANI.glob("*.yaml")):
    for p in yaml.safe_load(f.read_text(encoding="utf-8"))["post"]:
        if p["formato"] == "reel":
            reel.append(p)
reel.sort(key=lambda p: (str(p["data"]), str(p["ora"])))

blocchi, indice = [], []
for i, p in enumerate(reel, 1):
    d = dt.date.fromisoformat(str(p["data"]))
    quando = f"{GIORNI[d.weekday()]} {d.day} {MESI[d.month]} {d.year}"
    src = p["media"]["sorgente"][0]
    ig = str(p["caption"]).strip() + "\n\n" + " ".join(p.get("hashtag") or [])
    fb = str(p.get("caption_facebook") or "").strip()
    titolo = str(p["caption"]).strip().split("\n")[0]
    indice.append(f'<li><a href="#r{i}">{d.day}/{d.month}</a></li>')
    blocchi.append(f"""
<article class="post" id="r{i}">
  <header class="testa"><span>{quando} · ore {p['ora']}</span><span>Reel · {html.escape(pathlib.Path(src).stem)}</span></header>
  <h2>{html.escape(titolo)}</h2>
  <div class="corpo">
    <figure class="cop"><img src="{cover(src)}" alt="{html.escape(p.get('alt_text') or titolo)}" loading="lazy"></figure>
    <div class="parole">
      <h3>Descrizione Instagram</h3>
      <div class="testo" id="ig{i}">{html.escape(ig)}</div>
      <button class="copia" data-t="ig{i}">Copia descrizione</button>
      <details><summary>Versione per Facebook</summary><div class="testo" id="fb{i}">{html.escape(fb)}</div>
      <button class="copia" data-t="fb{i}">Copia testo Facebook</button></details>
    </div>
  </div>
</article>""")

pagina = f"""<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow"><title>Reel La Bolla</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;1,9..144,400&family=Manrope:wght@400;600&display=swap">
<style>
:root {{ --bg:#f3ece8; --carta:#fbf8f6; --fg:#2b211c; --muto:#6e5d57; --oro:#9a7440; --linea:#e2d6d0;
  --display:"Fraunces",Georgia,serif; --testo:"Manrope",system-ui,sans-serif; color-scheme:light }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#231b17; --carta:#2f2520; --fg:#efe8e4; --muto:#b9a5a2; --oro:#d9b57a; --linea:#4a3a33; color-scheme:dark }} }}
* {{ box-sizing:border-box }}
body {{ margin:0; background:var(--bg); color:var(--fg); font-family:var(--testo); font-size:16px; line-height:1.55;
  padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)) }}
img {{ max-width:100% }}
.pagina {{ max-width:1040px; margin:0 auto; padding-block:48px 80px; display:grid; gap:36px }}
.occhiello {{ text-transform:uppercase; letter-spacing:.3em; font-size:.75rem; color:var(--oro); font-weight:600 }}
h1 {{ font-family:var(--display); font-style:italic; font-weight:400; font-size:clamp(2.2rem,6vw,3.4rem); line-height:1.05; margin:.2em 0 .3em }}
.intro p {{ max-width:62ch; color:var(--muto); margin:0 }}
.calendario {{ display:flex; flex-wrap:wrap; gap:8px; padding:0; margin:20px 0 0; list-style:none }}
.calendario a {{ display:block; padding:7px 13px; border:1px solid var(--linea); border-radius:999px; color:var(--fg); text-decoration:none; font-size:.85rem; font-variant-numeric:tabular-nums }}
.calendario a:hover, .calendario a:focus-visible {{ border-color:var(--oro); outline:none }}
.post {{ background:var(--carta); border:1px solid var(--linea); border-radius:14px; padding:24px; display:grid; gap:12px }}
.testa {{ display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px; font-size:.78rem; text-transform:uppercase; letter-spacing:.14em; color:var(--oro); font-weight:600 }}
.post h2 {{ font-family:var(--display); font-weight:400; font-style:italic; font-size:1.6rem; margin:0; text-wrap:balance }}
.corpo {{ display:grid; grid-template-columns:minmax(0,240px) minmax(0,1fr); gap:28px; align-items:start }}
@media (max-width:700px) {{ .corpo {{ grid-template-columns:minmax(0,1fr) }} .cop {{ max-width:240px }} }}
.cop {{ margin:0 }} .cop img {{ width:100%; border-radius:10px; display:block }}
.parole {{ min-width:0; display:grid; gap:10px }}
.parole h3 {{ margin:0; font-size:.78rem; text-transform:uppercase; letter-spacing:.14em; color:var(--muto); font-weight:600 }}
.testo {{ white-space:pre-wrap; overflow-wrap:anywhere; background:var(--bg); border-radius:8px; padding:14px 16px; font-size:.95rem }}
.copia {{ justify-self:start; font:inherit; font-size:.85rem; font-weight:600; padding:9px 16px; border-radius:999px; border:1px solid var(--oro); background:transparent; color:var(--fg); cursor:pointer }}
.copia:hover, .copia:focus-visible {{ background:var(--oro); color:var(--carta); outline:none }}
details {{ display:grid; gap:10px }} details summary {{ cursor:pointer; color:var(--oro); font-weight:600; font-size:.9rem }}
</style></head><body>
<main class="pagina">
  <section class="intro">
    <div class="occhiello">La Bolla Hair Spa · Reel</div>
    <h1>I 19 reel, in ordine di uscita</h1>
    <p>Dal 15 dicembre: prima i reel che spiegano la hair spa, poi l’intervista a Sara, poi le ricorrenze da regalare. Tutti alle 19:00 su Instagram e Facebook. Testi in bozza, da approvare.</p>
    <ul class="calendario">{''.join(indice)}</ul>
  </section>
  {''.join(blocchi)}
</main>
<script>
document.querySelectorAll('.copia').forEach(b => b.addEventListener('click', async () => {{
  const el = document.getElementById(b.dataset.t), prima = b.textContent;
  try {{ await navigator.clipboard.writeText(el.textContent); b.textContent = 'Copiato'; }}
  catch (e) {{ const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = 'Selezionato: Ctrl+C'; }}
  setTimeout(() => b.textContent = prima, 1800);
}}));
</script>
</body></html>
"""
(OUT / "index.html").write_text(pagina, encoding="utf-8")
(OUT / "vercel.json").write_text('{"headers":[{"source":"/(.*)","headers":[{"key":"X-Robots-Tag","value":"noindex, nofollow"}]}]}', encoding="utf-8")
print(len(reel), "reel")
