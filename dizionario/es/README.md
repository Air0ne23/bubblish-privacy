# Diccionario español de Bubblish — fonti

File di partenza dell'elenco `parole_es.txt`, fissati il 19 dicembre 2026 (impronte in
`SHA256SUMS`). Si rigenera con `python3 tools/make_dizionario_lingua.py es`.

- **Fonte**: RLA-ES (Santiago Bosio e collaboratori, vedi `README_hunspell_es.txt`),
  come lo distribuisce LibreOffice 24.2.1 (tag `libreoffice-24.2.1.2` di
  https://github.com/LibreOffice/dictionaries, cartella `es/`). L'elenco e'
  l'**unione** di quattro varianti: `es_ES` (vosotros), `es_MX`, `es_AR` (voseo),
  `es_CO`. Tutte le 22 varianti aggiungerebbero l'1,1% di parole rare (misurato).
- **Licenza**: tripla a scelta — GNU GPL 3 o successive, GNU LGPL 3 o successive, MPL 1.1
  o successive (`LICENSE.md` e i tre testi qui). `parole_es.txt` e' una VERSIONE
  MODIFICATA: vale lo schema gia' in uso per l'italiano (sorgente pubblico con lo
  script, avviso di modifica datato accanto all'elenco, autori e licenza nei
  Riconoscimenti). **Scelta: GNU GPL 3 o successiva** (19 dicembre 2026), come
  l'italiano; avviso in `assets/data/parole_es_LEGGIMI.txt`.
- **Trasformazioni**: affissi espansi con `unmunch`; scartate le forme con la maiuscola
  iniziale; accenti traslitterati (á→a, ü→u) TRANNE la ñ, che e' una lettera; solo
  a-z più ñ, da 1 a 11 lettere; ordine per byte UTF-8. RLA-ES non marca parolacce.
- **Sacchetto senza W** (19 dicembre 2026, deciso dall'autore): solo 48 parole su
  531 mila la contengono (prestiti), e misurata e' dieci volte meno usabile della Q.
  Le parole con la W restano valide (si compongono con la jolly), ma la W non esce
  dalle bolle: `calcola_lettere.py --alfabeto abcdefghijklmnñopqrstuvxyz`.
- **Le 20 A su 118 NON sono un difetto** (misurato il 19 dicembre 2026). Sembravano un
  effetto delle forme verbali in -ar, ma (1) contando ogni famiglia di parole una volta
  sola (radice) la A scende appena, dal 17,2 al 15,8%: e' lo spagnolo del dizionario,
  non il conteggio; (2) togliendo A a favore di O/E/I i campi PEGGIORANO: 26,0 parole
  componibili per campo di 6 lettere con 20 A, 25,9 con 18, 25,5 con 16, 25,2 con 14.
  Le vocali in tutto sono il 45% delle tessere, contro il 48% dell'italiano del gioco.
