# Trailer TikTok
- Tools/Video | troupe.py (personaggi, mani e luci con le formule di Puppet.cs e Hands.cs), trailer.py (nove inquadrature e profilo), montaggio.py (musica, scritte, codifica). Serve il pacchetto bpy 5.3.1.
- Corto "Laundry" | corto.py e corto_montaggio.py, circa 19 secondi in inglese e italiano (--it) con narratore sintetico (frasi in Tools/Video/Voce).
- Video a ritmo | sagome.py (sagome trasparenti) e ritmo.py, "Tap with your HANDS", sei mondi, circa 42 secondi, 126 battiti al minuto.
- Zoom infinito | viaggio.py e viaggio_montaggio.py, sette mondi uno dentro l'altro, circa 21 secondi, l'ultimo riporta al primo.
- Cartoline | cartoline.py e cartoline_montaggio.py, diciotto inquadrature orizzontali al tramonto su fondo nero, circa 15 secondi.
- Versione 0.14 | nuovo.py, diciotto inquadrature nella città aggiornata, dal cartone alla cima dell'insegna. finale.py ha i vestiti e gli oggetti della fase finale. I video precedenti usavano la 0.7.
- Volo di drone | volo.py e volo_montaggio.py, città 0.15, ripresa unica di 19,6 secondi con scia di movimento, muta. `controllo` verifica che la rotta non tocchi niente.
- "In this game..." | gente.py (omini della 0.17, legge le tabelle da Look.cs e Outfit.cs), storia.py (copione e voce), storia_scene.py (25 scene), storia_montaggio.py. Circa 52 secondi, senza musica. Storia di fantasia sul debito con Tano: il finale con il Barone non è nella trama del gioco.
- Flex | flex.py (voci), flex_scene.py e flex_montaggio.py, versione 0.44, 24,5 secondi: le fiches al posto dei soldi, contatore, musica originale. Finito: Marketing/TikTok/HUSTLE_allin_EN.mp4. Corretto troupe.py: i materiali grezzi degli FBX non coprono piu' quelli del gioco, le etichette si vedono anche nelle stanze.
- "Day 1" | Serie in stile diario di sviluppo (0.48, 33 secondi). giorno1_tempi.py (voce Supertonic 3, licenza del modello da citare; tempi a parola), giorno1_editor.py (Blender 4.0 vero ripreso a schermo: il personaggio nasce dal cubo, cursore del naso), giorno1_citta.py (citta' di giorno in EEVEE, mani che seguono i bicchieri), giorno1_montaggio.py (sottotitoli, suoni e musica del gioco). Finito: HUSTLE_day1_EN.mp4, testi nel Post 16. Scene animate coi modelli del gioco, non riprese di una partita.
- "Day 2" | Seconda puntata (0.53, 31 secondi). pelle.py (omino fuso in una pelle sola, mani con dita vere, braccia e gambe con IK), giorno2_citta.py (scene con molle sui movimenti), giorno2_editor.py (Blender ripreso a schermo), giorno2_montaggio.py. Finito: HUSTLE_day2_EN.mp4, testi nel Post 17. Corpi e mani rifatti solo per il video, non ancora nel gioco; scene animate, non riprese di una partita.
- Profilo | profilo.py d: il ragazzino col bicchiere in testa (HUSTLE_profilo_v2.png).
- "My uncle's notes" | zio.py (copione, voce Kokoro fp32 senza vocoder, parole allineate all'audio), zio_scene.py (20 scene sulla 0.19), zio_montaggio.py. Lo zio gelataio si nasconde in tre scene: coppe, molo, chiedi. Il video anticipa la sorpresa di Ottavio.
- "Keep your eyes on the die" | occhio.py, occhio_scena.py, occhio_montaggio.py (0.23, 11 secondi). Il gioco dei bicchieri è onesto; intanto cambiano cappello, felpa, passante, furgone e cielo.
- "In this town... HUSS!" | huss.py, huss_scene.py, huss_montaggio.py (0.23, 44 secondi). Bicchieri e HUSS a tempo, 125 bpm, base musicale originale. Il Barone che perde il casinò è invenzione del video.
- "One job" | amici.py, amici_scene.py, amici_montaggio.py (0.37, 31 secondi). Quattro amici con quattro voci: tavolo, palo, buccia di banana, fuga, cella, torta. gente.py: Omino.cade per le cadute. Scene animate, non riprese di gioco.
- "3 cups" | salita_scene.py, salita_montaggio.py (0.39, 21 secondi). Senza voce: una frase a inquadratura, tagli a 120 bpm, musica originale. Selfie, soggettive, Palace.
- "The whole map" | giro.py, giro_montaggio.py (0.44, 33 secondi). Un'unica ripresa su tutta la mappa, rotta controllata con raggi, musica_tema del gioco (Tools/Audio/orchestra.py, FluidR3 GM da citare nei riconoscimenti).
- Uscita | Marketing/TikTok. Verticale 1080x1920, 24 fotogrammi al secondo, circa 30 secondi.
- Rifare | shots.py assemble citta.blend, poi trailer.py per ogni inquadratura (648 di larghezza, 4 campioni), infine montaggio.py.
- Da fare | Sostituire le scene con riprese dal gioco quando la 0.7 gira in Unity. Nessuna pubblicazione eseguita.
# HUSTLE 0.53 | Oggetti moderni, entrata in volo, area VIP
- Oggetti | Lavatrici, distributori, scaffali, casse, slot, cabinati, bar, palestra, strada e grotta rifatti dai disegni. I tavoli da gioco restano quelli di prima.
- Lingue | Etichette e insegne dei nuovi oggetti in sei lingue.
- Entrata | Volo sulla citta' col titolo, poi dentro il personaggio.
- Corretto | Ruota, martello, dolci e tiro ai barattoli: il punto dove premere E stava quattro metri sotto terra.
- Corretto | Le mani di chi gioca poggiano sul bordo del tavolo e non ci entrano piu'.
- Mongolfiera | Si vola sopra la citta' e si torna al prato.
- Donne | Figura propria: spalle, vita, braccia e gambe sottili, viso a uovo, naso piccolo, ciglia, capelli lunghi.
- Nightclub | Area VIP comprabile, con cubisti e pubblico.
- Grotta e palestra | Letti girati di 90 gradi, sacchi col centro all'altezza degli occhi. Tolto il ponte dell'officina.
- Generatore | La mappa si innesta: le modifiche fatte a mano su main (prati della valle, scale sul retro) non sono nel generatore.
- Prove fuori da Unity | 117 test, partita da soli e in due, sale, volo: 0 errori.
- **Da provare in Unity:** entrata in volo, mongolfiera, mani ai tavoli, area VIP di sera, prestazioni.

# HUSTLE 0.48 | Quattro correzioni
- Croupier | Chi cambia tavolo ci va a piedi: prima spariva e rientrava dalla strada quando se ne assumeva uno piu' bravo.
- Magazzino | Una macchina non si posa piu' addosso a un amico, solo dove non c'e' nessuno.
- Barra | Con piu' di nove oggetti l'ultimo posto gira pagina: refurtiva e chiavi non restano piu' fuori.
- Documenti | README e note di versione allineati, con le voci 0.46 e 0.47 che mancavano.
- Prove fuori da Unity | 117 test, magazzino, croupier, partita da soli e in due: 0 errori. SpazioTest e TettiTest girano solo in Unity.
- **Da provare in Unity:** assumere un croupier piu' bravo mentre si guarda il tavolo, posare una macchina in due.

# HUSTLE 0.47 | Victor von Goon
- Principale | Nuovo nome e nuovo aspetto: cappuccio, maschera, corona, corazza e mantello, pezzi fuori dal guardaroba.
- Porta blu | L'anta si spalanca e la guardia viene avanti dal buio.
- Uccelli | Piccioni e gabbiani non attraversano piu' muri, tetti e ponti (Tetti.cs).
- Citta' | Gradini alle porte sul vicolo, ponte ritoccato, cannocchiale spostato.

# HUSTLE 0.46 | Magazzino da arredare
- Magazzino | Ci si entra dal portone; stampanti, macchina del colore e scaffali si posano dove si vuole e si spostano con F.
- Operai | Ulisse e Zeno si vedono lavorare; senza paga incrociano le braccia.
- Sale | Un locale chiuso si riapre con E dalla porta del retro.
- Citta' | Galleria e spalla del monte rifatte, ringhiere del lungomare chiuse.

# HUSTLE 0.45 | Il magazzino sul molo
- Principale | Vende e basta. Nella stanza ci sono quattro uomini di guardia e le sue macchine accese, che non si toccano.
- Magazzino | Le macchine comprate si montano solo nel vecchio magazzino in fondo al molo ($5.000, una volta). La polizia non ci entra. Chi aveva gia' macchine o scorte lo trova suo, gratis.
- Persone | Non si attraversano piu': in strada, ai tre bicchieri e nelle sale. Non compaiono nello stesso punto.
- Croupier | Vanno al posto a piedi aggirando i tavoli; le fiches si danno da ogni lato del tavolo. I primi due bodyguard stanno fuori, ai lati della porta del retro.
- Citta' | Auto della concessionaria e dell'officina ridisposte e con collisioni, macchina del colore completa, tolte le finestre che affondavano nel marciapiede in salita.
- Collaudo | `-hustleQA -hustleGente` fa il giro di stanze, sale e strada e misura le distanze fra le persone (Logs/collaudo/rapporto.txt).
- Skill | 14 schede di lavoro in `.claude/skills`.
- Prove | 117 test EditMode, 9 PlayMode, build Windows, giro in gioco su RTX 3060 a 1600x900: 0 errori, 0 persone una nell'altra, media 151 FPS, minimo 74.
- Test corretti | CityWorks era rimasto indietro rispetto al gioco (porta chiusa del Palace, tasto dello skate, tavolini nel vicolo).
- **Cache di Unity:** la cartella Library di questo PC sta dentro OneDrive e ha file guasti; qui due test PlayMode falliscono all'apertura dei prefab. I test PlayMode sono passati in una copia pulita. Rimedio: a Unity chiuso cancellare Library, che si ricrea da sola.
- **Da provare a mano:** consegna delle fiches ai croupier, acquisto e trasporto delle macchine, gioco in due.

# HUSTLE 0.44 | Ogni locale la sua squadra
- Personale | Ogni locale ha la sua lista, con un candidato per ogni posto libero, e il tasto "Assumi tutti". Un tavolo resta sempre libero per voi.
- Croupier | Rifatto in tutti i giochi: i clienti si siedono e puntano uno alla volta, si chiudono le puntate, si gira o si distribuisce, si fanno i conti. E va sempre avanti nel modo giusto, le tappe sono scritte in alto. Con Q si bara: colore alla roulette, mazzo preparato a blackjack.
- Corretto | Le fiches stavano davanti al posto sbagliato e comparivano anche senza clienti.
- Bar | Nuovo ruolo: il barista. Serve i clienti e fa rendere il bancone quattro volte tanto.
- Sale | Officina, palestra, club, Palace e lavanderia riempite: divanetti, tavolini alti, tappeti, colonne, cordoni, neon, scaffali di bottiglie, cassa, piu' posti per slot e tavoli, gente sui divani e ai tavolini.
- Corretto | La missione "Svuota una slot" si bloccava se si assumeva subito il manager.
- Prove fuori da Unity | 111 test, tre mani in ognuno dei cinque giochi, due giocatori insieme, passaggi liberi in tutte le sale: 0 errori.
- **Da provare in Unity:** inquadratura del croupier, mani che danno le carte, fluidita' del Palace pieno di gente, luci delle sale.

# HUSTLE 0.43 | La porta del Principale
- Sviluppatore | SVILUPPATORE_HUSTLE.bat: stesso gioco con volo (F2), pannello (F1) per soldi, locali, livelli, ora, cielo e viaggi, segnaposto (F3), foto con posizione (F5). Partite in una cartella a parte. PROVA_HUSTLE.bat resta il gioco normale e non rifa' l'exe se e' gia' aggiornato.
- Molo | Una porta sola: si bussa, la guardia caccia via o fa passare. Dentro il Principale sul trono vende macchine e filo. Si entra dal secondo locale, l'officina; i due uomini arrivano con la palestra e si gestiscono dal telefono.
- Tavoli | Se le carte le dai tu, le perdite le pagano prima le fiches del tavolo.
- Livelli | Esperienza da ogni vendita, scambio, mano e trucco, con il "+N esp." accanto al cerchio e un soprannome ogni cinque livelli.
- Soldi | Premi delle missioni tagliati molto, soprattutto all'inizio.
- Partite | Cinque al massimo, con la spiegazione quando sono piene.
- Voci | Tolte le voci parlate (in italiano uomini e donne erano scambiati): mugugni a bocca chiusa, piano, che cambiano tono con l'umore.
- Mappa | Rotonda diventata un prato, magazzino di prima, insegna dell'approdo fissata alla roccia, prato senza riga, 14 lampioni tolti da davanti ai portoni, persiane fuori dagli spigoli.
- Corretto | Salendo sullo skate stando su una pedana ci si affondava dentro. I passanti si sedevano per aria davanti alla panchina.
- Prove fuori da Unity | 108 test, giro completo dal Principale, due giocatori insieme, festa, skatepark, sei lingue: 0 errori.
- **Da provare in Unity:** porta e guardia, luci della stanza, mugugni a orecchio, volo, ritmo dei soldi nella prima ora.

# HUSTLE 0.42 | Le fiches ce le facciamo noi
- Fiches | I croupier le consumano: a 100 mandano un messaggio, a zero smettono di dare le carte. Si consegnano al tavolo con E dalla valigetta. Sopra ogni tavolo si legge quante ne restano, e sul telefono c'e' l'app Fiches.
- Laboratorio | Porta blu sul molo di Riva d'Oro: stanza vera con stampanti 3D, macchina del colore, scaffali, terminale, bidone degli scarti e cassone fuori.
- Livelli | Tornano, per tutta la banda: il numero sta accanto al sospetto. Sbloccano altre stampanti e, al 30, gli operai della porta rossa (stampatore e fattorino) che fanno tutto da soli.
- Vecchie partite | Il livello si ricava da quello che si e' gia' fatto, e i tavoli avviati partono pieni.
- Guida | Tre pagine nuove (Le fiches, Il laboratorio, I livelli) e lezioni passo passo dentro il laboratorio, in sei lingue.
- Nota | In lavanderia non ci sono tavoli: le fiches servono dall'officina in poi.
- Prove fuori da Unity | 106 test, giro completo del laboratorio col tasto E, due giocatori insieme, campagna simulata: 0 errori.
- In arrivo | Oggetti in stile moderno: elenco in Tools/Blender/PROMPT_OGGETTI.md, in attesa delle immagini. I modelli del laboratorio sono provvisori.
- **Da provare in Unity:** entrata e uscita dal laboratorio, luci della stanza, stampanti in movimento, consegna ai tavoli, laboratorio in due.

# HUSTLE 0.41 | Sei lingue
- Lingue | Aggiunti spagnolo, francese e portoghese (brasiliano) con scritte e 498 battute parlate ciascuno, e tedesco con le sole scritte: le voci in tedesco restano inglesi, il modello vocale non lo parla. Ogni tabella ha 2922 frasi, nessuna mancante.
- Lingue | Al primo avvio la lingua del computer e' gia' selezionata. Logo con slogan, soldi e nomi dei tasti seguono la lingua.
- Lingue | Le scritte tradotte troppo lunghe si stringono da sole dentro pulsanti, schede e telefono (Ui.Squeeze). L'italiano non cambia.
- Corretto | Anche in inglese alcune frasi restavano a meta' in italiano (imprevisti, paghe saltate, missioni, azioni col prezzo): ora le frasi intere vincono sui modelli generici.
- Corretto | Come si gioca: l'ultima voce dell'elenco finiva sulla cornice, in tutte le lingue.
- Voci | Riconoscitore automatico: spagnolo 97%, portoghese 94%, francese 79%. In francese il modello ha una sola voce nativa, di donna: e' la lingua parlata piu' debole.
- Prove fuori da Unity | 102 test, bot da soli in ogni lingua, partita a due francese/portoghese, collaudo in spagnolo: 0 errori.
- **Da provare in Unity:** scelta fra sei lingue, voci a orecchio, finestre in tedesco.
- **Prima di vendere:** far rileggere ogni lingua a una persona madrelingua.

# HUSTLE 0.40 | Parla inglese
- Lingue | Al primo avvio si sceglie la lingua; si cambia anche da Pausa, Impostazioni. Italiano e inglese completi: 2916 scritte tradotte a mano e 498 battute parlate per lingua.
- Lingue | Il gioco resta scritto in italiano e si traduce un attimo prima di disegnare (Lingua.cs): in compagnia ognuno legge e sente la sua lingua nella stessa partita. Provato con chi ospita in italiano e l'ospite in inglese.
- Lingue | Anche lo slogan del logo e le migliaia dei soldi seguono la lingua. Le insegne dei negozi restano italiane: e' una citta' italiana.
- Voci | Il discorso del Barone ora ha la voce.
- Strumenti | Tools/Lingue: testi.py raccoglie le scritte, controlla.py segnala quelle senza traduzione, voci.py prepara le battute, logo.py lo slogan.
- In attesa | Fiches del nostro casino': idea annotata in PROSSIMA_VERSIONE.md, da non iniziare finche' non viene riproposta.
- **Da provare in Unity:** scelta della lingua, scritte inglesi lunghe nelle finestre strette, voci inglesi a orecchio.

# HUSTLE 0.39 | Insieme, con una voce
- Multiplayer | Il Barone e' di tutti: la limousine e lui si vedono in ogni partita, la sua posizione va sulla mappa, chi e' vicino vede la stessa scena e chiunque puo' rispondere. Si avvicina a uno qualsiasi della banda, non solo a chi ospita.
- Multiplayer | Apertura, debito saldato e finale li vedono tutti. Il finale si vota: maggioranza, a pari voti la scelta fatta per prima. Il comando degli ospiti prima era rifiutato dal filtro.
- Multiplayer | Chi entra a storia cominciata riceve un riassunto di Zia Rosa.
- Regola | Cio' che cambia la citta' si vive e si decide insieme; cio' che insegna (Rosa, Gino, capitoli) ognuno lo vede quando ci arriva.
- Privacy | L'IP non compare piu' da nessuna parte. Le partite in casa si trovano da sole per nome (Vicini.cs). Su Steam si passa sempre dai suoi server, mai in diretta.
- Voci | 498 battute parlate in italiano, una voce per personaggio, al posto dei versi. Riconoscitore automatico: 93% capito. Le frasi con numeri variabili restano solo scritte.
- Musica | Un tema originale arrangiato per menu, giorno, notte, casino', fuga, grotta, festa e musicista di strada, con strumenti campionati. Rumore di citta' dimezzato; la musica si abbassa quando qualcuno parla.
- Equilibrio | Fermi non si guadagna: dopo quattro ore di gioco senza fare niente i clienti calano fino a un quinto, e da soli il gioco va in pausa dopo due minuti e mezzo senza toccare nulla.
- Equilibrio | Premi delle missioni: +35% da soli, un po' meno a testa in compagnia. Simulazione: 7-11 ore da soli fino al Palace, circa 6-7 in tre.
- Personale | Chi cerca lavoro cambia ogni sei ore; piu' locali, gente migliore. Il telefono dice quanto manca; se il conto comune e' vuoto paga la tasca.
- Corretto | La limousine fa parte del traffico: 0 compenetrazioni in 6113 fotogrammi. La testa del cliente torna dritta dopo il tasto 1.
- Nuovo | PROVA_IN_DUE.bat: due finestre gia' collegate sullo stesso PC.
- **Da provare in Unity:** tutto l'audio a orecchio, PROVA_IN_DUE.bat, Barone in compagnia, due account Steam veri.

# HUSTLE 0.38.1 | Cosa ha visto il collaudo
- Collaudo | Primo giro completo in Unity (0.37.1, RTX 2060, 1600x900): media 149 fps, minimo 97 (retro della pizzeria), materiali a posto, un errore, 95 foto guardate una per una.
- Corretto | Errore "invalid matrix": le macchie di panna partivano da grandezza zero.
- Corretto | Mappa grande: dentro un gruppo Unity sposta cio' che ruota. Bussola, freccia del giocatore e linea del navigatore ora si disegnano senza rotazione o fuori dal gruppo.
- Corretto | Nel vicolo restavano alberi, staccionata e sei lampioni del prototipo. Alberi e staccionata tolti; i due lampioni davanti a Osteria e Robivecchi spostati fra le porte; tutti spenti di giorno.
- Corretto | Luci delle stanze a mezzo metro dal soffitto: lo bruciavano. Scese di 80 cm.
- Corretto | Insegne di Lavanderia e Pizzeria illeggibili (chiaro su chiaro): fondo nero come le altre.
- Corretto | Finestra del Fortuna Palace: la terza fila di arredi finiva sotto i riquadri.
- Cambiato | Di giorno facciate in ombra piu' chiare, finestre e lampioni quasi spenti; ombra delle scritte piu' forte.
- Collaudo | Il giro fotografa anche grotta, vicolo, ponte, galleria, collina, rotonda, baia, giardini, skatepark e navigatore.
- **Da provare in Unity:** luci interne, giorno e mappa, con un nuovo COLLAUDO.bat.

# HUSTLE 0.38 | Navigatore e primi guai veri
- Corretto | Dopo la prima notte i premi e il racconto di Zia Rosa partivano insieme: testo vuoto, comandi fermi, missione, sospetto e tasti nascosti. Ora prima i premi, poi il racconto.
- Corretto | "Un'altra mano" tre volte su dieci faceva alzare dal tavolo. Ora il cliente puo' andarsene solo dalla terza mano, e il tasto lo dice prima: "ha finito: salutalo".
- Aggiunto | Navigatore (Navigatore.cs): segnato un punto, una linea azzurra segue la strada vera su carta e minimappa, con i metri che mancano. Chi guida resta in strada, chi cammina usa marciapiedi e scale. 22 percorsi a piedi provati fuori da Unity senza blocchi.
- Cambiato | Sulla mappa il punto esclamativo e' solo della missione principale; chi ti aspetta ha la sua iniziale (R Rosa, G Gino).
- Cambiato | Il sospetto si vede sempre, anche a zero. V e' scritto fra i tasti in basso a destra.
- Corretto | Cabina del telefono: vetro arretrato e listelli pieni fino alla base.
- **Da provare in Unity:** linea sulla minimappa, mattina dopo la prima notte, cabina da vicino. Rapporto del collaudo non ancora ricevuto.

# HUSTLE 0.37.1 | L'exe si crea di nuovo
- Corretto | Dalla 0.31 il progetto non compilava in Unity: fumo, foglie e fuochi usano le particelle, ma il modulo com.unity.modules.particlesystem non era nel manifest. Aggiunto a manifest e lock.
- Controllo | La verifica fuori da Unity usava tutti i moduli, anche quelli spenti. Ora usa solo quelli del progetto: con il manifest vecchio ridà gli stessi cinque errori visti sul PC, con quello nuovo nessuno.
- **Da provare in Unity:** tutto cio' che va dalla 0.31 alla 0.37 non e' mai stato aperto in Unity.

# HUSTLE 0.37 | Collina, galleria, skate e giardinetti
- Collina | Il suolo era letto dall'alto compresi alberi e tetti (873 punti sbagliati su 8.990): ora conta solo il prato. Sentiero rifatto: scendeva a oltre 50 gradi e finiva in una casa, adesso e' una scaletta di tronchi che passa fra le case. Strada bianca veloce come l'asfalto, niente alberi sopra, tavolo, brace e cannocchiale in cima.
- Alberi | I pini avevano un ingombro di 3,7 e 5,3 metri: ora mezzo metro, quanto il tronco, che si vede. Chioma piu' alta, ci si passa sotto.
- Galleria | I due imbocchi non sono piu' una parete: il monte scende sull'arco, piede di prato e roccia, cespugli, edera, massi.
- Skate | Urti controllati anche sotto i 45 cm, niente compenetrazioni (5 su 4.560 fotogrammi prima, 0 adesso). In discesa accelera davvero: giu' dal ponte da 14 a 37 km/h in otto secondi, prima si fermava a 20.
- Giardinetti | 35 zone dietro le case, circa 190 pezzi, tutti usabili o con un senso. Tolti orti, baracche, legnaia, arnie e pollaio.
- Telefono | La freccia indietro lanciava un errore a ogni tocco.
- Verificato | Tools/Motore ora ha collisioni vere: strada e scaletta percorse su e giu' senza blocchi. 99 test.
- **Da provare in Unity:** fluidita' con i pezzi nuovi, skate a tutta velocita' giu' dalla collina, imbocchi della galleria da vicino.

# HUSTLE 0.36 | Tutto spiegato
- Serata piena | La prima volta una finestra dice cos'e', quando si fa (ogni giorno dalle 17 alle 23, una volta) e cosa vogliono i clienti; poi una prova guidata in quattro passi col tempo fermo. Alle 17 un avviso le prime tre volte. Nella finestra del locale c'e' sempre scritto se si puo' fare, o perche' no.
- Come si gioca | Nuova voce in pausa, 19 pagine brevi (Guida.cs).
- Regole al tavolo | Bicchieri, blackjack, baccarat, roulette, slot e quando si fa il banco: le prime tre volte, accanto al gioco.
- Lezioni nuove | Sospetto, vita, mappa, borsa, debito e rata, ubriaco, refurtiva, furgone, mezzo ammaccato, quartieri, guida.
- Corretti | La freccia della serata non compariva a chi aveva gia' finito un invito. Icona della slot inceppata assente. Nella retata il testo guardava la tasca invece del conto. Gli avvisi coprivano il pannello della serata.
- Verificato | 99 test e gioco intero in Tools/Motore, da solo e in due: nessuna eccezione, nessuna immagine mancante fra quelle aperte.
- **Da provare in Unity:** la prova guidata dall'inizio alla fine, e se le lezioni nuove sono troppe.

# HUSTLE 0.35.1 | Serata piena ribilanciata
- Mance | Meno di un terzo di prima. Chi serve un cliente ogni sei secondi prende $124 in lavanderia e $2.038 al Palace (simulazione, 40 semi per caso, senza i tempi di cammino).
- Difficolta' | Clienti piu' frequenti e meno pazienti, stelle a 45, 70 e 90 per cento.
- Spiegazione | La freccia sul carrello dice che e' facoltativa, quanto dura e cosa fare.
- **Da provare in Unity:** se diverte davvero. Se annoia, si toglie.

# HUSTLE 0.35 | Serata piena, lanci, voce e collaudo
- Corretti | Dopo una rissa o la scomparsa di chi stava parlando tutta la folla si fermava (Crowd.Gossip). Chi usciva dalla partita restava come fantasma agli altri ospiti, e dopo tre i nuovi non si vedevano. Errori alzandosi dalla roulette e al letto. Suono mancante "goccia". Riga di rete portata a 64 KB.
- Serata piena | Serata.cs, Pienone.cs: 150 secondi nel proprio locale, carrello, quattro richieste, serie, stelle, mance. Una al giorno dalle 17 alle 23.
- Lanci | Lanci.cs: pomodori, torte, bucce di banana; macchie in faccia e sullo schermo, scivoloni, agenti accecati, clienti distratti.
- Voce | Voce.cs, Adpcm.cs: prossimita' col tasto B o sempre aperta, niente salvato. Chi urla fa arrivare pubblico o insospettisce.
- Premi del mattino | Fino a quattro, piu' quanto manca al prossimo locale. Quattro traguardi nuovi.
- Solidita' | Un pezzo della giornata che sbaglia non ferma gli altri (Diario.cs). Gli errori si copiano da Pausa, Comandi. COLLAUDO.bat prova il gioco da solo e scrive Logs/collaudo/rapporto.txt.
- Verificato | 97 test, 1,5 milioni di azioni a caso, gioco intero eseguito in Tools/Motore da solo e in tre via rete: nessuna eccezione. Senza grafica, suoni e collisioni vere.
- **Da provare in Unity:** COLLAUDO.bat, microfono vero, lanci contro muri e vetrine, due account Steam.

# HUSTLE 0.34 | Finestre con anteprima
- Finestre.cs | Tutte le finestre in un solo file, con una regola: a sinistra si sceglie, a destra si vede cosa. In testa sempre quanto hai in tasca (o sul conto).
- Negozi, pegni, grotta, auto | Griglia pulita e anteprima grande di cio' che si guarda: effetto, vita prima e dopo, quante in borsa, quanto resta. Per i mezzi velocita' vera (Town.Pace), erba, ingombro.
- Locali | Foto della facciata, arredi con quanti ne mancano, quattro numeri (aperto, clienti, all'ora, da ritirare).
- Magazzino e carico | Il furgone coi suoi sei posti, schede con immagine e nome.
- Sportello | Passando su un importo si vedono i due saldi dopo l'operazione.
- Autobus e colpi | Foto dei posti; per i colpi cosa serve, sospetto prima e dopo, refurtiva possibile.
- Barone, suoi uomini, retata | Risposte coi numeri da tastiera. Inviti Steam con iniziale e stato. Tombola con cartella d'esempio.
- Avvisi e scritta E | Icona in un tondo, filo che mostra il tempo, prezzo staccato dal testo.
- Foto | Undici foto_*.jpg rese dalla citta' (Tools/Blender/Locandina/facciate.py).
- **Da provare in Unity:** anteprima col cursore vero, finestra del magazzino col testo grande, tasti 1 e 2 col Barone.

# HUSTLE 0.33 | Interni: la grotta dello zio, manifesti, tappeti
- Pavimenti | Al club e in pizzeria il prato copriva il pavimento (terrain.HALLS lo ritaglia); all'autosalone spuntava il lastricato.
- Stampe | Sedici manifesti della citta' (cinema Stella, pugilato, Riva d'Oro, Royal, festa, tombola, caffe' Tosto...) al posto dei due quadri uguali ovunque: 24 cornici nei locali, scelte per ogni negozio.
- Tappeti | Sei disegni diversi: sole, onde, carte, fiore, scacchi, ventagli.
- Grotta | Roccia con rilievo, stalattiti, massi, pozze. Parete dello zio con foto e filo rosso (si guarda), angolo di Rosa con moka e radio (due caffe' al giorno, +12 vita), tappeto, due luci calde in piu'.
- **Da provare in Unity:** luce della grotta, leggibilita' delle stampe da vicino, passaggio fra parete dello zio e letti.

# HUSTLE 0.32 | Tavole dei capitoli, aria della citta'
- Capitoli | Il cartello col sole non piaceva. Ora quattro tavole illustrate a tutto schermo (capitolo1-4.jpg), nello stile dei titoli di testa: la grotta all'alba, la lavanderia, il ponte sulla baia, il Palace di notte. Le tre strisce aprono e chiudono la tavola (Cards.Chapter, Town.Plates). E per continuare, tema musicale sotto.
- Titoli di testa | La tavola dello zio ha i bicchieri smaltati e la pallina rossa; via la riga orizzontale nel cielo.
- Aria.cs | Fumo dai comignoli (di piu' mattina e sera), foglie d'autunno col vento, schizzi a terra quando piove. Solo attorno a chi guarda.
- Dialoghi | L'inquadratura si stringe piano sul volto di chi parla. Le finestre si aprono con un piccolo slancio.
- Bordi | Qualita' Alta: MSAA 4x; camera SMAA al posto di FXAA. Fili, ringhiere e insegne piu' puliti.
- **Da provare in Unity:** fluidita' con MSAA 4x sulla RTX 2060, quantita' di foglie e fumo, schizzi sulle scale e sul ponte, chiusura della tavola.

# HUSTLE 0.31 | Prima ora, festa alla Rotonda, quartiere che cambia
- Prima ora | Dialoghi.cs: scene faccia a faccia con una scelta ciascuna. Rosa nella grotta, Gino nel vicolo (bicchieri, poi il trucco), telefonata muta, Rosa la mattina dopo, inaugurazione della lavanderia. Quattro cartelli di capitolo (Cards, kind 6). Barra "Per la lavanderia" finche' non e' vostra.
- Festa | Festa.cs (regole, in Sim) e Piazza.cs (scena). Giorno 3 e poi ogni quattro, dalle 18: banda, sei coppie, luminarie, fuochi alle 23. Ballo: Motion.Pose.Dance, visibile agli amici.
- Tombola | Seme e ora di partenza bastano a tutti i computer: si salvano in "tomb". Due partite a festa. Comandi: tombola buy, tombola say, ballo.
- Quartiere | Quartiere.cs: cartello e uomo del Barone davanti ai locali non vostri, stendardi e fili di luci per ogni acquisto, saluti dei passanti secondo la fama.
- Interfaccia | Tutto il nuovo usa quella della 0.29. Titolo della mappa e scheda della polizia portati allo stesso stile da locandina.
- Prove | FestaTest.cs, sei test nuovi: 86 in tutto.
- **Da provare in Unity:** scene coi personaggi (posizioni e inquadratura), mani delle coppie e strumenti, fuochi, luci sotto la cupola, tombola in due computer, uomini del Barone davanti alle porte.

# HUSTLE 0.30.1 | Torna l'interfaccia di prima
- Interfaccia | L'autore preferisce quella della 0.29: ripristinata per intero (Ui, Screens, Panels, Trade, Phone, Chart, Overlay, Lezioni, Pallina). Via il carattere Insegna. Restano tutte le correzioni alla mappa della 0.30.

# HUSTLE 0.30 | Mappa ricontrollata, interfaccia smaltata
- Mappa | incroci.py confronta le forme vere di tutti gli oggetti a tre altezze, compresi quelli del vicolo che stanno nella scena, e trova chi sta dentro a chi. Trentuno spostati (ritocchi.json, plan.retouch). Il lampione del vicolo e' uscito dal cassonetto.
- Bar e pizzeria | Tavolini staccati dalla vetrina; tolti gli ombrelloni che finivano dentro la tenda. Autosalone: due auto si toccavano.
- Pezzi staccati | Stelle del cinema e della Rotonda, maniglie del magazzino, luce dell'edicola, guanto della palestra: ora attaccati.
- Interfaccia | Stile dei disegni: cornice crema, verde petrolio, targa col titolo in corsivo grasso (Insegna.ttf, Shrikhand OFL), schede crema, prezzi su bottone vino. Stessa disposizione di prima. Vale per negozi, camerini, barbiere, telefono, mappa, menu, avvisi, soldi, ora, borsa.
- **Da provare in Unity:** leggibilita' del corsivo a 1080p, targhette in alto di notte, finestre alte col testo grande.

# HUSTLE 0.29 | Casino', strada e negozi dai disegni
- Seconda tavola | Tex/Etichette2 (4096), da dodici disegni in Generators/city/etichette. Riviste, giornali e cartoline dell'edicola raddrizzate dal disegno.
- gioco.py | Slot FORTUNA con la tabella dei premi vera (PAGHE = Games.Slot), blackjack, baccarat, roulette, cinque fiches col valore scritto, banchetto dei tre bicchieri, jukebox, bancomat, edicola, benzinaio con casotto, scaffale della farmacia.
- Stampe | felts.py: rulli coi sei simboli disegnati, ruota col sole, panno verde petrolio, dorso delle carte.
- Bicchieri | Bicchiere smaltato e pallina rossa al posto di bicchieri e dado (Street.Enamel monta i modelli sui pezzi della scena). Nei testi il dado dei bicchieri ora e' la pallina.
- Cabinati | Tre in lavanderia, giocabili per $1: Razzo, Gran Corsa, Pescatore (Sala.cs). Partita disegnata sullo schermo della macchina, tre vite, record salvato sul PC.
- In mano | Caffe' Tosto, panino, Scossa, Menta, Notte, spritz, mela, filato, cornetto, pronto soccorso, piede di porco, tagliavetro, chiavi, refurtiva: modelli e miniature nuovi.
- **Da provare in Unity:** presa dei bicchieri, leggibilita' dei rulli, le tre partite dei cabinati, misura degli oggetti in mano.

# HUSTLE 0.28 | Mappa aggiustata, cinema, skatepark
- Cinema Stella | Arena vera: facciata, botteghino, cabina di proiezione, gradoni, 70 poltroncine in cui ci si siede (FilaCinema), palco e schermo. Al posto del cimitero delle insegne: La Rotonda, con jukebox usabile.
- Skatepark | Rampe curve la cui superficie e' la collisione (hulls in Layout.json, City.Deck). Town.Drive: in discesa la tavola accelera, in salita rallenta, in cima alla rampa si stacca.
- Terreno | terrain.spur: lo sperone della galleria continua nel monte. STREAM: il torrente scende dalle nevi. Il piede del monte entra in mare. meadow_mat: erba sfumata, stessa funzione su collina e pendii. Sentiero posato sulla collina disegnata (turf).
- Molo | MOLE allargato: il magazzino (rifatto) poggia tutto. PierHead collega i pontili alla banchina.
- Faro e mulino | Portone in pietra con scalini, ingombri tondi (disc). Pale e lanterna girano: Life.Winds.
- Campagna | Quattro coltivazioni diverse, pollaio nuovo. Tolta la giostra coi cavalli.
- Schermo | La barra oggetti resta sempre (Screens.Belt). Durante il ping pong niente scritta "Gioca".
- Ingombri | ingombri.py confronta sagoma e collisione di ogni oggetto: corretti ruota panoramica (muro invisibile di 22 metri), tiro a segno, barca, aereo, osservatorio, bar.
- **Da provare in Unity:** skate sulle rampe, sedersi al cinema, porta del faro, lanterna di notte.

# HUSTLE 0.27 | Oggetti con una marca
- Metodo | L'autore approva un disegno e la tavola piatta delle etichette; negozi.py ricostruisce l'oggetto, etichette.py mette le tavole in una texture sola (Tex/Etichette) e ritaglia ogni grafica sul suo bordo.
- Rifatti | Distributore, frigo, bancone con bottigliera, scaffale a due facce, mensole a muro, lavatrice (il bucato gira ancora: Drum a .59 da terra), distributore di palline.
- Marche della città | Bibite: Spicchio, Lano, Brio, Moro, Onda, Cili, Latte. Bar: Colle, Erbe, Vetta, Sera, Radice, Olmo, Alba, Vela. Spesa: Grano, Biscotti, Rosso, Tosto, Ulivo, Lindo.
- Prezzi | Bucato a $4 come scritto sulla lavatrice (prima $2).
- In arrivo | Farmacia (etichette già in etichette/farmacia.webp, manca il disegno), bancomat, benzinaio.
- **Da provare in Unity:** leggibilità delle etichette da vicino, schiuma e panni nell'oblò, passaggio accanto alle palline (ora più larghe).

# HUSTLE 0.26 | Bordi della mappa composti
- Bordi | plan.py, YARDS: undici zone scritte a mano (giardinetti, orti, campo sportivo, stenditoi, merenda sul lago...) al posto del riempimento casuale di backs(). Ogni pezzo deve stare in piano, sul prato e fuori dalla roccia (FOOT_), altrimenti la generazione lo elenca come SENZA POSTO.
- Verde | terrain.py, RING: prato continuo dal retro delle case al monte, solo fuori dall'anello di strade. Fila di alberi ai piedi del monte. Cespugli solo sul prato.
- Tolti | Voliera, mattoni, nani, carcassa, piscinetta, amaca, garage e due parcheggi dove non arriva la strada.
- Corretti | Commesso della lavanderia e della palestra dentro uno scaffale; finestre del faro; specchietto e tergicristalli della spider.
- Camerini | Miniature grandi, nome e prezzo sotto.
- **Da provare in Unity:** passeggiata lungo tutto il bordo.

# HUSTLE 0.25 | Meno cose, fatte meglio
- Tolti | Produzione (Bottega, Laboratorio, banchi e modelli), livelli ed esperienza, sfide, giornale, sei app su dodici. Chi aveva comprato le macchine riprende i soldi al caricamento.
- Inviti | Ingaggi.cs: numeri, chat, tre tipi di invito (bicchieri, tavolo, prestito), fiducia. Serate.cs li mostra in città: gruppi, debitori. Agli inviti si punta fino a $50 (Sim.GigLimit).
- Barone | Barone.cs: tre incontri di persona (limousine), quattro mosse (strillone, clienti rubati, champagne, soffiata), ognuna con una risposta in strada. Missione finale "Al suo tavolo": blackjack, primo a tre, F quando infila la mano nella manica (Croupier.cs).
- Bicchieri | Trucchi.cs: tre trucchi imparati a 8, 18 e 30 mani vinte (tasti 1, 2, 3), nove reazioni col corpo. Scambi morbidi, bicchieri che si inclinano.
- Croupier | Banco.cs (regole, provate) e Croupier.cs (tavolo): blackjack servito cliente per cliente, roulette con puntate, tardivi, lancio, annuncio e pagamenti. Servizio da 0 a 100 decide le mance. Dadi, poker e baccarat come prima.
- Barare in due | Accanto a un amico che gioca, E lo copre per qualche secondo: messaggio di rete X in Coop.
- Prima ora | Sim.Novelty: nei primi quattro giorni, se per cinque ore di gioco non succede niente, succede qualcosa.
- Interfaccia | Avvisi.cs: una striscia sola, uno alla volta. Ui.Loud: caratteri da locandina solo in menu e storia. Counter1: tutti i negozi uguali, a griglia. Ui.Sizes: quattro grandezze dalle impostazioni. Barra oggetti e sospetto compaiono quando servono, i tasti solo i primi due giorni.
- Camerini | Eleganza, barbiere e creazione del personaggio tengono l'aspetto da locandina (preferito dall'autore): omino in vista, miniature. Non semplificarli.
- Negozi | Griglia con immagini grandi dentro la cornice da locandina: scelta dell'autore. Telefono e schermo di gioco restano sobri.
- Ritmo | Simulazione: 16 storie finite su 16, mediana 652 minuti.
- **Da provare in Unity:** tutto ciò che è elencato sopra compila ed è provato nelle regole, ma non è mai stato visto in movimento.

# HUSTLE 0.24 | Roba truccata
- Laboratorio | Bottega.cs (Shady: articoli, clienti, luoghi; Sim: scaffale, ordini, chat, corrieri), Laboratorio.cs (banchi, incontri, furgoncino, perquisizioni). Dadi, mazzi, gratta e vinci: un banco alla volta, un gioco di mano per ognuno, tre qualità. Si apre con 4 mani vinte.
- Clienti | Dodici, coi numeri presi ai bicchieri. Chat in Phone (Inbox, Conversation): accettare, trattare, rifiutare, mandare il corriere. Fiducia da 0 a 100. Chi non arriva perde 10.
- Squadra | Artigiani (uno per banco) e due corrieri con lo skateboard, posto di lavoro Sim.Lab. Interruttori: materiale e risposte in automatico.
- Guadagni | Ogni macchina ha il suo cassetto (Sim.Units, Till, Drawer): piena si ferma e arriva l'avviso. Col manager va subito sul conto. Il tavolo diretto da voi è di tasca vostra. Scritte sopra le macchine: Floor.Drawers.
- Da soli | Un saldo solo (Sim.Shared falso): niente conto comune, sportelli, app doppia.
- Paghe | Saltata una volta si lavora ancora, la seconda ci si ferma: Worker.Owed, comando `settle`, arretrato più 10%. Nessuno sparisce più: prima NewDay licenziava l'ultimo assunto.
- Partite | Worlds.cs: archivio in `partite`, nomi, da soli o online. Chi entra da un amico tiene una copia. Steam.Watch avvisa se un amico ha già aperto la partita. Codice con Esc.
- Menu | Steam resta acceso per tutta la vita del gioco (Steam.Shared): spegnerlo e riaccenderlo al cambio di scena è la causa più probabile del crash. La scena si ricarica fuori da OnGUI.
- Muri | City.Slide per chi cammina fuori dai percorsi (turisti, inseguitori, curiosi). Town.Doorstep ferma i mezzi sulle soglie. Nella grotta non entra nessuno.
- Tutorial | Lezioni.cs: freccia sopra la cosa da usare, passa avanti quando l'hai fatta. Si spegne dalle impostazioni.
- Ritmo | Incassi più alti e locali meno cari dopo la lavanderia: storia da 15 a circa 10 ore (simulazione).
- **Da provare in Unity:** torna al menu, salvataggi fra due PC, corrieri in strada, banchi, frecce.

# HUSTLE 0.23 | Ognuno il suo, e un conto in comune
- Soldi | Sim.Purses (tasca, oggetti e borsa per persona, chiave Town.Pid), Sim.Bank conto comune, Sim.Moves. Sim.Who dice chi agisce; l'host usa Town.SendAs. Dal conto: locali, arredi, stipendi, furgone, quartieri. Sportelli `atm` (Compagnia.Counter), app Banca.
- Locali | Prezzo unico col retro (1.600, 7.500, 24.000, 52.000, 115.000, 250.000). Porta vera dietro: shell(rear=), Local.rear, Layout.rears. Floor fa arrivare e uscire i clienti da lì, con percorso attorno ai tavoli; si leggono le puntate. Commesso da assumere, tranne in lavanderia.
- Slot | Ogni quattro ore le monete diventano ritirabili con avviso e segno verde (Sim.Ring4, comando `till`). Col manager vanno subito sul conto; lui siede alla scrivania `Direzione` nel retro.
- In compagnia | La folla e il traffico li muove l'host (Crowd.Pack/Unpack, Flow.Pack/Glide, messaggi Q, U, M); comparse e mezzi parcheggiati di ognuno col messaggio E. Un letto a testa, la notte passa quando dormono tutti (Sim.Roll, Abed). Chi perde il collegamento torna al menu.
- Colpi | Sim.Finesse: 5 su 5 niente ronde né rumore, sotto cresce il rischio, 0 o 1 allarme. Se prendono uno prendono tutti; Town.Together non lascia nessuno chiuso in un negozio.
- Mezzi | Carrozzeria.cs: lamiera piegata, fumo, officina (`dent`, `fix`). Town.Unstick impedisce di finire dentro muri e auto. Sul motorino il corpo si piega col mezzo; Esc mette in pausa anche alla guida.
- Cose vere | Pong.cs e Pallina.cs (anche fra amici, messaggio B), Quadrato.cs (ring, sfida, sacco), Pallone.cs, cannocchiale, fontanella. Tolti gli oggetti che rispondevano solo con una scritta.
- Interfaccia | Screens.Notice unico per giorno, missioni, scoperte, livelli. Niente archi né monete volanti. Missioni in legenda coi colori della minimappa. Torna al menu dalla pausa.
- Tolti | Talenti e consegne. Rata saltata: +25% al giorno, fino al doppio, nessun prelievo.
- Città | angoli.py: 12 pezzi unici più gli sportelli; cortili senza doppioni; siepi del labirinto rifatte; niente erba sui pavimenti; pini piantati nella roccia; capelli chiusi in cima.
- Salvataggi | ed=17: i vecchi si caricano; chi aveva già un locale trova metà dei soldi sul conto.
- **Da provare in Unity:** tutto, soprattutto la rete fra due PC, i clienti dal retro, il ping pong e il ring.

# HUSTLE 0.22 | Una città da scoprire
- Luoghi | wonders.py: 14 luoghi unici (plan.WONDERS), uno solo per tipo. Layout.finds, Tale.Finds (nome e battuta), comando `find`, cartolina (Cards kind 4), segno sulla mappa, missioni e traguardi. check.py controlla che si raggiungano a piedi.
- Cortili | Sette cose nuove (pollaio, grigliata, piscinetta, ping pong, auto sui mattoni, amaca, nani) usabili con E; dimezzati garage, baracche, stendini. Due copie dello stesso tipo stanno almeno a 26 metri.
- Niente bancarella | Richiesta esplicita: si gioca sempre in giro col cartone. Sim.Cap (15-30) e Sim.Audience crescono con le mani vinte. Chi aveva comprato il carretto riceve 500 dollari al caricamento. Street.Fixed serve solo alle prove.
- Correzioni | Insegna CASINO agganciata alla torre del Royal, via il trasformatore dai pali, motorini fuori dal semaforo, divano fuori dalla spider.
- **Da provare in Unity:** fluidità coi luoghi nuovi, collisioni di labirinto e skatepark.

# HUSTLE 0.21 | Mani in tasca, o in faccia
- Vita | Vigor.cs (numeri puri) e Boxe.cs. Personale, non condivisa: PlayerPrefs `vita`. Barra piccola in basso (Screens.Life). Cibi, medikit (`mend`, fino a tre) e sonno curano.
- Pugni | Sinistro colpisce, destro para, Ctrl schiva. Motion.Throw e Motion.Punch: carica, scatto, ritorno; piedi piantati, anca e busto ruotano. Mani Fore/Semi/Fist in folk.py. In prima persona Town.FistPose.
- 0.21.3 | Tre bicchieri: il trucco riuscito sposta il dado dove il cliente non guarda (Round.Pulse, Observer.Track avoid), cartellino sul dado, braccio puntato sul bicchiere scelto. Vita verde, rossa sotto 35.
- 0.21.2 | Il carretto si scopre prima di potersi sedere (Street.Update), telo col verso giusto, clienti al tavolo senza oggetti in mano.
- 0.21.1 | Gomiti davanti al petto nei pugni (Motion.Reach con pole), tracolla del borsello appoggiata tutto attorno, bavero del cappotto senza fessure dietro (NeckLapel).
- Clienti beffati | Street.rage: chi scopre il trucco può venire alle mani (Town.Offend). Comandi `fight start|win|bully|law`.
- Amici | Coop: messaggi J (gesto) e F (colpo). L'host controlla distanza e ritmo. Dieci danni, tre in guardia.
- Al tappeto o arrestati | Town.Floored, Faint: buio e risveglio di soprassalto nel letto. `ko` toglie il 10% (da 10 a 2500 dollari); chi viene preso in una rapina paga la multa.
- Negozi chiusi | Crowd.shopAt: chi passeggia non entra più nei locali, chi è dentro alla chiusura esce. Le porte si aprono sempre a chi è dentro (City.Indoors).
- Interfaccia | Il sospetto è una guardia che dorme, sbircia, fissa (face_mood0-4). Davanti a una porta chiusa compare una sola scritta E.
- Erba | plan.meadows guarda il terreno vero dall'alto prima di seminare. weeds.py controlla.
- **Da provare in Unity:** tutto quanto sopra, soprattutto pugni fra amici in rete e arresto.

# HUSTLE 0.20 | Piedi per terra
- Personalizzazione | Screens.Wardrobe rifatta: niente pannello con la griglia di faccine, una giostra per ogni cosa con la scelta grande al centro (frecce, rotella, clic). Sezioni: Viso, Testa, Vestiti, Scarpe, Dettagli.
- Colori | Look.Ordered: pelle dalla più chiara alla più scura, capelli dal bianco al nero, stoffe per sfumatura. Cambia solo l'ordine a schermo, non gli indici salvati.
- Inquadratura | Screens.Focus: volto, busto, scarpe o figura intera secondo ciò che si sceglie (Town.Update, lobby).
- Passo | Gait riscritto: tallone, rullata sulla punta, volo raccordato alla velocità del suolo, gamba mai in fine corsa. Scivolamento del piede a passo normale da 11,6 a 2,9 cm/s, in corsa da 71 a 6,3.
- Corpo | Motion: anticipo in partenza e in frenata, peso che passa da una gamba all'altra da fermi, passetti per girarsi sul posto, testa che precede la curva, avambracci in ritardo.
- Tutti gli omini | Puppet.Follow: il corpo insegue la posizione con inerzia, il passo segue la velocità che si vede. Chi siede o guida resta fisso.
- **Da provare in Unity:** folla in movimento, inquadratura delle scarpe, giostre col mouse.

# HUSTLE 0.19 | Lo zio non è mai andato via
- Storia | Ottavio.cs: otto biglietti (Tale.Notes, posti in Town.corners), il gelataio in TruckSpot accanto alla ruota è lo zio, il registro. Fine a tre scelte (Screens.Fork, comando `end`), Finale cambia testo e sfondo. Comandi `note`, `cone`, `ledger`, `end`.
- Scelte | Nove dilemmi nuovi in Fate. Fate.Souls pesa ogni scelta: contatori `cuore` e `paura`, Sim.Heart; la gente accetta di giocare più o meno volentieri. Si legge in Telefono, Oggi.
- Strada | Strada.cs: scippatore da rincorrere, turista che chiede la via, chi vi riconosce, fisarmonicista al caffè. Comando `street`, tetto di otto al giorno.
- Interfaccia | Cartello del giorno col sole a tre cerchi, cartello del colpo con le fiches, presentazione dei personaggi, monete che volano verso il saldo, plurali corretti.
- Cielo | Cielo.shader dipinto: tramonto coi tre cerchi, luna, stelle. Se lo shader non è supportato resta il cielo di prima.
- Suono | Brani `tema` (menu) e `fuga` (rapine, inseguimenti); ambienti mare, uccelli, fisarmonica, carillon (score.py natura). Sound.Duck abbassa la musica quando qualcuno suona.
- Fluidità | Controfigure `*_far.fbx` generate da city04.py, City.Distance le usa come LOD. Puppet: lontano spegne particolari e ombre e si muove a scatti.
- Veicoli | Bus rifatto: corriera anni Sessanta.
- **Da provare in Unity:** cielo, fluidità, volumi, incontri per strada, bivio finale.

# HUSTLE 0.18 | Stampa anni Settanta
- Interfaccia | Ui.cs riscritto: carta scura a biglietto (Plate), strisce ocra/arancio/vino (Stripes, Bow), adesivi (Label), titoli col contorno (Stamp). Il sospetto è un occhio (Ui.Eye). Guardaroba a figure (icone t_*). Menu con copertina (keyart.jpg) e logo.
- Titoli di testa | Tre tavole illustrate (intro0-2.jpg) e logo. Script in Tools/Blender/Locandina.
- Veicoli | props.car rifatta: tonda, fari normali (richiesta esplicita: niente occhi), mascherine, otto ruote diverse (Traffic.WheelOf). Nuovi: Apetta, CarSpider, CarLimo, Gelati.
- Sensazioni | Walker.Alive: passo, atterraggi, inclinazione, campo in corsa; si spegne da Impostazioni, Movimento di testa.
- Suono | Sound.Mumble: borbottio con tono per personaggio (Look.Voice), passi sul prato, timbro e tasti.
- Colore | Dusk03: grana, tinte divise, bianco più caldo.
- Obiettivi | Vedi PAGELLA.md.
- **Da provare in Unity:** fluidità, resa del colore, volume dei borbottii.

# HUSTLE 0.17 | La gente di Tutto Cappotto
- Stile | Scelto dall'utente. Nessuno ha la bocca: la coprono colli, sciarpe, pellicce; occhi pesanti, nasoni, manone a quattro dita. Chi gioca ha sempre la faccia di Tutto Cappotto.
- folk.py | 146 pezzi del guardaroba. Outfit.cs sceglie pezzi e colori (puro, usato anche dalle anteprime), Puppet.cs li monta, Look.cs contiene passanti, ruoli e divise dei negozi.
- Andature | Motion.manner: nove camminate (giocatore 0; spavaldo, anziano, molleggiato, impettito, pesante, di fretta, passerella, furtivo) con velocità proprie.
- Cappotti | In piedi la falda è intera, da seduti si apre e segue le cosce (Puppet.Drape).
- Negozi | Look.Clerk: una divisa per ogni luogo.
- **Da provare in Unity:** fluidità con la folla nuova.

# HUSTLE 0.16 | Un poliziottesco giocato, e un debito da saldare
- Identità | Film italiano anni Settanta: titoli di testa (Cards.Titles), fermo immagine al primo incontro (Reel.Meet), cartello del giorno, cartello del colpo con le stelle.
- Debito | Sim.Rates: dodici rate ogni due giorni, Tano riscuote fuori dalla grotta (Reel.Dun). Chi salta perde il 20% e paga di più la volta dopo.
- Rapina | Heist.cs: serratura a cerchio (4 su 5 o suona l'allarme), rumore, pattuglia con la torcia, scaffali, cassa a combinazione, fuga dalla volante. Comandi `breach`, `grab`, `alarm`, `flee`: tetto per negozio in Sim.HaulMax.
- Personaggi | Restano quelli della 0.15: la prova più realistica è stata scartata dall'utente. Non riproporla.
- Auto | Abitacolo scavato: sedili, plancia, strumenti, pannelli porta. Chi guida non esce più dal fondo.
- Città | Strada chiusa all'uscita est della galleria, retri dei palazzi vivi (plan.backs), sei specie di alberi (plan.species), frutta e fiori modellati, fioriere posate sui davanzali.
- Correzioni | Cursore sulla mappa in auto, suoni troppo forti (Sound.gain), niente teste davanti alla roulette (Puppet.Bubble), chi vende si vede, ruota alzata dalla pedana, trasformatore fuori dal palo.
- Salvataggi | Senza locali si riparte dal cartone, anche con una partita vecchia.
- Scanner nuovo | holes.py cerca il vuoto e il retro delle pareti.
- **Da provare in Unity:** rapina, titoli, prestazioni. Mancano ancora prove con giocatori veri.

# HUSTLE 0.15 | Capelli veri, puntate basse, meno pasticci
- Puntate | Sim.Cap: 15 a mano sul cartone, 30 col carretto, curiosi compresi. Lavanderia 700, officina 3500. Bot: carretto a 25 min, storia in circa 11 ore.
- Capelli | people.py: strand, comb, parted, gather, loose, spring. Ciocche modellate e fuse in un volume solo, 4-6 mila triangoli a taglio.
- Insegne | Lotto non è più coperta dal bovindo; Farmacia e Osteria stanno fra le mensole dei balconi.
- Prati | Erba e fiori solo dentro il prato, a 30 cm dal bordo e mai sui vialetti (terrain.PAVED).
- Terreno | Stradina della collina riportata a terra, strisce e prati staccati dall'asfalto quanto basta per non sfarfallare.
- Compenetrazioni | plan.prune distanzia chiome, cespugli, muri, lampioni e auto; yacht fuori dal molo. Scanner: overlap.py, surface.py.
- **Da provare in Unity.**

# HUSTLE 0.14 | Si parte da un cartone
- Inizio | Street.Pitch/Room/Fold: ci si propone ai passanti (Town.Hawk, Propose) e si gioca su `Cartone`. Il carretto nel vicolo costa 500 (`buy cart`), sta sotto `CarrettoTelo` e poi raduna gente. Salvataggi vecchi: chiave `ed`, il carretto è già loro.
- Tre bicchieri | Punters.Limit = 50 per mano, cliente e curiosi insieme; si vince o si perde ciò che c'è sul tavolo. Tetto applicato anche da Sim e Guard.
- Economia | Consegne e taxi circa un quinto di prima, locali circa il doppio. Bot: carretto a 19 min, lavanderia a 52, storia in circa 11 ore.
- Skate | Spazio salta anche in corsa: Town.Ollie/Fly/Ledge, Motion.leap/brace/tilt/Touch.
- Auto | Traffic.Shoulder spinge fuori chi finisce nella carrozzeria.
- Muri | terrain.parapet: un muro solo da terra alla copertina, pilastrini, spalle delle scale. Galleria anonima in conci di pietra.
- Natura | plan.meadows (erba e fiori a riquadri), FlowerBed, FlowerRound; plan.litter sparge lattine, sigarette e pacchetti (1 o 2 dollari).
- Scanner nuovi | drops.py (cadute senza ringhiera), floating.py (arredi sospesi), loose.py (pezzi staccati nei modelli).
- **Da provare in Unity.** Shader, salto, cartone e prestazioni dei prati non sono verificabili qui.

# HUSTLE 0.13 | Il centro di Riva, una presa per ogni oggetto
- Prese | HandPair.Styles (dita, orientamento, spalla) e HandPair.Ways (un oggetto, una presa). Panino, giornale e collana a due mani. Gadgets.Present mostra ciò che si compra o si sceglie dalla barra.
- Centro | Riva allargata di 18 m (terrain.N, City.East 286, Chart.X1 366). plan.centre: fontana, ruota, luna park, cinque bancarelle usabili.
- Costa | props.mountain scolpisce sperone, grotta e galleria in un volume unico: niente pareti separate.
- Banchina | Via i contrafforti davanti ai portoni.
- Verificato | Compilazione, test logici, traffico, storia, percorsi, scanner, provini di ogni presa. **Da provare in Unity.**

# HUSTLE 0.12 | Costa, luna park, mani vere
- Mani | Hand.bytes: punti per posa scritti da people.raw_hand, miscelati in Hands.cs. Non si usano più le forme dell'importatore, in gioco la mano restava aperta.
- Costa | Scogliera a terrazze con grotta e molo (props.coast), cascata fino all'acqua, muri senza triangoli scoperti, roccia a strati orizzontali, pietra senza crepe nere.
- Acqua, cascata, nuvole | Acqua.shader, Cascata.shader, Nuvola.shader in Resources. City.Mat li usa solo se supportati, altrimenti resta il materiale normale. **Mai compilati fuori da Unity: guardare la Console alla prima apertura.**
- Luna park | Ruota con ingombro pieno nella piazza del Royal, martello e barattoli (Fair.cs), dolci (negozio "fiera"). Banchina: lettini verso il mare, magazzini, fiori.
- Pose | Lounge per i lettini, inviata agli amici come "=lounge".
- Interfaccia | Niente campiture rosse, solo contorni (Ui.Rim).
- Verificato | Compilazione, 51 test logici, traffico, storia, percorsi, scanner. **Da provare in Unity: shader, fisica dei barattoli, prestazioni.**

# HUSTLE 0.11 | Corpo vero, casinò dal vivo, identità grafica
- Movimento | Motion.cs calcola tutte le pose (solo numeri, provate fuori da Unity): mani e piedi raggiungono punti reali. Skate con spinte, accovacciata, sedute, sonno, guida, motorino, bere.
- Casinò | Casino.cs (regia), Felt.cs (carte, fiche, dadi, ruota, rulli). Nessuna finestra: Games.cs decide l'esito, il tavolo lo mostra. Vale anche quando il giocatore fa il croupier.
- Rete | Coop invia posizione reale del corpo e posa (=sit, =stool, =lie:quota, =low, =eat:cibo, =deal). Messaggio T con i nomi per i banchetti. Host e ospiti devono avere la stessa versione.
- Mezzi | Abitacoli scavati, Traffic.Seat mette un omino al volante; V alterna il posto di guida.
- Interfaccia | Barlow Condensed (OFL), forme oblique in Ui.Slab, angoli vivi con Ui.Sharp.
- Mondo | seethrough.py lancia raggi dai punti calpestabili e segnala facce viste da dietro, vuoti e gradini.
- Verificato | Compilazione, 50 test logici, traffico, storia, percorsi, scanner. **Da provare in Unity: tavoli, multiplayer con pose, prestazioni.**

# HUSTLE 0.10 | Oggetti che servono, prove dal vivo
- Corretti | Terza persona (l'omino veniva nascosto prima di spostare la camera), negozi in salita, arredi sul ponte, lampioni sospesi, pensilina, fondo della grotta, furgone, fari del Royal rimossi, clacson raro.
- Oggetti | Uses.cs elenca le azioni, Sim "use" applica costi, effetti e limite giornaliero, Gadgets.cs trova l'oggetto davanti al giocatore. Slot giocabili ovunque, gettoniera nei propri locali.
- Cibo | Resta nella borsa e si consuma con i tasti 1-9, con animazione in prima e terza persona. Barra: solo oggetti posseduti.
- Sonno, sedute, ruota panoramica | Gadgets.cs. Chi cade in acqua si risveglia nella grotta.
- Banchetti | Street.Lay: un tavolino per ogni persona in partita. Tre carte rimosse.
- Rete | Campo codice stanza separato dall'indirizzo, Steam riprovato ogni 3 secondi dalla schermata iniziale.
- Controlli | check.py segnala locali in salita, arredi in strada o sospesi; hullcheck.py verifica il suolo.
- Verificato | Compilazione DLL 6000.6.12f1 e Steamworks.NET, 49 test logici, percorsi, traffico, provini. **Da riaprire in Unity, multiplayer da provare fra due account.**

# HUSTLE 0.9 | Città a più livelli, forme uniche, dettagli
- Mappa | terrain.py: strade come linee libere, isolati, marciapiedi, corsie, strisce e semafori derivati (serve `pip install shapely`). Borgo sale di 4 m verso il Palace, baia con costa irregolare e molo, porto a quota 0, citta' alta a 5 m, collina a est con strada bianca. Quote uguali in `terrain.base` e `City.Ground`/`City.Road`.
- Casino' | Palace a Borgo in fondo al viale, Royal a Riva: rive opposte.
- Collisioni | Il suolo arriva da Layout.hulls (MeshCollider), muri e arredi restano scatole.
- Sfarfallii | kit.part separa le superfici complanari di materiali diversi: porte, telai, muri, tetti.
- Forme | kit.tube e' una superficie continua, kit.soft per gli imbottiti, bordi sempre smussati, alberi e volti scolpiti in un pezzo.
- Interni | Tinte pulite, boiserie e cornici comuni, banconi curvi, merci in file ordinate.
- Omini | Gait.cs: appoggio reale del piede, caviglia, corsa distinta dal passo, salto.
- Porte | Si aprono dal lato opposto a chi arriva, entrando e uscendo.
- Interfaccia | Testo su velo, niente riquadri colorati: oggetti, avvisi, pausa, pannelli.
- Rete | Gli amici si vedono seduti, in salto e sul loro mezzo. Quattro posti: host e tre ospiti.
- Verificato | Compilazione DLL 6000.6.12f1 e Steamworks.NET, 47 test logici, percorsi, traffico, provini. **Da riaprire in Unity, multiplayer da provare fra due account.**

# HUSTLE 0.8 | Correzioni dalla prima prova in Unity
- Causa principale | Facce rovesciate e facce doppie sugli stessi vertici: acqua, parabrezza, colline, grotta e giacche invisibili o bucate. kit.py separa le facce doppie, i provini scartano le facce viste da dietro come Unity.
- Mondo | Due zone compatte, Borgo Grotta e Riva d'Oro, unite da ponte (z 22) e galleria (z 66). Royal, club e Palace a Riva. Auto in sosta solo negli stalli. plan.prune toglie gli arredi sovrapposti o sui percorsi.
- Botteghe | Osteria, lotto, robivecchi, farmacia e barbiere con interno. Vetrine finte rimosse. Interni arredati in plan.INSIDE.
- Aspetto | Capelli, barbe e pellicce scolpiti in un pezzo solo. Busti piu' asciutti sotto i capispalla. Prova addosso da Eleganza e dal barbiere, prezzi in Shelves.cs.
- Gioco | Terza persona (V), animazione dell'impulso, prodotti con effetti, passanti che si scansano.
- Interfaccia | Caratteri Nunito e Lilita One, menu di pausa nuovo, simboli della mappa (glyphs.py), minimappa con shader MapDisc, schermo intero all'avvio.
- Rete | runInBackground attivo: prima il gioco si fermava senza la finestra in primo piano. Stanza con codice di cinque lettere, inviti dentro il gioco, ingresso dagli amici in partita.
- Verificato | Compilazione DLL 6000.6.12f1 e Steamworks.NET, 47 test logici, percorsi, traffico, provini. **Da riaprire in Unity, multiplayer da provare fra due account.**

# HUSTLE 0.7 | La scalata
- Mondo | Quattro cittadine attorno al Lago Specchio: Borgo Grotta, Porto Ruggine, Collefiore, Riva d'Oro. Anello stradale, campagna, circa 420 x 380 m. Autobus fra le cittadine.
- Attività | Venues.cs. Lavanderia, officina, pizzeria, palestra, club, poi Fortuna Palace su tre piani con scale e insegna col nome scelto. Ogni retro ha giochi, posti e colori propri.
- Personale | Croupier, manager, bodyguard e palo assegnati a un locale, pagati ogni giorno. Senza croupier i tavoli li dirige il giocatore (Trade.cs). Clienti e squadra visibili (Floor.cs).
- Polizia | Il sospetto cresce con la folla. All'irruzione si paga, si chiude o si nasconde tutto.
- Mezzi | Skateboard, motorino, utilitaria, furgone con sei casse, fuoristrada, sportiva. Magazzino all'ingrosso al porto.
- Missioni | 27 principali e 22 secondarie, in alto a destra. Il telefono si riscatta con la quarta missione.
- Mappa | atlas.py disegna la carta dalla planimetria. Zoom, trascinamento, destinazione.
- Personaggi e veicoli | Rifatti sullo stile del riferimento fornito. 18 capi, 23 teste, uomini e donne, divise per ruolo.
- Rete | Steam.cs: stanza per amici, inviti e traffico via relay. Rete locale come alternativa. AppID 480 di prova: per pubblicare serve un AppID proprio.
- Salvataggi | Formato v2. Quelli della 0.6 non si caricano.
- Verificato | Compilazione DLL 6000.6.12f1 e Steamworks.NET, test logici, percorsi, traffico, riferimenti ad asset, bot su 60 partite (mediana circa 6 ore e mezza). **Non ancora aperta in Unity, Steam mai provato fra due account.**

# HUSTLE 0.6 | Un gioco da tenere
Analisi con bot su 200 partite della 0.5: storia finita in meno di due ore, clienti equivalenti (65-71% di mani vinte), nessuna crescita. Interventi:
- Profondità | Fate.cs. Livelli e 8 talenti, 3 sfide al giorno, 10 notizie con effetti, 14 imprevisti a due vie, 6 quartieri a 3 livelli contesi dal Barone, 24 traguardi. Storia da 20 missioni con finale. Mediana del bot circa 6 ore.
- Clienti | Memoria, attenzione e rischio distinti per tipo. L'agente in borghese scopre il trucco più spesso degli altri. S chiama un altro cliente, serie di vittorie.
- Lavoretti | Errands.cs, consegne e corse in taxi a tempo con mancia.
- Audio | Tools/Audio/score.py. Quattro brani e oltre trenta effetti originali, Sound.cs con dissolvenze per luogo e ora.
- Atmosfera | Life.cs con piccioni, monete, fasci sul Royal, segnali. Battute dei passanti. Vicolo rifatto con quattro palazzetti e acciottolato, vetri alle vetrine.
- Verificato | Compilazione DLL 6000.6.12f1, 38 test logici, percorsi, riferimenti a suoni, modelli, icone e materiali. **Non ancora aperta in Unity.**
- Da verificare | PlayMode, volumi della musica, trasparenze di Pane e Beam, prestazioni con i nuovi modelli.

# HUSTLE 0.5 | Storia, telefono, traffico vero
Primo avvio in Unity 6000.6.12f1 riuscito con la 0.4 (schermate dell'utente). La 0.5 **non è ancora stata aperta in Unity**.
- Corretto | Asfalto, pavimento della caverna e montagne avevano facce rovesciate e in Unity non si vedevano. city04.py ora si ferma se succede di nuovo. Colore del testo falsato in spazio lineare.
- Interfaccia | Screens.cs, Phone.cs, Chart.cs, Ui.cs. HUD senza riquadri, orologio a quadrante, barra oggetti, minimappa e mappa (M), telefono (T) con otto app, creazione dell'omino, ingresso, pausa.
- Storia | Tale.cs, 17 missioni con cinque personaggi. Riscossione automatica.
- Traffico | Flow.cs, semafori a turno su quattro incroci, frenata d'emergenza, clacson, investimento con caduta e fino a $15 di pronto soccorso.
- Banco | Curiosi che si radunano e puntano (Punters.cs), puntata trattabile con A e D, mani consecutive senza alzarsi.
- Colpi | Requisiti in Sim.Needs. La gioielleria chiede attrezzi, due colpi riusciti, notte e sala sul retro.
- Modelli | Volti, busti e spalle fusi, nuovi abiti e acconciature, auto con sezioni interpolate e cerchi, arredi per la sala, icone.
- Verificato | Compilazione con le DLL 6000.6.12f1, 32 test logici, 15 minuti di traffico simulato senza ingorghi o sovrapposizioni, percorsi, schermate dell'interfaccia disegnate fuori dall'Editor.
- Da verificare in Unity | PlayMode, resa, prestazioni, presa delle mani, camera della creazione, folla al banco, rete fra due computer.

# HUSTLE 0.4 | Città aperta
Base 084a19b. Lavoro svolto fuori dall'Editor: la 0.4 **non è ancora stata aperta né giocata in Unity**.
- Mondo | Town crea la città all'avvio sopra Prototype_Street, la scena resta invariata. Montagne e barriera, tre viali, Corso, parco, distributore, concessionaria, Royal, Sala Fortuna, lavanderia, caverna. Planimetria unica in Assets/Resources/City/Layout.json.
- Vita | 34 passanti con percorso, attraversamento, ingresso nei locali e uso. 20 veicoli su otto anelli. Meteo e ciclo giorno/notte.
- Gioco | Sim con comandi testuali: cassa, sospetto, giorni, negozi, furti, personale, sala. Tre bicchieri, tre carte, slot, blackjack, roulette, baccarat. Creazione personaggio, salvataggio con backup, auto guidabili.
- Rete | Cooperativa 1-4 su rete locale con host autoritativo, porta TCP 27815. Passanti e auto non sono sincronizzati. Steam e inviti non presenti.
- Verificato | Compilazione di Assets/Scripts con le DLL di Unity 6000.6.12f1 e input simulato da stub, 28 test logici su .NET, city/check.py senza ostacoli, provini Blender in Tools/Blender/Previews/City.
- Versione | Portata a Unity 6000.6.12f1 con i pacchetti del branch feature/city-slice. Questa città, col Royal, è quella predefinita. La variante City_Slice col Golden Goose resta in feature/city-slice e non è unita.
- Da verificare in Unity | Importazione FBX e materiali, PlayMode (StreetLoop aggiornato, CityWorks nuovo), build, prestazioni, luci e resa, presa delle mani, prova in rete fra due computer.

# HUSTLE 0.3 | Art pass
Base locale b78fb0f, checkpoint riferimenti d5a9b52. Progetto esistente migrato con Unity 6000.7.1f1 disponibile, URP 17.7, Input System 6.7 e Test Framework 1.9. Blender 5.3.1 headless. Nessun acquisto o pubblicazione. Nella copia iniziale mancavano Builds e Logs della 0.2. Il sorgente precedente rimane nella cronologia Git.
- A | Esaminato ImmaginiSpunto/immagine (1).png. Decisioni in ART_DIRECTION.md.
- B | Cast03 con quattro allestimenti e snodi comuni. Espressioni, occhi, torsione, gomiti e passi aggiornati dal gioco. Nessun controller Animator o skinning. Il cliente cambia dopo una mano fuori allenamento.
- C | District ha aggiornato Prototype_Street. Facciate, varco, cielo, serrande, alberi, lampioni, materiali, tonemapping neutro e grading. SSAO PC già attiva. Eliminati i tratti di asfalto e i nomi ripetuti.
- D | Saldo animato, suggerimenti, impulso Q/F e annullamento Q, pausa nel vicolo, comandi e preferenze locali. Al tavolo ESC mantiene l’uscita e la concessione della puntata in corso.
- E | Mani agganciate alle trasformazioni dei bicchieri, gesto verso il dado, banconote da cinque dollari virtuali, entrata e ritorno camera, contatto e scorrimento sintetici.
- F | Eseguibile Builds/v0.3/HUSTLE v0.3.exe. Vedere QA_03.md per immagini, misure e limiti. Nessuna modifica a Round.cs e Controls.cs.
- Prossimo controllo | Prova umana con inversioni, incroci delle mani, comfort della camera e ascolto. Rifinire giunti, presa e vegetazione. Verificare su RTX 2060.

# HUSTLE 0.2 | QA locale
Base 5d41f78 conservata. Unity 6000.6.12f1 URP, Blender 5.3.1. Eseguibili in Builds/HUSTLE.exe e Builds/v0.2/HUSTLE v0.2.exe. Nessuna pubblicazione.
- A | Verificati 4 riferimenti e 2 catture iniziali. Identificati memoria deterministica, sospetto persistente e saldo disponibile ambiguo.
- B | Cinque profili, allenamento, input e scambi rivisti, feedback di cassa, HUD Lato, impulso e animazioni.
- C | Intervento incrementale in Prototype_Street. Nove nuovi moduli e materiali, cache per generatore. Vecchi FBX invariati.
- D | 8 EditMode, 1 PlayMode e 20.000 mani logiche superati. Risolti raycast contro il giocatore, font assente e interferenza delle insegne. Screenshot e misure in QA_02.md. Pipeline eseguita per fasi da PowerShell, verificato parsing del wrapper.
- Prossimo task | Prova umana su tastiera, mouse e audio. Verificare trascinamento a inversione rapida, più risoluzioni e leggibilità del tutorial. Rifinire mani e articolazioni di Milo, ridurre ripetizioni nelle vetrine e controllare l’atlante delle ombre. Nessun networking implementato.

## 0.3 | Vicolo serale
Palette urbana, vetri, nebbia, lampioni, chiome, manifesto e pozzanghera in Prototype_Street. EditMode 8/8, PlayMode 1/1, build Windows e player 720p verificati. Logs/v03/1280/02-Street.png. Le catture 1080p si riferiscono alla revisione precedente.

Vicolo variato | Build separata Builds/v0.3-Vicolo/HUSTLE v0.3.exe. PlayMode superato, verifica visiva Editor Logs/TableInspection.png. Gameplay invariato.
