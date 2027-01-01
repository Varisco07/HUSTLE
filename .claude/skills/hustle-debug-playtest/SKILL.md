---
name: hustle-debug-playtest
description: Trovare bug e provare HUSTLE in automatico: log, test, collaudo con foto, misura di compenetrazioni e confronto prima/dopo. Usare per ogni bug e prima di dichiarare finito un lavoro.
---
# Debugging e playtesting

## Metodo
1. Riprodurre il difetto e fotografarlo.
2. Trovare la causa nel codice o nei dati, non il sintomo.
3. Scrivere un test o una misura che **fallisce**.
4. Correggere. Il test passa.
5. Cercare lo stesso errore negli altri posti simili.
6. Foto dallo stesso punto, confronto prima e dopo.

Non scrivere "fatto" per qualcosa che non è stato provato: dire cosa manca.

## Strumenti
| Cosa | Come |
|---|---|
| Regole | `Assets/Tests/Edit` (EditMode) |
| Scena e movimento | `Assets/Tests/Play` (PlayMode) |
| Giro completo con foto | `"Builds/v0.4/HUSTLE v0.4.exe" -hustleQA -screen-fullscreen 0 -screen-width 1600 -screen-height 900` |
| Solo persone, guardie, magazzino, auto | aggiungere `-hustleGente` |
| Prove a mano | `-hustleSviluppatore`: F1 pannello, F2 volo, F3 segnaposto, F5 foto |
| Lingue | `python Tools/Lingue/controlla.py` |

Foto e `rapporto.txt` finiscono in `Logs/collaudo`. Il collaudo cancella le foto precedenti: copiarle prima se servono per il confronto.

## Leggere i risultati
- Controllare **dentro** l'XML, non solo il codice di uscita.
- `ERRORI: 0` nel rapporto e nessuna eccezione nel log del giocatore.
- **Guardare le foto**: un rapporto pulito non vede una ruota mancante.

## Casi utili
- Persone una nell'altra: `Gauge` in `CollaudoGente.cs` conta i fotogrammi sotto 0,34 m.
- Chi non arriva al posto: provare la griglia di `Floor.Way1` su tutti i locali.
- Errore solo nei test e mai nel gioco: sospettare la cache (`hustle-unity-editor-automation`).
- Partite: provare sempre un salvataggio vecchio.

## Trappole già incontrate
- "Failed to load VirtualArtifacts": è la cache in `Library`, non il codice. Ripetere i test in una copia pulita di Assets, Packages e ProjectSettings prima di cercare un errore.
- Un test PlayMode lungo si ferma alla prima riga sbagliata: dopo ogni correzione rilanciarlo da solo con `-testFilter StreetTest.CityWorks`, poi la serie intera.
- Prima di dare la colpa alle modifiche nuove, eseguire lo stesso test sul codice di `HEAD` nella copia.
- I test usano `Street.Fixed=true` per avere il banco fisso nel vicolo: è statico, va rimesso a false.
