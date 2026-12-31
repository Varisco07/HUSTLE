using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
namespace Hustle {
/// <summary>Un articolo truccato: materiale, macchina che lo fa, prezzo e tempo di un operaio.</summary>
public sealed class Ware {public string Id,Name,Many,Raw,Tool,ToolText,Icon;public int RawCost,ToolCost,Price;public float Minutes;}
/// <summary>Qualcuno che compra: dove si fa trovare, cosa gli piace, come scrive.</summary>
public sealed class Buyer {public string Id,Name,Place,Likes;public int Seed,Sex;public string[] Ask;public string Happy,Angry;}
/// <summary>Una richiesta in chat. Stato: 0 aspetta risposta, 1 accettata, 2 in mano al corriere.</summary>
public sealed class Order {public int Id,Qty,Min,Pay,State;public string Who,Ware;public float From,To,Sent;public bool Haggled;}
/// <summary>Un messaggio: conversazione, chi scrive (vuoto se siete voi), testo e minuto.</summary>
public sealed class Chat {public string Room,From,Text;public float At;}
/// <summary>Catalogo del laboratorio nella grotta e rubrica dei clienti.</summary>
public static class Shady {
 public static readonly Ware[] All={
  new Ware{Id="dadi",Name="Dadi pesati",Many="paia di dadi pesati",Raw="Dadi grezzi",Tool="Trapano da banco",ToolText="Fori, piombo e un po' di stucco: esce sempre il sei",Icon="w_dadi",RawCost=4,ToolCost=90,Price=34,Minutes=45},
  new Ware{Id="mazzi",Name="Mazzo segnato",Many="mazzi segnati",Raw="Mazzi nuovi",Tool="Pressa per carte",ToolText="Un puntino sul dorso, e il mazzo ti parla",Icon="w_mazzi",RawCost=9,ToolCost=480,Price=80,Minutes=70},
  new Ware{Id="gratta",Name="Gratta e vinci falsi",Many="blocchi di gratta e vinci falsi",Raw="Cartoncino",Tool="Stampante",ToolText="Vincono tutti. Sulla carta",Icon="w_gratta",RawCost=16,ToolCost=1500,Price=165,Minutes=100}};
 public static Ware Find(string id)=>All.FirstOrDefault(w=>w.Id==id);
 /// <summary>Punti d'incontro: coordinate della città, per i tempi dei corrieri.</summary>
 public static readonly Dictionary<string,(float x,float z,string name)> Spots=new Dictionary<string,(float,float,string)>{{"osteria",(-6,0,"davanti all'osteria")},{"market",(-31,14,"al minimarket")},{"cafe",(-11,14,"al Caffè Luna")},{"fashion",(31,14,"da Eleganza")},{"laundry",(-30,30,"davanti alla lavanderia")},{"gym",(18,30,"fuori dalla palestra")},{"cars",(17,59,"da Auto Sprint")},{"palace",(0,77,"sotto il Palace")},{"barber",(164,15,"dal barbiere, a Riva")},{"garage",(170,-25,"al porto, vicino all'officina")},{"club",(170,32,"fuori dal Luna Rossa")},{"pizzeria",(242,31,"in pizzeria, a Riva")},{"farmacia",(6,-8,"in farmacia, nel vicolo")}};
 static Buyer B(string id,string name,int sex,int seed,string place,string likes,string happy,string angry,params string[] ask)=>new Buyer{Id=id,Name=name,Sex=sex,Seed=seed,Place=place,Likes=likes,Happy=happy,Angry=angry,Ask=ask};
 /// <summary>In ordine di comparsa: i primi stanno vicino alla grotta, gli ultimi a Riva d'Oro.</summary>
 public static readonly Buyer[] Buyers={
  B("piero","Piero",0,11,"osteria","dadi","Sei uscito sei volte. Mio cognato non mi parla più. Grazie!","Ho aspettato un'ora. Al freddo. Coi dadi veri.","Ciao, sono Piero dell'osteria. Sabato cena coi suoceri: mi serve un dado che faccia sei.","Rivincita coi suoceri. Stavolta portano i loro dadi. Io porto i tuoi."),
  B("wanda","Wanda",1,23,"laundry","mazzi","Le ragazze non hanno sospettato niente. Sono le ragazze del '48.","Alla mia età non si fa aspettare una signora.","Tesoro, sono Wanda, quella del burraco. Mi serve un aiutino. Piccolo. Sul dorso.","Il torneo del burraco si avvicina e Ines bara. Io no. Io mi difendo."),
  B("don","Don Fausto",0,37,"cafe","gratta","La lotteria della parrocchia è stata un successo. Dio perdona, il tetto è rifatto.","Figliolo, ho pregato per te. Ma ho anche preso nota.","Sono Don Fausto. Serve per la lotteria del tetto. Il fine è buono, sul mezzo ci accordiamo.","Il tetto regge, le finestre no. Stessa roba dell'altra volta."),
  B("kevin","Kevin",0,41,"gym","dadi","Bro. BRO. Hanno pagato tutti la cena a me.","Bro non si fa così.","bro sono kevin della palestra. mi servono dadi che fanno vincere. tipo sempre","bro ancora dadi. quelli di prima li ha presi mia nonna e ora comanda lei"),
  B("ines","Ines",1,53,"market","mazzi","Wanda ha pianto. È stato bellissimo.","Racconterò tutto a Wanda. No, a Wanda no.","So che rifornisci Wanda. Voglio lo stesso mazzo. Uguale. E lei non deve saperlo.","Wanda ha cambiato strategia. Mi serve un mazzo nuovo, con un segno diverso."),
  B("tito","Tito il ragioniere",0,67,"cars","gratta","L'ufficio non ha mai avuto il morale così alto. Domani lo scoprono.","Ho segnato il ritardo a registro.","Buongiorno, ragionier Tito. Festa dell'ufficio, serve materiale beneaugurante. Non chieda.","Buongiorno. Il direttore si è licenziato convinto di aver vinto. Me ne servono altri."),
  B("marisa","Marisa",1,71,"fashion","dadi","Ho deciso chi porta fuori il cane per i prossimi due anni.","Il cane l'ho portato fuori io. Di nuovo.","Ciao! In casa decidiamo tutto coi dadi. Ecco, vorrei cominciare a decidere io.","Funziona fin troppo bene. Ora vogliono cambiare dadi: me ne servono di un altro colore."),
  B("lupo","Il Lupo",0,83,"farmacia","mazzi","Non ci siamo mai visti. Ottimo lavoro.","Il Lupo non aspetta.","Mi chiamano il Lupo. Mi serve un mazzo. Di notte. Cioè, quando puoi.","Il Lupo ha di nuovo fame. Di carte."),
  B("olga","Olga",1,97,"barber","gratta","I clienti ora danno la mancia prima ancora che inizi. Adoro.","Mi hai fatto fare una figura da phon.","Ciao, sono Olga, dal barbiere di Riva. Vorrei regalare fortuna ai clienti. Quella finta costa meno.","Un cliente è andato a incassare. Ho cambiato numero. Me ne mandi altri?"),
  B("ugo","Ugo del porto",0,103,"garage","dadi","I marinai hanno remato fino a Genova per la vergogna.","Qui si aspetta la marea, non te.","Ugo, porto di Riva. I marinai giocano a dadi e io perdo sempre. Capisci dove voglio arrivare.","È attraccata una nave intera. Portane tanti."),
  B("bianca","Bianca",1,113,"club","mazzi","La sala privata è caduta in un'ora. Ti devo un ballo.","Le luci si sono accese e tu non c'eri.","Bianca, Luna Rossa. C'è un tavolo privato e un tizio con troppi anelli. Mi serve un mazzo perfetto.","Un altro tizio, più anelli. Stesso mazzo."),
  B("alfio","Alfio",0,127,"pizzeria","gratta","Un gratta e vinci ogni pizza: fila fino al ponte!","La pizza si è raffreddata, e pure io.","Sono Alfio, della pizzeria. Idea: un gratta e vinci con ogni margherita. Pensaci tu.","Hanno mangiato 400 margherite. Ho finito il cartoncino e la mozzarella.")};
 public static Buyer Who(string id)=>Buyers.FirstOrDefault(b=>b.Id==id);
}
/// <summary>Il laboratorio: materiale, produzione, clienti in chat, consegne, squadra.</summary>
public sealed partial class Sim {
 public const string Lab="grotta";
 public static bool LabRole(string role)=>role=="Artigiano"||role=="Corriere";
 public bool Vacancy(string role)=>Crew(role).Count()<(role=="Artigiano"?Math.Min(3,Shady.All.Count(w=>Tool(w.Id))):2);
 public IEnumerable<Worker> Crew(string role)=>Staff.Where(w=>w.Place==Lab&&w.Role==role);
 /// <summary>Si apre quando i tre bicchieri cominciano a rendere.</summary>
 public bool LabOpen=>Done("won")>=4;
 public float Now=>Day*1440+Minute;
 /// <summary>Scaffale: "raw.dadi" il materiale, "dadi1".."dadi3" i pezzi finiti per qualità.</summary>
 public readonly Dictionary<string,int> Shelf=new Dictionary<string,int>();
 public readonly List<Order> Orders=new List<Order>();public readonly List<Chat> Chats=new List<Chat>();
 /// <summary>Casse in viaggio col furgoncino: articolo, quantità, quando arrivano.</summary>
 public readonly List<(string ware,int n,float at)> Freight=new List<(string,int,float)>();
 public bool AutoRaw{get;private set;}public bool AutoSell{get;private set;}int orderIds;float labIn;
 public bool Tool(string ware)=>Owned.Contains("t_"+ware);public bool AnyTool=>Shady.All.Any(w=>Tool(w.Id));
 public int Raw(string ware)=>Shelf.TryGetValue("raw."+ware,out int n)?n:0;
 /// <summary>Pezzi pronti sullo scaffale, tutti o da una qualità in su.</summary>
 public int Ready(string ware,int min=1){int n=0;for(int q=min;q<=3;q++)n+=Shelf.TryGetValue(ware+q,out int k)?k:0;return n;}
 public int Carried(string ware,int min=1){int n=0;for(int q=min;q<=3;q++)n+=Bag.TryGetValue("w_"+ware+q,out int k)?k:0;return n;}
 public int Goods=>Shady.All.Sum(w=>Carried(w.Id));
 /// <summary>Casse lasciate fuori dalla grotta, da portare dentro.</summary>
 public int Boxes1=>Done("boxes");
 public bool Knows(string buyer)=>Done("k_"+buyer)>0;public int Trust(string buyer)=>Math.Max(0,Math.Min(100,Done("tr_"+buyer)));
 void Trusted(string buyer,int d)=>Stat["tr_"+buyer]=Math.Max(1,Math.Min(100,Trust(buyer)+d));
 static void Add(Dictionary<string,int> d,string k,int n){int v=(d.TryGetValue(k,out int o)?o:0)+n;if(v>0)d[k]=v;else d.Remove(k);}
 static string Clean(string s)=>s.Replace(";",",").Replace("|","/").Replace("~","-").Replace("=",":");
 public void Write(string room,string from,string text){Chats.Add(new Chat{Room=room,From=from,Text=Clean(text),At=Now});if(Chats.Count>70)Chats.RemoveAt(0);}
 public const string Team="squadra";
 void Brief(string from,string text){Write(Team,from,text);Say(from+": "+text);}
 public static string Hourly(float at)=>((int)(at%1440)/60).ToString("00")+":"+((int)(at%60)/10)+"0";
 public static string Piece(Ware w,int n)=>n==1?(w.Id=="dadi"?"un paio di dadi pesati":w.Id=="mazzi"?"un mazzo segnato":"un blocco di gratta e vinci"):n+" "+w.Many;
 /// <summary>Un numero nuovo in rubrica: si ottiene giocando ai bicchieri, o da un cliente contento.</summary>
 bool Meet(string via){var next=Shady.Buyers.FirstOrDefault(b=>!Knows(b.Id));if(next==null)return false;Mark("k_"+next.Id);Trusted(next.Id,20);Mark("contact");Write(next.Id,next.Name,via);Say(next.Name+" ti ha lasciato il numero");return true;}
 /// <summary>Solo per le prove: un numero subito.</summary>
 public bool Shady1()=>Meet("Ciao.");
 /// <summary>Dopo una mano finita bene per il cliente, o pulita, capita che lasci il numero.</summary>
 void Chatty(bool caught){if(!LabOpen||!HasPhone||caught)return;int have=Shady.Buyers.Count(b=>Knows(b.Id));if(have==0||random.Next(100)<Math.Max(7,30-have*3))Meet("Ciao, abbiamo giocato prima. Bella mano. Magari ti scrivo.");}
 void Request(){
  var free=Shady.Buyers.Where(b=>Knows(b.Id)&&!Orders.Any(o=>o.Who==b.Id)).ToList();var made=Shady.All.Where(w=>Tool(w.Id)).ToList();if(free.Count==0||made.Count==0)return;var b=free[random.Next(free.Count)];
  var w=made.FirstOrDefault(q=>q.Id==b.Likes);if(w==null||random.Next(4)==0)w=made[random.Next(made.Count)];int trust=Trust(b.Id),qty=1+random.Next(3+trust/20),min=trust>70&&random.Next(3)==0?3:trust>35&&random.Next(2)==0?2:1;
  float from=(float)Math.Ceiling((Now+70+random.Next(120))/30)*30;if(from%1440>21*60||from%1440<9*60)from=(float)Math.Floor(from/1440+(from%1440>21*60?1:0))*1440+10*60+random.Next(6)*30;
  int pay=(int)(w.Price*qty*(1+trust*.004f)*(min==3?1.35f:min==2?1.12f:1)*(.92f+random.Next(20)*.01f));
  var o=new Order{Id=++orderIds,Who=b.Id,Ware=w.Id,Qty=qty,Min=min,Pay=pay,From=from,To=from+210,Sent=Now};Orders.Add(o);string where=Shady.Spots[b.Place].name;
  Write(b.Id,b.Name,(w.Id!=b.Likes?"":Done("ask_"+b.Id)==0?b.Ask[0]+" ":Done("sold_"+b.Id)>0&&random.Next(2)==0?b.Ask[1]+" ":new[]{"Ehi, ci sei? ","Rieccomi. ","Ho bisogno di te. "}[random.Next(3)])+"Mi servono "+Piece(w,qty)+(min==3?", ma perfetti":min==2?", fatti bene":"")+". Ci vediamo "+where+", "+(from-Now>1440||(int)(from/1440)>Day?"domani ":"")+"dalle "+Hourly(from)+" alle "+Hourly(o.To)+". Ti do $"+pay+".");Mark("ask_"+b.Id);
  if(AutoSell&&Ready(w.Id,min)-Orders.Where(q=>q.State>0&&q.Ware==w.Id).Sum(q=>q.Qty)>=qty)Accept(o,true);else if(!asleep)Say(b.Name+" ti ha scritto: "+Piece(w,qty)+", $"+pay);
 }
 void Accept(Order o,bool courier){o.State=courier?2:1;Mark("deal1");Write(o.Who,"",courier?"Affare fatto. Ti mando il mio corriere.":"Affare fatto. Ci vediamo lì.");}
 void Drop(Order o,int trust,string say){Orders.Remove(o);Trusted(o.Who,trust);var b=Shady.Who(o.Who);if(say!=null)Write(o.Who,b.Name,say);}
 /// <summary>Consegna chiusa: soldi, fiducia, e ogni tanto un amico a cui passare il numero.</summary>
 int Close(Order o,int quality,bool courier){
  int pay=quality<o.Min?o.Pay*6/10:o.Pay+(quality==3&&o.Min<3?o.Pay/8:0);var b=Shady.Who(o.Who);Drop(o,quality<o.Min?-6:4+quality*2,quality<o.Min?"Non è quello che avevo chiesto. Te ne do $"+pay+" e siamo pari.":b.Happy);
  Mark("sold",o.Qty);Mark("sold_"+o.Who);Mark("delivered");Learn(14+o.Qty*4);Warm(.012f*o.Qty);Earned+=pay;LastIncome+=pay;if(Trust(o.Who)>55&&random.Next(4)==0)Meet("Mi manda "+b.Name+". Dice che sei una persona di parola.");return pay;
 }
 /// <summary>Toglie i pezzi migliori fra quelli chiesti e restituisce la qualità peggiore consegnata.</summary>
 static int Take1(Dictionary<string,int> from,string prefix,string ware,int n,int min){int worst=3;foreach(int q in Enumerable.Range(min,4-min).Concat(Enumerable.Range(1,min-1).Reverse())){string k=prefix+ware+q;int have=from.TryGetValue(k,out int h)?h:0,use=Math.Min(have,n);if(use<1)continue;Add(from,k,-use);n-=use;worst=Math.Min(worst,q);if(n==0)break;}return worst;}
 /// <summary>Minuti di strada con lo skateboard: nove metri al secondo, con qualche curva.</summary>
 public static float Trip(string place){var s=Shady.Spots[place];double d=Math.Sqrt(s.x*s.x+(s.z+39)*(s.z+39));return (float)(d*1.3/9)+4;}
 /// <summary>Ogni dieci minuti di gioco: casse, scadenze, operai, corrieri.</summary>
 void Bench(float minutes){
  for(int i=Freight.Count-1;i>=0;i--)if(Now>=Freight[i].at){var f=Freight[i];Freight.RemoveAt(i);Add(Shelf,"box."+f.ware,f.n);Mark("boxes",(f.n+9)/10);Say("Il furgoncino ha lasciato le casse fuori dalla grotta");}
  foreach(var o in Orders.ToList()){
   if(o.State==0&&Now-o.Sent>150)Drop(o,-1,"Va bene, ho trovato altrove.");
   else if(o.State==1&&Now>o.To){Mark("late");Drop(o,-10,Shady.Who(o.Who).Angry);Say("Appuntamento saltato con "+Shady.Who(o.Who).Name);}
   else if(o.State==2&&Now>o.To&&!Staff.Any(w=>w.Job==o.Id)){Drop(o,-10,Shady.Who(o.Who).Angry);Brief("Squadra","Consegna saltata per "+Shady.Who(o.Who).Name+": mancavano i pezzi o le braccia");}}
  if(asleep&&Minute<7*60)return;
  foreach(var w in Crew("Corriere").ToList()){
   if(w.Job>0){var o=Orders.FirstOrDefault(q=>q.Id==w.Job);if(o!=null&&Now>=w.Until-Trip(Shady.Who(o.Who).Place)){int q0=(int)w.Work;string name=Shady.Who(o.Who).Name;int pay=Close(o,q0,true);Post(pay,"Consegne",Shared?w.Name:"");Brief(w.Name,"Fatto con "+name+", $"+pay);}if(Now>=w.Until){w.Job=0;w.Work=0;}continue;}
   if(w.Idle||Minute<8*60||Minute>23*60)continue;
   foreach(var o in Orders.Where(o=>o.State==2&&!Staff.Any(z=>z.Job==o.Id)).OrderBy(o=>o.To)){float trip=Trip(Shady.Who(o.Who).Place)*(w.Trait=="Veloce"?.8f:w.Trait=="Pigro"?1.25f:1);if(Now+trip<o.From||Now+trip>o.To||Ready(o.Ware)<o.Qty)continue;w.Work=Take1(Shelf,"",o.Ware,o.Qty,o.Min);w.Job=o.Id;w.Until=Now+trip*2;Write(Team,w.Name,"Parto per "+Shady.Who(o.Who).Name);break;}
  }
  foreach(var w in Crew("Artigiano").ToList()){
   if(w.Idle||Minute<8*60||Minute>22*60)continue;var busy=Crew("Artigiano").Where(z=>z!=w&&z.Job>0).Select(z=>z.Job).ToList();
   if(w.Job==0){var pick=Shady.All.Select((a,i)=>(a,i)).Where(q=>Tool(q.a.Id)&&!busy.Contains(q.i+1)&&Raw(q.a.Id)>0&&Ready(q.a.Id)<16).OrderBy(q=>Ready(q.a.Id)).FirstOrDefault();if(pick.a==null)continue;w.Job=pick.i+1;w.Work=0;Add(Shelf,"raw."+pick.a.Id,-1);}
   var made=Shady.All[Math.Min(3,w.Job)-1];w.Work+=minutes*(w.Trait=="Veloce"?1.3f:w.Trait=="Pigro"?.7f:1);if(w.Work<made.Minutes)continue;int q1=random.Next(100)<(w.Trait=="Onesto"||w.Trait=="Discreto"?45:22)?3:random.Next(100)<14?1:2;Add(Shelf,made.Id+q1,1);Mark("made");w.Job=0;w.Work=0;
  }
  foreach(var a in Shady.All){if(!Tool(a.Id)||Raw(a.Id)>2||Freight.Any(f=>f.ware==a.Id)||(Shelf.TryGetValue("box."+a.Id,out int inBox)&&inBox>0)||Crew("Artigiano").Count()==0||Done("low_"+a.Id)==Day)continue;Stat["low_"+a.Id]=Day;
   if(AutoRaw&&Ship(a,10))Write(Team,Crew("Artigiano").First().Name,a.Raw+": ho ordinato altri dieci pezzi");else Brief(Crew("Artigiano").First().Name,a.Raw+" quasi finiti: ordinali dal telefono");}
 }
 public static int Delivery(Ware w,int n)=>(int)Math.Ceiling(w.RawCost*n*1.15);
 bool Ship(Ware w,int n){if(!Charge(Delivery(w,n),"Fornitore"))return false;Freight.Add((w.Id,n,Now+45));return true;}
 /// <summary>Ogni ora: nuove richieste, e qualcuno che prova la merce proprio al vostro tavolo.</summary>
 void Market(){
  int known=Shady.Buyers.Count(b=>Knows(b.Id));if(HasAnyPhone&&AnyTool&&Minute>=8*60&&Minute<22*60&&Orders.Count(o=>o.State==0)<4&&Orders.Count<8&&(Done("delivered")==0&&Orders.Count==0||random.NextDouble()<Math.Min(.85,.4+.07*known)))Request();
  if(Done("sold")<12||asleep||random.Next(100)>=4)return;var at=Mine.Where(v=>BackOpen(v)&&Hired(v,"Croupier")>0&&Tables(v)>0).ToList();if(at.Count==0)return;var hall=at[random.Next(at.Count)];var dealer=Staff.First(w=>w.Role=="Croupier"&&w.Place==hall.Id&&!w.Idle);
  if(random.NextDouble()<.45+.35*(Skill(dealer)-.75)*2){Mark("spotted");Learn(20);Say(dealer.Name+" ha scoperto un cliente coi vostri dadi pesati: fuori dalla "+hall.Name);}
  else{int loss=(int)(Units(hall).Where(q=>q.unit!="front").Sum(q=>q.rate)*2);Post(-Math.Min(loss,Bank),"Bari in sala");Say("Qualcuno ha sbancato un tavolo con la vostra merce: $"+loss+" in meno");}
 }
 public bool HasAnyPhone=>HasPhone||Purses.Values.Any(p=>p.Own.Contains("phone"));
 /// <summary>Comandi del laboratorio e della chat.</summary>
 bool Workshop(string[] a){
  int Num(int i)=>a.Length>i&&int.TryParse(a[i],NumberStyles.Integer,CultureInfo.InvariantCulture,out int n)?n:0;string Arg(int i)=>a.Length>i?a[i]:"";var w=Shady.Find(Arg(1));
  switch(a[0]){
   case "tool":{if(w==null||Tool(w.Id)||!LabOpen||!Charge(w.ToolCost,w.Tool))return false;int i=Array.IndexOf(Shady.All,w);if(i>0&&!Tool(Shady.All[i-1].Id)){Post(w.ToolCost,w.Tool);return false;}Owned.Add("t_"+w.Id);Mark("tools");Learn(40);if(!Shelf.ContainsKey("raw."+w.Id)&&i==0)Add(Shelf,"raw."+w.Id,3);Say(w.Tool+": è al suo posto nella grotta");return true;}
   case "raw":{int n=Num(2);if(w==null||n<1||n>50||!Tool(w.Id)||!Pay(w.RawCost*n))return false;Add(Bag,"r_"+w.Id,n);Tip(n+" "+w.Raw.ToLowerInvariant()+" in borsa: posali nella grotta");return true;}
   case "ship":{int n=Num(2);if(w==null||n<1||n>50||!Tool(w.Id)||Freight.Count>5||!Ship(w,n))return false;Mark("shipped");Tip("Il furgoncino arriva verso le "+Hourly(Now+45));return true;}
   case "stow":{bool any=false;foreach(var q in Shady.All){int n=Bag.TryGetValue("r_"+q.Id,out int k)?k:0;if(n>0){Bag.Remove("r_"+q.Id);Add(Shelf,"raw."+q.Id,n);any=true;}}return any;}
   case "haul":{bool any=false;foreach(var q in Shady.All)if(Shelf.TryGetValue("box."+q.Id,out int n)&&n>0){Shelf.Remove("box."+q.Id);Add(Shelf,"raw."+q.Id,n);any=true;}if(any){Stat["boxes"]=0;Mark("hauled");}return any;}
   case "craft":{int score=Num(2);if(w==null||!Tool(w.Id)||Raw(w.Id)<1||score<0||score>100||Goods>=30)return false;Add(Shelf,"raw."+w.Id,-1);int q=score>=85?3:score>=50?2:1;Add(Bag,"w_"+w.Id+q,1);Mark("made");Mark("crafted");Learn(5+q*3);return true;}
   case "store":{bool any=false;foreach(var k in Bag.Keys.Where(k=>k.StartsWith("w_")).ToList()){Add(Shelf,k.Substring(2),Bag[k]);Bag.Remove(k);any=true;}return any;}
   case "fetch":{ // dallo scaffale quello che serve per gli appuntamenti presi
    bool any=false;foreach(var o in Orders.Where(o=>o.State==1).OrderBy(o=>o.To)){int need=o.Qty-Carried(o.Ware,o.Min)+Orders.Where(q=>q.State==1&&q!=o&&q.Ware==o.Ware&&q.To<o.To).Sum(q=>q.Qty);for(int q=o.Min;q<=3&&need>0;q++){int have=Shelf.TryGetValue(o.Ware+q,out int h)?h:0,use=Math.Min(have,need);if(use<1)continue;Add(Shelf,o.Ware+q,-use);Add(Bag,"w_"+o.Ware+q,use);need-=use;any=true;}}return any;}
   case "chat":{var o=Orders.FirstOrDefault(q=>q.Id==Num(1));if(o==null||o.State!=0)return false;var b=Shady.Who(o.Who);string how=Arg(2);
    if(how=="yes"){Accept(o,false);return true;}if(how=="send"){if(Crew("Corriere").Count()==0)return false;Accept(o,true);return true;}if(how=="no"){Write(o.Who,"","Stavolta non posso.");Drop(o,0,"Peccato. Alla prossima.");return true;}
    if(how=="more"){if(o.Haggled)return false;o.Haggled=true;Write(o.Who,"","Facciamo $"+o.Pay*12/10+"?");if(random.Next(100)<40+Trust(o.Who)/2){o.Pay=o.Pay*12/10;Write(o.Who,b.Name,"E va bene, $"+o.Pay+". Ma che siano belli.");}else if(random.Next(3)>0)Write(o.Who,b.Name,"No, $"+o.Pay+" e basta.");else Drop(o,-3,"Allora lascia perdere.");return true;}
    return false;}
   case "switch":{var o=Orders.FirstOrDefault(q=>q.Id==Num(1));if(o==null||o.State==0||Staff.Any(z=>z.Job==o.Id)||o.State==1&&Crew("Corriere").Count()==0)return false;o.State=3-o.State;return true;}
   case "give":{var o=Orders.FirstOrDefault(q=>q.Id==Num(1));if(o==null||o.State!=1||Now<o.From||Now>o.To||Carried(o.Ware)<o.Qty)return false;int q1=Take1(Bag,"w_",o.Ware,o.Qty,o.Min);int pay=Close(o,q1,false);Cash+=pay;Tip(Shady.Who(o.Who).Name+" ti ha pagato $"+pay);return true;}
   case "auto":{if(Arg(1)=="raw")AutoRaw=Num(2)==1;else if(Arg(1)=="sell")AutoSell=Num(2)==1;else return false;return true;}
   case "search":{bool any=false;foreach(var k in Bag.Keys.Where(k=>k.StartsWith("w_")).ToList()){Bag.Remove(k);any=true;}if(any){Warm(.06f);Mark("searched");}return any;}
  }
  return false;
 }
 static readonly HashSet<string> shop1=new HashSet<string>{"tool","raw","ship","stow","haul","craft","store","fetch","chat","switch","give","auto","search"};
 string SaveLab(){
  var c=CultureInfo.InvariantCulture;return ";shelf="+string.Join("|",Shelf.Where(q=>q.Value>0).Select(q=>q.Key+","+q.Value))+";freight="+string.Join("|",Freight.Select(q=>q.ware+","+q.n+","+q.at.ToString("R",c)))+";autos="+(AutoRaw?1:0)+","+(AutoSell?1:0)+","+orderIds
   +";orders="+string.Join("|",Orders.Select(o=>string.Join(",",o.Id,o.Who,o.Ware,o.Qty,o.Min,o.Pay,o.State,o.From.ToString("R",c),o.To.ToString("R",c),o.Sent.ToString("R",c),o.Haggled?1:0)))+";chats="+string.Join("|",Chats.Select(m=>m.Room+"~"+m.From+"~"+(int)m.At+"~"+m.Text));
 }
 /// <summary>Legge senza toccare nulla: se qualcosa non torna lancia, e il caricamento si ferma intero.</summary>
 Action LoadLab(Func<string,string[]> list){
  var c=CultureInfo.InvariantCulture;var shelf=list("shelf").Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>int.Parse(s[1],c));var freight=list("freight").Select(s=>s.Split(',')).Select(s=>(s[0],int.Parse(s[1],c),float.Parse(s[2],c))).ToList();
  var orders=list("orders").Select(s=>s.Split(',')).Select(s=>new Order{Id=int.Parse(s[0],c),Who=s[1],Ware=s[2],Qty=int.Parse(s[3],c),Min=int.Parse(s[4],c),Pay=int.Parse(s[5],c),State=int.Parse(s[6],c),From=float.Parse(s[7],c),To=float.Parse(s[8],c),Sent=float.Parse(s[9],c),Haggled=s[10]=="1"}).ToList();
  var chats=list("chats").Select(s=>s.Split('~')).Select(s=>new Chat{Room=s[0],From=s[1],At=int.Parse(s[2],c),Text=s[3]}).ToList();var autos=list("autos").Length>0?list("autos")[0].Split(','):new[]{"0","0","0"};int ids=int.Parse(autos[2],c);
  if(orders.Any(o=>Shady.Who(o.Who)==null||Shady.Find(o.Ware)==null||o.Qty<1)||freight.Any(f=>Shady.Find(f.Item1)==null))throw new FormatException();
  return()=>{Shelf.Clear();foreach(var q in shelf)Shelf[q.Key]=q.Value;Freight.Clear();Freight.AddRange(freight);Orders.Clear();Orders.AddRange(orders);Chats.Clear();Chats.AddRange(chats);AutoRaw=autos[0]=="1";AutoSell=autos[1]=="1";orderIds=ids;};
 }
}
}
