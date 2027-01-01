using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Una tappa della storia o una secondaria: chi scrive, cosa dice, cosa serve per chiuderla.</summary>
public sealed class Mission {
 public string Who,Title,Task,Text,Place,Gift;
 public int Reward,Need=1;
 public Func<Sim,int> Count;public Func<Sim,bool> When;
 public int Progress(Sim s)=>Math.Min(Need,Math.Max(0,Count(s)));
 public bool Met(Sim s)=>Count(s)>=Need;
}
/// <summary>Storia principale, dalla grotta al Palace, e lavoretti secondari. Le condizioni leggono solo lo stato comune.</summary>
public static class Tale {
 static int Yes(bool b)=>b?1:0;
 static Mission M(string who,string title,string task,string place,int reward,int need,Func<Sim,int> count,string text)=>
  new Mission{Who=who,Title=title,Task=task,Place=place,Reward=reward,Need=need,Count=count,Text=text};
 static Mission X(string who,string title,string task,string place,int reward,int need,Func<Sim,int> count,Func<Sim,bool> when=null)=>
  new Mission{Who=who,Title=title,Task=task,Place=place,Reward=reward,Need=need,Count=count,When=when,Text=task};
 static int Put(Sim s,string venue,params string[] goods)=>goods.Sum(g=>s.Number(Venues.Find(venue),g));
 public const string Rosa="Zia Rosa",Bruni="Ispettrice Bruni",Baron="Il Barone",Gino="Gino il Lesto",Nives="Nives",Tano="Tano il Puntuale";
 /// <summary>La tappa in cui si impara a girare la città.</summary>
 public const int CartStep=5;public const string Uncle="Zio Ottavio";
 /// <summary>I biglietti dello zio, sparsi per la città. Letti tutti, dicono dov'è.</summary>
 public static readonly string[] Notes={
  "Nipote, se leggi questo la grotta gocciola ancora. Bene: vuol dire che nessuno l'ha comprata. Non cercarmi. O meglio, cercami male, così ci metti di più e intanto impari.",
  "La pallina non è mai stata il trucco. Il trucco è far guardare gli altri dove vuoi tu. Io, per esempio, sto facendo guardare tutti verso la stazione.",
  "Ho impegnato il telefono apposta. Chi lo riscatta è uno che vuole davvero rispondere. Se squilla e nessuno parla, sono io che controllo se mangi.",
  "Il giovedì, in palestra, il Barone mi prendeva a pugni. Pagavo io. Sapevo contare anche allora: ogni pugno costava meno di una rata.",
  "Nove volte su dieci, chi sparisce sta a meno di un chilometro da casa. La decima ha perso le chiavi. Io le chiavi le ho ancora.",
  "Del registro dei debiti esistono due copie. Una la tiene il Barone sotto il cuscino. L'altra tiene in fresco la panna.",
  "Da quassù si vede tutto: il Royal, la grotta e un furgone color crema che suona la stessa canzone tutto l'anno. Anche a gennaio. Nessuno si chiede mai perché.",
  "Quella notte al Royal non ho perso. Ho pagato, che è diverso. Ho comprato il tempo che ti serviva. Il resto te lo racconto davanti a un cono. Pistacchio, grazie."};
 /// <summary>I luoghi da scoprire: ce n'è uno solo di ognuno, e nessuno è segnato finché non ci si arriva.</summary>
 public static readonly Dictionary<string,(string name,string line)> Finds=new Dictionary<string,(string,string)>{
  {"CinemaStella",("Cinema Stella","In cartellone dal 1971: «Lo zio che visse due volte».")},{"Rotonda",("La Rotonda","L'orchestra è in pausa dal 1974. L'erba no.")},{"Bocciofila",("La bocciofila","Si gioca a soldi, ma nessuno lo ammette.")},
  {"Serra",("La serra di Ada","I pomodori vengono benissimo. Il resto è meglio non chiedere.")},{"BarcaSecca",("La Rosa in secca","Il peschereccio dello zio. L'ha perso a carte, ma non l'hanno mai spostato.")},{"Skatepark",("Lo skatepark","«Salta o spostati». Un consiglio valido anche altrove.")},
  {"Mongolfiera",("La mongolfiera","Costa meno di un taxi e arriva dove vuole lei.")},{"Domino",("Il cerchio del domino","Pietre alte tre metri. L'ultima è caduta, la partita no.")},{"Tram",("Tram 5","Il capolinea è diventato un bar. Il caffè passa ogni dieci minuti.")},
  {"Aereo",("L'aereo nel prato","Il pilota sta bene. È sceso, ha chiesto un panino e non è più tornato.")},{"Osservatorio",("L'osservatorio","Da qui si contano le stelle. E chi entra al Royal.")},
  {"Labirinto",("Il labirinto","Tre clienti dello zio sono ancora dentro, pare.")},{"Faro",("Il faro","Fa luce sul porto e, volendo, sugli affari.")}};
 public static readonly Mission[] Missions={
  M(Rosa,"Dal fondo","Raccogli 5 lattine o sigarette in giro","",3,5,s=>s.Done("can"),"Benvenuto nella grotta, nipote. Sì, gocciola. Tuo zio ci ha cresciuto un impero, poi se l'è giocato al Royal in una notte sola. Raccatta qualche lattina: il primo dollaro è quello che pesa di più."),
  M(Rosa,"Mani veloci","Proponi 3 mani ai passanti: basta un cartone","",8,3,s=>s.Done("hand"),"Tre bicchieri e una pallina: tuo zio ha cominciato così, su uno scatolone. Nel vicolo c'è Gino: lavorava con lui, fatti spiegare. Poi vai dalla gente e proponiti, qualcuno dirà di no. E ricorda: il banco sorride sempre."),
  M(Gino,"Il trucco","Vinci 4 mani in totale","",12,4,s=>s.Done("won"),"Ti ho visto lavorare, socio. Premi Q al momento giusto e la pallina cambia casa. Ma occhio a chi ti fissa le mani senza battere ciglio: quello non è un cliente."),
  M(Rosa,"Un filo col mondo","Riscatta il telefono dello zio al banco dei pegni","pawn",5,1,s=>Yes(s.HasPhone),"Il telefono di tuo zio è ancora al banco dei pegni. Venticinque dollari e torna in famiglia. Dentro ci sono i numeri di mezza città, e l'altra metà gli deve dei soldi."),
  M(Rosa,"Una notte asciutta","Dormi nella caverna","cave",20,1,s=>s.Done("slept"),"Torna a dormire quando fa buio. Chi lavora stanco si fa beccare. Col sonno si calma anche la voce che gira su di te."),
  M(Gino,"Chi gira, trova","Scopri 3 luoghi curiosi in giro per la città","",90,3,s=>s.Done("find"),"Socio, i clienti migliori non passano da qui: sono in giro. E la città è piena di posti che nessuno guarda più. Un aereo in un prato, un tram senza rotaie. Trovane tre, col cartone sottobraccio. Più ti vedono, più puntano."),
  M(Gino,"La gente ti cerca","Rispondi a un invito in chat e finisci la serata","",130,1,s=>s.Done("gigs"),"Socio, adesso si inverte la cosa: non sei più tu che cerchi loro. Chi si è divertito ti ha lasciato il numero. Apri i Messaggi, scegli un invito, contratta se ti va, e presentati coi bicchieri all'ora giusta. A un invito si punta più che per strada."),
  M(Rosa,"Panni puliti","Compra la lavanderia, retro compreso","laundry",80,1,s=>Yes(s.Has("laundry")),"La vecchia lavanderia sul Corso è in vendita. Davanti le vecchiette fanno il bucato, dietro… dietro c'è uno sgabuzzino. Tuo zio diceva che ogni impero comincia da uno sgabuzzino."),
  M(Bruni,"Occhi addosso","Compra un caffè al Luna e bevilo dalla barra","cafe",8,1,s=>s.Done("coffee"),"Sono l'ispettrice Bruni. In quel vicolo passa troppa gente contenta quando arriva e troppo poca quando se ne va. La tengo d'occhio. Si rilassi, beva un caffè. Io ne bevo sei."),
  M(Nives,"La porta sul retro","Metti 2 slot nel retro della lavanderia","laundry",60,2,s=>Put(s,"laundry","slot"),"Ciao, sono Nives. Facevo la croupier al Royal, finché il Barone ha deciso che sorridevo troppo ai clienti. Il retro è già tuo, ma è vuoto: le slot si comprano a parte, dal telefono alla voce Arredi o al magazzino all'ingrosso. Chi gioca non passa dalla lavanderia: entra dalla porta dietro."),
  M(Nives,"Giro di raccolta","Svuota una slot","laundry",25,1,s=>s.Done("till")+Math.Min(1,s.Hired("Manager")),"I gettoni restano dentro la macchina finché qualcuno non apre lo sportellino. Fatti un giro a fine giornata, prendi tutto e versalo in banca. Un manager lo farebbe da solo, tutti i giorni."),
  M(Nives,"Qualcuno che comandi","Assumi un manager per la lavanderia","laundry",40,1,s=>s.Hired("Manager"),"Senza qualcuno che apra, chiuda e conti i gettoni, metà dell'incasso evapora. Lui svuota le slot e versa tutto sul conto da solo. Un manager vuole la sua paga ogni giorno. Pagalo sempre: chi non viene pagato se ne va, e parla."),
  M(Baron,"Un invito","Vinci una puntata al Royal","royal",50,1,s=>s.Done("luck"),"Il nipote di quel gran perdente, in città? Che tenerezza. Venga al Royal, le offro da bere. Suo zio si sedeva sempre allo stesso tavolo. Glielo tengo caldo."),
  M(Rosa,"Oltre il borgo","Compra l'officina a Riva d'Oro, retro compreso","garage",250,1,s=>Yes(s.Has("garage")),"A Riva d'Oro, dall'altra parte della baia, giù al porto, vendono un'officina. Attraversa il ponte in fondo al Corso, o prendi il bus. Dietro il ponte sollevatore c'è un capannone vuoto. Vuoto per ora."),
  M(Rosa,"Qualcuno al banco","Assumi un commesso per l'officina","garage",120,1,s=>s.Served(Venues.Find("garage"))&&s.Has("garage")?1:0,"In lavanderia l'operaio c'era già. Qui no: finché dietro al banco non c'è nessuno, la porta davanti resta chiusa e l'officina non incassa. Vale per tutti i locali che comprerai."),
  M(Nives,"Il primo tavolo","Metti un tavolo da blackjack nel retro dell'officina","garage",250,1,s=>Put(s,"garage","blackjack"),"Adesso si gioca sul serio. Un tavolo verde, un mazzo nuovo e una lampada bassa. Il croupier? Guardati allo specchio."),
  M(Nives,"Dirigi tu","Fai il croupier per 5 mani","garage",250,5,s=>s.Done("dealt"),"All'inizio i croupier siete voi. Tu e i tuoi soci, uno per tavolo. Impara a dare le carte prima di pagare qualcuno che lo faccia per te."),
  M(Nives,"Mani in affitto","Assumi un croupier e un bodyguard","",250,2,s=>Math.Min(1,s.Hired("Croupier"))+Math.Min(1,s.Hired("Bodyguard")),"Non puoi stare a tutti i tavoli. Un croupier tiene un tavolo solo, un bodyguard mette fuori gli ubriachi al posto tuo. E un palo sente arrivare Bruni prima che bussi."),
  M(Bruni,"Troppa gente","Fai scendere il sospetto sotto il 20%","",120,1,s=>Yes(s.Heat<.2f),"Un'officina con quaranta clienti e nessuna macchina. Curioso. Quando il sospetto sale io busso: potrà pagare, chiudere qualche giorno o provare a nascondere tutto. Ci pensi prima."),
  M(Rosa,"Profumo di basilico","Compra la pizzeria a Riva d'Oro","pizzeria",500,1,s=>Yes(s.Has("pizzeria")),"Sul viale alto di Riva d'Oro il vecchio Alfio vende la pizzeria. Chi ci va ha soldi, noia e fame. In quest'ordine."),
  M(Nives,"Palati fini","Metti un tavolo da baccarat e il bar nel retro della pizzeria","pizzeria",600,2,s=>Math.Min(1,Put(s,"pizzeria","baccarat"))+Math.Min(1,Put(s,"pizzeria","bar")),"I clienti di Alfio non tirano leve. Vogliono una sala privata, il baccarat e un bicchiere con lo stelo lungo."),
  M(Gino,"Trasloco","Compra il furgone e scarica 2 casse in un locale","cars",500,3,s=>Yes(s.Has("Van"))+Math.Min(2,s.Done("unload")),"Socio, pagare la consegna è da signori. Con un furgone ritiri al magazzino di Riva d'Oro a prezzo da grossista e sposti le slot da un locale all'altro. Dietro ci stanno sei casse. E io, se serve."),
  M(Rosa,"Guantoni e tappeti","Compra la palestra a Borgo Grotta","gym",800,1,s=>Yes(s.Has("gym")),"La palestra sul Corso dove tuo zio prendeva pugni il giovedì. Sotto il ring c'è una sala grande come una chiesa. Lui ci pregava spesso, a modo suo."),
  M(Nives,"Dadi e palline","Metti dadi e roulette nella sala della palestra","gym",900,2,s=>Math.Min(1,Put(s,"gym","dice"))+Math.Min(1,Put(s,"gym","roulette")),"I dadi fanno rumore, la roulette fa silenzio. Servono tutti e due: chi grida attira gente, chi trattiene il fiato la fa restare."),
  M(Bruni,"Resa dei conti","Batti un agente in borghese con le tue mani","alley",1500,1,s=>s.Done("cop"),"Metto i miei agenti migliori davanti al suo tavolino. Se riesce a ingannare anche loro, le offro io il caffè. Il settimo della giornata."),
  M(Nives,"Luna Rossa","Compra il club a Riva d'Oro","club",2000,1,s=>Yes(s.Has("club")),"Riva d'Oro, viale alto, a due passi dal Royal. Il Club Luna Rossa è in vendita perché il proprietario deve dei soldi al Barone. Prendiamoglielo sotto il naso."),
  M(Nives,"Gira la fortuna","Monta la ruota della fortuna nel privé del club","club",2500,1,s=>Math.Min(1,Put(s,"club","wheel")),"Quando gira quella ruota si gira tutta la sala. Il Barone la voleva per il Royal. Peccato."),
  M(Baron,"In cima al viale","Compra il Fortuna Palace","palace",5000,1,s=>Yes(s.Has("palace")),"Tre piani in cima al viale di Borgo Grotta, licenza vera. Lo costruivo per tenervi d'occhio, voi del borgo. Ma lei mi ha svuotato i tavoli e il cantiere costa. Centoventimila dollari e non se ne parla più. Suo zio sarebbe insopportabile."),
  M(Nives,"Tre piani di luci","Arreda il Palace con 15 pezzi","palace",2000,15,s=>Venues.Goods.Keys.Sum(g=>s.Number(Venues.All[5],g)),"A terra le slot e la ruota, al primo i tavoli, al secondo il poker e la vista. Scegli i colori, il nome sull'insegna, tutto. Niente più tende, niente più retri."),
  M(Nives,"La squadra","Fai lavorare 8 persone al Palace","palace",2500,8,s=>s.Staff.Count(w=>w.Place=="palace"),"Un posto così non si tiene in piedi in due. Croupier, manager, bodyguard: spostali dagli altri locali o assumine di nuovi. E dai un giorno libero a me."),
  M(Baron,"L'ultima mano","Prendi il controllo di 3 quartieri","palace",10000,3,s=>s.Held3(),"Ha la gente, ha la vista, ha persino i miei croupier. Prenda anche i quartieri e la finiamo qui. Suo zio non ha mai capito che non era questione di fortuna: era questione di chi teneva le carte."),
  M(Baron,"Al suo tavolo","Batti il Barone a blackjack, al Royal: primo a tre mani","@duello",0,1,s=>s.Done("duel"),"Tre quartieri. Complimenti. Resta un tavolo solo, quello dove suo zio ha perso tutto. Cinquemila di posta, primo a tre mani. L'avverto: io baro. Se mi vede la mano nella manica, lo dica ad alta voce. Se si sbaglia, la mano è mia.")};
 /// <summary>Secondarie: compaiono quando hanno senso, al massimo tre alla volta.</summary>
 public static readonly Mission[] Sides={
  X(Rosa,"Vuoto a rendere","Raccogli 15 cose da terra","",5,15,s=>s.Done("can")),
  X(Gino,"Due assi e quattro ruote","Compra lo skateboard al banco dei pegni","pawn",5,1,s=>Yes(s.Has("skate")),s=>s.HasPhone),
  X(Gino,"Serie fortunata","Vinci 3 mani di fila","alley",15,1,s=>s.Done("streak3")),
  X(Rosa,"Un letto vero","Compra il letto: al tavolo nella grotta, o dal telefono in Arredi, Caverna","@desk",15,1,s=>Yes(s.Has("bed1")),s=>s.HasPhone),
  X(Gino,"Ferri del mestiere","Compra il piede di porco ai pegni","pawn",10,1,s=>s.Held("crowbar"),s=>s.HasPhone),
  X(Gino,"Spesa notturna","Svaligia il minimarket dopo la chiusura","market",30,1,s=>s.Done("rob"),s=>s.Held("crowbar")>0),
  X(Rosa,"Dall'altra parte","Attraversa la baia e visita Riva d'Oro","",15,1,s=>s.Done("t_riva"),s=>s.HasPhone),
  X(Gino,"Due ruote","Compra il motorino da Auto Sprint","cars",30,1,s=>Yes(s.Has("Scooter")),s=>s.Has("laundry")),
  X(Nives,"Sorrisi","Incassa $60 dai curiosi","alley",20,60,s=>s.Done("side"),s=>s.Done("won")>6),
  X(Nives,"Fuori di qui","Butta fuori un cliente molesto","",40,1,s=>s.Done("bounce"),s=>s.Back(Venues.All[0])),
  X(Rosa,"A quattro ruote","Compra la tua prima auto","cars",50,1,s=>Yes(s.Car),s=>s.Has("Scooter")),
  X(Gino,"Dove la porto?","Completa 3 corse in taxi","",30,3,s=>s.Done("taxi"),s=>s.Car),
  X(Nives,"Un tocco di stile","Cambia i colori di un retro","",40,1,s=>s.Done("theme"),s=>s.Back(Venues.All[0])),
  X(Gino,"Prestigio","Nascondi tutto durante una visita della polizia","",130,1,s=>s.Done("hidden"),s=>s.Done("raid")>0),
  X(Rosa,"Alza la voce","Assumi un palo","",50,1,s=>s.Hired("Palo"),s=>s.Has("garage")),
  X(Gino,"Vetro sottile","Svaligia la gioielleria","jewel",170,1,s=>s.Done("jewel"),s=>s.Done("rob")>1),
  X(Nives,"Banco pieno","Dirigi 25 mani da croupier","",200,25,s=>s.Done("dealt"),s=>s.Done("dealt")>4),
  X(Gino,"Magazziniere","Sposta 10 casse col furgone","depot",300,10,s=>s.Done("unload"),s=>s.Has("Van")),
  X(Nives,"Il nome sull'insegna","Scegli il nome del tuo casinò","palace",500,1,s=>s.Done("name"),s=>s.Has("palace")),
  X(Rosa,"Come un signore","Compra la Sprint GT","cars",500,1,s=>Yes(s.Has("CarSport")),s=>s.Has("gym")),
  X(Rosa,"Posta dello zio","Trova gli 8 biglietti dello zio, sparsi per la città","",150,8,s=>s.Done("note"),s=>s.Done("note")>0||s.Day>2),
  X(Rosa,"Pistacchio","Parla col gelataio vicino alla ruota panoramica","",250,1,s=>s.Done("ledger"),s=>s.Done("note")>=8),
  X(Nives,"Cartolina","Scopri tutti i 14 luoghi della città","",300,14,s=>s.Done("find"),s=>s.Done("find")>=3),
  X(Baron,"Tutto il tavolo","Controlla tutti e sei i quartieri","palace",60000,6,s=>s.Held3(),s=>s.Current==null),
  X(Nives,"Fatte in casa","Compra una stampante dal Principale e produci 500 fiches nel vecchio magazzino","@lab",250,500,s=>s.Done("made"),s=>s.Has("garage"))};
}
}
