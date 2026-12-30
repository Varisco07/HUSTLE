using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
public sealed class Talent {public string Id,Name,Text,Icon;}
public sealed class News {public string Title,Text;public float Crowd=1,Income=1,Offer=1,Cool=1;}
/// <summary>Imprevisto con due strade. Gli esiti restituiscono la frase da mostrare.</summary>
public sealed class Dilemma {public string Id,Who,Title,Text,A,B;public Func<Sim,bool> When;public Func<Sim,Random,string> Left,Right;}
public sealed class Dare {public string Text,Key;public int Need,Money;}
public sealed class District {public string Id,Name,Text;public int Price,Income;public float Heat;}
public sealed class Trophy {public string Name,Text;public Func<Sim,bool> Won;}
/// <summary>Contenuti che fanno girare le giornate: talenti, notizie, imprevisti, sfide, quartieri, traguardi.</summary>
public static class Fate {
 public static readonly Talent[] Talents={
  new Talent{Id="mano",Name="Mano svelta",Text="Finestra del trucco più larga del 14%"},
  new Talent{Id="bronzo",Name="Faccia di bronzo",Text="I clienti ti fissano meno le mani"},
  new Talent{Id="voce",Name="Parlantina",Text="Due curiosi in più e offerte +12%"},
  new Talent{Id="occhio",Name="Occhio clinico",Text="Leggi i clienti: agenti, memoria, tasche"},
  new Talent{Id="conti",Name="Contabile",Text="Tutte le attività rendono il 9% in più"},
  new Talent{Id="ombra",Name="Ombra",Text="Colpi: meno sospetto, bottino +15%"},
  new Talent{Id="amici",Name="Buoni agganci",Text="Tangenti e ricettatore più generosi"},
  new Talent{Id="volante",Name="Volante",Text="Auto più veloci, lavoretti pagati +20%"}};
 public static readonly News[] Papers={
  new News{Title="Giornata tranquilla",Text="Nessuna notizia, che è già una notizia."},
  new News{Title="Festa di quartiere",Text="Banda, frittelle e gente ovunque. I tavolini vanno a ruba.",Crowd=1.6f,Offer=1.15f},
  new News{Title="Nave da crociera in porto",Text="Tremila turisti con la mancia facile invadono il Corso.",Crowd=1.3f,Offer=1.4f},
  new News{Title="Bruni in prima pagina",Text="L'ispettrice promette pugno di ferro. Oggi il sospetto cala piano.",Cool=.45f},
  new News{Title="Giorno di paga in fabbrica",Text="Tasche piene e voglia di divertirsi: le sale incassano di più.",Income=1.35f,Offer=1.1f},
  new News{Title="Sciopero dei trasporti",Text="Poca gente in giro. Chi c'è, però, non ha fretta.",Crowd=.6f,Income=.85f},
  new News{Title="Derby cittadino",Text="Tutti allo stadio fino a sera, poi tutti a scommettere.",Income=1.2f,Crowd=.9f},
  new News{Title="Scandalo al municipio",Text="La polizia ha altro a cui pensare. Il sospetto cala in fretta.",Cool=2},
  new News{Title="Il Barone rilancia",Text="Champagne gratis al Royal: oggi le altre sale piangono.",Income=.75f},
  new News{Title="Mercatino dell'antiquariato",Text="Collezionisti e curiosi: occhi buoni e portafogli gonfi.",Offer=1.3f}};
 static string Pick(bool ok,string a,string b)=>ok?a:b;
 public static readonly Dilemma[] Dilemmas={
  new Dilemma{Id="cane",Who=Tale.Rosa,Title="Quattro zampe",Text="Un cane spelacchiato si è infilato nella grotta e dorme sulla mia coperta. Lo teniamo?",A="Lo teniamo",B="Portalo al canile",When=s=>true,
   Left=(s,r)=>{s.Give("cash",-12);s.Give("xp",40);return "Si chiama Jolly. Mangia per tre, ma abbaia ai poliziotti.";},Right=(s,r)=>{s.Give("cash",15);return "Il canile ringrazia con una piccola mancia. Rosa ti tiene il muso.";}},
  new Dilemma{Id="baro",Who=Tale.Nives,Title="Un baro al tavolo sei",Text="Un tizio segna le carte da un'ora. È bravo, quasi elegante. Che faccio?",A="Assumilo",B="Fuori dalla porta",When=s=>s.Hall,
   Left=(s,r)=>{bool ok=r.Next(3)>0;s.Give("cash",ok?420:-260);return Pick(ok,"Conosce ogni trucco: ne ha già smascherati altri due.","È sparito con l'incasso del tavolo. Elegante fino alla fine.");},Right=(s,r)=>{s.Give("xp",50);s.Give("heat",-4);return "Gli altri clienti hanno visto. La sala adesso si sente sicura.";}},
  new Dilemma{Id="busta",Who=Tale.Bruni,Title="Una busta anonima",Text="Mi è arrivata una busta con le sue foto al tavolino. Posso perderla. Le carte si perdono, in questo ufficio.",A="Offri $150 in beneficenza",B="Non so di cosa parla",When=s=>s.Heat>.25f&&s.Cash>=150,
   Left=(s,r)=>{s.Give("cash",-150);s.Give("heat",-25);return "La busta è finita nel trita-documenti. Che sbadata.";},Right=(s,r)=>{bool ok=r.Next(2)==0;s.Give("heat",ok?0:15);s.Give("xp",45);return Pick(ok,"Le foto erano sfocate. Ti è andata bene.","Le foto erano nitidissime. Adesso ti seguono.");}},
  new Dilemma{Id="lampadario",Who=Tale.Gino,Title="Caduto da un camion",Text="Ho un furgone di roba d'arredo. Provenienza: non chiedere. $300 e te lo scarico stanotte.",A="Prendi tutto",B="Stavolta passo",When=s=>s.Hall&&s.Cash>=300,
   Left=(s,r)=>{s.Give("cash",-300);bool ok=r.Next(4)>0;s.Give(ok?"palm":"heat",ok?2:18);s.Give("cash",ok?260:0);return Pick(ok,"Palme vere e una partita di bicchieri buoni. Affare fatto.","Il camion era della questura. Ottimo, Gino.");},Right=(s,r)=>{s.Give("xp",25);return "Gino alza le spalle: «Peggio per te, erano bellissime».";}},
  new Dilemma{Id="vecchietta",Who=Tale.Rosa,Title="La signora del terzo piano",Text="La signora Ada ha perso al tuo tavolo i soldi della bolletta. Piange in lavanderia.",A="Restituisci $40",B="Il gioco è gioco",When=s=>s.Cash>=40,
   Left=(s,r)=>{s.Give("cash",-40);s.Give("heat",-10);s.Give("xp",60);return "Ada racconta a tutti che siete brave persone. Ed è peggio di una pubblicità.";},Right=(s,r)=>{s.Give("heat",6);return "Ada racconta a tutti che siete dei mostri. Ha una bella voce.";}},
  new Dilemma{Id="giornalista",Who=Tale.Bruni,Title="Un'intervista",Text="Una giornalista fa domande sul Corso. Se parla con lei, scriverà. Se non parla, scriverà lo stesso.",A="Racconta la favola",B="Porta chiusa",When=s=>s.Has("laundry"),
   Left=(s,r)=>{bool ok=r.Next(3)>0;s.Boost(ok?1.3f:.9f);s.Give("heat",8);return Pick(ok,"«La lavanderia col cuore»: la fila arriva all'angolo.","«Bucato sporco»: il titolo non aiuta.");},Right=(s,r)=>{s.Give("heat",-5);return "L'articolo parla di un gatto. Meglio così.";}},
  new Dilemma{Id="barone",Who=Tale.Baron,Title="Una partita privata",Text="Solo io e lei, una mano, trecento dollari. Suo zio non ha mai saputo dirmi di no.",A="Accetto",B="Non oggi",When=s=>s.Story>9&&s.Cash>=300,
   Left=(s,r)=>{bool ok=r.Next(100)<48;s.Give("cash",ok?300:-300);s.Give("xp",ok?120:30);return Pick(ok,"Il Barone posa le carte e sorride con una sola metà della bocca.","«Buon sangue non mente», dice, e raccoglie le fiches.");},Right=(s,r)=>"«Saggio. O pavido. Lo scopriremo.»"},
  new Dilemma{Id="gemello",Who=Tale.Gino,Title="Il cugino di Gino",Text="Mio cugino ha un sistema infallibile per la roulette. Gli servono $200. Raddoppia in un'ora, giura.",A="Dagli i soldi",B="Neanche morto",When=s=>s.Cash>=200,
   Left=(s,r)=>{bool ok=r.Next(4)==0;s.Give("cash",ok?400:-200);return Pick(ok,"Incredibile: è tornato. E con i soldi.","È tornato senza soldi, senza scarpe e con un nuovo sistema.");},Right=(s,r)=>{s.Give("xp",30);return "Il cugino ha perso i soldi di qualcun altro. Sospiri di sollievo.";}},
  new Dilemma{Id="blackout",Who=Tale.Nives,Title="Buio in sala",Text="È saltata la corrente in tutto il Corso. La gente è al buio con le fiches in mano.",A="Candele e musica",B="Tutti a casa",When=s=>s.Hall,
   Left=(s,r)=>{s.Boost(1.5f);s.Give("xp",60);s.Give("heat",5);return "La serata a lume di candela diventa leggenda. Ne chiedono un'altra.";},Right=(s,r)=>{s.Boost(.8f);s.Give("heat",-6);return "Cassa salva, atmosfera un po' meno.";}},
  new Dilemma{Id="apprendista",Who=Tale.Rosa,Title="Mani giovani",Text="Un ragazzino guarda il tuo tavolino da tre giorni. Ha già capito metà dei trucchi. Vuole imparare.",A="Insegnagli",B="Mandalo a scuola",When=s=>s.Done("won")>=8,
   Left=(s,r)=>{s.Give("xp",110);s.Give("heat",4);return "Spiegando si impara. Lui, intanto, ti ha vuotato una tasca.";},Right=(s,r)=>{s.Give("heat",-8);s.Give("xp",20);return "Sua madre ti porta una torta. È buonissima.";}},
  new Dilemma{Id="ispezione",Who=Tale.Bruni,Title="Ispezione sanitaria",Text="Domani passa l'ufficio igiene in lavanderia. Lo dico per dovere, e perché il caffè era buono.",A="Pulisci tutta la notte",B="Paga il funzionario",When=s=>s.Hall,
   Left=(s,r)=>{s.Boost(.85f);s.Give("heat",-18);s.Give("xp",40);return "Si specchiano anche nei tubi. Il funzionario è quasi deluso.";},Right=(s,r)=>{int v=Math.Min(s.Cash,180);s.Give("cash",-v);s.Give("heat",-6);return "Il funzionario trova tutto pulitissimo, senza entrare.";}},
  new Dilemma{Id="cavallo",Who=Tale.Gino,Title="La soffiata",Text="Quinta corsa, cavallo numero sette. Me l'ha detto il fantino. Quello di un altro cavallo, ma un fantino.",A="Punta $100",B="Lascia perdere",When=s=>s.Cash>=100,
   Left=(s,r)=>{bool ok=r.Next(3)==0;s.Give("cash",ok?320:-100);return Pick(ok,"Ha vinto di un muso! Gino piange abbracciato a uno sconosciuto.","È arrivato. Il giorno dopo.");},Right=(s,r)=>"Il numero sette si è fermato a mangiare l'erba."},
  new Dilemma{Id="musicista",Who=Tale.Nives,Title="Un sax all'angolo",Text="Un sassofonista suona davanti alla sala. La gente si ferma, poi entra. Chiede $60 a serata.",A="Ingaggialo",B="Un po' di silenzio",When=s=>s.Hall&&s.Cash>=60,
   Left=(s,r)=>{s.Give("cash",-60);s.Boost(1.35f);s.Give("xp",40);return "Suona fino all'alba. Il Corso non ha mai avuto quell'aria.";},Right=(s,r)=>"Se n'è andato a suonare davanti al Royal. Ops."},
  new Dilemma{Id="valigia",Who=Tale.Gino,Title="La valigia",Text="Un tipo mi ha lasciato una valigia e non è più tornato. È pesante. Fa tic tac, ma piano.",A="Aprila",B="Nel fiume",When=s=>s.Day>2,
   Left=(s,r)=>{int k=r.Next(3);s.Give(k==0?"cash":k==1?"loot":"heat",k==0?350:k==1?200:12);return k==0?"Contanti e una sveglia. Il tipo doveva alzarsi presto.":k==1?"Orologi. Centinaia di orologi.":"Era dell'ispettrice. Un test. Non l'avete passato.";},Right=(s,r)=>{s.Give("heat",-3);return "Galleggia. Naturalmente galleggia.";}}};
 public static readonly Dare[] Dares={
  new Dare{Key="won",Need=4,Money=60,Text="Vinci 4 mani"},new Dare{Key="won",Need=8,Money=140,Text="Vinci 8 mani"},new Dare{Key="streak3",Need=1,Money=90,Text="Vinci 3 mani di fila"},new Dare{Key="side",Need=150,Money=80,Text="Incassa $150 dalla folla"},
  new Dare{Key="can",Need=8,Money=30,Text="Raccogli 8 lattine"},new Dare{Key="job",Need=2,Money=110,Text="Completa 2 consegne"},new Dare{Key="taxi",Need=2,Money=140,Text="Porta a destinazione 2 clienti"},new Dare{Key="coffee",Need=2,Money=25,Text="Bevi 2 caffè"},
  new Dare{Key="rob",Need=1,Money=120,Text="Metti a segno un colpo"},new Dare{Key="luck",Need=3,Money=90,Text="Vinci 3 puntate al Royal"},new Dare{Key="rich",Need=1,Money=130,Text="Spenna un riccone"},new Dare{Key="clean",Need=5,Money=100,Text="Vinci 5 mani senza farti scoprire"}};
 public static readonly District[] Districts={
  new District{Id="mercato",Name="Mercato vecchio",Text="Banchi, urla e tombola nel retro",Price=9000,Income=48,Heat=.004f},new District{Id="stazione",Name="Stazione",Text="Chi aspetta un treno, gioca",Price=16000,Income=82,Heat=.006f},
  new District{Id="porto",Name="Porto",Text="Marinai, dadi e poche domande",Price=28000,Income=140,Heat=.01f},new District{Id="universita",Name="Università",Text="Poker serio, soldi dei genitori",Price=42000,Income=200,Heat=.005f},
  new District{Id="lungolago",Name="Lungolago",Text="Terrazze, cocktail, baccarat",Price=70000,Income=320,Heat=.007f},new District{Id="collina",Name="Collina dei signori",Text="Il salotto buono. Era del Barone",Price=120000,Income=540,Heat=.012f}};
 public static readonly Trophy[] Trophies={
  new Trophy{Name="Il primo dollaro",Text="Raccogli una lattina",Won=s=>s.Done("can")>0},new Trophy{Name="Netturbino onorario",Text="Raccogli 60 lattine",Won=s=>s.Done("can")>=60},
  new Trophy{Name="Prestigiatore",Text="Vinci 25 mani",Won=s=>s.Done("won")>=25},new Trophy{Name="Leggenda del vicolo",Text="Vinci 150 mani",Won=s=>s.Done("won")>=150},
  new Trophy{Name="In serata",Text="Vinci 5 mani di fila",Won=s=>s.Done("best")>=5},new Trophy{Name="Intoccabile",Text="Vinci 10 mani di fila",Won=s=>s.Done("best")>=10},
  new Trophy{Name="Incantatore di folle",Text="Incassa $2.000 dai curiosi",Won=s=>s.Done("side")>=2000},new Trophy{Name="Pollo d'oro",Text="Spenna 10 ricconi",Won=s=>s.Done("rich")>=10},
  new Trophy{Name="Fegato",Text="Batti un agente in borghese",Won=s=>s.Done("cop")>0},new Trophy{Name="Beccato",Text="Fatti scoprire 5 volte",Won=s=>s.Done("caught")>=5},
  new Trophy{Name="Mattiniero",Text="Dormi 7 notti in grotta",Won=s=>s.Done("slept")>=7},new Trophy{Name="Insonnia",Text="Bevi 20 caffè",Won=s=>s.Done("coffee")>=20},
  new Trophy{Name="Corriere fidato",Text="Completa 15 consegne",Won=s=>s.Done("job")>=15},new Trophy{Name="Dove la porto?",Text="Completa 15 corse",Won=s=>s.Done("taxi")>=15},
  new Trophy{Name="Il colpo della vita",Text="Svaligia la gioielleria",Won=s=>s.Done("jewel")>0},new Trophy{Name="Attraversamento pericoloso",Text="Fatti investire 3 volte",Won=s=>s.Done("hurt")>=3},
  new Trophy{Name="Padroni di casa",Text="Apri il primo retro",Won=s=>s.Hall},new Trophy{Name="Il Palace",Text="Compra il casinò su tre piani",Won=s=>s.Has("palace")},
  new Trophy{Name="Tutto esaurito",Text="Riempi ogni posto di un locale",Won=s=>s.Mine.Any(v=>v.Room.All(r=>s.Number(v,r.Key)>=r.Value))},new Trophy{Name="Croupier onorario",Text="Dirigi 50 mani",Won=s=>s.Done("dealt")>=50},
  new Trophy{Name="Niente da vedere",Text="Nascondi tutto alla polizia 3 volte",Won=s=>s.Done("hidden")>=3},new Trophy{Name="Traslochi",Text="Scarica 25 casse",Won=s=>s.Done("unload")>=25},
  new Trophy{Name="Fortuna del principiante",Text="Vinci 25 puntate al Royal",Won=s=>s.Done("luck")>=25},new Trophy{Name="Decisioni difficili",Text="Affronta 10 imprevisti",Won=s=>s.Done("choice")>=10},
  new Trophy{Name="Mezza città",Text="Controlla 3 quartieri",Won=s=>s.Held3()>=3},new Trophy{Name="L'impero",Text="Controlla tutti i quartieri",Won=s=>s.Held3()>=6},
  new Trophy{Name="Milionario",Text="Incassa un milione in totale",Won=s=>s.Earned>=1000000},new Trophy{Name="Il banco",Text="Porta a termine la storia",Won=s=>s.Current==null}};
}
}
