#!/usr/bin/env python3
"""Genera i piani editoriali di Elisa Conti a partire dai reel e dalle descrizioni già scritte.

I reel escono in ordine, il lunedì e il giovedì alle 18:00. Si sceglie da quale reel ripartire e da che giorno:

  python clienti/elisa-conti/genera_piani.py                       (dal reel 11, da giovedì 3/12/2026: calendario originale)
  python clienti/elisa-conti/genera_piani.py --primo 1 --dal 2026-12-03
  python clienti/elisa-conti/genera_piani.py --primo 6 --dal 2026-12-07 --prova   (mostra le date, non scrive)

Le descrizioni vengono dalla pagina Claude «Descrizioni reel Elisa Conti» (27/10/2026).
Non sovrascrive un piano che ha già post approvati o programmati, a meno di --forza.
"""
import argparse
import datetime as dt
import pathlib
import sys

import yaml

QUI = pathlib.Path(__file__).resolve().parent
CARTELLA_VIDEO = r"C:\Users\stefa\OneDrive\Desktop\Elisa Conti - video social"
ORA = "18:00"
GIORNI_USCITA = (0, 3)  # lunedì, giovedì
LUOGO = "📍 Castelnuovo di Garfagnana"

H_BASE = ["#garfagnana", "#castelnuovodigarfagnana"]
H_PED = ["#osteopatiapediatrica", "#osteopatianeonatale", "#neonato"] + H_BASE
H_MAMMA = ["#neonato", "#neomamma", "#osteopatiapediatrica"] + H_BASE

