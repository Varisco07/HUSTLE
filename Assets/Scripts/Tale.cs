using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Una tappa della storia: chi scrive, cosa dice, cosa serve per chiuderla.</summary>
public sealed class Mission {
 public string Who,Title,Task,Text,Place;
 public int Reward,Need=1;
 public Func<Sim,int> Count;
 public int Progress(Sim s)=>Math.Min(Need,Math.Max(0,Count(s)));
 public bool Met(Sim s)=>Count(s)>=Need;
}
/// <summary>Storia principale, dalla grotta al Royal. Le condizioni leggono solo lo stato comune.</summary>
public static class Tale {
 static int Yes(bool b)=>b?1:0;
 static Mission M(string who,string title,string task,string place,int reward,int need,Func<Sim,int> count,string text)=>
  new Mission{Who=who,Title=title,Task=task,Place=place,Reward=reward,Need=need,Count=count,Text=text};
 public const string Rosa="Zia Rosa",Bruni="Ispettrice Bruni",Baron="Il Barone",Gino="Gino il Lesto",Nives="Nives";
 public static readonly Mission[] Missions={
  M(Rosa,"Dal fondo","Raccogli 5 lattine in giro","",10,5,s=>s.Done("can"),"Benvenuto nella grotta, nipote. Sì, gocciola. Tuo zio ci ha cresciuto un impero, poi se l'è giocato al Royal in una notte sola. Raccatta qualche lattina: il primo dollaro è quello che pesa di più."),
  M(Rosa,"Mani veloci","Tieni 3 mani ai tre bicchieri nel vicolo","alley",20,3,s=>s.Done("hand"),"Il tavolino di tuo zio è ancora nel vicolo. Mostra il dado, mescola, lasciali guardare. Più gente si ferma, più soldi girano. E ricorda: il banco sorride sempre."),
  M(Gino,"Il trucco","Vinci 4 mani in totale","alley",30,4,s=>s.Done("won"),"Ti ho visto lavorare, socio. Premi Q al momento giusto e il dado cambia casa. Ma occhio a chi ti fissa le mani senza battere ciglio: quello non è un cliente."),
  M(Rosa,"Una notte asciutta","Dormi nella caverna","cave",15,1,s=>s.Done("slept"),"Torna a dormire quando fa buio. Chi lavora stanco si fa beccare. Col sonno si calma anche la voce che gira su di te."),
  M(Gino,"Ferri del mestiere","Compra il piede di porco al banco dei pegni","pawn",0,1,s=>s.Held("crowbar"),"Vuoi crescere? Passa dal banco dei pegni e chiedi di vedere cosa tiene sotto il bancone. Di' che ti manda Gino. Anzi, no: non dirlo."),
  M(Gino,"Spesa notturna","Svaligia il minimarket dopo la chiusura","market",40,1,s=>s.Done("rob"),"Il minimarket chiude alle otto. Dopo quell'ora la serratura è più un consiglio che un divieto. La merce portala ai pegni, non tenerla in tasca."),
  M(Rosa,"Panni puliti","Compra la lavanderia","laundry",80,1,s=>Yes(s.Has("laundry")),"La vecchia lavanderia sul Corso è in vendita. Davanti le vecchiette fanno il bucato, dietro… dietro c'è una porta. Tuo zio la chiamava il suo piano pensione."),
  M(Bruni,"Occhi addosso","Offri un caffè a te stesso e fai calare la tensione","cafe",20,1,s=>s.Done("coffee"),"Sono l'ispettrice Bruni. In quel vicolo passa troppa gente contenta quando arriva e troppo poca quando se ne va. La tengo d'occhio. Si rilassi, beva un caffè. Io ne bevo sei."),
  M(Rosa,"La porta sul retro","Apri la sala clandestina","laundry",150,1,s=>Yes(s.Has("backroom")),"È ora di aprire quella porta. Rende bene, ma fa rumore. Se il sospetto sale troppo Bruni entra senza bussare, e non per fare il bucato."),
  M(Baron,"Un invito","Vinci una puntata al Royal","royal",100,1,s=>s.Done("luck"),"Il nipote di quel gran perdente, in città? Che tenerezza. Venga al Royal, le offro da bere. Suo zio si sedeva sempre allo stesso tavolo. Glielo tengo caldo."),
  M(Nives,"La Sala Fortuna","Compra Sala Fortuna","fortuna",300,1,s=>Yes(s.Has("fortuna")),"Ciao, sono Nives. Facevo la croupier al Royal, finché il Barone ha deciso che sorridevo troppo ai clienti. La sala sul Corso è vuota: compratela, e io vi insegno il resto."),
  M(Nives,"Luci accese","Metti almeno 5 macchine o tavoli in sala","fortuna",250,5,s=>new[]{"slot","blackjack","roulette","baccarat"}.Sum(s.Number),"Una sala vuota è solo una stanza triste. Apri il telefono, c'è il catalogo: slot lungo i muri, tavoli al centro. Consegna in giornata, montaggio compreso."),
  M(Nives,"Gente giusta","Assumi 3 dipendenti","fortuna",250,3,s=>s.Staff.Count,"I tavoli non si dirigono da soli. Un croupier per tavolo, un manager che li tenga svegli e qualcuno grosso alla porta. Leggi bene i difetti: uno che ruba costa più di uno lento."),
  M(Nives,"Con stile","Arreda la sala con 4 pezzi e scegli un tema","fortuna",300,5,s=>Math.Min(4,Sim.Charm.Keys.Sum(s.Number))+Yes(s.Done("theme")>0),"Adesso le palme, i lampadari, i colori. La gente perde volentieri solo dove si sente ricca."),
  M(Gino,"Vetro sottile","Svaligia la gioielleria","jewel",400,1,s=>s.Done("jewel"),"È il colpo della vita, socio. Di notte, col tagliavetro, senza fretta. Poi basta così, te lo giuro. Lo dico ogni volta."),
  M(Baron,"Il conto","Arriva a 40.000 dollari in cassa","fortuna",0,40000,s=>s.Cash,"Complimenti, la sua saletta mi ha portato via metà dei tavoli. Facciamola finita: quarantamila dollari sul tavolo di suo zio. Se li ha, il Royal ha trovato il suo erede. Se non li ha, si rifà una vita con le lattine."),
  M(Rosa,"Siete il banco","Prendi la Sprint GT e fai un giro in città","cars",1000,1,s=>Yes(s.Has("CarSport")),"Tuo zio piangerebbe. Di gioia, credo, con lui non si capiva mai. Ora fatti un giro con una macchina come si deve e suona sotto le finestre del Barone. Da parte mia."),
  M(Nives,"Oltre il Corso","Prendi il controllo di 2 quartieri","fortuna",2000,2,s=>s.Held3(),"La sala va da sola, ormai. Ma la città è grande e il Barone ne tiene ancora metà. Apri il telefono, guarda la mappa dei quartieri: si comincia dal mercato e si finisce in collina."),
  M(Bruni,"Resa dei conti","Batti un agente in borghese con le tue mani","alley",1500,1,s=>s.Done("cop"),"Metto i miei agenti migliori davanti al suo tavolino. Se riesce a ingannare anche loro, straccio il fascicolo e le offro io il caffè. Il settimo della giornata."),
  M(Baron,"L'ultima mano","Controlla tutti e sei i quartieri","royal",25000,6,s=>s.Held3(),"Ha preso il mercato, il porto, persino la collina dove sono nato. Resta solo il mio tavolo. Venga, si sieda dalla parte giusta. Suo zio non ha mai capito che non era questione di fortuna: era questione di chi teneva le carte.")};
}
}
