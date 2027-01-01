---
name: hustle-character-design
description: Disegnare e correggere personaggi di HUSTLE: proporzioni, anatomia semplificata, volti, abiti, silhouette e varietà della folla. Usare per omini, personaggi della storia e divise.
---
# Character Design e anatomia

## Canone del gioco
- Altezza circa 1,8 m, testa grande rispetto al reale, mani e sopracciglia leggibili da lontano.
- L'identità sta in tre cose: sagoma, capelli o cappello, un colore. Se servono più di tre, semplificare.
- Espressione affidata a sopracciglia, palpebre e bocca.

## Anatomia che si nota
- Gomito all'altezza della vita, polso al cavallo, ginocchio a metà gamba.
- Le articolazioni piegano da un lato solo; spalla e anca ruotano, gomito e ginocchio no.
- Peso sopra i piedi: la proiezione del bacino cade fra le due suole.
- Collo inclinato in avanti e spalle mai perfettamente orizzontali rendono viva la posa.

## In HUSTLE
- L'aspetto è una struttura `Look` (`Assets/Scripts/Look.cs`): `Look.Any` per i passanti, `Look.Role` per i ruoli, `Look.Clerk` per i negozi. Stesso seme, stessa persona su ogni computer.
- Le parti stanno nei modelli importati e si assemblano in `Puppet.Build`; `Outfit.Kit` elenca i pezzi.
- `Look.Pack/Unpack` viaggia in rete: un campo nuovo va aggiunto a entrambi e provato col test `EveryLookHasItsPieces`.
- Non cambiare la faccia del giocatore fra una partita e l'altra (`ThePlayerAlwaysKeepsTheSameFace`).
- Facciate e personaggi mantengono lo stile attuale: le regole "oggetti moderni" non valgono per loro.

## Verifica
Foto di fronte, tre quarti e profilo; poi a 3, 8 e 20 metri. Cappelli che non bucano i capelli, abiti che non bucano il corpo nelle pose seduto, a braccia conserte e mentre cammina.
