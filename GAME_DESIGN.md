# HUSTLE
Start with nothing. Own everything.

Dal rifugio umido ai giochi di strada. Il banco sfida un osservatore ai tre bicchieri e usa un impulso temporizzato per deviare il dado. Puntate solo virtuali, saldo netto ± puntata. In seguito tre carte, lavanderia, sala clandestina, personale e costi, locali, casinò, veicoli e lusso in città.
Coop futura 1–4 con lobby, inviti e rete Steam. Host autoritativo con salvataggi locali e backup. Patrimonio, attività e progressione comuni, estetica personale prima della lobby.


## v0.2
Allenamento con fondi separati. La partita reale blocca due quote uguali e il vincitore riceve il piatto. Abbandonare dopo la conferma concede la mano. Profilo iniziale Principiante, successivi selezionabili nel campo profile di Street. Milo memorizza il guscio mostrato e può confonderlo in base a velocità, attenzione e memoria. L’impulso trasferisce il dado a un altro guscio solo entro la finestra utile con attenzione bassa.

## v0.4
Partenza da $0. Un secondo reale vale un minuto. Clienti: Distratto, Curioso, Attento, Riccone, agente in borghese (mostrato come "Sguardo fisso"). Il sospetto sale con trucchi scoperti, furti e sala sul retro; cala con tempo, sonno, lavanderia e bodyguard. Oltre 0,55 arrivano controlli, oltre 0,82 retate. I tavoli rendono solo con un croupier ciascuno. Paghe a mezzanotte. Prezzi e rese in Sim.cs.


## v0.5
Storia: Zia Rosa affida al nipote la grotta e il tavolino dello zio, rovinato al Royal. Gino insegna i trucchi, l'ispettrice Bruni tiene d'occhio, Nives apre la sala, il Barone aspetta al varco. Testi e condizioni in Tale.cs.
La folla punta di lato: ogni curioso ha il 45% di probabilità di seguire il cliente, altrimenti sceglie a caso. L'esposizione totale non supera mai la cassa. Arredi con bonus percentuale in Sim.Charm, quattro temi per la sala.

## Scalata 0.7
Tavolino, lavanderia (solo slot), officina (blackjack), pizzeria (baccarat), palestra (dadi, roulette), club (ruota), Palace (poker, tre piani). Ogni gradino chiede il locale precedente; il retro è compreso nel prezzo. Prima si lavora di persona, poi si assume. Più clienti significa più incasso e più polizia. Mezzi: piedi, skateboard, motorino, auto, furgone.

## 0.19
Lo zio Ottavio è nascosto in piena vista: guida il furgone dei gelati. Otto biglietti portano a lui e al registro dei debiti. Alla fine si sceglie che banco essere: il nuovo Barone, il falò dei debiti, la sedia per lo zio (solo col registro). Ogni scelta fa voler bene o temere, e la città si comporta di conseguenza.

## 0.26
Niente oggetti a riempire. Ai bordi ogni cosa sta in una zona che si spiega da sola; tra una zona e l'altra c'e' solo verde.

## 0.25
Il gioco è il banco: tre bicchieri, tavoli, locali. La produzione è stata provata e tolta. Si cresce imparando trucchi, non salendo di livello. La gente cerca voi per giocare; il Barone vi cerca per fermarvi, e alla fine lo si batte al suo tavolo.

## 0.24
I bicchieri fanno conoscere, il laboratorio fa crescere, i locali fanno comandare. Chi gioca con voi vi lascia il numero, poi vi cerca: la gente cerca voi. I soldi restano dove sono stati vinti finché qualcuno li porta via. Si impara facendo, con una freccia e una riga.

## 0.23
Ognuno ha i propri soldi e i propri oggetti; un conto comune paga l'impresa. Ogni locale si compra una volta sola, retro compreso, ma va riempito e servito: slot, tavoli e commessi sono a parte. Le slot si svuotano a mano ogni quattro ore finché non c'è un manager. Una serratura perfetta vale un colpo perfetto. Se una cosa si può toccare, deve funzionare davvero.

## 0.22
Il banco non si compra e non sta fermo: si va sempre in giro dalla gente. La città premia chi esplora con luoghi unici, mai ripetuti.

