using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>
/// Il Barone gioca contro di voi: più crescete, più si muove. Ogni mossa ha una risposta che si fa in strada, non un bottone.
/// Alla fine lo si batte al suo tavolo.
/// </summary>
public sealed partial class Sim {
 public const string BaronRoom="barone";
 /// <summary>Mossa in corso, locale colpito e quando finisce da sola.</summary>
 public string Plot{get;private set;}="";public string PlotAt{get;private set;}="";public float PlotEnd{get;private set;}
 /// <summary>Nome, cosa scrive il Barone, cosa si può fare.</summary>
 public static readonly Dictionary<string,(string name,string says,string todo)> Schemes=new Dictionary<string,(string,string,string)>{
  {"strillone",("Lo strillone","Ho mandato un amico a tenerle compagnia. Ha una bella voce.","Un uomo del Barone grida che bari: meno gente ai bicchieri. Trovalo e fallo smettere")},
  {"esca",("Clienti rubati","I suoi clienti sono persone deliziose. Li ho invitati da me.","Un uomo del Barone dirotta i clienti davanti al locale. Mandalo via")},
  {"champagne",("Champagne gratis","Stasera al Royal offro io. A tutti. Anche ai suoi.","Il Royal offre da bere e le tue sale rendono meno. Vinci 3 puntate al Royal per rovinargli la festa")},
  {"soffiata",("La soffiata","Ho fatto due chiacchiere con la questura. Parlavamo di lei.","Bruni ti tiene d'occhio e il sospetto non scende. Compra un mazzo per lei al banco dei fiori")}};
 public int Defied=>Done("defied");
 /// <summary>Il Barone fa una mossa adatta a quanto siete grandi. Una alla volta.</summary>
 bool Scheme(){
  if(Plot!=""||Done("baron0")==0||Done("duel")>0)return false;var able=new List<string>{"strillone"};var open=Mine.Where(v=>!v.Palace&&Reopens(v)==0).ToList();if(open.Count>0)able.Add("esca");if(open.Any(v=>Machines(v)>1)){able.Add("champagne");able.Add("esca");}if(Heat>.12f)able.Add("soffiata");
  Plot=able[random.Next(able.Count)];if(Done("plots")==0)Plot="strillone";Mark("plots");PlotAt=Plot=="esca"?open[random.Next(open.Count)].Id:"";PlotEnd=Now+(Plot=="champagne"?700:480);if(Plot=="champagne")Stat["bubbly"]=Done("luck");
  var s=Schemes[Plot];Write(BaronRoom,Tale.Baron,s.says);Say("Il Barone si muove: "+s.name.ToLowerInvariant());return true;
 }
 /// <summary>La mossa è finita: per mano vostra, o perché si è stancato.</summary>
 void Foiled(bool yours){if(Plot=="")return;string was=Plot;Plot="";PlotAt="";if(!yours){Write(BaronRoom,Tale.Baron,"Per oggi basta così. Domani, forse, ricomincio.");return;}
  Mark("defied");Mark("cuore");int prize=30+Mine.Count()*60;Gain(prize);Write(BaronRoom,Tale.Baron,new[]{"Touché. Mi costa più del previsto, lei.","Suo zio non avrebbe osato. O non ci avrebbe pensato.","Le faccio i complimenti. Non ci si abitui."}[random.Next(3)]);Say(Schemes[was].name+": risolto  ·  +$"+prize);}
 void Plots(){
  if(Plot=="champagne"&&Done("luck")-Done("bubbly")>=3)Foiled(true);if(Plot!=""&&Now>=PlotEnd)Foiled(false);
  if(Plot=="esca"&&Hired(Venues.Find(PlotAt),"Bodyguard")>0&&PlotEnd-Now<420){Say(Staff.First(w=>w.Role=="Bodyguard"&&w.Place==PlotAt).Name+" ha fatto sloggiare l'uomo del Barone");Foiled(true);}
  // si fa vivo ogni tre giorni circa, più spesso se gli state portando via la città
  if(Plot==""&&!asleep&&Minute>10*60&&Minute<20*60&&random.Next(1000)<9+Mine.Count()*2+Turf.Count*2)Scheme();
 }
 /// <summary>Quanto pesa la mossa in corso su un locale.</summary>
 float Squeeze(Venue v)=>Plot=="champagne"?.72f:Plot=="esca"&&PlotAt==v.Id?.5f:1;
 /// <summary>Posta della sfida finale: chi perde la paga, poi si può riprovare.</summary>
 public const int DuelStake=5000;public const int DuelWins=3;
 bool Versus(string[] a){
  string w=a.Length>1?a[1]:"";
  switch(a[0]){
   case "baron":{ // i tre incontri: quello che si risponde pesa su come vi vede la città
     int i=w=="0"?0:w=="1"?1:w=="2"?2:-1;if(i<0||Done("baron"+i)>0)return false;Mark("baron"+i);bool bold=a.Length>2&&a[2]=="1";Mark(bold?"bold":"polite");if(bold)Mark("cuore");else Warm(-.05f);
     Write(BaronRoom,Tale.Baron,i==0?(bold?"Ha carattere, il nipote. Mi segno il numero.":"Educato. Suo zio non lo era mai."):i==1?(bold?"Una lavanderia. Che tenerezza. Pulita, mi raccomando.":"Accetti un consiglio: resti piccolo."):bold?"D'accordo. Allora si gioca.":"La cortesia è una bella maschera. La conosco bene.");return true;}
   case "foil":if(Plot!=w||w!="strillone"&&w!="esca")return false;Foiled(true);return true;
   case "duel":{ // open: si mette la posta; win: chi vince si riprende la posta e chiude la partita
     if(w=="open"){if(Current==null||Current.Count(this)>0||Current.Place!="@duello"||duelling)return false;if(!Either(DuelStake,"Sfida al Barone"))return false;duelling=true;return true;}
     if(!duelling)return false;duelling=false;if(w=="win"){Mark("duel");Reward(DuelStake*2);Say("Hai battuto il Barone al suo tavolo");return true;}if(w=="lose"){Mark("duellost");Write(BaronRoom,Tale.Baron,"Ci ha provato. Il tavolo resta lì, se le tornano le dita.");return true;}return false;}
  }
  return false;
 }
 bool duelling;
}
}
