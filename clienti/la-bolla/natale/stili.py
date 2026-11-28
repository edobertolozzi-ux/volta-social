#!/usr/bin/env python3
"""Grafiche di Natale di La Bolla: 3 stili a confronto (cornice, arco, bolla), formato post 4:5.
Uso: python stili.py --foto FOTO --titolo "Nuvola di Coccole" --sotto "Il rituale invernale" --prezzo "130 €" --out CARTELLA
"""
import argparse
import base64
import pathlib

from playwright.sync_api import sync_playwright

FONT = pathlib.Path(r"C:\Users\stefa\la-bolla\node_modules\@fontsource")
LOGO = pathlib.Path(r"C:\Users\stefa\la-bolla\public\brand\la-bolla-lockup-cipria.png")


def b64(p, mime):
    return f"data:{mime};base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()


def css_base():
    f = lambda n: b64(FONT / n, "font/woff2")
    return f"""
@font-face{{font-family:Fraunces;src:url({f('fraunces/files/fraunces-latin-400-normal.woff2')});font-weight:400}}
@font-face{{font-family:Fraunces;font-style:italic;src:url({f('fraunces/files/fraunces-latin-400-italic.woff2')});font-weight:400}}
@font-face{{font-family:Manrope;src:url({f('manrope/files/manrope-latin-600-normal.woff2')});font-weight:600}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:var(--w);height:var(--h);overflow:hidden;background:#2b211c;color:#efe8e4;font-family:Manrope;position:relative}}
.bg{{position:absolute;inset:-60px;background:var(--foto) center/cover;filter:blur(38px) brightness(.45) saturate(1.1)}}
.bokeh{{position:absolute;inset:0;pointer-events:none;
 background:
 radial-gradient(circle at 12% 18%,rgba(233,207,156,.55) 0 6px,transparent 22px),
 radial-gradient(circle at 86% 10%,rgba(233,207,156,.45) 0 9px,transparent 30px),
 radial-gradient(circle at 78% 30%,rgba(233,207,156,.30) 0 5px,transparent 18px),
 radial-gradient(circle at 8% 62%,rgba(233,207,156,.35) 0 8px,transparent 26px),
 radial-gradient(circle at 92% 70%,rgba(233,207,156,.40) 0 7px,transparent 24px),
 radial-gradient(circle at 20% 90%,rgba(233,207,156,.30) 0 10px,transparent 34px),
 radial-gradient(circle at 60% 6%,rgba(233,207,156,.25) 0 4px,transparent 14px)}}
.kick{{font-size:22px;letter-spacing:.42em;text-transform:uppercase;color:#e9cf9c}}
.tit{{font-family:Fraunces;font-style:italic;font-size:92px;line-height:1;color:#efe8e4}}
.sub{{font-family:Fraunces;font-size:34px;color:#d9c7c3}}
.prezzo{{display:inline-flex;align-items:center;justify-content:center;width:150px;height:150px;border-radius:50%;
 background:radial-gradient(circle at 35% 30%,#e9cf9c,#b08a50 70%);color:#2b211c;font-family:Fraunces;font-size:46px;
 box-shadow:0 10px 40px rgba(0,0,0,.45),inset 0 0 0 3px rgba(255,255,255,.25)}}
.cta{{font-size:22px;letter-spacing:.18em;text-transform:uppercase;color:#efe8e4;opacity:.9}}
.logo{{height:96px}}
.oro{{border:2px solid rgba(233,207,156,.75)}}
.foto{{background:var(--foto) center/cover}}
"""


def html_cornice(d):
    return f"""<div class=bg></div>
<div class=foto style="position:absolute;inset:0"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(43,33,28,.35) 0%,rgba(43,33,28,.05) 25%,rgba(43,33,28,.1) 45%,rgba(43,33,28,.93) 78%)"></div>
<div class=bokeh></div>
<div class=oro style="position:absolute;inset:34px;border-radius:6px"></div>
<div class=oro style="position:absolute;inset:46px;border-radius:4px;border-width:1px;opacity:.6"></div>
<img class=logo src="{d['logo']}" style="position:absolute;top:80px;left:50%;transform:translateX(-50%);height:110px">
<div style="position:absolute;left:90px;right:90px;bottom:110px">
 <div class=kick>{d['kicker']}</div>
 <div class=tit style="margin:18px 0 14px">{d['titolo']}</div>
 <div class=sub>{d['sotto']}</div>
 <div style="display:flex;align-items:center;gap:30px;margin-top:34px"><span class=prezzo>{d['prezzo']}</span><span class=cta>{d['cta']}</span></div>
</div>"""


