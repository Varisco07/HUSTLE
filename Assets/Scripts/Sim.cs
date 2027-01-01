using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;
namespace Hustle {
/// <summary>Dipendente del casinò: ruolo, paga giornaliera, un pregio o un difetto.</summary>
public sealed class Worker {
 public string Name,Role,Trait,Place="";
 public int Wage;
 /// <summary>Paghe arretrate e da quanti giorni: dopo il primo si lavora ancora, dopo il secondo si incrociano le braccia.</summary>
 public int Owed,Late;public bool Idle=>Late>1;
 /// <summary>Consegna in corso (0 nessuna), minuto in cui torna, avanzamento del pezzo al banco.</summary>
 public int Job;public float Until,Work;
 /// <summary>Per farlo tornare: gli arretrati e un decimo in più per il disturbo.</summary>
 public int Settle=>(int)Math.Ceiling(Owed*1.1);
 static readonly HashSet<string> girls=new HashSet<string>{"Rita","Sole","Lia","Nives","Ines","Mara","Cleo","Vera"};
 public bool Girl=>girls.Contains(Name);
 public string Pack()=>string.Join(",",Name,Role,Trait,Wage,Place,Owed,Late,Job,Until.ToString("R",CultureInfo.InvariantCulture),Work.ToString("R",CultureInfo.InvariantCulture));
 public static Worker Unpack(string s){var a=s.Split(',');return new Worker{Name=a[0],Role=a[1],Trait=a[2],Wage=int.Parse(a[3]),Place=a.Length>4?a[4]:"",Owed=a.Length>5?int.Parse(a[5]):0,Late=a.Length>6?int.Parse(a[6]):0,Job=a.Length>7?int.Parse(a[7]):0,Until=a.Length>8?float.Parse(a[8],CultureInfo.InvariantCulture):0,Work=a.Length>9?float.Parse(a[9],CultureInfo.InvariantCulture):0};}
}
/// <summary>Quello che è di una persona sola: contanti, oggetti comprati, borsa.</summary>
public sealed class Purse {public readonly Dictionary<string,int> Today=new Dictionary<string,int>();public int Cash;public string Name="";public readonly HashSet<string> Own=new HashSet<string>();public readonly Dictionary<string,int> Bag=new Dictionary<string,int>();}
public enum Client {Distratto,Curioso,Attento,Riccone,InBorghese}
/// <summary>
/// Stato comune della banda. Nessuna dipendenza da Unity: l'host la esegue, i client ricevono Save().
/// Ogni modifica passa da Execute, così in rete viaggiano solo comandi testuali.
/// </summary>
public sealed partial class Sim {
 public const float Open=8*60,Evening=20*60;
 // ---------------------------------------------------------------- soldi: ognuno i suoi in tasca, il conto comune in banca
 /// <summary>Chi sta agendo: la sua tasca, la sua borsa. In partita singola resta sempre la stessa persona.</summary>
 public string Who="";
 public readonly SortedDictionary<string,Purse> Purses=new SortedDictionary<string,Purse>(StringComparer.Ordinal);
 /// <summary>Le persone in partita adesso. Vuoto vuol dire una sola.</summary>
 public readonly HashSet<string> Here=new HashSet<string>();
 public Purse Me{get{if(!Purses.TryGetValue(Who,out var p))Purses[Who]=p=new Purse();return p;}}
 IEnumerable<Purse> Gang(){if(Here.Count<2)return new[]{Me};return Purses.Where(q=>Here.Contains(q.Key)).Select(q=>q.Value);}
 public int Cash{get=>Me.Cash;private set=>Me.Cash=value;}
 /// <summary>Conto comune: compra locali, arredi, squadra e quartieri. Si riempie agli sportelli.</summary>
 /// <summary>Partita in compagnia: tasche personali e conto comune. Da soli il saldo è uno e basta.</summary>
 public bool Shared{get;private set;}int bank;
 public void Share(bool shared){Shared=shared;if(!shared&&bank>0){Cash+=bank;bank=0;}}
 public int Bank{get=>Shared?bank:Cash;private set{if(Shared)bank=value;else Cash=value;}}public int Paidin=>Done("deposit");
 /// <summary>Ultimi movimenti del conto, dal più recente: giorno, chi, importo, causale.</summary>
 public readonly List<(int day,string who,int sum,string why)> Moves=new List<(int,string,int,string)>();
 void Post(int sum,string why,string who=""){if(sum==0)return;Bank=Math.Max(0,Bank+sum);int k=Moves.FindIndex(m=>m.day==Day&&m.why==why&&m.who==who);if(k>=0){sum+=Moves[k].sum;Moves.RemoveAt(k);Moves.Insert(0,(Day,who,sum,why));}else{Moves.Insert(0,(Day,who,sum,why));if(Moves.Count>14)Moves.RemoveAt(14);}}
 bool Charge(int price,string why){if(price<0||Bank<price){Tip(Shared?"Sul conto comune servono $"+price+": depositate a uno sportello":"Servono $"+price);return false;}Post(-price,why,Shared?Me.Name:"");return true;}
 /// <summary>Ogni slot, ogni tavolo e ogni cassa ha il suo cassetto: "luogo.macchina". Piena, la macchina si ferma finché non la si svuota.</summary>
 readonly Dictionary<string,float> tills=new Dictionary<string,float>();readonly HashSet<string> brim=new HashSet<string>();
 public int Till(Venue v,string unit)=>tills.TryGetValue(v.Id+"."+unit,out float n)?(int)n:0;
 public int Till(Venue v)=>tills.Where(q=>q.Key.StartsWith(v.Id+".")).Sum(q=>(int)q.Value);
 public int Tills=>Mine.Sum(Till);
 /// <summary>Quanto ci sta prima di fermarsi: circa mezza giornata di gioco.</summary>
 public static int Drawer(Venue v,string unit){if(unit=="front")return v.Front*12;var g=Venues.Goods[unit.TrimEnd('0','1','2','3','4','5','6','7','8','9')];return g.Hour*8;}
 public bool Full(Venue v,string unit)=>Till(v,unit)>=Drawer(v,unit);
 /// <summary>Tutto ciò che incassa in un locale, una voce per macchina: nome del cassetto e resa all'ora.</summary>
 public IEnumerable<(string unit,float rate)> Units(Venue v){
  if(!v.Palace&&Front(v)>0)yield return ("front",Front(v));if(!BackOpen(v))yield break;float k=Mood(v);
  foreach(var g in Venues.Goods.Values)if(!g.Table&&g.Hour>0)for(int i=0;i<Number(v,g.Id);i++)yield return (g.Id+i,g.Hour*k);
  foreach(var d in Desks(v))if(d.dealer!=null&&Chips(v,d.unit)>0)yield return (d.unit,d.good.Hour*Skill(d.dealer)*k);
 }
 float Mood(Venue v){var boss=Staff.FirstOrDefault(w=>w.Role=="Manager"&&w.Place==v.Id&&!w.Idle);float k=Squeeze(v)*(1+Style(v))*(boss==null?.55f:1.1f*Skill(boss))*(Night?1.5f:.8f);if(Staff.Any(w=>w.Trait=="Mano lesta"&&w.Place==v.Id&&!w.Idle))k*=Hired(v,"Bodyguard")>0?.96f:.86f;return k;}
 /// <summary>Chi è già a letto: in compagnia il giorno passa solo quando ci sono tutti.</summary>
 public readonly HashSet<string> Abed=new HashSet<string>();
 public int Crowded=>Math.Max(1,Here.Count);
 /// <summary>Fermi a mezzanotte: si aspetta che vadano tutti a letto.</summary>
 public bool Late=>Here.Count>1&&Minute>=24*60-1;
 public int Day{get;private set;}=1;
 public float Minute{get;private set;}=8*60;
 public float Heat{get;private set;}
 public int Loot{get;private set;}
 /// <summary>Retri tenuti chiusi per scelta e giorno di riapertura dopo una retata.</summary>
 public readonly HashSet<string> Closed=new HashSet<string>();
 public readonly Dictionary<string,int> Sealed=new Dictionary<string,int>();
 public readonly Dictionary<string,int> Look=new Dictionary<string,int>();
 public Raid Raid{get;private set;}
 /// <summary>Locale con un cliente molesto e minuti rimasti per buttarlo fuori.</summary>
 public string Brawl{get;private set;}="";
 public int BrawlLeft{get;private set;}
 public string Sign{get;private set;}="FORTUNA";
 public int Earned{get;private set;}
 public int LastIncome{get;private set;}
 public readonly HashSet<string> Owned=new HashSet<string>();
 public readonly Dictionary<string,int> Count=new Dictionary<string,int>();
 public readonly List<Worker> Staff=new List<Worker>();
 public readonly List<Worker> Candidates=new List<Worker>();
 // ---------------------------------------------------------------- il colpo in corso
 /// <summary>Negozio scassinato, refurtiva nella borsa, cose già prese, allarme.</summary>
 public string Breach{get;private set;}="";/// <summary>Scatti giusti della serratura: cinque su cinque e nessuno sente niente.</summary>
 public int Finesse{get;private set;}=5;public int Haul{get;private set;}public bool Alarm{get;private set;}public readonly HashSet<int> Taken=new HashSet<int>();float breachLeft;
 public static int HaulMax(string shop)=>shop=="jewel"?620:shop=="fashion"?260:130;
 void EndBreach(){if(Breach!="")robbed[Breach]=Day;Breach="";Haul=0;Alarm=false;Taken.Clear();breachLeft=0;}
 // ---------------------------------------------------------------- il debito dello zio col Barone
 /// <summary>Rate in ordine: si paga ogni due giorni, chi salta paga di più.</summary>
 public static readonly int[] Rates={40,70,120,200,350,600,1000,1700,2800,4500,7000,11000};
 public int Paid{get;private set;}=-1;public int DueDay{get;private set;}public int Missed{get;private set;}
 public int Debt=>Paid<0||Paid>=Rates.Length?0:Rates.Skip(Paid).Sum();
 public int Rate1=>Debt==0?0:(int)(Rates[Paid]*(1+.25f*Missed));public bool DebtDue=>Debt>0&&Day>=DueDay;
 int morning1;public int Yesterday{get;private set;}/// <summary>Quanto hanno reso i locali ieri.</summary>
 public int Tallied{get;private set;}
 readonly Dictionary<string,int> robbed=new Dictionary<string,int>();
 readonly Queue<(string to,string text)> notices=new Queue<(string,string)>();
 readonly Random random;
 float carry,clock;bool asleep;