## Prima ora (0.31)
Le persone si incontrano di persona, non solo in chat. Rosa nella grotta, Gino nel vicolo (due volte: i bicchieri, poi il trucco), la telefonata muta dopo il riscatto del telefono, Rosa la mattina dopo la prima notte, l'inaugurazione della lavanderia con brindisi. Dialoghi in Dialoghi.cs: battute corte, una scelta per scena, nessuna conseguenza punitiva, Esc salta. Ogni scena una volta sola per partita e per persona. Quattro capitoli col cartello: Dal fondo, Il banco, Oltre la baia, In cima al viale.

## Festa alla Rotonda (0.31)
Giorno 3 e poi ogni quattro giorni, dalle 18 a mezzanotte, a Riva d'Oro. Banda, coppie, luminarie, fuochi alle 23. Ballare nove secondi abbassa il sospetto, una volta a festa. Tombola: cartella $3 per (1 + 3 per ogni locale), stessa estrazione per tutti i giocatori, quattro vicini di tavolo. I numeri si coprono a mano e il premio va gridato: i vicini ci mettono due estrazioni.

## Il quartiere cambia (0.31)
Davanti a ogni locale non vostro: cartello del Barone e un suo uomo. Comprato il locale spariscono, e sui tre lampioni vicini salgono gli stendardi coi tre bicchieri. Dal secondo locale un filo di luci in piu' sul vicolo per ogni acquisto. I passanti salutano secondo quanti locali avete, fino alla sconfitta del Barone.

## Serata piena (0.35)
Una al giorno, dalle 17 alle 23, in un locale con almeno due macchine: si apre dal carrello nel retro e dura 150 secondi. Quattro richieste: da bere, fiches, slot inceppata (tre colpi), ubriaco (tre spinte o un lancio). Ogni richiesta ha un tempo; la serie moltiplica le mance fino al doppio, una persa la azzera. Piu' amici, piu' richieste. Stelle a 45, 70 e 90 per cento di serviti. Mance sul conto comune: un extra, non la fonte di guadagno (al massimo circa il 14 per cento del prezzo in lavanderia, 3 al Palace). Facoltativa e in prova: se annoia si toglie. Regole in Serata.cs, sala in Pienone.cs.

## Lanci, bucce e voce (0.35)
Pomodori e torte si comprano e si tirano col clic; la banana lascia la buccia. Chi tira decide se ha colpito gente di citta', chi riceve decide per se'. Utili: accecano gli agenti, stordiscono chi fa a pugni, distraggono il cliente di un amico, scacciano gli uomini del Barone. Voce di prossimita' (Voce.cs, ADPCM 12 kHz) col tasto B, udibile entro 26 metri; chi urla porta pubblico ai tre bicchieri e fa rumore durante un colpo. Nessuna registrazione viene salvata.

## Premi del mattino (0.35)
Al risveglio fino a quattro premi scherzosi sulla giornata di ognuno, e quanto manca al prossimo locale.

## Chiarezza (0.36)
Regola: niente nel gioco deve richiedere una spiegazione fuori dal gioco. Ogni novita' ha tre cose: una lezione con la freccia la prima volta (Lezioni.cs), una voce in Pausa, Come si gioca (Guida.cs), e orari e condizioni scritti dove si usa. La prima serata piena apre una finestra e una prova guidata in quattro passi col tempo fermo. Le regole dei giochi stanno accanto al tavolo le prime tre volte.

## Giardinetti e collina (0.37)
Dietro le case niente campi ne' capannoni: giardinetti di cinque tipi (griglia, sole, fuoco, gazebo, amaca), in plan.py YARDS e garden. Ogni pezzo si usa: brace, fuoco, nano, sedute. La collina si sale dalla strada bianca, veloce come l'asfalto, o dalla scaletta di tronchi. Lo skateboard prende velocita' in discesa fino a 72 km/h e la perde in salita e per attrito.

## Il Principale e il vecchio magazzino (0.45)
- Il Principale vende e basta. Nella sua stanza ci sono quattro uomini di guardia e le sue macchine, sempre accese: si guardano e non si toccano.
- Le macchine comprate arrivano imballate e si montano solo nel vecchio magazzino in fondo al molo, porta di lato. Si compra una volta, $5.000, in vendita dall'officina in poi. Sembra abbandonato: la polizia non ci entra mai.
- Nel magazzino stanno quattro stampanti, macchina del colore, scaffali e bidone. Secondo cassone degli scarti fuori dalla porta.
- Partite di prima: chi aveva gia' macchine o scorte trova il magazzino suo, gratis.
- Persone: in piedi stanno ad almeno 58 cm fra loro. Chi cammina gira attorno agli altri; se resta bloccato 3,5 secondi passa comunque. Chi e' di passaggio non taglia fra il banco dei tre bicchieri e chi guarda.
- Croupier e manager vanno al posto a piedi, aggirando i tavoli. Le fiches si danno da ogni lato del tavolo. I primi due bodyguard stanno fuori, ai lati della porta del retro.

