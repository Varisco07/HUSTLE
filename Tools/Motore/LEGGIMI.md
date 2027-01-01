# Motore di prova
Un finto UnityEngine, quanto basta a eseguire tutto Assets/Scripts con .NET senza Editor ne' licenza: niente grafica, suoni o collisioni vere. Serve a trovare errori di esecuzione.
- motore.sh compila, gioca.sh avvia: `solo`, `host`, `ospite`, `collaudo`, `foto`, `scene`, poi seme, secondi di gioco e limite in secondi.
- Motore.cs contiene i bot che premono tutto a caso; B_motore.cs segnala eccezioni, oggetti distrutti usati ancora, posizioni NaN, gruppi GUI non chiusi.
- scena.py disegna con bpy una .scena scritta da Motore: stessi modelli e posizioni del gioco.
I percorsi negli script puntano alla cartella di lavoro di chi li ha scritti: vanno adattati. Fuori da Assets, quindi Unity non li compila.