 public static readonly Dictionary<string,int> Price=new Dictionary<string,int>{
  {"bed1",150},{"light1",120},{"safe1",250},  {"coffee",3},{"crowbar",120},{"cutter",900},{"phone",25},{"skate",60},
  {"Scooter",550},{"CarCity",1900},{"CarClassic",4800},{"Van",3600},{"CarSport",26000},{"Apetta",1200},{"CarSpider",14500},{"CarLimo",68000},{"compare",20}};
 /// <summary>Oggetti nella borsa comune, nell'ordine della barra.</summary>
 public static readonly string[] Slots={"cups","coffee","cornetto","panino","energy","spritz","camomilla","gomme","filato","mela","banana","torta","pomodoro","skate","crowbar","cutter","kit","fiches","scarti","loot","key"};
 /// <summary>Oggetti posseduti, nell'ordine dei tasti numerici.</summary>
 public List<string> Belt=>Slots.Where(s=>Held(s)>0).ToList();
 /// <summary>Quello che si compra per sé. Locali, mezzi e caverna restano di tutti.</summary>
 public static bool Personal(string id)=>own1.Contains(id);
 static readonly HashSet<string> own1=new HashSet<string>(Shelves.All.Where(p=>p.Once).Select(p=>p.Id)){"phone","skate"};
 static string Tidy(string s,int max){var q=new string((s??"").Where(c=>char.IsLetterOrDigit(c)||c==' '||c=='.'||c=='-').ToArray()).Trim();return q.Length>max?q.Substring(0,max):q;}
 /// <summary>Una persona entra in partita: la sua tasca resta la stessa anche se se ne va e torna.</summary>
 public void Adopt(){if(!Purses.ContainsKey(Who)&&Purses.Count>0){var k=Purses.Keys.First();Purses[Who]=Purses[k];Purses.Remove(k);}}
 public string Enter(string key,string name){key=Tidy(key,12);string old=Who;Who=key;Me.Name=Tidy(name,14);Who=old;return key;}
 public bool Any(string id)=>Owned.Contains(id)||Purses.Values.Any(p=>p.Own.Contains(id));
 public static readonly HashSet<string> Food=new HashSet<string>{"coffee","cornetto","panino","energy","spritz","camomilla","gomme","filato","mela","banana"};
 public int Used(string id)=>Done("u_"+id)-(dawn.TryGetValue("u_"+id,out int n)?n:0);
 public int Story{get;private set;}
 public Dictionary<string,int> Bag=>Me.Bag;
 public readonly Dictionary<string,int> Stat=new Dictionary<string,int>();
 public int Held(string id)=>id=="cups"?1:id=="loot"?(Loot>0?1:0):id=="skate"?(Has("skate")?1:0):id=="key"?(Car||Has("Scooter")?1:0):Bag.TryGetValue(id,out int n)?n:0;
  public bool Car=>Has("CarCity")||Has("CarClassic")||Has("CarSport")||Has("Van")||Has("CarSpider")||Has("CarLimo")||Has("Apetta");
 /// <summary>Almeno un retro aperto al gioco.</summary>
 public bool Hall=>Mine.Any(Back);
 // ---------------------------------------------------------------- casse: "luogo.arredo", con luogo depot, van o un locale
 public readonly Dictionary<string,int> Stock=new Dictionary<string,int>();
 public const int VanRoom=6;
 public int Crates(string place)=>Stock.Where(s=>s.Key.StartsWith(place+".")).Sum(s=>s.Value);
 public List<string> Boxes(string place){var l=new List<string>();foreach(var s in Stock)if(s.Key.StartsWith(place+"."))for(int i=0;i<s.Value;i++)l.Add(s.Key.Substring(place.Length+1));return l;}
 public int Crates(string place,string good)=>Stock.TryGetValue(place+"."+good,out int n)?n:0;
 void Shift(string place,string good,int n){string k=place+"."+good;int v=Crates(place,good)+n;if(v>0)Stock[k]=v;else Stock.Remove(k);}
 public static int Trade(string good)=>Venues.Goods[good].Price*3/4;
 static readonly HashSet<string> met=new HashSet<string>{"rosa","gino","bruni","nives","barone","tano","ottavio"};
 public int Done(string id)=>Stat.TryGetValue(id,out int n)?n:0;
 void Mark(string id,int n=1)=>Stat[id]=Done(id)+n;
 static readonly string[] names={"Rita","Gino","Sole","Berto","Lia","Oscar","Nives","Tullio","Ines","Dario","Mara","Elvio","Cleo","Rocco","Vera","Pino"};
 static readonly string[] traits={"Veloce","Carismatico","Discreto","Onesto","Pigro","Mano lesta"};
 public static readonly string[] Roles={"Commesso","Manager","Croupier","Bodyguard","Palo"};

 // ---------------------------------------------------------------- crescita e giornate
 public int Streak{get;private set;}
 public readonly Dictionary<string,int> Turf=new Dictionary<string,int>();
 public readonly HashSet<string> Trophies=new HashSet<string>();
 readonly Dictionary<string,int> dawn=new Dictionary<string,int>();
 public string Trouble{get;private set;}="";
 public int Lost{get;private set;}=-1;
 float boost=1,calm=8;
 public int Held3()=>Turf.Count;
 int chew,tipsy;
 /// <summary>Come vi vede la città: sopra zero vi vuole bene, sotto vi teme.</summary>
 public int Heart=>Done("cuore")-Done("paura");
 public Dilemma Pending=>Fate.Dilemmas.FirstOrDefault(d=>d.Id==Trouble);
 public float Offers=>(tipsy>0?1.15f:1)*(Has("orologio")?1.1f:1);
 /// <summary>Si gioca sempre in giro, sul cartone: più mani si vincono, più gente si ferma e più si punta.</summary>
 /// <summary>Quanto si può mettere in gioco in una mano, curiosi compresi.</summary>
 public int Cap=>Math.Min(Punters.Limit,Punters.Street+Done("won")/3);
 public int Audience=>Math.Max(1,(int)((1.4f+Math.Min(4,Done("won")/8))*(Crowdy?1.7f:1)*(Plot=="strillone"?.45f:1)));
 public float Window=>(chew>0?1.12f:1)*(Has("magnet")?1.1f:1);
 /// <summary>Effetti degli imprevisti: solo voci previste, mai valori fuori scala.</summary>
 public void Give(string what,int n){
  switch(what){case "cash":if(n<0)Cash=Math.Max(0,Cash+n);else Gain(n);break;case "heat":Warm(n/100f);break;case "loot":Loot+=Math.Max(0,n);break;default:foreach(var v in Venues.All.Reverse())if(Back(v)&&v.Room.TryGetValue(what,out int room)&&Number(v,what)<room){Count[v.Id+"."+what]=Math.Min(room,Number(v,what)+n);break;}break;}
 }
 public void Boost(float k)=>boost=k;

