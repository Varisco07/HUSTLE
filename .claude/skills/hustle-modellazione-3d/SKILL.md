---
name: hustle-modellazione-3d
description: Modellare oggetti 3D professionali per HUSTLE: forme, topologia, smussi, UV, misure, LOD e collisioni. Usare quando si crea o si corregge un oggetto, un mobile, un veicolo o un edificio.
---
# Modellazione 3D

## Prima
Leggere `ART_DIRECTION.md`, `ASSET_REGISTRY.md`, `Tools/Blender/PROMPT_OGGETTI.md`. Cercare un modello riusabile. Scrivere le misure reali in metri prima di toccare la geometria.

## Ordine di lavoro
1. Blocco: poche scatole con le misure giuste, viste di fronte, lato e tre quarti.
2. Silhouette: deve riconoscersi da 10 metri.
3. Pezzi funzionali: cerniere, piedini, staffe. Ogni pezzo tocca qualcosa: niente parti sospese.
4. Smussi da 5 a 20 mm sugli spigoli vicini alla camera.
5. UV in metri, così la grana resta uguale su tutti gli oggetti.

## Topologia
- Pezzi chiusi, normali fuori, niente facce doppie o complanari: sfarfallano.
- Triangoli solo dove cambiano la sagoma. Un dettaglio sotto i 5 mm va nella texture.
- Due superfici affiancate: almeno 5 mm di distacco, oppure fonderle.
- Un contenitore aperto deve avere l'interno modellato e un fondo visibile.

## Budget indicativi (scelta di progetto, non limiti di Unity)
| Tipo | Triangoli |
|---|---|
| Oggetto piccolo | 200-1.500 |
| Macchina o mobile importante | 2.000-8.000 |
| Edificio | fino a 35.000, con versione `_far` |

## Prima di promuovere
- [ ] Ingombro uguale alle misure dichiarate (`ispeziona_fbx.py` nella skill `hustle-blender-unity-pipeline`).
- [ ] Anteprima da davanti, dietro, sopra e all'altezza degli occhi (1,6 m).
- [ ] Accanto a una persona di 1,8 m.
- [ ] Collisione presente e non più larga del modello di oltre 5 cm.
- [ ] Stato aggiornato in `ASSET_REGISTRY.md`.

## Errori già visti
- Coloratrice: tramoggia rovesciata, interno invisibile; rulli e serbatoi senza sostegni.
- Lavanderia e palestra: finestre di lato sotto il marciapiede in salita. Confrontare sempre il davanzale con la quota del terreno; usare `blind=` in `shell()`.