REEL = [
    dict(n="1", file="reel-01.mp4", pilastro="Conoscere l'osteopatia", titolo="Fisioterapista o osteopata?",
         idea="Le differenze tra le due professioni e quando rivolgersi all'una o all'altra. Elisa le pratica entrambe.",
         hashtag=["#osteopata", "#fisioterapista", "#osteopatia"] + H_BASE,
         caption="""Fisioterapista o osteopata? Non sono la stessa cosa 👇

🦴 Il FISIOTERAPISTA si occupa di riabilitazione funzionale e motoria: patologie ortopediche, neurologiche, cardio-respiratorie, oncologiche e recupero dopo un intervento.

🙌 L'OSTEOPATA lavora soprattutto sulla prevenzione: dopo una valutazione accurata, interviene con un trattamento manuale per ripristinare l'equilibrio del corpo.

💜 E io? Sono entrambe, per adulti e bambini. Prima valuto la persona, poi scelgo l'approccio più adatto: fisioterapia, osteopatia o tutte e due insieme.
Perché è il trattamento che si adatta alla persona, e non il contrario.

📌 Salvalo e condividilo con chi ha sempre avuto questo dubbio.
📍 Castelnuovo di Garfagnana"""),
    dict(n="2", file="reel-02.mp4", pilastro="Conoscere l'osteopatia", titolo="La prima seduta dall'osteopata",
         idea="Come si svolge il primo incontro, così chi arriva in studio sa cosa aspettarsi.",
         hashtag=["#osteopata", "#osteopatia", "#postura"] + H_BASE,
         caption="""Come si svolge la prima seduta dall'osteopata? Ecco cosa succede, passo dopo passo 👇

Tutto parte dall'ascolto: capire chi sei e cosa ti ha portato da me. Ogni persona è diversa e risponde in modo diverso al trattamento.

1️⃣ Ci conosciamo: raccolgo la tua storia, recente e passata
2️⃣ Red flags: test ortopedici e neurologici per capire se posso trattarti o se è meglio rivolgersi al medico
3️⃣ Valutazione posturale: osservo il corpo e la postura, con test statici e dinamici
4️⃣ Test osteopatici: cerco la causa, che spesso non è dove senti dolore
5️⃣ Trattamento manuale, individuale e personalizzato
6️⃣ Consigli su attività fisica e alimentazione, per mantenere il lavoro fatto
7️⃣ Insieme concordiamo il percorso delle sedute successive

L'osteopatia è un percorso, e lo costruiamo insieme 💜

📌 Salvalo e condividilo con chi non è mai stato dall'osteopata.
📍 Castelnuovo di Garfagnana"""),
    dict(n="3", file="reel-03.mp4", pilastro="Conoscere l'osteopatia", titolo="I segnali che hai bisogno dell'osteopata",
         idea="I campanelli d'allarme del corpo che possono suggerire una valutazione.",
         hashtag=["#osteopata", "#osteopatia", "#maldischiena"] + H_BASE,
         caption="""Il tuo corpo ti manda dei segnali. Eccone 6 che vale la pena ascoltare 👇 L'ultimo non te lo aspetti.

1️⃣ Ti svegli spesso con il collo rigido
2️⃣ Il mal di schiena passa per qualche giorno, poi torna
3️⃣ Spalla, anca, ginocchio o caviglia non si muovono più come prima
4️⃣ Le tensioni muscolari tornano nonostante massaggi, stretching e riposo
5️⃣ Stringi i denti o senti tensione alla mandibola, magari con mal di testa
6️⃣ Gastrite, reflusso, colon irritabile o dolori mestruali: i disturbi viscerali possono essere collegati anche al mal di schiena

Ti sei riconosciuto in almeno uno? Una valutazione osteopatica aiuta a capire da dove nasce il problema.

💬 Scrivimi nei commenti quale numero ti riguarda.
📍 Castelnuovo di Garfagnana"""),
    dict(n="4", file="reel-04.mp4", pilastro="Conoscere l'osteopatia", titolo="Dall'osteopata dopo sette chiese",
         idea="Chi arriva in studio dopo aver provato di tutto: la storia di tanti pazienti.",
         hashtag=["#osteopata", "#osteopatia", "#postura"] + H_BASE,
         caption="""Hai già provato di tutto e il problema torna sempre? 🔄
Spesso si arriva dall'osteopata dopo "il giro delle sette chiese".

Con l'osteopatia guardo il corpo come un sistema a 360 gradi. Non mi fermo alla zona del dolore: lì qualcosa è successo, ma la causa spesso sta da un'altra parte. Ed è lì che lavoro per ridurre il sintomo.

Per questo il trattamento diventa un percorso: alcune sedute distribuite nel tempo, fino al mantenimento.

💬 Anche tu hai fatto il giro delle sette chiese? Raccontamelo nei commenti.
📍 Castelnuovo di Garfagnana"""),
    dict(n="5", file="reel-05.mp4", pilastro="Conoscere l'osteopatia", titolo="Quante sedute servono?",
         idea="Da cosa dipende la durata di un percorso e perché ogni caso è diverso.",
         hashtag=["#osteopata", "#osteopatia", "#benessere"] + H_BASE,
         caption="""Quante sedute di osteopatia servono per risolvere un problema? 🤔

La risposta onesta è: dipende. Dal problema, da quanto dura, dalla persona e da come evolve durante il percorso.

Il mio obiettivo non è renderti dipendente dal trattamento. È aiutarti a recuperare funzione e autonomia.
Per questo ti rivaluto a ogni seduta e decidiamo insieme come proseguire.

Il trattamento deve avere un obiettivo, non un numero di sedute fissato in partenza 🎯

📌 Salvalo e condividilo con chi se lo è sempre chiesto.
📍 Castelnuovo di Garfagnana"""),
    dict(n="vf", file="reel-vf.mp4", pilastro="Conoscere l'osteopatia", titolo="Vero o falso?",
         idea="Miti e luoghi comuni sull'osteopatia, smontati uno alla volta.",
         hashtag=["#osteopata", "#osteopatia", "#veroofalso"] + H_BASE,
         caption="""Vero o falso? Sei sicuro di sapere come funziona l'osteopatia? 🤔

Nel video smonto alcuni dei luoghi comuni più diffusi: il mal di schiena, gli "schiocchi", i neonati, il numero di sedute.

Guardalo fino alla fine e conta quante ne indovini. Scrivi il tuo punteggio nei commenti! 💬

📌 Condividilo con chi pensa ancora che l'osteopatia sia solo "crack".
📍 Castelnuovo di Garfagnana"""),
    dict(n="6", file="reel-06.mp4", pilastro="Conoscere l'osteopatia", titolo="Mi schiocchi la schiena?",
         idea="Il famoso scrocchio: cosa fa davvero l'osteopata durante il trattamento.",
         hashtag=["#osteopata", "#osteopatia", "#maldischiena"] + H_BASE,
         caption="""\"Ma se vengo da te mi schiocchi la schiena?\" 🤔
Non funziona proprio così.

L'osteopatia usa tante tecniche diverse, scelte dopo una valutazione e dei test specifici, persona per persona.
Sì, esistono anche le tecniche strutturali, i famosi "crack". Ma solo quando servono davvero.

La vera osteopatia si basa sul tocco: mani che ascoltano i tessuti, ne rispettano i tempi e aspettano il rilascio. Spesso con tecniche dolci, accompagnate dal respiro 🙌

💬 Tu pensavi che l'osteopatia fossero solo gli schiocchi? Scrivimelo nei commenti.
📍 Castelnuovo di Garfagnana"""),
    dict(n="7", file="reel-07.mp4", pilastro="Conoscere l'osteopatia", titolo="Osteopatia per tutte le età",
         idea="Dal neonato all'anziano: a chi si rivolge l'osteopatia. Apre il ciclo dedicato ai bambini.",
         hashtag=["#osteopata", "#osteopatia", "#osteopatiapediatrica"] + H_BASE,
         caption="""L'osteopatia è davvero adatta a tutte le età? Sì, ma mai con lo stesso protocollo per tutti 👇

👶 Neonati: supporto in alcune difficoltà funzionali dopo la nascita e attenzione alle tappe del neurosviluppo
🧒 Bambini: le problematiche legate alla crescita
🧑 Adulti: dolori muscolari e articolari
🤰 Gravidanza: benessere durante i cambiamenti del corpo
👵 Anziani: più comfort e mobilità

Un neonato, uno sportivo e un adulto hanno esigenze completamente diverse. Per questo ogni trattamento parte da una valutazione individuale e non sostituisce le cure mediche quando servono.

📌 Condividilo con chi pensa che l'osteopatia sia solo per adulti.
📍 Castelnuovo di Garfagnana"""),
    dict(n="8", file="reel-08.mp4", pilastro="Bambini e neonati", titolo="Quando portare il bambino dall'osteopata",
         idea="I momenti e le situazioni in cui può essere utile una valutazione.",
         controllo="Basato sui copioni «Quando portare il neonato» e «Quando portare il vostro bambino dall'osteopata pediatrico»: confrontare con la trascrizione del video.",
         hashtag=H_PED,
         caption="""Quando portare il tuo bambino dall'osteopata? 👶

Prima si interviene, più il bambino risponde al trattamento: i suoi tessuti sono molto plastici.
Molti genitori scelgono un controllo dopo le prime settimane di vita, soprattutto dopo un parto cesareo, lungo o con l'uso della ventosa.

In visita osservo la forma della testa, i riflessi, la postura, eventuali asimmetrie e se il collo ruota allo stesso modo da entrambi i lati.

Hai notato che gira la testa sempre dallo stesso lato o qualche asimmetria? Parlane prima con il pediatra, poi valutiamo insieme. Con i neonati la sicurezza viene sempre prima 💜

📌 Salvalo e condividilo con una neomamma.
📍 Castelnuovo di Garfagnana"""),
    dict(n="9", file="reel-09.mp4", pilastro="Bambini e neonati", titolo="Il trattamento può aiutare il bambino?",
         idea="Cosa può fare l'osteopatia per i più piccoli, con un approccio delicato.",
         hashtag=H_PED,
         caption="""Osteopatia pediatrica: può davvero aiutare un bambino? 👶

Sì, anche pochi giorni dopo la nascita. Ma con un bambino la prospettiva cambia completamente: non è un piccolo adulto. Il suo corpo e i suoi tessuti sono diversi e ancora in formazione.

Con i più piccoli valuto e lavoro su:
• forma della testa
• asimmetrie posturali
• piccoli disturbi viscerali
• tappe dello sviluppo motorio

Il trattamento è delicato e adattato all'età. Per alimentazione, crescita, respirazione o sviluppo il riferimento resta il pediatra: lavoriamo in squadra con lui, con l'ostetrica, la consulente per l'allattamento e il terapista della neuro e psicomotricità 💜

📌 Salvalo e condividilo con chi ha un bimbo piccolo.
📍 Castelnuovo di Garfagnana"""),
    dict(n="10", file="reel-10.mp4", pilastro="Bambini e neonati", titolo="Perché portare il bambino dall'osteopata",
         idea="Le ragioni che spingono i genitori a scegliere una valutazione osteopatica.",
         nota="Descrizione riscritta il 30/11/2026 sulla trascrizione del video (quella del 27/10 seguiva un copione diverso).",
         hashtag=H_PED,
         caption="""Perché portare il tuo bambino dall'osteopata? 👶 È una domanda che mi fate spesso 👇

Con i più piccoli, da 0 a 12 mesi, valuto e tratto:
• i dismorfismi del cranio
• le asimmetrie posturali, per esempio quando usa di più un lato del corpo
• il torcicollo miogeno e le paralisi ostetriche
• le tappe del neurosviluppo, da seguire e incoraggiare
• i piccoli disturbi viscerali: difficoltà nella suzione, rigurgiti, reflusso, colichette, stitichezza, otiti ricorrenti

Attenzione però: non dobbiamo cercare per forza un problema in un bambino sano. Conta essere informati e sapere quando intervenire. E voi mamme siete delle ottime osservatrici.

Pediatra, ostetrica, terapista della neuro e psicomotricità, consulente dell'allattamento e osteopata: lavoriamo insieme per accompagnare la crescita del vostro bambino 💜

📌 Salvalo e condividilo con una futura mamma.
📍 Castelnuovo di Garfagnana"""),
    dict(n="11", file="reel-11.mp4", pilastro="Bambini e neonati", titolo="La visita pediatrica: cosa aspettarsi",
         idea="Come si svolge la seduta con un neonato o un bambino, passo per passo.",
         controllo="Basato sul copione «Cosa aspettarsi dalla visita osteopatica» (quello con la triade e i 5 passaggi): confrontare con la trascrizione del video.",
         hashtag=H_PED,
         caption="""Cosa succede quando porti il tuo bambino dall'osteopata? Te lo racconto passo dopo passo 👇

In studio mi fa piacere accogliere tutta la famiglia: mamma, papà, il piccolo e anche fratellini e sorelline. La famiglia è il punto di partenza.

1️⃣ Anamnesi: raccolgo informazioni su gravidanza, parto e primi giorni di vita
2️⃣ Osservazione: postura, mobilità e comportamento del bambino
3️⃣ Valutazione: con tocchi molto delicati su alcuni punti importanti
4️⃣ Trattamento: tecniche dolci, adatte all'età
5️⃣ Consigli: posizionamenti e piccoli esercizi da fare a casa per lo sviluppo motorio

Una visita pediatrica è prima di tutto osservazione 💜

📌 Salvalo e condividilo con chi aspetta un bimbo.
📍 Castelnuovo di Garfagnana"""),
    dict(n="12", file="reel-12.mp4", pilastro="Bambini e neonati", titolo="Il bambino piange spesso",
         idea="Il pianto frequente del neonato e quando può valere la pena parlarne con l'osteopata.",
         nota="Descrizione riscritta il 30/11/2026 sulla trascrizione del video. Nel video Elisa dice «aiutando a risolvere questi problemi»: nel testo è stato tolto (pubblicità sanitaria) e aggiunto il richiamo al pediatra.",
         hashtag=H_MAMMA,
         caption="""Il tuo bambino piange spesso e non sai perché? 😢

Durante il parto il corpo del neonato è sottoposto a forze importanti, che possono lasciare delle zone di tensione.

Per questo a volte il piccolo può avere:
🍼 difficoltà nella suzione
🌀 colichette
🌙 difficoltà nel sonno

Il trattamento osteopatico non è magia: è un lavoro manuale e delicato su queste zone, per aiutare il corpo del bambino a ritrovare equilibrio. E un bambino più sereno fa bene anche a mamma e papà.

Quando serve, è importante valutarlo nei primi sei mesi. Se il pianto ti sembra insolito, il primo riferimento resta sempre il pediatra 💜

📌 Salvalo e condividilo con una neomamma.
📍 Castelnuovo di Garfagnana"""),
    dict(n="13", file="reel-13.mp4", pilastro="Bambini e neonati", titolo="Plagiocefalia e forma della testa",
         idea="Testa piatta o asimmetrica nel neonato: cosa sono plagiocefalia e dismorfismi del cranio.",
         hashtag=["#plagiocefalia", "#osteopatiapediatrica", "#neonato"] + H_BASE,
         caption="""Il tuo bambino ha la testa un po' piatta da un lato? Non ignorarlo, ma niente panico 👇

I dismorfismi del cranio sono alterazioni della forma della testa. I più frequenti sono plagiocefalia, dolicocefalia e brachicefalia.

Il cranio del neonato è malleabile: le ossa non sono ancora fuse tra loro. Per questo la forma può cambiare per la posizione nella pancia, durante il parto o stando a lungo appoggiato sempre sullo stesso lato.

Non parliamo di estetica, ma di funzione e sviluppo. E non tutte le deformità sono uguali: alcune richiedono una valutazione del pediatra per escludere condizioni più rare.

Prima si capisce di cosa si tratta, meglio si può decidere cosa fare 💜

📌 Salvalo e condividilo con chi ha un neonato.
📍 Castelnuovo di Garfagnana"""),
    dict(n="14", file="reel-14.mp4", pilastro="Bambini e neonati", titolo="Reflusso del neonato",
         idea="Rigurgiti e reflusso nei primi mesi: cosa sapere.",
         hashtag=H_MAMMA,
         caption="""Il tuo bambino rigurgita dopo quasi ogni poppata? Non significa per forza che abbia un reflusso patologico 🍼

Nei neonati il rigurgito è molto frequente e spesso fisiologico, perché lo stomaco è ancora immaturo.

Qualche accorgimento utile:
• tenerlo in verticale per 20-30 minuti dopo la poppata
• poppate più frequenti e meno abbondanti
• fargli fare il ruttino durante e dopo la poppata
• non stringere troppo il pannolino

Non modificare però da solo la posizione in cui dorme il neonato.

Se fatica a mangiare, cresce poco, vomita molto, tossisce o respira con difficoltà, il riferimento è il pediatra.

Rigurgito non significa automaticamente malattia 💜

📌 Salvalo e condividilo con una neomamma.
📍 Castelnuovo di Garfagnana"""),
    dict(n="15", file="reel-15.mp4", pilastro="Bambini e neonati", titolo="Coliche neonatali",
         idea="Le coliche del neonato e il ruolo che può avere l'osteopata.",
         hashtag=["#coliche", "#neonato", "#neomamma"] + H_BASE,
         caption="""Coliche neonatali: cosa sono e come gestirle 👶

Sono episodi di pianto intenso che compaiono di solito tra le 2 e le 16 settimane di vita. Durano almeno 3 ore al giorno, per almeno 3 giorni a settimana. Non sono pericolose, ma sono molto stressanti per i genitori.

Come riconoscerle:
• pianto intenso e inconsolabile
• pancino duro e gonfio
• viso rosso
• pugni chiusi e gambe raccolte verso la pancia

Cosa puoi fare:
🤲 massaggio circolare sulla pancia
🍼 tenerlo in verticale dopo la poppata
💪 tenerlo a pancia in giù sul tuo avambraccio
🤍 contatto pelle a pelle e dondolio lento

Se il pianto ti sembra diverso dal solito o hai dubbi, confrontati sempre con il pediatra.

📌 Salvalo per i momenti più difficili.
📍 Castelnuovo di Garfagnana"""),
    dict(n="16", file="reel-16.mp4", pilastro="Bambini e neonati", titolo="Stitichezza del neonato",
         idea="La stitichezza nei primi mesi di vita e cosa sapere.",
         hashtag=H_MAMMA,
         caption="""Il tuo neonato non fa la cacca tutti i giorni? Non significa per forza che sia stitico 👶

Nei primi mesi la frequenza cambia molto, anche in base all'alimentazione, al seno o artificiale. La vera stitichezza riguarda soprattutto la consistenza delle feci e la fatica a evacuarle.

Qualche aiuto delicato:
🤲 massaggio sulla pancia in senso orario, con olio tiepido
🦵 portare le gambine verso la pancia, una alla volta o insieme
🛁 bagnetto caldo
🤸 tummy time: la posizione a pancia in giù stimola l'intestino

Feci dure a palline, sforzo con pianto prolungato, pancia gonfia e tesa, più di 4-5 giorni senza evacuare o rifiuto della poppata: in questi casi senti il pediatra. E attenzione ai rimedi fai da te.

Prima di trattare un sintomo, bisogna capire perché è comparso 💜

📌 Salvalo e condividilo con una neomamma.
📍 Castelnuovo di Garfagnana"""),
    dict(n="17", file="reel-17.mp4", pilastro="Bambini e neonati", titolo="Tummy time",
         idea="Il tempo a pancia in giù: cos'è e perché è importante per il neonato.",
         hashtag=["#tummytime", "#neonato", "#neomamma"] + H_BASE,
         caption="""Se hai un neonato, c'è una cosa semplice che puoi iniziare a fare già dalle prime settimane: il tummy time 👶

È il tempo che il bambino passa a pancia in giù. Rinforza i muscoli di collo e schiena, aiuta postura e movimento, stimola i sensi e aiuta a prevenire la plagiocefalia.

Come farlo:
👀 solo da sveglio e sempre con un adulto vicino
🤗 anche sul tuo petto o sul tuo avambraccio
🎶 con stimoli da guardare e ascoltare
⏱️ pochi minuti all'inizio, poi sempre di più, senza forzare

Rispetta i suoi tempi e fallo diventare un momento di gioco con mamma e papà. Ogni minuto a pancia in giù è un passo verso nuove conquiste 💜

📌 Salvalo e condividilo con una neomamma.
📍 Castelnuovo di Garfagnana"""),
]

