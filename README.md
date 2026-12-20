# Iveco MyWay 12 m per openOMSI

Autobus interurbano italiano dei primi anni 2000, costruito da zero per [openOMSI](https://github.com/openOMSI-org/openOMSI), che usa i dati di OMSI 2.
Modello, texture, script e suoni sono **generati da programmi Python**: nessun file è preso da altri bus.

![MyWay con la livrea ARST](immagini/arst.jpg)

*An Iveco MyWay 12 m intercity bus for openOMSI (OMSI 2 content), generated entirely from Python code. Ready-to-use bus in [Releases](../../releases); the documentation is in Italian.*

## Cosa c'è

- **Due versioni**: cambio sequenziale ZF a 8 marce (AVS) e automatico ZF a 5 marce, entrambe da 345 CV.
- **12 livree**: ARST Sardegna, SAB Bergamo, GTT Torino, ATV Verona, FER Emilia-Romagna, AMI Pesaro Adriabus, AIR Avellino, Fratarcangeli Cocco, AVM Forlì, Arriva Italia, azzurro extraurbano e una di fantasia.
- **69 comandi azionabili con il mouse**: plancia, leve, chiave, computer di bordo, finestrino, botole, obliteratrice, bagagliai, aperture di emergenza.
- **Interni completi**: 53 posti, cappelliere, luci notturne, indicatore di fermata, specchi funzionanti.
- **Targhe italiane**, numeri aziendali, display di linea.
- **Suoni sintetici**, ricostruiti dalle misure di registrazioni di mezzi veri.
- **Pioggia sui vetri** con tergicristalli che puliscono la zona spazzata, lavavetri, un po' di sporco su coda e ruote.
- **Fisica misurata nel gioco**: frenata a fondo di 5 m/s² (il minimo di legge), 0-30 km/h in 4,5-6 s a vuoto, raggio di sterzata di 19,6 m fra i marciapiedi; fischio dei freni negli ultimi metri.

| | |
|---|---|
| ![Posto guida](immagini/guida.jpg) | ![Specchio sinistro](immagini/specchio.jpg) |
| ![Salone](immagini/salone.jpg) | ![Coda](immagini/coda.jpg) |

![Le livree](immagini/livree.jpg)

## Installazione

Servono OMSI 2 (originale, per esempio da Steam) e openOMSI.

1. Scarica `Iveco_MyWay.zip` dalla pagina [Releases](../../releases).
2. Estrailo nella cartella di openOMSI: contiene `Vehicles/Iveco_MyWay` e `Fonts`.
3. Avvia openOMSI e scegli **MyWay 12 m** nell'elenco dei bus.

Per partire subito: `Maiusc+U` avvia tutto, `.` toglie il freno di stazionamento, `Maiusc+1` e `Maiusc+2` aprono e chiudono le porte.
Tutti gli altri comandi sono in [Leggimi.txt](sorgenti/Leggimi.txt).

## Limiti

- Provato **solo in openOMSI 0.3.60**, non in OMSI 2 originale.
- Niente vendita di biglietti a bordo, pedana o inginocchiamento.
- Le gocce di pioggia di openOMSI non si vedono nelle immagini di prova automatiche (nemmeno sui bus di serie): vetri e spazzole sono riconosciuti dal gioco, ma l'effetto va guardato guidando.
- Rapporti del cambio a 8 marce, altezza del pavimento, tinte delle livree e misure dei pezzi interni sono stime.
- I marchi delle aziende sono ridisegnati a mano: simili, non identici.

## Generare il bus dai sorgenti

Servono Windows, Git Bash e Python 3 con `numpy`, `scipy` e `pillow`. I caratteri usati sono quelli di Windows.

```bash
cd sorgenti
cp percorsi.esempio.sh percorsi.sh   # poi scrivi dentro le tue cartelle
./build.sh                           # crea il bus in ../out (circa 550 MB)
./deploy.sh                          # lo copia in openOMSI
```

| File | Cosa genera |
|---|---|
| `model.py`, `interno_a.py`, `interno_b.py`, `geo.py` | carrozzeria, interni, meccanica |
| `liv.py`, `loghi.py`, `loghi.json` | livree e marchi |
| `tex.py`, `tex_i.py`, `icone.py`, `com.py` | texture, quadro, caratteri dei display |
| `scr.py`, `comandi.py` | script: motore, cambio, porte, spie, comandi |
| `snd.py`, `suoni.py`, `suoni_misure.json`, `eventi.json` | suoni e relativi volumi |
| `cfg.py` | file di configurazione, telecamere, specchi |
| `strumenti/` | prove automatiche: foto dal gioco, clic su ogni comando, posizione degli specchi |

`suoni_misure.json` ed `eventi.json` contengono solo numeri (livelli, frequenze, durate). Foto, video, dépliant e registrazioni consultati **non** sono nel repository.

## Da dove vengono le misure

- [Scheda GTT Torino, Irisbus 399E.12.35 MyWay](http://www.tplitalia.it/GTT/AutobusInterurb/GTTautobusInt4000-4099.php): 12,00 × 2,55 × 3,09 m, passo 6,15 m, 53 posti.
- Dépliant e schede tecniche Iveco e Irisbus del 1999 e del 2001, raccolti su [tplitalia.it](https://www.tplitalia.it/produttori/Irisbus-IvecoBus.php).
- Frontale, specchi e tetto: misurati con la prospettiva su foto di bus veri.
- Retro: disegno ufficiale e un video di un bus ARST ripreso da dietro. Il pannello antracite sopra il lunotto è documentato solo sui bus ARST.
- Suoni e interni: i video consultati sono elencati in [Leggimi.txt](sorgenti/Leggimi.txt).

## Marchi e diritti

Progetto amatoriale e gratuito, **non collegato né approvato** da Iveco, Irisbus, dalle aziende di trasporto citate, dagli autori di OMSI 2 o di openOMSI. Nomi e marchi appartengono ai rispettivi proprietari e servono solo a riprodurre l'aspetto dei mezzi. Le combinazioni delle targhe sono inventate.

Per ora il repository non ha una licenza: il codice è consultabile, ma i diritti restano all'autore.

Codice scritto con [Claude Code](https://claude.com/claude-code).
