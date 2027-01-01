---
name: hustle-unity-hub-cli
description: Gestire versioni e moduli di Unity da terminale: Hub CLI vecchio e nuovo Unity CLI. Usare per installare o elencare editor, aggiungere moduli o sistemare Unity Hub.
---
# Unity Hub CLI e Unity CLI

## Quale usare
- **Hub CLI** (`"Unity Hub.exe" -- --headless ...`): deprecato dal 3.18, tolto dal 4.0. Con Hub 4 stampa il comando nuovo ed esce con errore.
- **Unity CLI** (`unity`): il sostituto ufficiale, ancora sperimentale. Su Windows: `winget install Unity.CLI`.

Installare CLI, editor o moduli è un download: **chiedere prima il permesso**, dicendo cosa e quanto pesa.

| Scopo | Hub 3 (dopo `-- --headless`) | Unity CLI |
|---|---|---|
| Editor installati | `editors -i` | `unity editors -i` |
| Installare | `install --version V` | `unity install V` |
| Moduli | `install-modules --version V -m id` | `unity install-modules --editor-version V -m id` |
| Elenco moduli | | `unity install-modules --editor-version V -l` |
| Aggiungere un editor già presente | | `unity editors add <percorso>` |
| Diagnosi | | `unity doctor` |
| Aprire un progetto | | `unity open <cartella>` |

Codici di uscita con `--wait`: 6 compilazione o build fallita, 8 test falliti, 12 Editor chiuso, 14 tempo scaduto. `unity open --wait` non funziona su Windows.

Comandare un Editor aperto (`unity command`, `unity status`, `unity mcp`) richiede il pacchetto Unity Pipeline nel progetto.

## Su questo PC
- Unity Hub viene dal Microsoft Store: il suo eseguibile non è nel percorso classico.
- La versione giusta è scritta in `ProjectSettings/ProjectVersion.txt` (6000.6.12f1). Non aprire il progetto con un'altra.
- Per test e build non serve l'Hub: usare `Unity.exe` (skill `hustle-unity-editor-automation`).

Fonti: [Hub CLI](https://docs.unity.com/en-us/hub/hub-cli), [Unity CLI](https://docs.unity.com/en-us/unity-cli/use-unity-cli), [comandi](https://docs.unity.com/en-us/unity-cli/reference/editor-project-commands).
