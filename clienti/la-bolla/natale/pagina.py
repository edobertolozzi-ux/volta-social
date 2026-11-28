#!/usr/bin/env python3
"""Pagina di anteprima del kit di Natale di La Bolla (da condividere): immagini + date + descrizioni."""
import html
import pathlib
import subprocess
import sys

import yaml

RADICE = pathlib.Path(__file__).resolve().parents[3]
PIANO = RADICE / "clienti/la-bolla/piani/2026-12.yaml"
GRAFICHE = pathlib.Path(r"C:\Users\stefa\OneDrive\Desktop\La Bolla - Natale")
OUT = pathlib.Path(sys.argv[1])
(OUT / "img").mkdir(parents=True, exist_ok=True)

GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
FORMATO = {"carosello": "Carosello", "foto": "Post", "story": "Storia", "reel": "Reel"}


def jpg(png: pathlib.Path) -> str:
    dest = OUT / "img" / (png.stem + ".jpg")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(png), "-vf", "scale=900:-2",
                    "-q:v", "4", str(dest)], check=True)
    return f"img/{dest.name}"


def immagini(pid: str) -> list[str]:
    singola = GRAFICHE / f"{pid}.png"
    if singola.exists():
        return [jpg(singola)]
    return [jpg(p) for p in sorted(GRAFICHE.glob(f"{pid}-*.png"), key=lambda p: int(p.stem.rsplit("-", 1)[1]))]


def data_it(d: str) -> str:
    import datetime as dt
    g = dt.date.fromisoformat(d)
    return f"{GIORNI[g.weekday()]} {g.day} dicembre"


piano = yaml.safe_load(PIANO.read_text(encoding="utf-8"))
post = piano["post"]
principali = [p for p in post if p["formato"] != "story"]
storie = {p["data"]: p for p in post if p["formato"] == "story"}

blocchi = []
for i, p in enumerate(principali, 1):
    imgs = immagini(p["id"])
    s = storie.get(p["data"])
    simg = immagini(s["id"]) if s else []
    cap = (p.get("caption") or "").strip()
    tags = " ".join(p.get("hashtag") or [])
    ig = cap + ("\n\n" + tags if tags else "")
    fb = (p.get("caption_facebook") or "").strip()
    titolo = (p["media"].get("testi_grafica") or [{}])[0].get("titolo", "")
    if p["formato"] == "carosello":
        titolo = "Coccole sotto l’albero"
    galleria = "".join(
        f'<img src="{src}" alt="{html.escape(p.get("alt_text") or titolo)}" loading="lazy">' for src in imgs)
    storia = (f'<figure class="storia"><img src="{simg[0]}" alt="Storia: {html.escape(titolo)}" loading="lazy">'
              f'<figcaption>Storia · ore {s["ora"]}</figcaption></figure>') if simg else ""
    fbblock = (f'<details><summary>Versione per Facebook</summary><div class="testo" id="fb{i}">{html.escape(fb)}</div>'
               f'<button class="copia" data-t="fb{i}">Copia testo Facebook</button></details>') if fb else ""
    blocchi.append(f"""
<article class="post" id="post-{i}">
  <header class="testa">
    <span class="quando">{data_it(p['data'])} · ore {p['ora']}</span>
    <span class="tipo">{FORMATO.get(p['formato'], p['formato'])}{' · ' + str(len(imgs)) + ' immagini' if len(imgs) > 1 else ''}</span>
  </header>
  <h2>{html.escape(titolo)}</h2>
  <div class="corpo">
    <div class="media"><div class="galleria{' multi' if len(imgs) > 1 else ''}">{galleria}</div>{storia}</div>
    <div class="parole">
      <h3>Descrizione Instagram</h3>
      <div class="testo" id="ig{i}">{html.escape(ig)}</div>
      <button class="copia" data-t="ig{i}">Copia descrizione</button>
      {fbblock}
    </div>
  </div>
</article>""")

