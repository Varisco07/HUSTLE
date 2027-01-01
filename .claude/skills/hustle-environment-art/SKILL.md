---
name: hustle-environment-art
description: Comporre e correggere ambienti di HUSTLE: strade, interni, sale, vetrine, arredi, lampioni, vegetazione. Usare quando si sistemano spazi, si riempie una stanza o qualcosa si compenetra.
---
# Environment Art

## Composizione
- Un punto focale per vista, in luce; il resto lo sostiene.
- Tre scale: grandi masse, arredi, piccoli segni di vita.
- Ripetizioni rotte con rotazione, altezza e posti vuoti, mai con casualità pura.

## Misure di gioco
| Cosa | Minimo |
|---|---|
| Passaggio a piedi | 1,0 m; 1,4 m dove ci si incrocia |
| Spazio davanti a un oggetto da usare | 0,9 m |
| Distanza fra due persone in piedi | 0,58 m |
| Porta | 0,95 x 2,1 m |

Un croupier sta **dietro** il tavolo: misurare il bordo vero del modello, non il centro.

## In HUSTLE
- La pianta nasce da `Tools/Blender/Generators/city/plan.py` e diventa `Assets/Resources/City/Layout.json`: `items` (modelli), `solids` (collisioni), `acts` (tasto E), `mounts` (arredi comprabili), `rears` (retro), `nodes`/`links` (passanti).
- Ogni `item` su cui si può camminare vuole il suo `solid`. Per le auto usare `Local.car`, che li crea insieme.
- Se si corregge `Layout.json` a mano, riportare la stessa modifica in `plan.py`.
- Terreno in pendenza: la quota si legge da `City.Ground(x,z)`, mai fissa.
- Controlli pronti: `check.py`, `overlap.py`, `floating.py`, `seethrough.py`, `incroci.py`, `ingombri.py`.

## Verifica
1. Foto prima e dopo dalla stessa posizione.
2. Camminare negli spazi nuovi: nessun punto dove si resta incastrati, nessun oggetto attraversabile.
3. Guardare anche di lato e da dietro: i difetti stanno lì.
