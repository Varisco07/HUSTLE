# HUSTLE — Start with nothing. Own everything.
Aprire la cartella in Unity 6000.7.1f1, aprire Assets/Scenes/Prototype_Street.unity e premere Play. Per il player Windows avviare Builds/v0.3/HUSTLE v0.3.exe mantenendo accanto i file della build.

La base 0.2 è nel commit b78fb0f. La modalità iniziale della v0.3 è un allenamento a saldo separato. T lo salta e permette di ripeterlo dal vicolo. Dopo il risultato premi E per passare alla partita reale. La difficoltà si imposta nel campo Profile del componente Street. Il default è Principiante.

## Comandi
WASD, mouse, Shift corsa, Ctrl abbassati, Spazio salto. Esc apre la pausa a schermo intero con impostazioni locali e comandi. Avvicinati frontalmente al banco e premi E. Attendi Milo e conferma con E. Il banco e Milo impegnano ciascuno la puntata. Esc durante una mano aperta concede il piatto a Milo.

Segui il dado. Tieni premuto il sinistro su un bicchiere e rilascia sopra un altro. Il destro durante il trascinamento solleva il guscio. Dopo almeno uno scambio, Spazio chiude. Q avvia un impulso facoltativo una volta per mano. Q di nuovo annulla senza consumare l’impulso. Premi F fra il 22% e il 100% della barra quando è verde. Il successo sposta il dado virtuale di un'identità. Un errore concede la mano. E dopo il risultato lascia il tavolo. Attendi che Milo si allontani per ripetere. A fondi esauriti riavvia la sessione.

## Verifica
A Editor chiuso, da PowerShell dove l'esecuzione di script locali è consentita, usare .\Tools\verify_project.ps1 e aggiungere -Build per il player. -ArtOnly limita il lavoro a Blender. Log, report e XML in Logs. La politica Restricted può impedire il lancio diretto. In alternativa usare Test Runner in Unity, prima EditMode poi PlayMode, quindi Build Profiles per Windows. Per la verifica grafica usare "HUSTLE v0.3.exe" -hustleQA -screen-fullscreen 0 -screen-width 1920 -screen-height 1080 con logFile indirizzato a Logs/player03.log tramite l’opzione -logFile. Il player si chiude da solo.
HUSTLE/Generate Street ricostruisce la scena e i prefab dal catalogo FBX e sovrascrive le modifiche manuali. Usarlo solo per ricostruzioni intenzionali e poi eseguire HUSTLE/Apply 0.2 details e HUSTLE/District 0.3. Le acquisizioni automatiche sono in Logs/v03/<larghezza>.