# Grafiche a data fissa del calendario originale: non esistono ancora, restano in bozza.
GRAFICHE = [
    dict(data="2026-12-15", titolo="Chiusura per le feste",
         idea="I giorni di chiusura dello studio e i contatti di Elisa, WhatsApp e telefono.",
         caption="[DA VERIFICARE: date di chiusura per le feste e contatti di Elisa]"),
    dict(data="2026-12-24", titolo="Buon Natale",
         idea="Gli auguri di Elisa ai pazienti e alle famiglie, nella grafica del brand.",
         caption="[DA SCRIVERE: auguri di Natale, da far approvare a Elisa]"),
    dict(data="2026-12-31", titolo="Buon anno",
         idea="Gli auguri per il 2027 con la data di riapertura dello studio.",
         caption="[DA VERIFICARE: data di riapertura dello studio]"),
]

STATI_BLOCCATI = {"approvato", "programmato", "pubblicato"}


class Blocco(str):
    """Testo su più righe, scritto nello YAML con la barra verticale."""


def _blocco(dumper, dato):
    return dumper.represent_scalar("tag:yaml.org,2002:str", str(dato), style="|")


yaml.add_representer(Blocco, _blocco, Dumper=yaml.SafeDumper)


def date_uscita(dal, quante, occupate):
    giorno, fatte = dal, []
    while len(fatte) < quante:
        if giorno.weekday() in GIORNI_USCITA and giorno.isoformat() not in occupate:
            fatte.append(giorno)
        giorno += dt.timedelta(days=1)
    return fatte


