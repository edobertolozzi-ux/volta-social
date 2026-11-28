#!/usr/bin/env python3
"""Aggiunge al piano di dicembre di La Bolla gli elenchi «cosa comprende» (dalla locandina di Sara e dal sito):
nelle caption (✦) e nei testi delle grafiche (campo `elenco`). Decisioni di Edoardo del 28/11/2026."""
import pathlib
import re

from ruamel.yaml import YAML
from ruamel.yaml.scalarstring import LiteralScalarString as L

PIANO = pathlib.Path(__file__).resolve().parents[1] / "piani/2026-12.yaml"

ELENCHI = {
    "Il Rituale delle Piccole Coccole": ["Purificazione della cute", "Massaggio rilassante alla testa", "Lavaggio dei capelli",
                                         "Trattamento delle lunghezze con vapore", "Coccole dedicate a viso e mani"],
    "Abbraccio di Natale": ["Tutto il Rituale delle Piccole Coccole", "Massaggio a viso e décolleté"],
    "Dolce Abbandono": ["Tutto l’Abbraccio di Natale", "Trattamento dedicato alle gambe"],
    "Nuvola di Coccole": ["Consulenza", "Pretrattamento cute e capelli", "Massaggio cute", "Lavaggio", "Trattamento Nuvola",
                          "Vapore", "Cascata", "Piega", "Stone massage", "Panni caldi"],
    "Caldo Natale": ["Shirodhara: un flusso di olio caldo sulla fronte", "Ispirato alle tradizioni ayurvediche",
                     "Aggiungibile a qualsiasi rituale"],
}
ALIAS = {"Piccole Coccole": "Il Rituale delle Piccole Coccole"}
VALIDITA = "✦ Valido fino al 31 marzo 2027, su appuntamento"
EXTRA = "✦ Puoi aggiungere «Caldo Natale», lo Shirodhara, a 20 €"
POST_PACCHETTO = {"2026-12-03-a": "Il Rituale delle Piccole Coccole", "2026-12-05-a": "Abbraccio di Natale",
                  "2026-12-09-a": "Dolce Abbandono", "2026-12-12-a": "Nuvola di Coccole", "2026-12-16-a": "Caldo Natale"}
CAROSELLO = ["✦ Il Rituale delle Piccole Coccole · 60 €", "✦ Abbraccio di Natale · 80 €", "✦ Dolce Abbandono · 95 €",
             "✦ Nuvola di Coccole · 130 €"]

# frasi da togliere perché ora il dettaglio sta nell'elenco
TAGLI = [
    r" Comprende la purificazione della cute, un massaggio rilassante alla testa, il lavaggio, il trattamento delle lunghezze con il vapore e qualche coccola dedicata a viso e mani\.",
    r" ha tutta la dolcezza del Rituale delle Piccole Coccole: purificazione della cute, massaggio alla testa, lavaggio, vapore sulle lunghezze, coccole a viso e mani\. In più, un massaggio a viso e décolleté:",
]


def blocco(pacchetto: str, con_extra: bool) -> str:
    righe = ["Comprende:"] + [f"✦ {x}" for x in ELENCHI[pacchetto]] + [""]
    righe.append(VALIDITA)
    if con_extra:
        righe.append(EXTRA)
    return "\n".join(righe)


def inserisci(testo: str, extra: str) -> str:
    """Mette il blocco prima della riga con il link (ultima riga «Regala un rituale…»)."""
    parti = testo.rstrip("\n").split("\n\n")
    idx = next((i for i in range(len(parti) - 1, -1, -1) if parti[i].startswith("Regala un rituale")), len(parti))
    parti.insert(idx, extra)
    return "\n\n".join(parti) + "\n"


def pulisci(testo: str) -> str:
    for t in TAGLI:
        testo = re.sub(t, "", testo)
    testo = testo.replace("Abbraccio di Natale un abbraccio avvolgente", "Abbraccio di Natale è un abbraccio avvolgente")
    return testo


def main():
    y = YAML()
    y.preserve_quotes = True
    y.width = 4096
    piano = y.load(PIANO.read_text(encoding="utf-8"))
    for p in piano["post"]:
        pid = p["id"]
        # elenchi nelle grafiche (post, story e slide del carosello)
        for t in p["media"].get("testi_grafica") or []:
            nome = ALIAS.get(t.get("titolo"), t.get("titolo"))
            if nome in ELENCHI and "elenco" not in t:
                t["elenco"] = ELENCHI[nome]
        # elenchi nelle caption
        if pid in POST_PACCHETTO and "Comprende:" not in p["caption"]:
            pac = POST_PACCHETTO[pid]
            b = blocco(pac, con_extra=pac != "Caldo Natale")
            for campo in ("caption", "caption_facebook"):
                if p.get(campo):
                    p[campo] = L(inserisci(pulisci(str(p[campo])), b))
        if pid == "2026-12-01-a" and "✦" not in p["caption"]:
            b = "\n".join(CAROSELLO + ["", VALIDITA, EXTRA])
            for campo in ("caption", "caption_facebook"):
                if p.get(campo):
                    p[campo] = L(inserisci(str(p[campo]), b))
    with PIANO.open("w", encoding="utf-8", newline="\n") as f:
        y.dump(piano, f)
    print("ok")


if __name__ == "__main__":
    main()