pagina = f"""<title>Natale La Bolla</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;1,9..144,400&family=Manrope:wght@400;600&display=swap">
<style>
/* Layout: una colonna di schede-post in ordine di uscita; immagini a sinistra, testo a destra su desktop */
:root {{
  --bg:#f3ece8; --carta:#fbf8f6; --fg:#2b211c; --muto:#6e5d57; --oro:#9a7440; --linea:#e2d6d0;
  --display:"Fraunces",Georgia,serif; --testo:"Manrope",system-ui,sans-serif;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg:#231b17; --carta:#2f2520; --fg:#efe8e4; --muto:#b9a5a2; --oro:#d9b57a; --linea:#4a3a33; color-scheme:dark }} }}
:root[data-theme="dark"] {{ --bg:#231b17; --carta:#2f2520; --fg:#efe8e4; --muto:#b9a5a2; --oro:#d9b57a; --linea:#4a3a33; color-scheme:dark }}
body {{ background:var(--bg); color:var(--fg); font-family:var(--testo); font-size:16px; line-height:1.55;
  padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); }}
.pagina {{ max-width:1080px; margin:0 auto; padding-block:48px 80px; display:grid; gap:40px }}
.intro h1 {{ font-family:var(--display); font-style:italic; font-weight:400; font-size:clamp(2.4rem,6vw,3.6rem); line-height:1.05; text-wrap:balance; margin:.2em 0 .3em }}
.intro .occhiello {{ text-transform:uppercase; letter-spacing:.3em; font-size:.75rem; color:var(--oro); font-weight:600 }}
.intro p {{ max-width:62ch; color:var(--muto); margin:0 }}
.calendario {{ display:flex; flex-wrap:wrap; gap:8px; padding:0; margin:20px 0 0; list-style:none }}
.calendario a {{ display:block; padding:8px 14px; border:1px solid var(--linea); border-radius:999px; color:var(--fg); text-decoration:none; font-size:.85rem; font-variant-numeric:tabular-nums }}
.calendario a:hover, .calendario a:focus-visible {{ border-color:var(--oro); outline:none }}
.post {{ background:var(--carta); border:1px solid var(--linea); border-radius:14px; padding:24px; display:grid; gap:12px }}
.testa {{ display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px; font-size:.8rem; text-transform:uppercase; letter-spacing:.14em; color:var(--oro); font-weight:600 }}
.post h2 {{ font-family:var(--display); font-weight:400; font-style:italic; font-size:1.9rem; margin:0; text-wrap:balance }}
.corpo {{ display:grid; grid-template-columns:minmax(0,1.1fr) minmax(0,1fr); gap:28px; align-items:start }}
@media (max-width:760px) {{ .corpo {{ grid-template-columns:minmax(0,1fr) }} }}
.media {{ display:flex; gap:14px; align-items:flex-start; min-width:0 }}
.galleria {{ flex:1 1 auto; min-width:0 }}
.galleria img {{ width:100%; border-radius:8px; display:block }}
.galleria.multi {{ display:flex; gap:10px; overflow-x:auto; scroll-snap-type:x mandatory; padding-bottom:8px }}
.galleria.multi img {{ flex:0 0 88%; scroll-snap-align:start }}
.storia {{ flex:0 0 30%; margin:0 }}
.storia img {{ width:100%; border-radius:8px; display:block }}
.storia figcaption {{ font-size:.75rem; color:var(--muto); margin-top:6px; text-align:center }}
.parole {{ min-width:0; display:grid; gap:10px }}
.parole h3 {{ margin:0; font-size:.8rem; text-transform:uppercase; letter-spacing:.14em; color:var(--muto); font-weight:600 }}
.testo {{ white-space:pre-wrap; overflow-wrap:anywhere; background:var(--bg); border-radius:8px; padding:14px 16px; font-size:.95rem }}
.copia {{ justify-self:start; font:inherit; font-size:.85rem; font-weight:600; padding:9px 16px; border-radius:999px; border:1px solid var(--oro); background:transparent; color:var(--fg); cursor:pointer }}
.copia:hover, .copia:focus-visible {{ background:var(--oro); color:var(--carta); outline:none }}
details summary {{ cursor:pointer; color:var(--oro); font-weight:600; font-size:.9rem }}
details {{ display:grid; gap:10px }}
details[open] summary {{ margin-bottom:10px }}
.piede {{ color:var(--muto); font-size:.85rem; text-align:center }}
</style>
<main class="pagina">
  <section class="intro">
    <div class="occhiello">La Bolla Hair Spa · Natale 2026</div>
    <h1>Coccole sotto l’albero</h1>
    <p>Gli 8 post di dicembre per Instagram e Facebook, con le storie dello stesso giorno. Le foto sono quelle vere del salone, con l’atmosfera di Natale. Il kit è in bozza: niente viene pubblicato prima dell’ok.</p>
    <ul class="calendario">{''.join(f'<li><a href="#post-{i}">{data_it(p["data"]).split(" ",1)[1]}</a></li>' for i, p in enumerate(principali, 1))}</ul>
  </section>
  {''.join(blocchi)}
  <p class="piede">Preparato da VOLTA per La Bolla Hair Spa, Borgo a Mozzano.</p>
</main>
<script>
document.querySelectorAll('.copia').forEach(b => b.addEventListener('click', async () => {{
  const el = document.getElementById(b.dataset.t);
  const prima = b.textContent;
  try {{ await navigator.clipboard.writeText(el.textContent); b.textContent = 'Copiato'; }}
  catch (e) {{ const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = 'Selezionato: premi Ctrl+C'; }}
  setTimeout(() => b.textContent = prima, 1800);
}}));
</script>
"""
(OUT / "index.html").write_text(pagina, encoding="utf-8")
print(OUT / "index.html", len(list((OUT / "img").glob("*.jpg"))), "immagini")