def voce_reel(r, giorno):
    da_controllare = bool(r.get("controllo"))
    return {
        "id": f"{giorno.isoformat()}-a",
        "data": giorno.isoformat(),
        "ora": ORA,
        "canali": ["instagram", "facebook"],
        "formato": "reel",
        "pilastro": r["pilastro"],
        "obiettivo": "Far conoscere Elisa e portare richieste di valutazione",
        "idea": f"Reel {r['n'].upper()} · {r['titolo']}. {r['idea']}",
        "media": {
            "lavorazione": "nessuna",
            "sorgente": [r["file"]],
            "pronto": [CARTELLA_VIDEO + "\\" + r["file"]],
        },
        "caption": Blocco(r["caption"] + "\n"),
        "hashtag": list(r["hashtag"]),
        "primo_commento": "",
        "alt_text": "",
        "stato": "da_rivedere" if da_controllare else "pronto",
        "revisione": {"esito": "" if da_controllare else "ok", "note": r.get("controllo") or r.get("nota", "")},
        "note_edoardo": "",
    }


def voce_grafica(g):
    return {
        "id": f"{g['data']}-g",
        "data": g["data"],
        "ora": ORA,
        "canali": ["instagram", "facebook"],
        "formato": "foto",
        "pilastro": "Lo studio",
        "obiettivo": "Informare i pazienti",
        "idea": f"Grafica · {g['titolo']}. {g['idea']}",
        "media": {"lavorazione": "grafica", "sorgente": [], "template": "", "testi_grafica": [], "pronto": []},
        "caption": Blocco(g["caption"] + "\n"),
        "hashtag": list(H_BASE),
        "primo_commento": "",
        "alt_text": "",
        "stato": "bozza",
        "revisione": {"esito": "", "note": "Grafica non ancora fatta: mancano kit grafico di Elisa e date."},
        "note_edoardo": "",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--primo", default="11", help="primo reel ancora da pubblicare: 1…17 oppure vf (default 11)")
    ap.add_argument("--reel", default="", help="elenco preciso dei reel da programmare, nell'ordine di uscita: es. 10,12,13,vf (vince su --primo)")
    ap.add_argument("--dal", default="2026-12-03", help="primo giorno utile, AAAA-MM-GG (default 2026-12-03)")
    ap.add_argument("--primo-il", default="", help="giorno di uscita del primo reel, anche fuori dal lunedì/giovedì (AAAA-MM-GG)")
    ap.add_argument("--approvati", default="", help="segna i reel come approvati: scrivere qui l'ok di Edoardo (data e parole)")
    ap.add_argument("--senza-grafiche", action="store_true", help="non mettere le grafiche di chiusura, Natale e buon anno")
    ap.add_argument("--prova", action="store_true", help="mostra le date senza scrivere i file")
    ap.add_argument("--forza", action="store_true", help="sovrascrive anche piani con post approvati o programmati")
    a = ap.parse_args()

    numeri = [r["n"] for r in REEL]
    if a.reel:
        scelti = [x.strip().lower() for x in a.reel.split(",") if x.strip()]
        sbagliati = [x for x in scelti if x not in numeri]
        if sbagliati:
            sys.exit(f"Reel non trovati: {', '.join(sbagliati)}. Valori: {', '.join(numeri)}")
        da_fare = [REEL[numeri.index(x)] for x in scelti]
    else:
        if a.primo.lower() not in numeri:
            sys.exit(f"Reel '{a.primo}' non trovato. Valori: {', '.join(numeri)}")
        da_fare = REEL[numeri.index(a.primo.lower()):]
    dal = dt.date.fromisoformat(a.dal)

    grafiche = [] if a.senza_grafiche else [g for g in GRAFICHE if dt.date.fromisoformat(g["data"]) >= dal]
    occupate = {g["data"] for g in grafiche}
    if a.primo_il:
        # il primo reel esce in un giorno scelto (anche fuori dal lunedì/giovedì), gli altri seguono il ritmo
        primo_giorno = dt.date.fromisoformat(a.primo_il)
        giorni = [primo_giorno] + date_uscita(max(dal, primo_giorno + dt.timedelta(days=1)), len(da_fare) - 1, occupate)
    else:
        giorni = date_uscita(dal, len(da_fare), occupate)
    voci = [voce_reel(r, g) for r, g in zip(da_fare, giorni)]
    if a.approvati:
        for v in voci:
            v["stato"] = "approvato"
            v["revisione"]["esito"] = "ok"
            v["note_edoardo"] = a.approvati
    voci += [voce_grafica(g) for g in grafiche]
    voci.sort(key=lambda v: v["data"])

    for v in voci:
        print(f"  {v['data']}  {v['ora']}  {v['stato']:<12} {v['idea'][:70]}")
    if a.prova:
        print("Prova: nessun file scritto.")
        return

    per_mese = {}
    for v in voci:
        per_mese.setdefault(v["data"][:7], []).append(v)
    for mese, post in per_mese.items():
        file = QUI / "piani" / f"{mese}.yaml"
        if file.exists() and not a.forza:
            vecchio = yaml.safe_load(file.read_text(encoding="utf-8")) or {}
            if any(p.get("stato") in STATI_BLOCCATI for p in vecchio.get("post") or []):
                sys.exit(f"{file.name} ha già post approvati o programmati: non lo tocco (usa --forza se sei sicuro).")
        piano = {
            "cliente": "elisa-conti",
            "mese": mese,
            "stato_piano": "in_revisione",
            "aggiornato": dt.date.today().isoformat(),
            "strategia": {
                "obiettivo_mese": "Far conoscere Elisa a Castelnuovo e in Garfagnana con i reel già girati, uno alla volta, lunedì e giovedì alle 18",
                "pilastri": [
                    {"nome": "Conoscere l'osteopatia", "perche": "Toglie i dubbi di chi non è mai stato dall'osteopata"},
                    {"nome": "Bambini e neonati", "perche": "L'osteopatia pediatrica è la specialità che distingue Elisa in zona"},
                    {"nome": "Lo studio", "perche": "Avvisi e auguri: chiusure, riaperture, ricorrenze"},
                ],
                "ricorrenze": [],
                "note_per_edoardo": "I reel sono già montati e sottotitolati: si caricano così come sono. Pubblicità sanitaria: niente promesse di risultato.",
            },
            "post": post,
        }
        testo = yaml.safe_dump(piano, allow_unicode=True, sort_keys=False, width=1000)
        with open(file, "w", encoding="utf-8", newline="\n") as f:
            f.write(testo)
        print(f"Scritto {file.relative_to(QUI.parent.parent)} ({len(post)} post)")


if __name__ == "__main__":
    main()
