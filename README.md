# HUSTLE 0.35.1
Per provare l'ultima versione su Windows: chiudi Unity e fai doppio clic su PROVA_HUSTLE.bat. Scarica le modifiche, crea Builds/v0.4/HUSTLE v0.4.exe e lo avvia. Richiede Unity 6000.6.12f1 e Git.

Aprire in Unity 6000.6.12f1, scena Assets/Scenes/Prototype_Street.unity, Play. La prima apertura importa circa 110 modelli.

T apre il telefono, M la mappa, 1-7 usano gli oggetti in basso (3 è lo skateboard). Il telefono si riscatta al banco dei pegni. Al banco A e D trattano la puntata, S chiama un altro cliente.

Si parte da $0: raccogli lattine, apri il banco nel vicolo (E), poi la scalata: lavanderia, officina, pizzeria, palestra, club e il Fortuna Palace. WASD, mouse, Shift, Ctrl, Spazio, E interagisce, Esc chiude o mette in pausa. Bicchieri: trascina, Q e F per l'impulso, Spazio termina. Carte: clic su due carte, Q e F per il trucco. Auto: WASD, Spazio frena, E scende. Dormi nella caverna dalle 17.
COLLAUDO.bat fa girare il gioco da solo per circa quattro minuti e scrive foto e rapporto in Logs/collaudo. Con gli amici: B per parlare a chi e' vicino, clic per tirare quello che si ha in mano.
Insieme: uno sceglie Ospita, gli altri scrivono il suo indirizzo locale. Windows può chiedere il permesso per la porta TCP 27815.

Rigenerare la città: `python Tools/Blender/Generators/city04.py` con bpy 5.3.1, poi `python Tools/Blender/Generators/city/check.py`. Non modificare a mano i file in Assets/Resources/City. Le sezioni seguenti descrivono la 0.3; il tutorial con T non esiste più.

# HUSTLE — Start with nothing. Own everything.
Aprire la cartella in Unity 6000.7.1f1, aprire Assets/Scenes/Prototype_Street.unity e premere Play. Per il player Windows avviare Builds/v0.3/HUSTLE v0.3.exe mantenendo accanto i file della build.

La base 0.2 è nel commit b78fb0f. La modalità iniziale della v0.3 è un allenamento a saldo separato. T lo salta e permette di ripeterlo dal vicolo. Dopo il risultato premi E per passare alla partita reale. La difficoltà si imposta nel campo Profile del componente Street. Il default è Principiante.

## Comandi
WASD, mouse, Shift corsa, Ctrl abbassati, Spazio salto. Esc apre la pausa a schermo intero con impostazioni locali e comandi. Avvicinati frontalmente al banco e premi E. Attendi Milo e conferma con E. Il banco e Milo impegnano ciascuno la puntata. Esc durante una mano aperta concede il piatto a Milo.

Segui il dado. Tieni premuto il sinistro su un bicchiere e rilascia sopra un altro. Il destro durante il trascinamento solleva il guscio. Dopo almeno uno scambio, Spazio chiude. Q avvia un impulso facoltativo una volta per mano. Q di nuovo annulla senza consumare l’impulso. Premi F fra il 22% e il 100% della barra quando è verde. Il successo sposta il dado virtuale di un'identità. Un errore concede la mano. E dopo il risultato lascia il tavolo. Attendi che Milo si allontani per ripetere. A fondi esauriti riavvia la sessione.

## Verifica
A Editor chiuso, da PowerShell dove l'esecuzione di script locali è consentita, usare .\Tools\verify_project.ps1 e aggiungere -Build per il player. -ArtOnly limita il lavoro a Blender. Log, report e XML in Logs. La politica Restricted può impedire il lancio diretto. In alternativa usare Test Runner in Unity, prima EditMode poi PlayMode, quindi Build Profiles per Windows. Per la verifica grafica usare "HUSTLE v0.3.exe" -hustleQA -screen-fullscreen 0 -screen-width 1920 -screen-height 1080 con logFile indirizzato a Logs/player03.log tramite l’opzione -logFile. Il player si chiude da solo.
HUSTLE/Generate Street ricostruisce la scena e i prefab dal catalogo FBX e sovrascrive le modifiche manuali. Usarlo solo per ricostruzioni intenzionali e poi eseguire HUSTLE/Apply 0.2 details e HUSTLE/District 0.3. Le acquisizioni automatiche sono in Logs/v03/<larghezza>.

V passa dalla prima alla terza persona.

In compagnia: con Steam aperto scegli Ospita la partita, poi Invita accanto a un amico oppure detta il codice stanza: chi entra lo scrive al posto dell'indirizzo. Finché il gioco non ha un AppID proprio, su Steam risulta come Spacewar. Senza Steam si entra con l'indirizzo, sulla stessa rete.
