---
name: hustle-unity-editor-automation
description: Automatizzare Unity per HUSTLE da riga di comando: test, build, metodi editor, importazioni e cache guasta. Usare per compilare, lanciare test, fare la build o quando Unity in batch fallisce.
---
# Unity Editor Automation

Editor su questo PC: `C:\Program Files\Unity\Hub\Editor\6000.6.12f1\Editor\Unity.exe`

```bash
U="/c/Program Files/Unity/Hub/Editor/6000.6.12f1/Editor/Unity.exe"
"$U" -batchmode -projectPath "$PWD" -runTests -testPlatform EditMode -testResults Logs/EditMode.xml -logFile Logs/EditMode.log
"$U" -batchmode -projectPath "$PWD" -runTests -testPlatform PlayMode -testResults Logs/PlayMode.xml -logFile Logs/PlayMode.log
"$U" -batchmode -quit -projectPath "$PWD" -executeMethod StreetMaker.Build -logFile Logs/Windows.log
```

## Regole
- **Mai `-quit` con `-runTests`**: esce prima della fine dei test.
- Un solo Unity per progetto: chiudere l'Editor, lanciare le fasi in fila.
- Questo PC ha 16 GB: due Unity insieme, anche su progetti diversi, esauriscono la memoria.
- Cancellare l'XML prima dei test: uno vecchio sembra un successo.
- `-executeMethod` vuole un metodo statico in una cartella `Editor`. Un'eccezione fa uscire con 1.
- In batch l'aggiornamento automatico delle API è spento: aggiungere `-accept-apiupdate` solo se voluto.
- `-nographics` non va bene per foto e test visivi.
- `Tools/verify_project.ps1` fa tutto il giro; qui serve `-Unity "<percorso>"`.
- Un `AssetPostprocessor` deve filtrare per cartella, come `VociImport.cs`.
- Tante importazioni insieme: `AssetDatabase.StartAssetEditing()` e `StopAssetEditing()` dentro `try/finally`.

## Cache guasta
Sintomo: `Failed to load 'VirtualArtifacts/Primary/...'. File may be corrupted`. Fa fallire i test PlayMode anche se il gioco è sano.
1. Copiare `Assets`, `Packages`, `ProjectSettings` in una cartella temporanea fuori da OneDrive e rifare lì i test, con cache nuova.
2. Se lì passano, il codice è sano e va rigenerata `Library` del progetto, a Unity chiuso e dopo averlo detto all'autore.

`Library` sta dentro OneDrive, che può bloccarne i file: è meglio escluderla dalla sincronizzazione.

Fonti: [argomenti dell'Editor](https://docs.unity.com/en-us/engine/6000.6/manual/unity-editor/command-line-arguments/editor), [Test Framework](https://docs.unity3d.com/Packages/com.unity.test-framework@1.4/manual/reference-command-line.html).