 public Sim(int seed){random=new Random(seed);faces=new Random(seed*31+7);Applicants();}
 public bool Has(string id)=>Personal(id)?Me.Own.Contains(id):Owned.Contains(id);
 public int Number(string id)=>Count.Where(c=>c.Key.EndsWith("."+id)).Sum(c=>c.Value);
 public int Number(Venue v,string id)=>Count.TryGetValue(v.Id+"."+id,out int n)?n:0;
 public int Hired(string role)=>Staff.Count(w=>w.Role==role);
 public int Hired(Venue v,string role)=>Staff.Count(w=>w.Role==role&&w.Place==v.Id&&!w.Idle);
 public IEnumerable<Venue> Mine=>Venues.All.Where(v=>Has(v.Id));
 /// <summary>Il retro è compreso nel prezzo: chi ha il locale ha anche la sala dietro.</summary>
 public bool Back(Venue v)=>Has(v.Id);
 /// <summary>Al banco davanti serve qualcuno. In lavanderia l'operaio c'era già, altrove si assume un commesso.</summary>
 public bool Served(Venue v)=>v.Palace||v.Id=="laundry"||Hired(v,"Commesso")>0;
 public int Reopens(Venue v)=>Sealed.TryGetValue(v.Id,out int d)&&d>Day?d:0;
 public bool FrontOpen(Venue v)=>Has(v.Id)&&Minute>=v.From*60&&Minute<v.To*60&&Reopens(v)==0;
 public bool BackOpen(Venue v)=>Party!=null&&Party.Venue==v.Id||Back(v)&&Reopens(v)==0&&!Closed.Contains(v.Id)&&Minute>=6*60;
 public int Tables(Venue v)=>Venues.Goods.Values.Where(g=>g.Table).Sum(g=>Number(v,g.Id));
 public int Machines(Venue v)=>Venues.Goods.Values.Where(g=>g.Hour>0&&g.Id!="bar").Sum(g=>Number(v,g.Id));
 /// <summary>Clienti nel retro in questo momento: posti occupati secondo ora, arredo e personale.</summary>
 public int Guests(Venue v){
  if(Party!=null&&Party.Venue==v.Id)return v.Seats;
  if(!BackOpen(v))return 0;float seats=0;int dealers=Dealing(v);foreach(var g in Venues.Goods.Values.OrderByDescending(g=>g.Hour)){int n=Number(v,g.Id);if(g.Table){int on=Math.Min(n,dealers);dealers-=on;n=on;}seats+=n*g.Seats;}
  return (int)Math.Round(seats*(Night?.95f:Minute<13*60?.35f:.6f)*Math.Min(1.25f,Squeeze(v)*(1+Style(v)*.3f)));
 }
 public float Style(Venue v)=>Venues.Goods.Values.Sum(g=>g.Charm*Number(v,g.Id));
 public int Theme(Venue v)=>Look.TryGetValue(v.Id,out int n)?n:Math.Min(v.Themes-1,Array.IndexOf(Venues.All,v));
 public bool Night=>Minute<6*60||Minute>=Evening;
 public string Clock=>((int)Minute/60).ToString("00")+":"+((int)Minute/10%6)+"0";
 public string Notice()=>Notice(out _);
 /// <summary>Messaggio e destinatario: nullo se riguarda tutti.</summary>
 public string Notice(out string to){to=null;if(notices.Count==0)return null;var n=notices.Dequeue();to=n.to;return n.text;}
 void Tip(string s){notices.Enqueue((Who,s));while(notices.Count>5)notices.Dequeue();}
 void Say(string s){notices.Enqueue((null,s));while(notices.Count>5)notices.Dequeue();}
 public bool ShopOpen(string id){
  if(id=="royal"||id=="cave"||id=="alley")return true;
  var own=Venues.Find(id);if(own!=null){if(own.Palace)return Has(id)&&Reopens(own)==0;if(Has(id))return Reopens(own)==0;if(id!="laundry"&&id!="pizzeria"&&id!="gym"&&id!="club")return Minute>=Open&&Minute<Evening;return Minute>=own.From*60&&Minute<own.To*60;}
  if(id=="farmacia"||id=="osteria")return Minute>=8*60&&Minute<23*60;
  if(id=="cafe")return Minute>=7*60&&Minute<23*60;
  return Minute>=Open&&Minute<Evening;
 }
 /// <summary>Condizioni per un colpo, da mostrare e da rispettare. Il gioielliere è un traguardo, non un inizio.</summary>
 public List<(string text,bool met)> Needs(string shop){
  bool shut=!ShopOpen(shop);var l=new List<(string,bool)>();
  if(shop=="market"){if(shut)l.Add(("Piede di porco",Held("crowbar")>0));}
  else if(shop=="fashion"){l.Add(("Di notte, a negozio chiuso",shut));l.Add(("Piede di porco",Held("crowbar")>0));l.Add(("Un colpo riuscito al minimarket",Done("rob")>0));}
  else if(shop=="jewel"){l.Add(("Di notte, a negozio chiuso",shut));l.Add(("Piede di porco",Held("crowbar")>0));l.Add(("Tagliavetro",Held("cutter")>0));l.Add(("Due colpi già riusciti",Done("rob")>1));l.Add(("Un retro aperto, per far sparire la merce",Mine.Any(Back)));}
  return l;
 }
 public bool Robbable(string shop)=>shop=="market"||shop=="jewel"||shop=="fashion";
 public bool Restocked(string shop)=>!robbed.TryGetValue(shop,out int d)||Day-d>=2;
 public bool CanRob(string shop)=>Robbable(shop)&&Restocked(shop)&&Needs(shop).All(n=>n.met);

 /// <summary>Ogni sei ore (mezzanotte, 6, 12, 18) cambia chi cerca lavoro.</summary>
 public int FreshAt=>((int)(Minute/360)+1)*6%24;
 /// <summary>Un'assunzione o un arretrato: dal conto comune, e se non basta dalla tasca di chi assume.</summary>
 public bool CanPay(int price)=>Bank>=price||Shared&&Cash>=price;
 bool Wages(int price,string why)=>Shared&&Bank<price&&Cash>=price?Pay(price):Charge(price,why);
 readonly Random faces;
 void Applicants(){
  Candidates.Clear();int size=Has("palace")?9:Mine.Count()>2?7:5;
  for(int i=0;i<size;i++){
   string role=Roles[i<5?i:faces.Next(3)==0?faces.Next(5):2],trait=traits[faces.Next(traits.Length)];
   // più locali avete, più si presenta gente in gamba
   if((trait=="Pigro"||trait=="Mano lesta")&&faces.Next(10)<2+Math.Min(5,Mine.Count()))trait=traits[faces.Next(4)];
   int wage=(role=="Manager"?95:role=="Bodyguard"?65:role=="Palo"?50:role=="Commesso"?35:45)+faces.Next(-2,4)*5+(trait=="Pigro"||trait=="Mano lesta"?-15:0);
   Candidates.Add(new Worker{Name=names[(faces.Next(3)+i*3+Day+(int)(Minute/360)*5)%names.Length],Role=role,Trait=trait,Wage=wage});
  }
 }
 void Warm(float v)=>Heat=Math.Max(0,Math.Min(1,Heat+v));
 void Gain(int v){Cash+=v;if(v>0)Earned+=v;if(Cash<0)Cash=0;}

