#!/usr/bin/env python3
"""Kit di Natale di La Bolla, stile «Bolla» (scelto da Edoardo il 28/11/2026).

Legge clienti/la-bolla/piani/2026-12.yaml e per ogni post crea le grafiche con le foto ritoccate da ChatGPT:
post e slide del carosello in 4:5 (1080×1350), story in 9:16 (1080×1920).
Uso:  python genera_kit.py [--solo 2026-12-03-a ...] [--out CARTELLA]
"""
import argparse
import pathlib
import sys

import yaml
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from stili import LOGO, b64, css_base  # noqa: E402

RADICE = pathlib.Path(__file__).resolve().parents[3]
PIANO = RADICE / "clienti/la-bolla/piani/2026-12.yaml"
GPT = RADICE / ".cache/lavoro/la-bolla/natale/gpt"
OUT = pathlib.Path(r"C:\Users\stefa\OneDrive\Desktop\La Bolla - Natale")

# foto originale del sito → foto ritoccata da ChatGPT
FOTO = {
    "spazio-specchio-dorato-5066.jpg": "specchio.png",
    "rituale-massaggio-testa-4864.jpg": "coccole.png",
    "sensoriale-gua-sha-viso-4783.jpg": "abbraccio.png",
    "regala-massaggio-piedi-5217.jpg": "piedi.png",
    "rituale-lavaggio-schiuma-4932.jpg": "nuvola.png",
    "relax-lampada-penombra-4982.jpg": "lampada.png",
    "regala-massaggio-mani-5029.jpg": "mani.png",
    "hero-doccia-pioggia-a-5277.jpg": "doccia.png",
}


def taglia_titolo(t: str, story: bool) -> int:
    n = len(t)
    if story:
        return 92 if n <= 18 else 80 if n <= 24 else 70
    return 80 if n <= 18 else 68 if n <= 24 else 60


def medaglia(prezzo, stile):
    return f'<span class=prezzo style="position:absolute;{stile}">{prezzo}</span>' if prezzo else ""


def html_post(t, logo):
    fs = taglia_titolo(t["titolo"], False)
    return f"""<div class=bg></div><div class=bokeh></div>
<div style="position:absolute;left:50%;top:60px;transform:translateX(-50%);width:700px;height:700px;border-radius:50%;overflow:hidden;
 box-shadow:0 40px 120px rgba(0,0,0,.6),0 0 0 2px rgba(233,207,156,.7),0 0 0 22px rgba(233,207,156,.08)">
 <div class=foto style="width:100%;height:100%;background-position:center 35%"></div>
 <div style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 30% 22%,rgba(255,255,255,.34),rgba(255,255,255,0) 22%),radial-gradient(circle at 50% 50%,transparent 60%,rgba(20,14,11,.5))"></div></div>
{medaglia(t.get('prezzo'), 'left:calc(50% + 220px);top:610px')}
<div style="position:absolute;left:70px;right:70px;bottom:56px;text-align:center">
 <img src="{logo}" style="height:72px;margin-bottom:12px">
 <div class=kick>{t.get('kicker','')}</div>
 <div class=tit style="margin:12px 0 10px;font-size:{fs}px;line-height:1.05">{t['titolo']}</div>
 <div class=sub style="font-size:30px">{t.get('sotto','')}</div>
 <div class=cta style="margin-top:16px">{t.get('cta','')}</div>
</div>"""


def html_story(t, logo):
    fs = taglia_titolo(t["titolo"], True)
    return f"""<div class=bg></div><div class=bokeh></div>
<img src="{logo}" style="position:absolute;top:150px;left:50%;transform:translateX(-50%);height:96px">
<div style="position:absolute;left:50%;top:300px;transform:translateX(-50%);width:880px;height:880px;border-radius:50%;overflow:hidden;
 box-shadow:0 40px 120px rgba(0,0,0,.6),0 0 0 2px rgba(233,207,156,.7),0 0 0 26px rgba(233,207,156,.08)">
 <div class=foto style="width:100%;height:100%;background-position:center 35%"></div>
 <div style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 30% 22%,rgba(255,255,255,.34),rgba(255,255,255,0) 22%),radial-gradient(circle at 50% 50%,transparent 60%,rgba(20,14,11,.5))"></div></div>
{medaglia(t.get('prezzo'), 'left:calc(50% + 280px);top:1080px;width:170px;height:170px;font-size:52px')}
<div style="position:absolute;left:70px;right:70px;top:1260px;text-align:center">
 <div class=kick style="font-size:26px">{t.get('kicker','')}</div>
 <div class=tit style="margin:18px 0 14px;font-size:{fs}px;line-height:1.05">{t['titolo']}</div>
 <div class=sub style="font-size:36px">{t.get('sotto','')}</div>
 <div class=cta style="margin-top:30px;font-size:26px;display:inline-block;padding:18px 34px;border:2px solid rgba(233,207,156,.8);border-radius:60px">{t.get('cta','')}</div>
</div>"""


def lista(voci, size, cols):
    li = "".join(f'<li><span style="color:#e9cf9c;margin-right:12px">✦</span>{v}</li>' for v in voci)
    return (f'<ul style="list-style:none;margin:0 auto;padding:0;display:grid;grid-template-columns:repeat({cols},max-content);'
            f'justify-content:center;column-gap:48px;row-gap:8px;text-align:left;font-size:{size}px;color:#efe8e4">{li}</ul>')


