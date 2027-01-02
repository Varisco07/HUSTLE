# Registro
Modelli originali HUSTLE generati da Tools/Blender/Generators/street.py. Nessun contenuto di terzi incorporato negli FBX e nessuna licenza esterna richiesta per i modelli. Percorsi Assets/Art/Models/<nome>.fbx, Tools/Blender/Previews/<nome>.png. Prefab e materiali derivati in Assets/Art tramite StreetMaker.

| Nome | Uso | Stato |
|---|---|---|
| Table | banco pieghevole di 154 cm | ART PASS |
| Cup | guscio cavo di 13,2 cm | ART PASS |
| Die | dado di 4,05 cm | ART PASS |
| Front | facciata, tende, pluviale | ART PASS |
| Lamp | lanterna | ART PASS |
| Walk | marciapiede | ART PASS |
| Bin | cassonetto | ART PASS |
| Milo | cliente senza rig | BLOCKOUT |

Audio originale sintetizzato in Assets/Scripts/Street.cs, BLOCKOUT. Settings e file iniziali dal template Unity URP Blank 17.2.6 distribuito con l’Editor, condizioni Unity. Nessuna musica.

## v0.2
Moduli originali aggiunti da Tools/Blender/Generators/polish.py con gli stessi percorsi e condizioni dei modelli sopra. Head, Jacket, Jeans, Sleeve formano Milo articolato, ART PASS. Il vecchio renderer Milo rimane disattivato. Store, Bench, Parcel, Cover e Note sono ART PASS. Materiali procedurali URP in Assets/Art/Materials, trattamenti di facciata, segnaletica e cavi in Assets/Editor/Detail.cs. Audio sintetico interno. HUD con [Lato Regular e Bold](https://github.com/google/fonts/tree/main/ofl/lato) originali in Assets/Resources, copyright tyPoland Lukasz Dziedzic, SIL OFL 1.1 in Assets/Fonts/OFL.txt e Builds/v0.2/Lato-LICENSE.txt. I quattro riferimenti esterni rimangono esclusi da Assets e Git.
## 0.3 | Modelli e materiali
- Cast03, generatore originale Tools/Blender/Generators/cast03.py e Assets/Resources/Cast03.fbx. Quattordici gruppi mesh, scala metrica controllata in Unity, testa centrata a 1,622 m, altezza con berretto 1,918 m. Base comune di Milo, Nora, Elia e Teo. Materiali URP creati per istanza di Street e riusati per colore. Mani e abiti senza marchi. ART PASS, articolazioni rigide e pose nel codice di Cast.cs e Street.cs.
- District.cs modifica Prototype_Street, riusa Front, Cup, Note e gli altri prefab. TerraGrain, Terra, Bark, Leaf, Canopy, Dusk03, Cream e CupRed originali, skybox procedurale di Unity e profilo Dusk03. Nuove superfici e vegetazione ART PASS.
- Audio sintetico interno e Lato Regular/Bold OFL 1.1 già registrati nella 0.2. Licenza font copiata in Builds/v0.3/Lato-LICENSE.txt. Nessuna musica o nuova risorsa di terzi. L’immagine in ImmaginiSpunto è solo un riferimento locale.

## Vicolo serale
Evening.cs, materiali Urban, mesh Crown e Rain e manifesto originali HUSTLE. Nessuna risorsa esterna.

Variation.cs | ClosedFront, Wear, Ripple, toni Urban, contatore e cassetta postale originali. Riutilizzo di Front, Walk e Crown.

## 0.4 | Città
Modelli, texture, materiali e planimetria originali, generati da Tools/Blender/Generators/city04.py e dalla cartella city. FBX, PNG e .mat in Assets/Resources/City. Extras.fbx amplia Cast03 con capelli, cappelli, abiti, gambe con ginocchio e mano modellata. Hand.fbx ha quattro forme: Rest, Grip, Point, Pinch. Le insegne usano il font incorporato in Blender convertito in mesh. Nessuna risorsa scaricata. ART PASS fino alla verifica in Unity.

## 0.5
Icone in Assets/Resources/City/Icons, provini dei modelli originali da city/icons.py. Nuovi Jukebox, Statue, Aquarium, ruote, volti e abiti originali. Dusk03 riprende i valori di CityDusk dal branch feature/city-slice. ART PASS.

## 0.6
Musica ed effetti in Assets/Resources/City/Audio, originali, sintetizzati da Tools/Audio/score.py e codificati con ffmpeg. Nuovi modelli originali: palazzetti del vicolo, piccione, panni stesi, rampicante, manifesti, bicicletta, barca del parco, pacco, moneta, banconota, segnali. ART PASS.

## 0.7
Personaggi (Extras.fbx), veicoli, locali, casse, porto, campagna, lungolago, ritratti e Map.png: originali, generati in Tools/Blender/Generators. Personaggi e veicoli seguono lo stile di un'immagine fornita dal proprietario del progetto, rimodellati da zero. ART PASS da confermare in Unity.
Packages/com.rlabrecque.steamworks.net 2025.162.1, licenza MIT, dal repository ufficiale rlabrecque/Steamworks.NET. Include le librerie redistribuibili Steam di Valve.

## Marketing
Marketing/TikTok/HUSTLE_trailer_tiktok.mp4 e HUSTLE_profilo.png: originali, generati da Tools/Video con modelli, città, musica ed effetti già registrati qui sopra. Sono scene costruite in Blender, non riprese dall'eseguibile. Font delle scritte [Bowlby One](https://fontsource.org/fonts/bowlby-one), copyright Vernon Adams, SIL OFL 1.1, in Tools/Video/Fonts con licenza. File fuori da Assets, Unity non li importa.
Tools/Video/Voce: narratore sintetico, voci am_puck, am_fenrir, am_michael, af_bella, im_nicola e if_sara di Kokoro-82M, recitazione con pyworld (MIT) in recita.py. Tools/Video/Voce/storia: voce af_sky alzata e schiarita, non imita persone reali. Tools/Video/Voce/zio: Kokoro fp32 (Apache-2.0), miscela af_heart e am_puck. Tools/Video/Fonts/Caveat.ttf: OFL, licenza accanto, licenza Apache 2.0. Il modello non è incluso.
Tools/Video/Fonts/TikTokSans.ttf: TikTok Sans, copyright TikTok Inc., SIL OFL 1.1, licenza accanto. Musica delle cartoline originale, scritta in cartoline_montaggio.py con gli strumenti di score.py.

## 0.8
Nuovi modelli originali: ponte, galleria, grotta, cinque botteghe, venticinque arredi d'interno, icone dei prodotti, simboli della mappa. Caratteri Nunito e Lilita One, licenza OFL, da google/fonts: testi in Assets/Fonts. Lato rimosso.

## 0.9
Rifatti: ponte, galleria, grotta, cascata, gru, yacht, edera, alberi, cespugli, parcheggio, porta, banconi, scaffali, divani, tavoli, stender. Nuovi: aiuole, gradini, schiuma. Tutti originali.

## 0.10
Nuovi o rifatti: ruota panoramica in tre pezzi, lavatrice col cestello, vetrina, pensilina, peschereccio, vaso, nuvole, scogliera, mano col telefono, sei gioielli, cibi da tenere in mano. Tutti originali.

## 0.11
Nuovi o rifatti: mazzo, ruota, panno e rulli stampati (felts.py), fiche, dado, leva, rotore, banchetto col nome, urna del lotto, edicola, abitacoli delle auto, sperone della galleria, presa della mano. Tutti originali. Caratteri Barlow Condensed e Semi Condensed, licenza OFL in Assets/Fonts/OFL-barlow.txt.

## 0.12
Nuovi o rifatti: scogliera con grotta, cascata, tre nuvole, lettino, magazzini della banchina, bougainvillea, baracconi e pennoni del luna park, barattolo, martello, zucchero filato, mela caramellata, mano in formato proprio, tre shader. Tutti originali.

## 0.13
Nuovi o rifatti: sperone roccioso in un solo volume, quattro bancarelle, oggetti da tenere in mano per ogni prodotto, tre pose della mano. Tutti originali.

## 0.14
Nuovi o rifatti: quattro bancarelle, cartone, carretto col telo, lattine piegate e schiacciate, sigaretta, pacchetto, aiuole, prati, galleria, muri e scale. Tutti originali.

## 0.15
Rifatti: tutti i tagli di capelli e le sopracciglia, insegne di Lotto, Farmacia e Osteria. Tutti originali.

## 0.16
Nuovi: BoxAuto, Orto, Legnaia, Stendino, Altalena, Campetto, Pergola, Baracca; TreePino, TreeOlivo, TreeBetulla, TreeCiliegio, TreePlatano, TreeSalice. Rifatti: interni delle auto, frutta, verdura, fiori, bancarelle, fioriere. Tutti originali.

## 0.17
Extras.fbx rifatto per intero da folk.py (volti, capelli, cappelli, colli, capi, arti, accessori). Hand.bytes e Hand.fbx: manone. Nuovo ForearmBare.fbx. Ritratti rifatti. Tutto originale.

## 0.18
Rifatti: tutti i veicoli, motorino. Nuovi: CarSpider, CarLimo, Gelati, Apetta, WheelCity, WheelSport, WheelWire, WheelOff, WheelVan, WheelLux, WheelBus; logo, keyart, intro0-2, 81 miniature t_*; suoni voce0-9, erba0-2, timbro, soffio, tasto. Tutto originale.

## 0.19
Nuovi: FisarFianco, FisarMantice, Custodia, controfigure *_far (stessi modelli alleggeriti), Cielo.shader, face_ottavio; musica_tema, musica_fuga, giro_mare, giro_uccelli, giro_fisarmonica, giro_carillon. Rifatti: Bus. Tutto originale.

## 0.21
Nuovi: mani Semi* e Fist* in Extras.fbx, face_mood0-4. Rifatti: prati Meadow*. Tutto originale.

## 0.25
Tolti i modelli e le icone del laboratorio (tre banchi, scaffale, casse, merce) e i volti di artigiano e corriere. Nessun modello nuovo.

## 0.24
Generati da bottega.py: BancoDadi, BancoCarte, BancoStampa, Scaffale, CassaMerce, MerceDadi, MerceMazzi, MerceGratta. Direzione ha ora computer e sedia. Icone: w_dadi, w_mazzi, w_gratta, merce, i tre banchi, volti di artigiano e corriere.

## 0.23
Generati da angoli.py: Bancomat, Racchetta, Pallina, Pallone, Direzione, Orologio, Fiches, GattoFortuna, Moka, Guantone, Cartelli, Ancora, Vasca, Edicoletta, Cannocchiale, Mascherone, PupazzoLatta, Arnie, Voliera, Carcassa. Rifatti: Labirinto, BoxingRing (pedana calpestabile), Campetto, PingPong, Forest, Extras, i cinque locali con porta sul retro. Icone: m_banca, face_commesso0-1.

## 0.22
Nuovi: CinemaStella, Insegne, Bocciofila, Serra, BarcaSecca, Skatepark, Mongolfiera, Domino, Tram, Aereo, Giostra, Osservatorio, Labirinto, Faro, Pollaio, Grigliata, Piscinetta, PingPong, Mattoni, Amaca, Nani. Rifatti: CasinoRoyal, Pole. Tutto originale.

## 0.27
Generati da negozi.py: Vending, Fridge, Bar, Shelf, WallShelf, Washer, Drum, GumStand. Grafiche dalle tavole dell'autore (create con ChatGPT) in Tools/Blender/Generators/city/etichette. Nuovi materiali: Etichette, Crema, Corallo, Petrolio, Noce, Graniglia, vetri colorati.

## 0.28 e 0.29
luoghi.py: CinemaStella, FilaCinema, Rotonda, Skatepark, Faro, LampadaFaro, RaggioFaro, Windmill, PaleMulino, PierHead, Warehouse, Pollaio, Orto, OrtoZucche, OrtoGirasoli, OrtoFagioli. gioco.py: SlotMachine, SlotLever, Fiche1/5/25/100/500, BlackjackTable, BaccaratTable, RouletteTable, RouletteHub, Bicchiere, PallinaRossa, Cartone, Jukebox, CabinatoRazzo/Corsa/Pesca, Bancomat, Kiosk, GasStation, MedShelf. Grafiche dalle tavole dell'autore (create con ChatGPT). Tolti: Insegne, Giostra.

## 0.31 | Festa e quartiere
Modelli originali in Tools/Blender/Generators/city/festa.py: Luminaria, FiloLuci, FiloCorto, Tromba, Contrabbasso, BancoTombola, Stendardo, CartelloBarone. Tarantella originale giro_festa.ogg da Tools/Audio/score.py festa. Nessuna risorsa di terzi.

## 0.33 | Interni
Sedici stampe originali (Tools/Blender/Locandina/singoli.py per le figure, stampe.py per la grafica; foglio city/etichette/manifesti.webp, texture Tex/Manifesti.png). Modelli originali in interni.py: quattordici Quadro*, sei Tappeto*, PareteZio, AngoloCaffe. Nessuna risorsa di terzi.

## 0.34 | Foto dei luoghi
Undici Icons/foto_*.jpg rese dai modelli originali con Tools/Blender/Locandina/facciate.py.

## 0.35 | Lanci e serata
Modelli originali in icons.py: Food_pomodoro, Food_torta, Food_banana, Food_buccia, Food_spruzzo, Food_panna, Food_carrello. Icone omonime e macchia_rossa, macchia_panna (le due macchie viste dall'alto). Nessuna risorsa di terzi.

## 0.37 | Giardinetti, galleria, collina
Modelli originali in Tools/Blender/Generators/city/giardini.py: Barbecue, TavoloPicnic, Sdraio, Amaca, Dondolo, Braciere, Gazebo, Siepe, Staccionata, Nano, LuciGiardino, Vialetto. Imbocchi della galleria in props.py bocca, scaletta di tronchi in terrain.py country. PineA e PineB rifatti col tronco in vista. Non piu' piazzati: Orto*, Baracca, Legnaia, Arnie, Pollaio. Nessuna risorsa di terzi.

## 0.39 | Voci e musica
- Voci parlate (City/Voci/<lingua>): generate con Tools/Voci/voci.py usando Kokoro-82M, pesi Apache 2.0 (hexgrad/Kokoro-82M). Le frasi si raccolgono dal codice con frasi.py. Steam chiede di dichiarare i contenuti generati con l'IA: voci e immagini vanno dichiarate nella scheda del negozio.
- Musica (musica_*, giro_festa, giro_fisarmonica): tema originale scritto in Tools/Audio/orchestra.py, suonato con FluidR3 GM di Frank Wen, licenza MIT. Il nome va nei riconoscimenti.
- Scartata la voce Piper "Paola": deriva da registrazioni senza uso commerciale chiaro.

## Pagina Steam
- Marketing/Steam: immagini originali da Tools/Video/steam_gruppi.py (gruppi) e steam_immagini.py (impaginazione), con i personaggi del gioco e Locandina.ttf. Logo senza slogan: sulle capsule è ammesso solo il titolo.

## 0.41 | Lingue
- Voci es, fr, pt (City/Voci/<lingua>, 498 battute ciascuna): Kokoro-82M, Apache 2.0, come le precedenti. In francese il modello ha una sola voce, di donna: gli uomini sono una miscela abbassata di altezza.
- Tabelle Resources/Lingue/es, fr, pt, de: traduzioni scritte con l'IA, da far rileggere a una persona madrelingua prima della vendita. Anche questo va dichiarato su Steam.
- Logo con slogan per ogni lingua: Tools/Lingue/logo.py.

## 0.42 | Laboratorio
- LabStanza, Stampante (con testa, ugello e bobina separati), Coloratrice, FichesGrezze, FichesPronte, ScaffaleFiches, BancoLab, BidoneScarti, MucchioScarti, CassoneScarti, Food_fiches, Food_scarti: originali, da Tools/Blender/Generators/fiches.py. Provvisori, da rifare nello stile moderno.

## 0.43 | Stanza del Principale e mugugni
- City/Mugugni: 252 mugugni (14 timbri, 6 umori, 3 varianti), generati con Tools/Voci/mugugni.py da Kokoro-82M (Apache 2.0) e dal vocoder WORLD (pyworld, MIT). Valgono per tutte le lingue. Sostituiscono City/Voci, tolte: in italiano uomini e donne erano scambiati.
- Modelli del laboratorio rifatti in stile moderno (Tools/Blender/Generators/fiches.py), piu' Trono, PortaBoss, AntaBoss. Forme ispirate alle immagini fornite dall'autore del gioco.
- Audio/bussa: sintesi propria (Tools/Audio/score.py). Icona face_principale: ritratto generato da icons.py.

## 0.44 | Arredi delle sale
- SalaTavolino, SalaSepare, SalaCordone, SalaColonna, SalaTappeto, SalaNeon, SalaBottiglie, SalaLampada, SalaCassa: modelli propri, generati da arredi.py. Icone face_barista0 e 1: ritratti generati da icons.py.

## 0.45 | Magazzino e macchina del colore
- DepositoStanza, PortaDeposito, CassaMacchina: modelli propri, da Tools/Blender/Generators/fiches.py. ART PASS.
- Coloratrice completata (tramoggia con interno, coperchio a cerniera, staffe di rulli e serbatoi). Icone Coloratrice e CassaMacchina rifatte.
- Gym e Laundry (anche _far): tolte le finestre di lato che finivano sotto il marciapiede in salita.

## Video "Day 1" | Strumenti di terzi
- Voce: Supertonic 3 di Supertone Inc. (codice MIT; il modello ha una licenza propria, da rileggere prima di usare la voce dentro il gioco). Solo nei video, non nel gioco.
- Sottotitoli: Montserrat, SIL Open Font License, testo in Tools/Video/Fonts.
- Oggetti moderni 0.53 | 60 modelli in `Tools/Blender/Generators/city/moderni.py`, dalle tavole fornite dal progetto; grafiche in `etichette/n_*.webp`, texture `Etichette3` e una per lingua.