 /// <summary>Tempo di gioco: un secondo reale vale un minuto.</summary>
 public void Tick(float minutes){
  while(minutes>0){
   float step=Math.Min(minutes,Party!=null?1:10);minutes-=step;RushTick(step);
   if(Here.Count>1&&!asleep&&Minute+step>=24*60){Minute=24*60-1;return;}
   int turn=(int)(Minute/360);Minute+=step;clock+=step;if(Minute<24*60&&(int)(Minute/360)!=turn)Applicants();if(!asleep&&Mine.Any())Still=Math.Min(600,Still+step);if(Still>=240&&!stillTold){stillTold=true;Say("È un po' che non vi si vede: i clienti calano. Basta una mano, una consegna, una cassa da svuotare");}
   LabTick(step);Income(step/60);
   if(Breach!=""){breachLeft-=step;if(breachLeft<0||ShopOpen(Breach))EndBreach();}
   if(Raid!=null&&(Raid.Left-=(int)Math.Ceiling(step))<=0)Answer("close");
   if(Brawl!=""&&(BrawlLeft-=(int)Math.Ceiling(step))<=0){int v=Math.Min(Bank,(int)(Bank*.05f)+25);Post(-v,"Danni in sala");Warm(.05f);Say("L'ubriaco ha sfasciato mezzo locale: danni per $"+v);Brawl="";}
   if((gigIn+=step)>=10){gigIn=0;Gigs();Plots();}if(clock>=60){clock-=60;Hour();Market();Novelty();Brimming();}
   Numbers();if(Minute>=24*60){Minute-=24*60;NewDay();}
  }
 }
 /// <summary>Incasso orario di un locale: facciata più retro. Senza manager il retro rende poco più di metà.</summary>
 public float Rate(Venue v){
  return Front(v)+Takings(v);
 }
 public float Front(Venue v)=>FrontOpen(v)&&Served(v)?v.Front:0;
 public float Takings(Venue v)=>Units(v).Where(q=>q.unit!="front").Sum(q=>q.rate);
 /// <summary>Incasso orario di tutto, utile anche al pannello di gestione.</summary>
 public float Rate()=>(Mine.Sum(v=>Rate(v))+Rents())*Tide;
 float Rents(){
  float sum=0;foreach(var t in Turf)if(Lost!=Array.FindIndex(Fate.Districts,d=>d.Id==t.Key))sum+=Fate.Districts.First(d=>d.Id==t.Key).Income*(1+.6f*(t.Value-1));
  return sum;}
 float Tide=>Bustle*(Any("anello")?1.05f:1)*(Any("spilla")?1.08f:1)*boost;
 static float Skill(Worker w)=>w.Trait=="Veloce"?1.25f:w.Trait=="Carismatico"?1.15f:w.Trait=="Pigro"?.75f:1;
 void Income(float hours){
  // facciate, affitti e sale con un manager vanno sul conto; il resto aspetta dentro le macchine
  float tide=Tide*hours;carry+=Rents()*tide;
  foreach(var v in Mine){bool boss=Hired(v,"Manager")>0;foreach(var (unit,rate) in Units(v).ToList()){
   if(boss){carry+=rate*tide;continue;}string key=v.Id+"."+unit;float had=tills.TryGetValue(key,out float n)?n:0,cap=Drawer(v,unit),now=Math.Min(cap,had+rate*tide);if(now<=had)continue;tills[key]=now;int fresh=(int)now-(int)had;Earned+=fresh;LastIncome+=fresh;if(now>=cap)brim.Add(v.Id);}}
  Spend(hours);int whole=(int)carry;if(whole>0){carry-=whole;Post(whole,"Incassi");Earned+=whole;LastIncome+=whole;}
 }
 /// <summary>Avviso quando qualche macchina è piena: una riga per locale, mai due volte per la stessa.</summary>
 void Brimming(){foreach(var id in brim){var v=Venues.Find(id);if(Hired(v,"Manager")>0)continue;int full=Units(v).Count(q=>Full(v,q.unit));if(full>0)Say((full==1?"Una macchina è piena":full+" macchine sono piene")+"  ·  "+v.Name+"  ·  $"+Till(v)+" da ritirare");}brim.Clear();}
 void Sweep(Venue v,bool pay){int n=0;foreach(var k in tills.Keys.Where(k=>k.StartsWith(v.Id+".")).ToList()){n+=(int)tills[k];tills.Remove(k);}if(pay&&n>0)Post(n,"Incassi");}
 void Hour(){
  // le facciate pulite calmano le acque, la folla nei retri le agita
  float cool=.012f+.002f*Mine.Count(v=>!v.Palace)+.004f*Staff.Count(w=>w.Trait=="Discreto");
  foreach(var v in Mine){int g=Guests(v);if(g>0)Warm(g*(v.Palace?.0008f:.0034f)*(1-.12f*Math.Min(3,Hired(v,"Palo")))*(Night?1:1.25f));}
  if(Plot!="soffiata")Warm(-cool);foreach(var t in Turf)Warm(Fate.Districts.First(d=>d.Id==t.Key).Heat);
  // un imprevisto ogni tanto, mai due insieme
  if(Trouble==""&&Day>1&&(calm-=1)<0&&Minute>8*60&&Minute<23*60&&random.Next(4)==0){
   var able=Fate.Dilemmas.Where(d=>d.When(this)&&Done("d_"+d.Id)<=Day/9).ToList();if(able.Count>0){Trouble=able[random.Next(able.Count)].Id;calm=9;}}
  // le prime volte lo si ricorda all'ora giusta, poi si sa
  if(!asleep&&(int)(Minute/60)==17&&Done("rush")<3){var hall=Mine.FirstOrDefault(v=>RushBar(v)=="");if(hall!=null)Say("Fino alle 23 puoi fare la serata piena: dal carrello nel retro, "+hall.Name);}
  if(asleep)return;Rowdy();
  if(Raid==null&&Heat>.5f&&random.NextDouble()<(Heat-.4f)*.5f)Knock();
 }
 /// <summary>Senza un bodyguard un ubriaco può rovinare la serata: ci pensate voi, o si paga.</summary>
 void Rowdy(){
  if(Brawl!=""||random.Next(9)!=0)return;var open=Mine.Where(v=>Guests(v)>1).ToList();if(open.Count==0)return;var at=open[random.Next(open.Count)];
  if(Hired(at,"Bodyguard")>0){if(random.Next(3)==0)Say(Staff.First(w=>w.Role=="Bodyguard"&&w.Place==at.Id).Name+" accompagna fuori un ubriaco: "+at.Name+" tranquilla");return;}
  Brawl=at.Id;BrawlLeft=110;
 }
 /// <summary>La polizia bussa. Più gente c'era nel retro, più è probabile e più costa.</summary>
 void Knock(){
  Loot=0;var full=Mine.Where(v=>Guests(v)>0).ToList();
  if(full.Count==0){float share=Has("safe1")?.04f:.08f;foreach(var p in Gang())p.Cash-=Math.Min(p.Cash,(int)(p.Cash*share)+20);Warm(-.25f);Say("Controllo per strada: una multa a testa. I soldi in banca non si toccano");return;}
  int total=full.Sum(v=>Guests(v)),pick=random.Next(total);Venue hit=full[0];foreach(var v in full){pick-=Guests(v);if(pick<0){hit=v;break;}}
  Raid=new Raid{Venue=hit.Id,Bribe=(int)((90+hit.Price*.05f+Bank*(Has("safe1")?.05f:.09f))*(Any("horn")?.88f:1)),Days=hit.Days,Left=45+15*Math.Min(3,Hired(hit,"Palo"))};
 }
 void Shut(Venue v,int days){Sweep(v,false);Sealed[v.Id]=Day+days;Mark("shut");}
 public int HideChance(Venue v)=>Math.Min(90,22+16*Math.Min(2,Hired(v,"Bodyguard"))+14*Math.Min(2,Hired(v,"Palo")));
 bool Answer(string how){
  if(Raid==null)return false;var v=Venues.Find(Raid.Venue);int bribe=Raid.Bribe,days=Raid.Days;
  if(how=="pay"){if(!Charge(bribe,"Bustarella"))return false;Warm(-.3f);Mark("bribe");Say("L'agente intasca $"+bribe+" e trova tutto in regola");}
  else if(how=="hide"){bool ok=random.Next(100)<HideChance(v);if(ok){Warm(-.38f);Mark("hidden");Say("Tavoli ribaltati, tovaglie stese: solo una normale "+v.Name.ToLowerInvariant());}else{int f=(int)(Bank*.12f);Post(-f,"Multa");Shut(v,days+1);Warm(-.5f);Say("Trovata una fiche sotto il bancone: chiusi "+(days+1)+" giorni e multa di $"+f);}}
  else{Shut(v,days);Warm(-.5f);Say(v.Name+": sigilli e incasso sequestrato per "+days+(days==1?" giorno":" giorni"));}
  Raid=null;Mark("raid");return true;
 }
 void NewDay(){
  Day++;Yesterday=Math.Max(0,Earned-morning1);morning1=Earned;
  // la rata saltata: nessuno perde la partita, il giorno dopo costa un quarto in più, fino al doppio
  if(Debt>0&&Day>DueDay){Missed=Math.Min(4,Missed+1);DueDay=Day;Say("Rata saltata: il Barone aspetta, ma oggi sono $"+Rate1);}
  // paghe: chi resta senza lavora ancora un giorno, poi incrocia le braccia ma non se ne va
  int paidOut=0;var unpaid=new List<Worker>();foreach(var w in Staff.OrderBy(w=>w.Role=="Manager"?0:1)){
   if(w.Idle)continue;int due=w.Wage+w.Settle;if(Bank<due)foreach(var v in Mine)if(Bank<due)Sweep(v,true);
   if(Bank>=due){Bank-=due;paidOut+=due;w.Owed=w.Late=0;}else{w.Owed+=w.Wage;w.Late++;unpaid.Add(w);}}
  if(paidOut>0){Bank+=paidOut;Post(-paidOut,"Paghe");}
  foreach(var g in unpaid.GroupBy(w=>w.Late>1)){bool one=g.Count()==1;string who=one?g.First().Name:g.Count()+" persone";Say(g.Key?(one?who+" ha smesso di lavorare: paghi gli arretrati dal telefono, app Personale":who+" hanno smesso di lavorare: paghi gli arretrati dal telefono, app Personale"):one?"Paga saltata a "+who+": oggi lavora lo stesso, domani no":"Paga saltata a "+who+": oggi lavorano lo stesso, domani no");}
  foreach(var k in Sealed.Where(s=>s.Value<=Day).Select(s=>s.Key).ToList()){Sealed.Remove(k);Say(Venues.Find(k).Name+" riapre");}
  if(FestaDay(Day))Say("Stasera si balla alla Rotonda, a Riva d'Oro: banda e tombola dalle 18, fuochi alle 23");
  Tallied=LastIncome;LastIncome=0;Owned.Remove("compare");Applicants();boost=1;dawn.Clear();foreach(var p in Stat)dawn[p.Key]=p.Value;
  // il Barone prova a riprendersi un quartiere: i bodyguard lo scoraggiano
  Lost=-1;if(Turf.Count>0&&random.Next(100)<Math.Max(6,14+Turf.Count*7-Hired("Bodyguard")*16)){string id=Turf.Keys.ElementAt(random.Next(Turf.Count));Lost=Array.FindIndex(Fate.Districts,d=>d.Id==id);Say("Gli uomini del Barone bloccano "+Fate.Districts[Lost].Name+" per oggi");}
 }