def html_post_elenco(t, logo):
    voci = t["elenco"]
    cols = 2 if len(voci) > 5 else 1
    fs = taglia_titolo(t["titolo"], False)
    return f"""<div class=bg></div><div class=bokeh></div>
<img src="{logo}" style="position:absolute;top:44px;left:50px;height:64px">
<div style="position:absolute;left:50%;top:40px;transform:translateX(-50%);width:520px;height:520px;border-radius:50%;overflow:hidden;
 box-shadow:0 40px 120px rgba(0,0,0,.6),0 0 0 2px rgba(233,207,156,.7),0 0 0 18px rgba(233,207,156,.08)">
 <div class=foto style="width:100%;height:100%;background-position:center 35%"></div>
 <div style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 30% 22%,rgba(255,255,255,.34),rgba(255,255,255,0) 22%),radial-gradient(circle at 50% 50%,transparent 60%,rgba(20,14,11,.5))"></div></div>
{medaglia(t.get('prezzo'), 'left:calc(50% + 170px);top:420px;width:140px;height:140px;font-size:42px')}
<div style="position:absolute;left:60px;right:60px;top:600px;bottom:50px;display:flex;flex-direction:column;align-items:center;text-align:center">
 <div class=kick>{t.get('kicker','')}</div>
 <div class=tit style="margin:10px 0 26px;font-size:{min(fs,70)}px;line-height:1.05">{t['titolo']}</div>
 {lista(voci, 28 if cols == 1 else 26, cols)}
 <div style="flex:1"></div>
 <div class=sub style="font-size:24px;margin-bottom:8px">Valido fino al 31 marzo 2027</div>
 <div class=cta>{t.get('cta','')}</div>
</div>"""


def html_story_elenco(t, logo):
    voci = t["elenco"]
    cols = 2 if len(voci) > 5 else 1
    fs = taglia_titolo(t["titolo"], True)
    return f"""<div class=bg></div><div class=bokeh></div>
<img src="{logo}" style="position:absolute;top:140px;left:50%;transform:translateX(-50%);height:90px">
<div style="position:absolute;left:50%;top:270px;transform:translateX(-50%);width:720px;height:720px;border-radius:50%;overflow:hidden;
 box-shadow:0 40px 120px rgba(0,0,0,.6),0 0 0 2px rgba(233,207,156,.7),0 0 0 24px rgba(233,207,156,.08)">
 <div class=foto style="width:100%;height:100%;background-position:center 35%"></div>
 <div style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 30% 22%,rgba(255,255,255,.34),rgba(255,255,255,0) 22%),radial-gradient(circle at 50% 50%,transparent 60%,rgba(20,14,11,.5))"></div></div>
{medaglia(t.get('prezzo'), 'left:calc(50% + 230px);top:860px;width:170px;height:170px;font-size:52px')}
<div style="position:absolute;left:60px;right:60px;top:1050px;text-align:center">
 <div class=kick style="font-size:26px">{t.get('kicker','')}</div>
 <div class=tit style="margin:14px 0 30px;font-size:{fs}px;line-height:1.05">{t['titolo']}</div>
 {lista(voci, 32 if cols == 1 else 30, cols)}
 <div class=sub style="font-size:28px;margin-top:30px">Valido fino al 31 marzo 2027</div>
 <div class=cta style="margin-top:24px;font-size:26px;display:inline-block;padding:18px 34px;border:2px solid rgba(233,207,156,.8);border-radius:60px">{t.get('cta','')}</div>
</div>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tmp = RADICE / ".cache/lavoro/la-bolla/natale/_html"
    tmp.mkdir(parents=True, exist_ok=True)
    piano = yaml.safe_load(PIANO.read_text(encoding="utf-8"))
    logo = b64(LOGO, "image/png")
    css = css_base()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for post in piano["post"]:
            pid = post["id"]
            if a.solo and pid not in a.solo:
                continue
            story = post["formato"] == "story"
            w, h = (1080, 1920) if story else (1080, 1350)
            sorgenti = post["media"].get("sorgente") or []
            testi = post["media"].get("testi_grafica") or []
            for i, t in enumerate(testi):
                src = sorgenti[min(i, len(sorgenti) - 1)]
                foto = GPT / FOTO.get(src, "")
                if not foto.is_file():
                    print(f"{pid}-{i + 1}: manca la foto ritoccata {foto.name}, salto")
                    continue
                corpo = ((html_story_elenco if story else html_post_elenco) if t.get('elenco') else (html_story if story else html_post))(t, logo)
                pagina = tmp / f"{pid}-{i + 1}.html"
                pagina.write_text(
                    f"<html><head><meta charset=utf-8><style>:root{{--w:{w}px;--h:{h}px;--foto:url('{foto.resolve().as_uri()}')}}"
                    f"{css}</style></head><body>{corpo}</body></html>", encoding="utf-8")
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.goto(pagina.resolve().as_uri())
                pg.wait_for_timeout(300)
                nome = f"{pid}-{i + 1}.png" if len(testi) > 1 else f"{pid}.png"
                pg.screenshot(path=str(out / nome))
                pg.close()
                print(out / nome)
        b.close()


if __name__ == "__main__":
    main()
