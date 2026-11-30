#!/usr/bin/env python3
"""Costruisce la pagina «Reel di Elisa» per Edoardo: calendario, reel da scaricare e descrizione da copiare.

Legge i piani in clienti/elisa-conti/piani/ e i video ORIGINALI (dal piano), che divide in pezzi in .cache/lavoro/elisa-conti/pagina/pezzi/
e scrive .cache/lavoro/elisa-conti/pagina/index.html (da pubblicare come pagina Claude, con le cartelle pezzi/ e video/*.jpg).

  python clienti/elisa-conti/pagina_reel.py
"""
import json
import pathlib
import re

import yaml

QUI = pathlib.Path(__file__).resolve().parent
RADICE = QUI.parent.parent
USCITA = RADICE / ".cache" / "lavoro" / "elisa-conti" / "pagina"

PEZZO = 12 * 1024 * 1024  # la pagina accetta file fino a 15 MB: gli originali si caricano a pezzi e si ricompongono al download

USCITI = [
    ("27 ott", "1", "Fisioterapista o osteopata?"),
    ("29 ott", "2", "La prima seduta dall'osteopata"),
    ("2 nov", "3", "I segnali che hai bisogno dell'osteopata"),
    ("5 nov", "4", "Dall'osteopata dopo sette chiese"),
    ("9 nov", "5", "Quante sedute servono?"),
    ("13 nov", "6", "Mi schiocchi la schiena?"),
    ("17 nov", "7", "Osteopatia per tutte le età"),
    ("20 nov", "8", "Quando portare il bambino dall'osteopata"),
    ("23 nov", "9", "Il trattamento può aiutare il bambino?"),
    ("27 nov", "11", "La visita pediatrica: cosa aspettarsi"),
]


def durata(nome):
    f = QUI / "trascrizioni" / f"{nome}.md"
    m = re.search(r"Durata: ([\d:]+)", f.read_text(encoding="utf-8")) if f.exists() else None
    return m.group(1) if m else ""


def main():
    reel, grafiche = [], []
    (USCITA / "pezzi").mkdir(parents=True, exist_ok=True)
    for piano in sorted((QUI / "piani").glob("*.yaml")):
        for p in yaml.safe_load(piano.read_text(encoding="utf-8")).get("post") or []:
            titolo = p["idea"].split(" · ", 1)[1].split(". ", 1)[0].rstrip(".")
            if p["formato"] == "reel":
                nome = pathlib.Path(p["media"]["sorgente"][0]).stem
                originale = pathlib.Path(p["media"]["pronto"][0])
                byte = originale.read_bytes()
                pezzi = [byte[i:i + PEZZO] for i in range(0, len(byte), PEZZO)]
                for i, pezzo in enumerate(pezzi, 1):
                    (USCITA / "pezzi" / f"{nome}.{i}.mp4").write_bytes(pezzo)
                numero = p["idea"].split(" · ")[0].replace("Reel ", "")
                reel.append({
                    "d": p["data"], "ora": p["ora"], "n": "V/F" if numero == "VF" else numero,
                    "t": "Vero o falso?" if numero == "VF" else titolo,
                    "f": nome, "dur": durata(nome),
                    "peso": len(byte), "pezzi": len(pezzi),
                    "testo": p["caption"].strip() + "\n\n" + " ".join(p.get("hashtag") or []),
                })
            else:
                grafiche.append({"d": p["data"], "t": titolo})
    dati = json.dumps({"reel": reel, "grafiche": grafiche, "usciti": USCITI}, ensure_ascii=False).replace("<", "\\u003c")
    html = (QUI / "pagina_reel.html").read_text(encoding="utf-8").replace("/*DATI*/null", dati)
    USCITA.mkdir(parents=True, exist_ok=True)
    with open(USCITA / "index.html", "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"Scritto {USCITA / 'index.html'} · {len(reel)} reel, {len(grafiche)} grafiche")
    for r in reel:
        print(f"  {r['d']}  reel {r['n']:<4} {r['peso'] / 1048576:5.1f} MB  {r['t']}")


if __name__ == "__main__":
    main()