 public float FenceShare=>.7f;
 bool duped,feud;
 public int BribeCost=>(int)((60+Heat*340));
 /// <summary>Spese che riguardano tutti ma si pagano al volo: prima la tasca, se non basta il conto.</summary>
 bool Either(int price,string why)=>Cash<price&&Bank>=price?Charge(price,why):Pay(price);
 bool Pay(int price){if(price<0||Cash<price){Tip("Servono $"+price+" in tasca");return false;}Cash-=price;if(price>0)Tally("spent",price);return true;}
 /// <summary>Unico ingresso per modificare lo stato. Restituisce vero se il comando è valido.</summary>
 /// <summary>Minuti di gioco da quando qualcuno ha fatto qualcosa per la città: vale per tutta la banda.</summary>
 public float Still{get;private set;}bool stillTold;
 static readonly HashSet<string> lively=new HashSet<string>{"hand","can","deal","till","gig","rush","toss","taxi","rob","grab","breach","fence","fit","hire","venue","buy","sell","load","unload","set","order","pack","bounce","raid","foil","duel","bribe","turf","street","fight","find","note","tombola","ballo","choose","chat","collect","side","lab"};
 /// <summary>La gente viene dove vi si vede: dopo quattro ore senza fare niente i clienti calano, fino a un quinto.</summary>
 public float Bustle=>Still<240?1:Math.Max(.2f,1-(Still-240)/180*.8f);
 public bool Execute(string line){bool ok=Run1(line);string verb=line.Split(' ')[0];if(ok&&lessons.TryGetValue(verb,out int taught))Learn(taught);if(ok&&(verb=="hire"||verb=="fit"||verb=="set"||verb=="unload"||verb=="move"||verb=="settle"))Seed();if(ok&&lively.Contains(verb)){if(stillTold)Say("Vi hanno rivisto in giro: i clienti tornano");Still=0;stillTold=false;}return ok;}
 bool Run1(string line){
  var a=line.Split(' ');
  int Num(int i)=>a.Length>i&&int.TryParse(a[i],NumberStyles.Integer,CultureInfo.InvariantCulture,out int n)?n:0;
  string Arg(int i)=>a.Length>i?a[i]:"";
  if(a[0]=="tombola"||a[0]=="ballo")return Feast(a);if(a[0]=="chat"||a[0]=="gig"||a[0]=="collect")return Reply(a);if(a[0]=="baron"||a[0]=="foil"||a[0]=="duel")return Versus(a);
  switch(a[0]){
   case "meet":{string w=Arg(1);if(!met.Contains(w)||Done("met_"+w)>0)return false;Mark("met_"+w);return true;}
   case "debt":{
    if(Arg(1)=="open"){if(Paid>=0)return false;Paid=0;DueDay=Day+2;return true;}
    if(Arg(1)!="pay"||!DebtDue||!Either(Rate1,"Rata del Barone"))return false;Paid++;Missed=0;DueDay=Day+(Mine.Any()||Paid<2?2:4);/* finché non avete un locale le rate grosse si diradano: chi va piano non affoga */Learn(25);if(Debt==0){Mark("free");Say("Il debito dello zio è saldato. Siete liberi.");}return true;}
   case "breach":{string s=Arg(1);int hits=Num(2);if(Breach!=""||ShopOpen(s)||!CanRob(s)||hits<0||hits>5)return false;Breach=s;Haul=0;Taken.Clear();Finesse=hits;Alarm=hits<2;breachLeft=240;Warm(hits<2?.08f:(5-hits)*.02f);return true;}
   case "grab":{int i=Num(1),v=Num(2);if(Breach==""||i<0||i>40||v<1||v>HaulMax(Breach)/2||!Taken.Add(i))return false;Haul=Math.Min(HaulMax(Breach),Haul+v);return true;}
   case "alarm":if(Breach==""||Alarm)return false;Alarm=true;Warm(.1f);return true;
   case "flee":{if(Breach=="")return false;string s=Breach;int v=Haul;bool loud=Alarm;
    if(Num(1)==1){if(v>0){Loot+=v;Mark("rob");if(s=="jewel")Mark("jewel");Warm((loud?.16f:.05f));}}
    else{foreach(var p in Gang())p.Cash-=Math.Min(p.Cash,30+(int)(p.Cash*.12f));Mark("busted");Warm(.25f);}
    EndBreach();return true;}
  case "can":{int v=Arg(1)==""?2:Num(1);if(v<1||v>2)return false;Gain(v);Mark("can");Tally("can");return true;}
   case "hand":{ // hand <importo con segno> <scoperto> <in borghese>
    var gig=Playing(Num(5));int top=gig!=null?GigLimit:Cap,v=Math.Max(-top,Math.Min(top,Num(1)));if(-v>Cash)v=-Cash;Gain(v);
    bool caught=Num(2)==1,cop=Num(3)==1;Mark("hand");if(chew>0)chew--;if(tipsy>0)tipsy--;if(v>0){Mark("won");Tally("cups",v);Learn(3);}else Learn(1);if(caught){Mark("caught");Tally("caught");}
    bool rich=Num(3)==2;int crowd=Math.Min(Cap,Num(4));
    if(caught)Streak=0;else if(v>0){Streak++;Stat["best"]=Math.Max(Done("best"),Streak);if(Streak%3==0)Mark("streak3");Mark("clean");if(cop)Mark("cop");if(rich)Mark("rich");if(crowd>0)Mark("side",crowd);}else{Streak=0;}
    duped=caught&&!cop;
    Warm(caught?(cop?.34f:.13f)*(Has("dente")?.8f:1):v>0?(cop?.05f:.013f):-.01f);
    if(gig!=null)GigHand(gig,v,caught);else Chatty(caught);if(cop&&caught)Say("Era un poliziotto in borghese. Il sospetto sale.");
    return true;}
   case "bet":{int v=Num(1);if(v<=0||v>Cash)return false;Cash-=v;return true;}
   case "win":if(Num(1)<0)return false;Gain(Num(1));Mark("luck");return true;
   case "buy":{
    string id=Arg(1);var item=Shelves.Find(id);
    if(item!=null){
     // cibi e bevande finiscono nella borsa: si consumano quando si vuole
     if(Toss.TryGetValue(id,out var air)){if(Held(id)+air.buy>air.most||!Pay(item.Price))return false;Bag[id]=Held(id)+air.buy;Mark("shop");return true;}
     if(Food.Contains(id)){if(Held(id)>=5||!Pay(item.Price))return false;Bag[id]=Held(id)+1;Mark("shop");Mark("tool");return true;}
     if(item.Once&&Has(id)||id=="kit"&&Held("kit")>=Vigor.Kits||!Pay(item.Price))return false;Mark("shop");
     switch(id){
      case "fiori":Warm(-.1f);Say("L'ispettrice Bruni ha trovato dei fiori sulla scrivania");break;case "pasta":Warm(-.03f);Say("Come la faceva lo zio, ma buona");break;case "kit":Bag["kit"]=Held("kit")+1;Tip("Il kit è nella borsa");break;
      case "gratta":Scratch();break;
      case "collana":Me.Own.Add(id);Warm(-.15f);Say("Zia Rosa non si commuove mai. Quasi mai.");break;
      default:Me.Own.Add(id);Tip(item.Name+": è tuo");break;}
     return true;}if(!Price.TryGetValue(id,out int price))return false;
    if(id=="crowbar"||id=="cutter"){
     if(Held(id)>0||id=="cutter"&&Mine.Count()==0)return false;
     if(!Pay(price))return false;Bag[id]=Held(id)+1;Mark("tool");return true;
    }
    if(Has(id)||!(id=="Van"?Charge(price,"Furgone"):Pay(price)))return false;
    if(Personal(id))Me.Own.Add(id);else Owned.Add(id);
    return true;}
   case "order":{string g=Arg(1);if(!Has("Van")||!Venues.Goods.ContainsKey(g)||Crates("depot")>=24||!Charge(Trade(g),"Ingrosso"))return false;Shift("depot",g,1);return true;}
   case "pack":{var v=Venues.Find(Arg(1));string g=Arg(2);if(v==null||Number(v,g)<1)return false;Count[v.Id+"."+g]--;Shift(v.Id,g,1);return true;}
   case "set":{var v=Venues.Find(Arg(1));string g=Arg(2);if(v==null||!Back(v)||Crates(v.Id,g)<1||!v.Room.TryGetValue(g,out int free)||Number(v,g)>=free)return false;Shift(v.Id,g,-1);Count[v.Id+"."+g]=Number(v,g)+1;return true;}
   case "load":{string p=Arg(1),g=Arg(2);if(!Has("Van")||p=="van"||Crates(p,g)<1||Crates("van")>=VanRoom)return false;Shift(p,g,-1);Shift("van",g,1);return true;}
   case "unload":{var v=Venues.Find(Arg(1));var l=Boxes("van");if(v==null||!Has(v.Id)||l.Count==0)return false;string g=l[0];Shift("van",g,-1);
    if(Back(v)&&v.Room.TryGetValue(g,out int free)&&Number(v,g)<free)Count[v.Id+"."+g]=Number(v,g)+1;else Shift(v.Id,g,1);Mark("unload");return true;}
   case "see":{string t=Arg(1);if(t!="borgo"&&t!="riva"||Done("t_"+t)>0)return false;Mark("t_"+t);return true;}
   case "bus":if(!Pay(5))return false;Tick(25);Mark("bus");return true;
   // locali: prima la facciata, poi il retro, poi quello che ci sta dentro
   case "venue":{var v=Venues.Find(Arg(1));if(v==null||Has(v.Id)||!Unlocked(v)||!Charge(v.Price,v.Name))return false;Owned.Add(v.Id);Say(v.Name+(v.Palace?" apre le porte. Siete il banco, sul serio.":": è vostro, retro compreso. "+(Served(v)?"La facciata lavora già da sola":"Per aprire davanti serve un commesso")));return true;}
   case "till":{ // till <locale> [macchina]: si svuota un cassetto alla volta, o tutto in una volta dal computer
    var v=Venues.Find(Arg(1));if(v==null||!Has(v.Id))return false;string u=Arg(2);int n=0;foreach(var k in tills.Keys.Where(k=>u==""?k.StartsWith(v.Id+"."):k==v.Id+"."+u).ToList()){int m=(int)tills[k];if(m<1)continue;n+=m;tills[k]-=m;}
    if(n<1)return false;Cash+=n;Mark("till");if(n>=20)Learn(2);return true;}
   case "bank":{if(!Shared)return false; // bank in|out <importo>: si versa e si preleva solo agli sportelli
    int n=Num(2);if(Arg(1)=="in"){n=Math.Min(n,Cash);if(n<1)return false;Cash-=n;Post(n,"Versamento",Me.Name);Mark("deposit",n);return true;}
    if(Arg(1)=="out"){n=Math.Min(n,Bank);if(n<1)return false;Post(-n,"Prelievo",Me.Name);Cash+=n;return true;}return false;}
   case "dent":{string id=Arg(1);int n=Num(2);if(!Cars.Contains(id)||!Has(id)||n<1||n>60)return false;Stat["w_"+id]=Math.Min(100,Wear(id)+n);return true;}
   case "fix":{string id=Arg(1);if(!Cars.Contains(id)||Wear(id)<1||!Pay(FixCost(id)))return false;Stat["w_"+id]=0;Mark("fixed");return true;}
   case "fit":{var v=Venues.Find(Arg(1));string id=Arg(2);if(v==null||!Back(v)||!v.Room.TryGetValue(id,out int room)||Number(v,id)>=room)return false;if(!Charge(Venues.Goods[id].Price,Venues.Goods[id].Name))return false;Count[v.Id+"."+id]=Number(v,id)+1;Mark("fit");return true;}
   case "sell":{var v=Venues.Find(Arg(1));string id=Arg(2);if(v==null||Number(v,id)<1)return false;Count[v.Id+"."+id]--;Post(Venues.Goods[id].Price/2,"Vendita");return true;}
   case "style":{var v=Venues.Find(Arg(1));int n=Num(2);if(v==null||!Back(v)||n<0||n>=v.Themes||n==Theme(v)||!Charge(150+v.Price/50,"Tinteggiatura"))return false;Look[v.Id]=n;Mark("theme");return true;}
   case "open":{var v=Venues.Find(Arg(1));if(v==null||!Back(v))return false;if(Num(2)==1)Closed.Remove(v.Id);else Closed.Add(v.Id);return true;}
   case "raid":return Answer(Arg(1));
   case "bounce":if(Brawl==""||Brawl!=Arg(1))return false;Brawl="";Mark("bounce");Gain(20+Mine.Count()*15);Say("Fuori! La sala applaude e lascia una mancia");return true;
   case "deal":{ // deal <incasso> <scoperto> <prenotazione> <locale.tavolo>: una mano diretta da voi. Se si perde pagano prima le fiches del tavolo
    int v=Num(1);string desk=Arg(4);if(v<0&&chips.TryGetValue(desk,out float pile)&&pile>0){int from=Math.Min(-v,(int)pile);chips[desk]=pile-from;v+=from;Mark("paidchips",from);}if(-v>Cash)v=-Cash;if(v!=0)Gain(v);Mark("dealt");if(Num(2)==1){Warm(.09f);Mark("caught");}var party=Invites.FirstOrDefault(o=>o.Id==Num(3)&&o.Kind=="tavolo"&&o.State==1&&Now>=o.From);if(party!=null&&--party.Left<=0)TableDone(party,People.Who(party.Who).Happy);return true;}
   case "name":{string s=new string(line.Length>5?line.Substring(5).ToUpperInvariant().Where(c=>c>='A'&&c<='Z'||c>='0'&&c<='9'||c==' ').Take(12).ToArray():new char[0]).Trim();if(s.Length<2)return false;Sign=s;Mark("name");return true;}
   case "pay":return Pay(Num(1));
   case "hire":{int i=Num(1);var v=Venues.Find(Arg(2));if(i<0||i>=Candidates.Count||v==null||!Back(v)||Staff.Count>=60)return false;
    var w=Candidates[i];if(Arg(3).Length>1&&Arg(3)!=w.Name){Tip(Arg(3)+" se n'è già andato: guarda chi c'è adesso");return false;}if(!Wages(w.Wage,"Assunzioni"))return false;Candidates.RemoveAt(i);w.Place=Arg(2);Staff.Add(w);Mark("hired");if(w.Role=="Manager")Sweep(v,true);return true;}
   case "move":{int i=Num(1);var v=Venues.Find(Arg(2));if(i<0||i>=Staff.Count||v==null||!Back(v)||Staff[i].Place=="molo")return false;Staff[i].Place=v.Id;return true;}
   case "settle":{int i=Num(1);if(i<0||i>=Staff.Count||Staff[i].Owed<1||!Wages(Staff[i].Settle,"Arretrati"))return false;Staff[i].Owed=Staff[i].Late=0;Say(Staff[i].Name+" torna al lavoro");return true;}
   case "fire":{int i=Num(1);if(i<0||i>=Staff.Count)return false;Staff.RemoveAt(i);return true;}
   case "rob":{string s=Arg(1);if(!CanRob(s))return false;
    bool shut=!ShopOpen(s);int v=(s=="jewel"?420:s=="fashion"?170:80)+random.Next(60);
    robbed[s]=Day;Mark("rob");if(s=="jewel")Mark("jewel");Loot+=v;Warm((shut?.2f:.36f));Say("Merce per $"+v+". Portala al banco dei pegni.");return true;}
   case "fence":if(Loot<=0)return false;{int paid=(int)(Loot*FenceShare);var all=Gang().ToList();foreach(var p in all)p.Cash+=paid/all.Count;Earned+=paid;Say("Ricettato per $"+paid+(all.Count>1?": $"+paid/all.Count+" a testa":""));}Loot=0;Mark("fence");return true;
   case "drink":return Execute("eat coffee");
   case "eat":{string id=Arg(1);if(!Food.Contains(id)||Held(id)<1)return false;Bag[id]--;Mark("ate");Tally("ate");
    switch(id){case "coffee":Warm(-.04f);Mark("coffee");Tip("Un sorso, un respiro. Il sospetto cala");break;case "cornetto":Warm(-.025f);Tip("Zucchero a velo ovunque, pensieri zero");break;case "camomilla":Warm(-.06f);Tip("Respiri. Anche la questura respira");break;case "filato":Warm(-.02f);Tip("Appiccica le dita, scioglie i pensieri");break;case "mela":Warm(-.03f);Tip("Croccante fuori, dolce dentro. Come Zia Rosa, al contrario");break;case "panino":Tip("Con lo stomaco pieno si pensa meglio");break;case "energy":Tip("Le gambe vanno da sole per due minuti");break;case "gomme":chew=5;Tip("Menta forte: mani ferme per 5 mani");break;case "spritz":tipsy=3;Tip("I prossimi tre clienti puntano di più");break;}return true;}
   case "use":{ // oggetti dei locali: rendono qualcosa solo un certo numero di volte al giorno
    string id=Arg(1);if(!Uses.All.TryGetValue(id,out var c))return false;bool fresh=Used(id)<c.Max;if(!fresh&&id!="sit"){Tip("Per oggi basta così");return false;}if(!Pay(c.Price))return false;Mark("u_"+id);if(!fresh)return true;
    switch(id){
     case "posy":Warm(-.05f);if(Plot=="soffiata")Foiled(true);break;
     case "soda":case "gum":case "fruit":case "bite":{string food=id=="soda"?"energy":id=="gum"?"gomme":id=="fruit"?"mela":"panino";Bag[food]=Math.Min(5,Held(food)+1);break;}
     case "sit":Warm(-.006f);return true;case "eggs":Gain(3);break;case "fire":Warm(-.02f);break;case "gnome":Mark("gnome");if(Done("gnome")%7==0){Gain(7);Tip("Sotto il nano c'erano $7. E un biglietto: «bravo»");return true;}break;case "bbq":case "grill":Bag["panino"]=Math.Min(5,Held("panino")+1);break;case "pong":Gain(6);Mark("pongwin");break;case "sip":Warm(-.01f);break;case "moka":Warm(-.02f);break;case "wall":break;case "wash":Warm(-.03f);break;case "juke":case "punch":break;case "spar":Gain(15);break;
     case "draw":Scratch();return true;case "coin":if(random.Next(100)<7){Gain(25);Tip("La fontana restituisce: +$25");return true;}break;
     case "trash":{int v=random.Next(100)<45?1+random.Next(4):0;Gain(v);Tip(v>0?"Nel cestino: $"+v:"Solo cartacce");return true;}case "rummage":{int v=random.Next(100)<35?6+random.Next(20):0;Gain(v);Tip(v>0?"Sotto un vecchio disco: $"+v:"Polvere e ricordi");return true;}
     case "post":break;case "toast":tipsy=3;Boost(Math.Min(1.4f,boost+.04f));break;case "ferris":Warm(-.02f);break;
     case "spin":{int v=(random.Next(20)==0?250:15+random.Next(60))+Mine.Count()*12;Gain(v);Tip("La ruota si ferma su $"+v);return true;}}
    Tip(c.Done);return true;}
   case "bump":Mark("hurt");return true;
   case "rush":return Arg(1)=="go"?RushGo(Arg(2),Arg(3)=="prova"):Arg(1)=="via"?RushSerious():Arg(1)=="do"?RushDo(Num(2)):false;
   case "lab":return Lab1(a);case "dev":return Dev1(Arg(1),a.Length>2?Num(2):0);
   case "toss":{string id=Arg(1);if(!Toss.ContainsKey(id)||Held(id)<1)return false;Bag[id]--;Mark("toss");return true;}
   case "gag":if(!gags.Contains(Arg(1)))return false;Tally(Arg(1));Mark("g_"+Arg(1));return true;
   case "ko":{int v=Vigor.Bill(Cash);Cash-=v;Mark("ko");Tally("ko");return true;}
   case "mend":if(Held("kit")<1)return false;Bag["kit"]=Held("kit")-1;Mark("mended");return true;
   case "fight":{ // start: il cliente beffato fa da solo e non chiama nessuno; win: chi lo stende si tiene gli spiccioli
    string w=Arg(1);if(w=="start"){if(!duped)return false;duped=false;feud=true;Warm(-.1f);return true;}
    if(w=="win"){if(!feud)return false;feud=false;Mark("box");Tally("box");Gain(6+random.Next(15));return true;}
    if(w=="bully"){Warm(.05f);Mark("paura");return true;}if(w=="law"){Warm(.22f);return true;}return false;}
   case "claim":return Claim();
   case "street":{ if(Arg(1)=="tip"){if(!Pay(1))return false;Mark("tip");if(Done("tip")%5==1)Mark("cuore");return true;} // incontri per strada: al massimo otto al giorno
    int k=Done("stday");if(k/100!=Day)k=Day*100;if(k%100>=8)return false;string w=Arg(1);int pay=0;
    if(w=="thief"){pay=12+random.Next(20);Mark("cuore");Mark("hero");Give("heat",-6);}else if(w=="guide"){pay=5+random.Next(8);Mark("cuore");}else if(w=="wrong")Mark("paura");else if(w=="gift"&&Math.Abs(Heart)>=4)pay=8+random.Next(16);else return false;
    Stat["stday"]=k+1;if(pay>0)Gain(pay);return true;}
   case "find":{string f=Arg(1);if(!Tale.Finds.ContainsKey(f)||Done("f_"+f)>0)return false;Mark("f_"+f);Mark("find");Gain(5);return true;}
   case "note":{int i=Num(1);if(i<0||i>=Tale.Notes.Length||Done("n_"+i)>0)return false;Mark("n_"+i);Mark("note");return true;}
   case "cone":if(!Pay(2))return false;Mark("cone");Give("heat",-3);return true;
   case "ledger":if(Done("note")<Tale.Notes.Length||Done("ledger")>0)return false;Mark("ledger");return true;
   // in compagnia si vota: decide la maggioranza, a pari voti la prima scelta fatta
   case "end":{int n=Num(1);if(Current!=null||Done("end")>0||n<1||n>3||n==3&&Done("ledger")==0)return false;if(!Poll(ref n))return true;Mark("end",n);if(n==1){Give("cash",50000);Mark("paura",5);}else if(n==2){Give("heat",-100);Boost(1.6f);Mark("cuore",5);}else{Boost(1.4f);Mark("cuore",3);}return true;}
   case "choose":{var d=Pending;if(d==null)return false;Trouble="";Mark("choice");if(Fate.Souls.TryGetValue(d.Id,out var soul)){int h=Num(1)==0?soul.a:soul.b;if(h>0)Mark("cuore",h);else if(h<0)Mark("paura",-h);}Mark("d_"+d.Id);Say((Num(1)==0?d.Left:d.Right)(this,random));return true;}
   case "taxi":{int v=Num(1);if(v<=0||v>150)return false;Gain(v);Mark("taxi");Tip("Corsa pagata  ·  +$"+v);return true;}
   case "turf":{string id=Arg(1);var d=Fate.Districts.FirstOrDefault(q=>q.Id==id);if(d==null||!Has("palace"))return false;int l=Turf.TryGetValue(id,out int n)?n:0;if(l>=3||!Charge(TurfPrice(d),d.Name))return false;Turf[id]=l+1;Say(l==0?d.Name+" è vostro":d.Name+" sale al livello "+(l+1));return true;}
   case "bribe":{if(!Either(BribeCost,"Una buona parola"))return false;Warm(-.3f);Mark("bribe");Say("Qualcuno ha chiuso un occhio.");return true;}
   case "side":{int i=Num(1);var q=Tale.Sides.ElementAtOrDefault(i);if(q==null||Sides.Contains(q.Title)||!q.Met(this))return false;Sides.Add(q.Title);Reward(q.Reward);Say("Fatto: "+q.Title+"  ·  +$"+Prize(q.Reward)+(Here.Count>1?" a testa":""));return true;}
   case "sleep":{
    float wake=7*60,left=(wake-Minute+24*60)%(24*60);if(left<60)left+=24*60;
    if(!Night&&Minute>=wake&&Minute<17*60){Say("È presto per dormire.");return false;}
    Abed.Add(Who);if(Here.Count>1&&!Here.All(Abed.Contains))return true;
    Night1(left);return true;}
   case "rise":return Abed.Remove(Who);
  }
  return false;
 }
 void Night1(float left){Abed.Clear();if(Party!=null)RushEnd();Ceremony();asleep=true;Tick(left);asleep=false;Mark("slept");Warm(Has("bed1")?-.14f:-.07f);}
 /// <summary>Qualcuno è uscito dalla partita: se gli altri dormono già tutti, la notte passa.</summary>
 public void Roll(IEnumerable<string> keys){Here.Clear();Here.UnionWith(keys);Abed.IntersectWith(Here);if(Here.Count>0&&Abed.Count>0&&Here.All(Abed.Contains)){float left=(7*60-Minute+24*60)%(24*60);if(left<60)left+=24*60;Night1(left);}}
 // ---------------------------------------------------------------- i mezzi si ammaccano
 public static readonly HashSet<string> Cars=new HashSet<string>{"Scooter","Apetta","CarCity","Van","CarClassic","CarSpider","CarSport","CarLimo"};
 /// <summary>Danni del mezzo da 0 (nuovo) a 100 (da rottamare).</summary>
 public int Wear(string id)=>Done("w_"+id);
 public int FixCost(string id)=>Math.Max(5,(int)(Math.Sqrt(Price[id])*1.6f*Wear(id)/100));
 void Scratch(){int k=random.Next(1000),win=k<5?200:k<40?40:k<120?10:k<300?5:0;Gain(win);if(win>0)Mark("luck");Tip(win>0?"Fortuna… $"+win+"!":"Niente. Ma che emozione");}
 public int TurfPrice(District d)=>Turf.TryGetValue(d.Id,out int l)?(int)(d.Price*(.7f+.5f*l)):d.Price;
 /// <summary>Zona verde quando si dirige un tavolo: talento, gemelli e mazzo segnato la allargano.</summary>
 public float Sleight=>.13f+(Has("gemelli")?.03f:0)+(Has("deck")?.03f:0);
 /// <summary>Nuovi traguardi raggiunti, da festeggiare una volta sola.</summary>
 public string Unlock(){foreach(var q in Fate.Trophies)if(!Trophies.Contains(q.Name)&&q.Won(this)){Trophies.Add(q.Name);return q.Name;}return null;}
 public bool Unlocked(Venue v){int i=Array.IndexOf(Venues.All,v);return i==0||Back(Venues.All[i-1]);}
 public Venue Next=>Venues.All.FirstOrDefault(v=>!Has(v.Id));
 /// <summary>Il telefono si guadagna con la storia.</summary>
 public bool HasPhone=>Has("phone");
 public readonly HashSet<string> Sides=new HashSet<string>();
 /// <summary>Al massimo tre secondarie in vista, nell'ordine in cui diventano possibili.</summary>
 public List<(int index,Mission quest)> Extra(){var l=new List<(int,Mission)>();for(int i=0;i<Tale.Sides.Length&&l.Count<3;i++){var q=Tale.Sides[i];if(!Sides.Contains(q.Title)&&(q.When==null||q.When(this)))l.Add((i,q));}return l;}
 public Mission Current=>Story<Tale.Missions.Length?Tale.Missions[Story]:null;
 /// <summary>Premio di una missione, a testa: da soli un terzo in più, in compagnia ognuno un po' meno, così la banda non corre il doppio.</summary>
 public int Prize(int n){int c=Here.Count;if(n<=0)return n;return !Shared?(int)Math.Round(n*1.35f):c<2?n:(int)Math.Round(n*(1+.5f*(c-1))/c);}
 void Reward(int n){n=Prize(n);foreach(var p in Gang())p.Cash+=n;Earned+=n;}
 bool Claim(){
  var m=Current;if(m==null||!m.Met(this))return false;
  Story++;Reward(m.Reward);return true;
 }
 public string Goal()=>Current!=null?Current.Task:"La città è vostra. Siete il banco.";