## Fiches, Principale e livelli (0.43)
- Una porta sola sul molo. Si bussa: senza l'officina la guardia caccia via, con l'officina si entra, anche di notte. Dentro c'e' il Principale sul trono, che vende macchine e filo. Nessun affitto.
- Stampanti $4.500, $9.000, $18.000, $34.000 (livelli 1, 10, 17, 24), macchina del colore $3.500, bobina $35 per 250 fiches, un'ora di gioco a stampata, mezz'ora di colore. Quattro sacchi di scarti e ci si ferma.
- Il tavolo perde prima le sue fiches, poi la tasca di chi da' le carte. Vale col croupier e quando da' le carte un giocatore. Il primo croupier ne porta 200. A 100 avvisa, a zero si ferma.
- Con la palestra il Principale presta stampatore ($15.000, $190 al giorno) e fattorino ($12.000, $150 al giorno): non si vedono, si gestiscono dal telefono.
- Livelli: esperienza da ogni vendita, scambio, mano e trucco, di piu' da missioni e locali. Un soprannome nuovo ogni cinque.
- Premi: le prime quattro missioni danno in tutto meno di $40. Lavanderia $1.400. Senza un locale le rate del Barone, dopo le prime due, arrivano ogni quattro giorni.
- Cinque partite salvate al massimo; quelle in piu' gia' esistenti restano.


## Personale, croupier e sale (0.44)
- Personale per locale: un candidato per ogni posto libero (commesso 1, manager 1, croupier = tavoli meno uno, barista = banconi, bodyguard 1-2-4, palo 1-2). Un tasto assume tutti. Le facce cambiano ogni sei ore, il numero no.
- Un tavolo di blackjack o roulette resta sempre senza croupier: lo tengono i giocatori.
- Barista: il bancone rende $42 l'ora con lui, $10 senza.
- Fare il croupier: tre clienti entrano, si siedono, puntano uno alla volta (mai fiches senza un cliente). E fa sempre la cosa giusta. Con Q, prima di cominciare, si bara: colore alla roulette, mazzo preparato a blackjack, mano accompagnata negli altri giochi. Mance: un decimo del piatto.
- Sale: arredi fissi compresi nel locale (Sala* in Tools/Blender/Generators/city/arredi.py), posti in vendita aumentati. Distanze e passaggi si verificano con uno script prima di pubblicare.

## Aggiunte 0.53
- Entrata in partita: volo che si allontana sulla citta', titolo HUSTLE, tuffo verso la grotta e dentro gli occhi. Un tasto lo salta. Da soli l'orologio aspetta.
- Mongolfiera $10 (78 secondi sopra la citta'), ruota $3, fiera di nuovo usabile.
- Club: area VIP $6.500, +15% agli incassi, cubisti in costume di scena e pubblico.
- Lavanderia, palestra e officina: asciugatrici, detersivo, carrelli, panca, compressore, tutti usabili.
- Insegne ed etichette degli oggetti moderni nella lingua scelta; i nomi di marca restano uguali.

## Aggiunte 0.57
- Magazzino a catena: filo, fiches e valigette stanno sugli scaffali (12 posti ciascuno). Cinque operai con la palestra, un pezzo a testa: stampa, colore, scaffali, valigette, consegne. Chi non trova il materiale lo scrive.
- Fino a sei stampanti, quattro macchine del colore, otto scaffali, un banco delle valigette. Una valigetta vuota costa $25, tiene 500 fiches e resta al tavolo. In mano se ne portano sei.
- Dove c'e' un croupier con le fiches si gioca a ogni ora di apertura. Il Palace non chiude mai.
- I mezzi si fermano davanti alle persone a ogni velocita'; nessuno attraversa muri o auto.
- Controller completo, tasti modificabili, obiettivi Steam pronti (servono il numero vero del gioco e i nomi T01...).
