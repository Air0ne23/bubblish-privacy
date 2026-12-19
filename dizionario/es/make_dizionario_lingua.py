#!/usr/bin/env python3
"""Genera l'elenco delle parole giocabili di una LINGUA NUOVA (en, es).

E' il gemello di tools/make_dictionary.sh (l'italiano), con le differenze che
le due lingue chiedono. Stessa idea: i file di partenza sono FISSATI nel
repository (docs/dizionario_<lingua>/, con SHA256SUMS), si espandono gli affissi
con unmunch di hunspell, si filtra e si ordina; un comando rifa' l'elenco byte
per byte.

FONTI (scaricate e fissate il 19 dicembre 2026):
  en: SCOWL 2026.02.25 di Kevin Atkinson, dizionari hunspell en_US-large e
      en_GB-large (github.com/kevina/wordlist, release rel-2026.02.25). UNIONE
      dei due: in un gioco di parole «color» e «colour» devono valere tutte e
      due. Licenza PERMISSIVA (basta riportare la nota di copyright, vedi i
      README), il file degli affissi deriva da Ispell (licenza BSD). Niente
      sorgente da pubblicare, ma la nota va nei Riconoscimenti.
      «large» = SCOWL 70: piu' parole rare valide, che in un gioco di parole
      sono un pregio (chi le trova va premiato, non respinto).
  es: RLA-ES di Santiago Bosio e collaboratori, come lo distribuisce LibreOffice
      24.2.1 (tag libreoffice-24.2.1.2 di LibreOffice/dictionaries). UNIONE di
      quattro varianti: es_ES (il vosotros), es_MX, es_AR (il voseo), es_CO.
      Tutte e 22 le varianti aggiungerebbero l'1,1% di parole rare (misurato).
      TRIPLA LICENZA a scelta (GPL 3+, LGPL 3+, MPL 1.1+): l'elenco e' una
      versione modificata, quindi vale lo schema gia' in uso per l'italiano
      (sorgente pubblico, avviso di modifica, Riconoscimenti).

REGOLE, ognuna con la sua ragione di gioco:
  - si scartano le parole con la MAIUSCOLA iniziale nella fonte: nomi propri e
    sigle (in inglese hunspell ne contiene decine di migliaia; l'italiano invece
    abbassava tutto, perche' it_IT quasi non ne ha);
  - gli accenti si TRASLITTERANO (á->a, ü->u): il sacchetto non ha lettere
    accentate, come per l'italiano. In spagnolo la Ñ NO: e' una lettera
    dell'alfabeto, non un accento, e «año» e «ano» sono due parole diverse;
  - solo [a-z] (+ ñ in spagnolo): apostrofi e trattini non sono componibili
    (via quindi anche i possessivi inglesi «cat's»);
  - lunghezza massima MAXLEN, la stessa dell'italiano (11);
  - ordine per BYTE dell'UTF-8 (= ordine dei code point, che e' quello con cui
    confronta le String di Godot): la bisezione di G.check_word lo pretende.

INSULTI (solo en): l'elenco "scarta" di LINGUE li toglie del tutto, vedi li'.

PAROLE TABU' (solo en): SCOWL marca le parolacce col flag NOSUGGEST («!»).
Restano nell'elenco (sono parole vere: rifiutarle sembrerebbe un difetto), ma
le loro forme si scrivono a parte in parole_en_tabu.txt, perche' l'aiuto
SUGGERIMENTO non le proponga mai. Lo spagnolo non marca niente.

Uso:
  python3 tools/make_dizionario_lingua.py en      # -> build/dizionari/parole_en.txt
  python3 tools/make_dizionario_lingua.py es
  OUT=assets/data python3 tools/make_dizionario_lingua.py es
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
MAXLEN = 11
LINGUE = {
    "en": {"fonti": ["en_US-large", "en_GB-large"], "extra": "",
           "minimo": 100000,      # SCOWL 70 filtrato: ~110k (meno flessione dell italiano)
           "prova": ["house", "running", "colour", "color", "smartphone", "email", "quickly"],
           # parole vicine agli insulti che devono restare (il controllo e' nato
           # dopo che "spic" si era portato via spiced/spices/spicing)
           "prova_dopo_scarta": ["spice", "spiced", "spices", "spicing", "chink", "cracker",
                                 "retard", "gypsy", "dyke", "fag", "coonskin"],
           # Insulti (razziali, etnici, omofobi): parole che sono SOLO un insulto si
           # tolgono dall'elenco, cosi' non valgono punti e nessuno le vede premiate
           # nell'epilogo o nella cartolina condivisa (19 dicembre 2026, deciso
           # dall'autore). RESTANO quelle con un significato comune: chink
           # (fessura), cracker, dyke (argine), fag (sigaretta, GB), retard
           # (rallentare), gypsy. Si tolgono anche plurali e varianti: il controllo
           # sotto pretende che nessuna sia rimasta.
           "scarta": ["coon", "dago", "faggot", "gook", "gyp", "honky", "kike", "kraut",
                      "negro", "nigga", "niggaz", "nigger", "niggerhead", "spic", "spick",
                      "tranny", "wetback", "wop", "gypped", "gypping", "dagoes"]},
    "es": {"fonti": ["es_ES", "es_MX", "es_AR", "es_CO"], "extra": "ñ",
           "minimo": 400000,
           "prova": ["casa", "año", "ano", "comer", "corazon", "vosotros", "comiste", "cantas"]},
}


def unmunch():
    u = shutil.which("unmunch")
    if u:
        return u, None
    tmp = tempfile.mkdtemp()
    print("== scarico hunspell-tools (unmunch) ==")
    subprocess.run("apt-get download hunspell-tools >/dev/null && dpkg-deb -x hunspell-tools_*.deb t",
                   shell=True, cwd=tmp, check=True)
    return os.path.join(tmp, "t/usr/bin/unmunch"), tmp


def normalizza(w, extra):
    if not w or not w[0].islower():
        return None
    w = w.lower()
    for c in extra:                       # le lettere vere da proteggere (ñ)
        w = w.replace(c, "\x00" + str(extra.index(c)))
    w = "".join(c for c in unicodedata.normalize("NFD", w) if not unicodedata.combining(c))
    for i, c in enumerate(extra):
        w = w.replace("\x00" + str(i), c)
    if len(w) > MAXLEN or not all("a" <= c <= "z" or c in extra for c in w):
        return None
    return w


def espandi(u, dic, aff):
    r = subprocess.run([u, str(dic), str(aff)], capture_output=True)
    return r.stdout.decode("utf-8", "replace").splitlines()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in LINGUE:
        sys.exit("uso: make_dizionario_lingua.py en|es")
    ling = sys.argv[1]
    cfg = LINGUE[ling]
    # FONTE: la cartella coi file di partenza. Di norma quella del repository; il
    # pacchetto pubblicato (tools/pacchetto_dizionario.sh) la punta alla propria,
    # per provare che rigenera l'elenco identico.
    fonte = Path(os.environ.get("FONTE", RADICE / f"docs/dizionario_{ling}"))
    out_dir = Path(os.environ.get("OUT", RADICE / "build/dizionari"))
    out_dir.mkdir(parents=True, exist_ok=True)

    print("== controllo i file di partenza (SHA256SUMS) ==")
    for riga in (fonte / "SHA256SUMS").read_text().splitlines():
        h, nome = riga.split(None, 1)
        if nome.startswith("parole_"):
            continue
        if hashlib.sha256((fonte / nome).read_bytes()).hexdigest() != h:
            sys.exit(f"RIFIUTO: {nome} non corrisponde a SHA256SUMS")

    u, tmp = unmunch()
    parole, tabu = set(), set()
    for base in cfg["fonti"]:
        dic, aff = fonte / f"{base}.dic", fonte / f"{base}.aff"
        forme = espandi(u, dic, aff)
        tenute = {x for x in (normalizza(f.strip(), cfg["extra"]) for f in forme) if x}
        print(f"   {base}: {len(forme)} forme, {len(tenute)} giocabili")
        parole |= tenute
        # parolacce: le radici col flag NOSUGGEST, espanse da sole
        flag = next((l.split()[1] for l in aff.read_text(encoding="utf-8").splitlines()
                     if l.startswith("NOSUGGEST ")), None)
        if flag:
            righe = dic.read_text(encoding="utf-8").splitlines()[1:]
            sporche = [r for r in righe if "/" in r and flag in r.split("/", 1)[1]]
            with tempfile.NamedTemporaryFile("w", suffix=".dic", delete=False, encoding="utf-8") as t:
                t.write(f"{len(sporche)}\n" + "\n".join(sporche) + "\n")
            tabu |= {x for x in (normalizza(f.strip(), cfg["extra"]) for f in espandi(u, t.name, aff)) if x}
            os.unlink(t.name)
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)

    scarta = set()
    for w in cfg.get("scarta", []):
        # SOLO il plurale in -s/-ies: con -es/-ed/-ing "spic" prendeva spices/spiced/spicing
        # (le forme di "spice"). Le altre forme si scrivono a mano nell'elenco.
        scarta |= {f for f in (w, w + "s",
                               w[:-1] + "ies" if w.endswith("y") else None) if f}
    tolte = sorted(parole & scarta)
    parole -= scarta
    if tolte:
        print(f"   insulti tolti: {len(tolte)} forme ({' '.join(tolte)})")
    ordinate = sorted(parole, key=lambda w: w.encode("utf-8"))
    # Controlli prima di scrivere: un elenco rotto non da' errori, smette solo di
    # riconoscere le parole.
    if len(ordinate) < cfg["minimo"]:
        sys.exit(f"RIFIUTO: solo {len(ordinate)} parole (attese almeno {cfg['minimo']})")
    rimasti = [w for w in cfg.get("scarta", []) if w in parole]
    for w in cfg.get("prova_dopo_scarta", []):
        if w not in parole:
            sys.exit(f"RIFIUTO: tolta per sbaglio '{w}'")
    if rimasti:
        sys.exit(f"RIFIUTO: insulti ancora presenti: {rimasti}")
    for w in cfg["prova"]:
        if w not in parole:
            sys.exit(f"RIFIUTO: manca '{w}'")
    out = out_dir / f"parole_{ling}.txt"
    out.write_bytes(("\n".join(ordinate) + "\n").encode("utf-8"))
    print(f"== fatto: {len(ordinate)} parole, {out.stat().st_size / 1e6:.1f} MB -> {out}")
    if tabu:
        t_out = out_dir / f"parole_{ling}_tabu.txt"
        t_ord = sorted(tabu & parole, key=lambda w: w.encode("utf-8"))
        t_out.write_bytes(("\n".join(t_ord) + "\n").encode("utf-8"))
        print(f"   tabu': {len(t_ord)} forme -> {t_out}")
    print(f"   sha256 {hashlib.sha256(out.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
