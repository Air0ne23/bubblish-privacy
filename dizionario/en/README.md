# Dizionario inglese di Bubblish — fonti

File di partenza dell'elenco `parole_en.txt`, fissati il 19 dicembre 2026 (impronte in
`SHA256SUMS`). Si rigenera con `python3 tools/make_dizionario_lingua.py en`.

- **Fonte**: SCOWL 2026.02.25 di Kevin Atkinson, dizionari hunspell `en_US-large` e
  `en_GB-large` (https://github.com/kevina/wordlist, release `rel-2026.02.25`). L'elenco
  e' l'**unione** dei due (valgono sia «color» sia «colour»).
- **Licenza**: permissiva. «Copyright 2000-2026 by Kevin Atkinson» con la nota di
  permesso riportata nei due `README_*.txt`, che va ripetuta nei Riconoscimenti del
  gioco. Il file degli affissi deriva da quello di Ispell di Geoff Kuenning (licenza
  BSD). Nessun obbligo di pubblicare il sorgente (lo si conserva comunque qui).
- **Trasformazioni**: affissi espansi con `unmunch`; scartate le forme con la maiuscola
  iniziale (nomi propri, sigle), con apostrofo (possessivi) o trattino; accenti
  traslitterati; solo a-z, da 1 a 11 lettere; ordine per byte UTF-8.
- **Insulti** (razziali, etnici, omofobi): TOLTI dall'elenco (19 dicembre 2026, deciso
  dall'autore), 34 forme, elencate in `tools/make_dizionario_lingua.py` («scarta»).
  Restano le parole che hanno anche un significato comune (chink, cracker, dyke, fag,
  retard, gypsy). Si tolgono solo base e plurale in -s/-ies, piu' le forme scritte a
  mano: una regola piu' larga si era portata via spiced/spices/spicing con «spic», e
  ora un controllo lo impedisce.
- **Parolacce**: le radici col flag `NOSUGGEST` di SCOWL (37 forme) restano valide, ma
  stanno anche in `parole_en_tabu.txt`, da escludere dal SUGGERIMENTO.