 static string F(float v)=>v.ToString("R",CultureInfo.InvariantCulture);
 public string Save(){
  var b=new StringBuilder("v2");b.Append(";ed=19");
  b.Append(";brk=").Append(Breach).Append(";haul=").Append(Haul).Append(";alm=").Append(Alarm?1:0).Append(";tkn=").Append(string.Join("|",Taken)).Append(";paid=").Append(Paid).Append(";due=").Append(DueDay).Append(";miss=").Append(Missed).Append(";morn=").Append(morning1).Append(";yest=").Append(Yesterday);
  b.Append(";purse=").Append(string.Join("|",Purses.Select(q=>q.Key+"~"+q.Value.Name+"~"+q.Value.Cash+"~"+string.Join("+",q.Value.Own)+"~"+string.Join("+",q.Value.Bag.Where(z=>z.Value!=0).Select(z=>z.Key+"*"+z.Value))+"~"+string.Join("+",q.Value.Today.Select(z=>z.Key+"*"+z.Value)))));
  b.Append(";here=").Append(string.Join("|",Here)).Append(";abed=").Append(string.Join("|",Abed)).Append(";fine=").Append(Finesse).Append(";tally=").Append(Tallied).Append(";tills=").Append(string.Join("|",tills.Where(q=>q.Value>0).Select(q=>q.Key+","+F(q.Value)))).Append(";moves=").Append(string.Join("|",Moves.Select(q=>q.day+","+q.who+","+q.sum+","+q.why)));
  b.Append(";shr=").Append(Shared?1:0).Append(";bank=").Append(bank).Append(";day=").Append(Day).Append(";min=").Append(F(Minute)).Append(";heat=").Append(F(Heat));
  b.Append(";loot=").Append(Loot).Append(";sum=").Append(Earned).Append(";inc=").Append(LastIncome);
  string Join(Dictionary<string,int> q)=>string.Join("|",q.Select(p=>p.Key+","+p.Value));
  b.Append(";run=").Append(Streak).Append(";lost=").Append(Lost).Append(";boost=").Append(F(boost)).Append(";calm=").Append(F(calm)).Append(";trouble=").Append(Trouble);
  b.Append(";turf=").Append(Join(Turf)).Append(";dawn=").Append(Join(dawn)).Append(";won=").Append(string.Join("|",Trophies));
  b.Append(";story=").Append(Story).Append(";sides=").Append(string.Join("|",Sides)).Append(";closed=").Append(string.Join("|",Closed)).Append(";sealed=").Append(Join(Sealed)).Append(";look=").Append(Join(Look)).Append(";sign=").Append(Sign).Append(";chew=").Append(chew).Append(";tipsy=").Append(tipsy).Append(";box=").Append(Join(Stock));
  b.Append(";brawl=").Append(Brawl).Append(";brawlm=").Append(BrawlLeft).Append(";bust=").Append(Raid==null?"":Raid.Venue+","+Raid.Bribe+","+Raid.Days+","+Raid.Left);
  b.Append(";stat=").Append(string.Join("|",Stat.Select(p=>p.Key+","+p.Value)));
  b.Append(";own=").Append(string.Join("|",Owned));
  b.Append(";cnt=").Append(string.Join("|",Count.Select(p=>p.Key+","+p.Value)));
  b.Append(";rob=").Append(string.Join("|",robbed.Select(p=>p.Key+","+p.Value)));
  b.Append(";staff=").Append(string.Join("|",Staff.Select(w=>w.Pack())));
  b.Append(";cand=").Append(string.Join("|",Candidates.Select(w=>w.Pack())));
  b.Append(";tomb=").Append(Game?.Pack()??"");b.Append(SaveGigs());b.Append(SaveFun());b.Append(SaveLab());return b.ToString();
 }
 /// <summary>Carica in modo atomico: con dati non validi lo stato resta com'era.</summary>
 public bool Load(string text){
  if(string.IsNullOrEmpty(text)||!text.StartsWith("v2;"))return false;
  try{
   var d=text.Split(';').Skip(1).Select(p=>p.Split(new[]{'='},2)).ToDictionary(p=>p[0],p=>p[1]);
   string[] List(string k)=>d.TryGetValue(k,out var s)&&s.Length>0?s.Split('|'):new string[0];
   int I(string k)=>int.Parse(d[k],CultureInfo.InvariantCulture);
   float R(string k)=>float.Parse(d[k],CultureInfo.InvariantCulture);
   int cash=d.ContainsKey("cash")?I("cash"):0,bank=d.ContainsKey("bank")?I("bank"):0,day=I("day"),loot=I("loot"),sum=I("sum"),inc=I("inc");
   float min=R("min"),heat=R("heat");
   var own=List("own");
   var cnt=List("cnt").Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>int.Parse(s[1]));
   var rob=List("rob").Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>int.Parse(s[1]));
   var staff=List("staff").Select(Worker.Unpack).Where(w=>w.Place!="grotta").ToList();var cand=List("cand").Select(Worker.Unpack).Where(w=>Roles.Contains(w.Role)).ToList();
   Dictionary<string,int> Map(string k)=>List(k).Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>int.Parse(s[1]));
   var tomb=Tombola.Unpack(d.TryGetValue("tomb",out var tb0)?tb0:"");var gigs=LoadGigs(List);var fun=LoadFun(d);var lab=LoadLab(d);var bag=Map("bag");var stat=Map("stat");var sides=List("sides");var closed=List("closed");var seal=Map("sealed");var style=Map("look");var box=Map("box");string sign=d.TryGetValue("sign",out var z1)?z1:"FORTUNA",brawl=d.TryGetValue("brawl",out var z2)?z2:"";int brawlLeft=d.ContainsKey("brawlm")?I("brawlm"):0;Raid raid=null;if(d.TryGetValue("bust",out var z3)&&z3!=""){var h=z3.Split(',');raid=new Raid{Venue=h[0],Bribe=int.Parse(h[1]),Days=int.Parse(h[2]),Left=int.Parse(h[3])};}
   if(closed.Concat(seal.Keys).Concat(style.Keys).Concat(staff.Select(w=>w.Place).Where(w=>w!="molo")).Any(id=>Venues.Find(id)==null)||raid!=null&&Venues.Find(raid.Venue)==null||brawl!=""&&Venues.Find(brawl)==null)return false;
   int story=d.ContainsKey("story")?I("story"):0;
   var turf=Map("turf");var morning=Map("dawn");var cups=List("won");int run=d.ContainsKey("run")?I("run"):0,lost=d.ContainsKey("lost")?I("lost"):-1;float k=d.ContainsKey("boost")?R("boost"):1,rest=d.ContainsKey("calm")?R("calm"):8;string trouble=d.TryGetValue("trouble",out var q)?q:"";
   if(turf.Keys.Any(id=>!Fate.Districts.Any(z=>z.Id==id)))return false;
   // partite iniziate prima del carretto: chi aveva già il banco se lo tiene, la storia scala di una tappa
   if(!d.ContainsKey("ed")){if(story>=Tale.CartStep)story++;}
   // il banco si comincia sul cartone: il carretto resta solo a chi ha già comprato un locale
   if(!d.ContainsKey("ed")||int.Parse(d["ed"])<16){if(!own.Any(o=>Venues.Find(o)!=null)&&story>Tale.CartStep)story=Tale.CartStep;}
   // la bancarella non c'è più: chi l'aveva comprata riprende i suoi soldi
   if(own.Contains("cart")){own=own.Where(o=>o!="cart").ToArray();if(int.Parse(d.TryGetValue("ed",out var ed0)?ed0:"0")>=16)cash+=500;}
   // dalla 17: conto comune, retri compresi nel prezzo e tre tappe in più nella storia
   if(int.Parse(d.TryGetValue("ed",out var ed1)?ed1:"0")<17){story+=story<7?0:story<9?1:story<12?2:3;if(own.Any(o=>Venues.Find(o)!=null)){bank=cash/2;cash-=bank;}own=own.Where(o=>!o.EndsWith("*")).ToArray();}
   int refund=0;foreach(var (tool,back) in new[]{("t_dadi",90),("t_mazzi",480),("t_gratta",1500)})if(own.Contains(tool)){refund+=back;own=own.Where(o=>o!=tool).ToArray();}
   if(int.Parse(d.TryGetValue("ed",out var ed2)?ed2:"0")<19&&story==Tale.Missions.Length-1&&stat.ContainsKey("end")){story++;stat["duel"]=1;}
   var purses=new SortedDictionary<string,Purse>(StringComparer.Ordinal);
   if(d.ContainsKey("purse"))foreach(var s in List("purse")){var q0=s.Split('~');var p=new Purse{Name=q0[1],Cash=int.Parse(q0[2])};if(p.Cash<0)return false;foreach(var o in q0[3].Split('+'))if(o!="")p.Own.Add(o);foreach(var o in q0[4].Split('+'))if(o!=""){var z=o.Split('*');p.Bag[z[0]]=int.Parse(z[1]);}if(q0.Length>5)foreach(var o in q0[5].Split('+'))if(o!=""){var z=o.Split('*');p.Today[z[0]]=int.Parse(z[1]);}purses[q0[0]]=p;}
   else{var p=new Purse{Cash=cash};foreach(var o in own)if(Personal(o))p.Own.Add(o);foreach(var q0 in bag)p.Bag[q0.Key]=q0.Value;purses[Who]=p;own=own.Where(o=>!Personal(o)).ToArray();}
   var till=List("tills").Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>float.Parse(s[1],CultureInfo.InvariantCulture));var moves=List("moves").Select(s=>s.Split(',')).Select(s=>(int.Parse(s[0]),s[1],int.Parse(s[2]),s[3])).ToList();if(bank<0||till.Keys.Any(k0=>Venues.Find(k0.Split('.')[0])==null))return false;foreach(var k0 in till.Keys.Where(k0=>!k0.Contains('.')).ToList()){bank+=(int)till[k0];till.Remove(k0);}
   foreach(var p0 in purses.Values)foreach(var k0 in p0.Bag.Keys.Where(k0=>k0.StartsWith("w_")||k0.StartsWith("r_")).ToList())p0.Bag.Remove(k0);if(refund>0&&purses.Count>0)purses.Values.First().Cash+=refund;
   if(story<0||story>Tale.Missions.Length)return false;
   if(cash<0||day<1||min<0||min>=1440)return false;
   int O(string key,int no)=>d.ContainsKey(key)?I(key):no;string breach=d.TryGetValue("brk",out var z5)?z5:"";if(breach!=""&&!Robbable(breach))return false;int paid=O("paid",-1);if(paid<-1||paid>Rates.Length)return false;var taken=List("tkn").Select(int.Parse).ToArray();
   Breach=breach;Haul=O("haul",0);Alarm=O("alm",0)==1;Taken.Clear();Taken.UnionWith(taken);if(Breach!=""&&breachLeft<=0)breachLeft=120;Paid=paid;DueDay=O("due",0);Missed=O("miss",0);morning1=O("morn",sum);Yesterday=O("yest",0);
   Purses.Clear();foreach(var q0 in purses)Purses[q0.Key]=q0.Value;this.bank=bank;Shared=d.TryGetValue("shr",out var sh0)?sh0=="1":purses.Count>1;if(!Shared&&bank>0&&Purses.Count>0){var first=Purses.TryGetValue(Who,out var mine0)?mine0:Purses.Values.First();first.Cash+=bank;this.bank=0;}Moves.Clear();Moves.AddRange(moves);tills.Clear();foreach(var q0 in till)tills[q0.Key]=q0.Value;brim.Clear();Here.Clear();Here.UnionWith(List("here"));Abed.Clear();Abed.UnionWith(List("abed"));Finesse=O("fine",5);Tallied=O("tally",0);
   Day=day;Loot=loot;Earned=sum;LastIncome=inc;Raid=raid;Brawl=brawl;BrawlLeft=brawlLeft;Sign=sign;Minute=min;Heat=Math.Max(0,Math.Min(1,heat));
   Streak=run;Lost=lost;boost=k;calm=rest;Trouble=trouble;void Put(Dictionary<string,int> a,Dictionary<string,int> z){a.Clear();foreach(var p in z)a[p.Key]=p.Value;}Put(Turf,turf);Put(dawn,morning);Trophies.Clear();Trophies.UnionWith(cups);
   Put(Sealed,seal);Put(Look,style);Put(Stock,box);chew=d.ContainsKey("chew")?I("chew"):0;tipsy=d.ContainsKey("tipsy")?I("tipsy"):0;Sides.Clear();Sides.UnionWith(sides);Closed.Clear();Closed.UnionWith(closed);
   Story=story;Stat.Clear();foreach(var p in stat)Stat[p.Key]=p.Value;
   Owned.Clear();Owned.UnionWith(own);Count.Clear();foreach(var p in cnt)Count[p.Key]=p.Value;
   robbed.Clear();foreach(var p in rob)robbed[p.Key]=p.Value;
   Game=tomb;gigs();fun();Staff.Clear();Staff.AddRange(staff);Candidates.Clear();Candidates.AddRange(cand);lab();return true;
  }catch(Exception e) when(e is FormatException||e is KeyNotFoundException||e is IndexOutOfRangeException||e is ArgumentException||e is OverflowException){return false;}
 }
 /// <summary>Chi si ferma al banchetto: più sospetto, più agenti in borghese.</summary>
 public Client Draw(Random r){
  double v=r.NextDouble(),cop=.03+Heat*.22;
  if(Day>1||Earned>60){if(v<cop)return Client.InBorghese;if(v<cop+.12)return Client.Riccone;}
  v=r.NextDouble();return v<.45?Client.Distratto:v<.78?Client.Curioso:Client.Attento;
 }
 public Observer Observe(Client c,int seed){
  var tier=c switch{Client.Distratto=>Observer.Tier.Principiante,Client.Curioso=>Observer.Tier.Occasionale,Client.Attento=>Observer.Tier.Abituale,Client.Riccone=>Observer.Tier.Occasionale,_=>Observer.Tier.Esperto};
  var o=new Observer(tier,seed);
  // carattere del cliente: chi segue bene il dado va distratto col trucco, chi fissa le mani lascia poco spazio
  (o.recall,o.skill,o.attention,o.risk)=c switch{Client.Distratto=>(.60f,.25f,.24f,.86f),Client.Curioso=>(.84f,.45f,.42f,.68f),Client.Attento=>(.985f,.85f,.60f,.46f),Client.Riccone=>(.90f,.5f,.50f,.56f),_=>(.995f,.95f,.70f,.36f)};
  o.attention=Math.Max(.1f,o.attention+Math.Min(.1f,Done("won")*.0012f));
  // chi si siede ha in tasca più del minimo: la puntata massima cresce con la fama del banco
  int fame=Math.Min(10,Done("won")/3);
  float v=c switch{Client.Distratto=>4+random.Next(5),Client.Curioso=>5+random.Next(6),Client.Attento=>7+random.Next(7),Client.Riccone=>18+random.Next(9),_=>9+random.Next(7)}+fame*.4f;
  v*=Offers;if(Has("compare"))v*=1.5f;v*=.6f+.4f*Math.Min(1,Done("won")/40f);o.stake=Math.Min(Cap,Math.Max(2,(int)v));
  return o;
 }
}
}
