#!/usr/bin/env python3
"""Trascrive i video di un cliente e prepara un provino di fotogrammi, per capire il senso e scrivere la caption.

Per ogni video nuovo della cartella (o per i file indicati):
  - clienti/<slug>/trascrizioni/<nome>.md  → durata, formato, testo parlato con i tempi (va nel repository: è leggero)
  - .cache/lavoro/<slug>/provini/<nome>.jpg → 9 fotogrammi in griglia 3×3 (fuori dal repository)

La trascrizione gira sul PC con faster-whisper (gratis, niente servizi esterni). Il primo avvio scarica il modello.

Esempi:
  trascrivi_video.py --cliente la-bolla                    (cartella da config.yaml: pubblicazione.cartella_video_pc)
  trascrivi_video.py --cliente la-bolla --cartella "D:/video"
  trascrivi_video.py --cliente la-bolla --file video1.mp4 video2.mov --rifai
  trascrivi_video.py --cliente la-bolla --modello medium   (più leggero se il PC è lento)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path

from comune import CACHE, CLIENTI, Errore, carica_yaml, esegui_main, info, avviso

ESTENSIONI = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm", ".3gp"}
MODELLO_DEFAULT = "large-v3-turbo"


def sonda(video: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height:stream_tags=rotate",
         "-of", "json", str(video)],
        capture_output=True, text=True, timeout=60,
    )
    try:
        dati = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise Errore(f"{video.name}: non riesco a leggere il file (è un video?)")
    durata = float(dati.get("format", {}).get("duration") or 0)
    flussi = dati.get("streams", [])
    v = next((s for s in flussi if s.get("codec_type") == "video"), {})
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    if str((v.get("tags") or {}).get("rotate", "0")) in ("90", "270", "-90"):
        w, h = h, w
    audio = any(s.get("codec_type") == "audio" for s in flussi)
    formato = "verticale 9:16" if h > w * 1.5 else "verticale 4:5" if h > w else "quadrato" if h == w else "orizzontale"
    return {"durata": durata, "larghezza": w, "altezza": h, "formato": formato, "audio": audio}


def provino(video: Path, durata: float, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    # 9 fotogrammi distribuiti sulla durata, griglia 3×3, lato corto 360 px
    passo = max(durata / 9, 0.1)
    filtro = f"fps=1/{passo:.3f},scale='if(gt(iw,ih),-2,360)':'if(gt(iw,ih),360,-2)',tile=3x3"
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{passo / 2:.2f}", "-i", str(video),
         "-vf", filtro, "-frames:v", "1", "-q:v", "4", str(out)],
        capture_output=True, text=True, timeout=300,
    )
    if not out.exists():
        avviso(f"{video.name}: provino non riuscito")
    return out


def hms(s: float) -> str:
    m, s = divmod(int(s), 60)
    return f"{m}:{s:02d}"


def audio_16k(video: Path):
    """Audio mono a 16 kHz in float32, estratto con ffmpeg (evita il lettore PyAV, che cambia spesso interfaccia)."""
    import numpy as np
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000",
         "-f", "f32le", "-"],
        capture_output=True, timeout=900,
    )
    if r.returncode != 0:
        raise Errore(f"{video.name}: non riesco a estrarre l'audio ({r.stderr.decode(errors='ignore')[-200:]})")
    return np.frombuffer(r.stdout, dtype=np.float32)


def trascrivi(modello, video: Path) -> tuple[list[tuple[float, float, str]], str]:
    segmenti, dettagli = modello.transcribe(audio_16k(video), language="it", vad_filter=True, beam_size=5)
    righe = [(seg.start, seg.end, seg.text.strip()) for seg in segmenti if seg.text.strip()]
    return righe, getattr(dettagli, "language", "it")


def scrivi_md(dest: Path, video: Path, meta: dict, righe, prov: Path, secondi: float, nome_modello: str) -> None:
    testo = " ".join(t for _, _, t in righe).strip()
    corpo = [
        f"# Trascrizione — {video.name}",
        "",
        f"- File: `{video}`",
        f"- Durata: {hms(meta['durata'])} ({meta['durata']:.1f} s) · formato {meta['formato']} "
        f"({meta['larghezza']}×{meta['altezza']}) · audio: {'sì' if meta['audio'] else 'no'}",
        f"- Provino fotogrammi: `{prov}`",
        f"- Trascritto il {time.strftime('%d/%m/%Y %H:%M')} con faster-whisper {nome_modello} in {secondi:.0f} s",
        "",
        "## Testo",
        "",
        testo or "_(nessun parlato riconosciuto: solo musica o rumore di fondo)_",
        "",
        "## Con i tempi",
        "",
    ]
    corpo += [f"- [{hms(a)}–{hms(b)}] {t}" for a, b, t in righe] or ["_(niente)_"]
    corpo += ["", "## Senso del video (da compilare)", "", "", "## Caption proposta (da compilare)", ""]
    dest.write_text("\n".join(corpo) + "\n", encoding="utf-8")


def main() -> None:
    import sys
    for flusso in (sys.stdout, sys.stderr):  # la console di Windows non è UTF-8: niente errori sui simboli
        if hasattr(flusso, "reconfigure"):
            flusso.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cliente", required=True)
    ap.add_argument("--cartella", help="cartella dei video (default: config.yaml → pubblicazione.cartella_video_pc)")
    ap.add_argument("--file", nargs="*", help="solo questi file")
    ap.add_argument("--rifai", action="store_true", help="ritrascrive anche i video già fatti")
    ap.add_argument("--modello", default=MODELLO_DEFAULT, help=f"modello faster-whisper (default {MODELLO_DEFAULT})")
    a = ap.parse_args()

    cartella_cliente = CLIENTI / a.cliente
    if not cartella_cliente.exists():
        raise Errore(f"cliente '{a.cliente}' non trovato in clienti/")
    if a.file:
        video = [Path(f) for f in a.file]
    else:
        conf = carica_yaml(cartella_cliente / "config.yaml") or {}
        sorgente = a.cartella or (conf.get("pubblicazione") or {}).get("cartella_video_pc")
        if not sorgente:
            raise Errore("manca la cartella dei video: passa --cartella o imposta pubblicazione.cartella_video_pc")
        video = sorted(p for p in Path(sorgente).iterdir() if p.suffix.lower() in ESTENSIONI)
    if not video:
        info("Nessun video da trascrivere.")
        return

    dest_dir = cartella_cliente / "trascrizioni"
    dest_dir.mkdir(exist_ok=True)
    da_fare = [v for v in video if a.rifai or not (dest_dir / f"{v.stem}.md").exists()]
    if not da_fare:
        info(f"Tutti i {len(video)} video sono già trascritti (usa --rifai per rifarli).")
        return

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise Errore("serve faster-whisper: python -m pip install faster-whisper")
    info(f"Carico il modello {a.modello} (al primo avvio lo scarica, può volerci qualche minuto)…")
    modello = WhisperModel(a.modello, device="cpu", compute_type="int8")

    for i, v in enumerate(da_fare, 1):
        if not v.exists():
            avviso(f"{v}: non trovato, salto")
            continue
        info(f"[{i}/{len(da_fare)}] {v.name}")
        meta = sonda(v)
        prov = provino(v, meta["durata"], CACHE / "lavoro" / a.cliente / "provini" / f"{v.stem}.jpg")
        t0 = time.time()
        righe = trascrivi(modello, v)[0] if meta["audio"] else []
        dest = dest_dir / f"{v.stem}.md"
        scrivi_md(dest, v, meta, righe, prov, time.time() - t0, a.modello)
        info(f"    {hms(meta['durata'])} · {meta['formato']} · {len(righe)} frasi → {dest.relative_to(CLIENTI.parent)}")


if __name__ == "__main__":
    esegui_main(main)