def html_arco(d):
    return f"""<div class=bg></div><div class=bokeh></div>
<img class=logo src="{d['logo']}" style="position:absolute;top:56px;left:50%;transform:translateX(-50%)">
<div class=foto style="position:absolute;left:50%;top:200px;transform:translateX(-50%);width:600px;height:690px;
 border-radius:300px 300px 18px 18px;box-shadow:0 30px 80px rgba(0,0,0,.55);outline:2px solid rgba(233,207,156,.8);outline-offset:14px"></div>
<span class=prezzo style="position:absolute;right:110px;top:770px">{d['prezzo']}</span>
<div style="position:absolute;left:0;right:0;bottom:70px;text-align:center">
 <div class=kick>{d['kicker']}</div>
 <div class=tit style="margin:16px 0 12px;font-size:84px">{d['titolo']}</div>
 <div class=sub>{d['sotto']}</div>
 <div class=cta style="margin-top:20px">{d['cta']}</div>
</div>"""


def html_bolla(d):
    return f"""<div class=bg></div><div class=bokeh></div>
<div style="position:absolute;left:50%;top:70px;transform:translateX(-50%);width:720px;height:720px;border-radius:50%;overflow:hidden;
 box-shadow:0 40px 120px rgba(0,0,0,.6),0 0 0 2px rgba(233,207,156,.7),0 0 0 22px rgba(233,207,156,.08)">
 <div class=foto style="width:100%;height:100%;background-position:center 35%"></div>
 <div style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 30% 22%,rgba(255,255,255,.38),rgba(255,255,255,0) 22%),radial-gradient(circle at 50% 50%,transparent 60%,rgba(20,14,11,.5))"></div></div>
<span class=prezzo style="position:absolute;left:calc(50% + 230px);top:640px">{d['prezzo']}</span>
<div style="position:absolute;left:0;right:0;bottom:60px;text-align:center">
 <img class=logo src="{d['logo']}" style="height:76px;margin-bottom:14px">
 <div class=kick>{d['kicker']}</div>
 <div class=tit style="margin:12px 0 10px;font-size:78px">{d['titolo']}</div>
 <div class=sub>{d['sotto']}</div>
 <div class=cta style="margin-top:16px">{d['cta']}</div>
</div>"""


STILI = {"cornice": html_cornice, "arco": html_arco, "bolla": html_bolla}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", required=True)
    ap.add_argument("--titolo", required=True)
    ap.add_argument("--sotto", default="")
    ap.add_argument("--prezzo", default="")
    ap.add_argument("--kicker", default="Coccole sotto l\u2019albero")
    ap.add_argument("--cta", default="Regalalo su labollahairspa.it")
    ap.add_argument("--stili", default="cornice,arco,bolla")
    ap.add_argument("--nome", default="post")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d = dict(logo=b64(LOGO, "image/png"), titolo=a.titolo, sotto=a.sotto, prezzo=a.prezzo, kicker=a.kicker, cta=a.cta)
    foto = pathlib.Path(a.foto).resolve().as_uri()
    w, h = 1080, 1350
    with sync_playwright() as p:
        b = p.chromium.launch()
        for s in a.stili.split(","):
            pg = b.new_page(viewport={"width": w, "height": h})
            pagina = out / f"_{a.nome}-{s}.html"
            pagina.write_text(f"<html><head><meta charset=utf-8><style>:root{{--w:{w}px;--h:{h}px;--foto:url('{foto}')}}{css_base()}</style></head>"
                              f"<body>{STILI[s](d)}</body></html>", encoding="utf-8")
            pg.goto(pagina.resolve().as_uri())
            pg.wait_for_timeout(400)
            f = out / f"{a.nome}-{s}.png"
            pg.screenshot(path=str(f))
            pg.close()
            print(f)
        b.close()


if __name__ == "__main__":
    main()
