using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;
namespace Hustle {
/// <summary>Dipendente del casinò: ruolo, paga giornaliera, un pregio o un difetto.</summary>
public sealed class Worker {
 public string Name,Role,Trait;
 public int Wage;
 public string Pack()=>Name+","+Role+","+Trait+","+Wage;
 public static Worker Unpack(string s){var a=s.Split(',');return new Worker{Name=a[0],Role=a[1],Trait=a[2],Wage=int.Parse(a[3])};}
}
public enum Client {Distratto,Curioso,Attento,Riccone,InBorghese}
/// <summary>
/// Stato comune della banda. Nessuna dipendenza da Unity: l'host la esegue, i client ricevono Save().
/// Ogni modifica passa da Execute, così in rete viaggiano solo comandi testuali.
/// </summary>
public sealed class Sim {
 public const float Open=8*60,Evening=20*60;
 public int Cash{get;private set;}
 public int Day{get;private set;}=1;
 public float Minute{get;private set;}=8*60;
 public float Heat{get;private set;}
 public int Loot{get;private set;}
 public bool NightShift{get;private set;}
 public int RaidUntil{get;private set;}
 public int Earned{get;private set;}
 public int LastIncome{get;private set;}
 public readonly HashSet<string> Owned=new HashSet<string>();
 public readonly Dictionary<string,int> Count=new Dictionary<string,int>();
 public readonly List<Worker> Staff=new List<Worker>();
 public readonly List<Worker> Candidates=new List<Worker>();
 readonly Dictionary<string,int> robbed=new Dictionary<string,int>();
 readonly Queue<string> notices=new Queue<string>();
 readonly Random random;
 float carry,clock;

 public static readonly Dictionary<string,int> Price=new Dictionary<string,int>{
  {"bed1",150},{"light1",120},{"safe1",250},{"laundry",400},{"backroom",900},{"fortuna",5000},
  {"slot",350},{"blackjack",900},{"roulette",1400},{"baccarat",1200},{"bar",800},
  {"palm",120},{"sofa",240},{"chandelier",600},{"jukebox",450},{"aquarium",700},{"statue",2200},
  {"coffee",3},{"crowbar",120},{"cutter",900},
  {"CarCity",1200},{"CarClassic",3800},{"CarSport",18000},{"compare",20}};
 /// <summary>Posti disponibili in sala per ogni arredo, come nella planimetria.</summary>
 public static readonly Dictionary<string,int> Room=new Dictionary<string,int>{{"slot",10},{"blackjack",2},{"roulette",2},{"baccarat",2},{"bar",1},{"palm",4},{"sofa",2},{"chandelier",2},{"jukebox",1},{"aquarium",1},{"statue",1}};
 /// <summary>Quanto ogni arredo aumenta l'incasso della sala.</summary>
 public static readonly Dictionary<string,float> Charm=new Dictionary<string,float>{{"palm",.02f},{"sofa",.04f},{"chandelier",.07f},{"jukebox",.07f},{"aquarium",.09f},{"statue",.16f}};
 /// <summary>Oggetti nella borsa comune, nell'ordine della barra.</summary>
 public static readonly string[] Slots={"cups","coffee","crowbar","cutter","loot","key"};
 public const int Themes=4;
 public int Theme{get;private set;}
 public int Story{get;private set;}
 public readonly Dictionary<string,int> Bag=new Dictionary<string,int>();
 public readonly Dictionary<string,int> Stat=new Dictionary<string,int>();
 public int Held(string id)=>id=="cups"?1:id=="loot"?(Loot>0?1:0):id=="key"?(Has("CarCity")||Has("CarClassic")||Has("CarSport")?1:0):Bag.TryGetValue(id,out int n)?n:0;
 public int Done(string id)=>Stat.TryGetValue(id,out int n)?n:0;
 void Mark(string id,int n=1)=>Stat[id]=Done(id)+n;
 static readonly Dictionary<string,int> hourly=new Dictionary<string,int>{{"slot",12},{"blackjack",32},{"roulette",46},{"baccarat",40},{"bar",14}};
 static readonly string[] names={"Rita","Gino","Sole","Berto","Lia","Oscar","Nives","Tullio","Ines","Dario","Mara","Elvio","Cleo","Rocco","Vera","Pino"};
 static readonly string[] traits={"Veloce","Carismatico","Discreto","Onesto","Pigro","Mano lesta"};
 public static readonly string[] Roles={"Croupier","Manager","Bodyguard"};

 // ---------------------------------------------------------------- crescita e giornate
 public int Xp{get;private set;}
 public int Streak{get;private set;}
 public readonly Dictionary<string,int> Gifts=new Dictionary<string,int>();
 public readonly Dictionary<string,int> Turf=new Dictionary<string,int>();
 public readonly HashSet<string> Trophies=new HashSet<string>();
 readonly Dictionary<string,int> dawn=new Dictionary<string,int>();
 public string Trouble{get;private set;}="";
 public int DaresDone{get;private set;}
 public int Lost{get;private set;}=-1;
 float boost=1,calm=8;
 public static int Need(int level)=>(int)(55*Math.Pow(level,1.55));
 public int Level{get{int l=0;while(l<40&&Xp>=Need(l+1))l++;return l;}}
 public int Rank(string id)=>Gifts.TryGetValue(id,out int n)?n:0;
 public int Points=>Level-Gifts.Values.Sum();
 public int Held3()=>Turf.Count;
 public string Title=>Level<2?"Spiantato":Level<5?"Imbonitore":Level<8?"Prestigiatore":Level<12?"Gestore":Level<16?"Padrone del Corso":Level<22?"Re della notte":"Il banco";
 public News Paper=>Day<2?Fate.Papers[0]:Fate.Papers[new Random(Day*7919+17).Next(Fate.Papers.Length)];
 public Dilemma Pending=>Fate.Dilemmas.FirstOrDefault(d=>d.Id==Trouble);
 /// <summary>Tre sfide al giorno, uguali per tutta la banda, diverse fra loro.</summary>
 public List<Dare> Today(){
  var r=new Random(Day*104729+3);var l=new List<Dare>();bool car=Held("key")>0;
  while(l.Count<3){var d=Fate.Dares[r.Next(Fate.Dares.Length)];if(l.Any(q=>q.Key==d.Key)||d.Key=="taxi"&&!car||d.Key=="rob"&&Held("crowbar")==0)continue;l.Add(d);}return l;
 }
 public int DareProgress(Dare d)=>Math.Max(0,Math.Min(d.Need,Done(d.Key)-(dawn.TryGetValue(d.Key,out int n)?n:0)));
 public int DareMoney(Dare d)=>d.Money+Level*12;
 public bool DareTaken(int i)=>(DaresDone&1<<i)!=0;
 public float Offers=>Paper.Offer*(1+.12f*Rank("voce"));
 public int Audience=>Math.Max(3,(int)((4+Math.Min(5,Done("won")/4)+2*Rank("voce"))*Paper.Crowd));
 public float Window=>1+.14f*Rank("mano");
 /// <summary>Effetti degli imprevisti: solo voci previste, mai valori fuori scala.</summary>
 public void Give(string what,int n){
  switch(what){case "cash":if(n<0)Cash=Math.Max(0,Cash+n);else Gain(n);break;case "xp":Learn(n);break;case "heat":Warm(n/100f);break;case "loot":Loot+=Math.Max(0,n);break;default:if(Room.TryGetValue(what,out int room))Count[what]=Math.Min(room,Number(what)+n);break;}
 }
 public void Boost(float k)=>boost=k;
 void Learn(int n){int before=Level;Xp+=Math.Max(0,n);if(Level>before)Say("Livello "+Level+"  ·  "+Title+". Un punto talento da spendere sul telefono");}

 public Sim(int seed){random=new Random(seed);Applicants();}
 public bool Has(string id)=>Owned.Contains(id);
 public int Number(string id)=>Count.TryGetValue(id,out int n)?n:0;
 public int Hired(string role)=>Staff.Count(w=>w.Role==role);
 public bool Night=>Minute<6*60||Minute>=Evening;
 public string Clock=>((int)Minute/60).ToString("00")+":"+((int)Minute/10%6)+"0";
 public string Notice(){return notices.Count>0?notices.Dequeue():null;}
 void Say(string s){notices.Enqueue(s);while(notices.Count>5)notices.Dequeue();}
 public bool ShopOpen(string id){
  if(id=="royal"||id=="cave"||id=="alley")return true;
  if(id=="laundry"&&Has("laundry")||id=="fortuna")return Has(id);
  if(id=="cafe")return Minute>=7*60&&Minute<23*60;
  return Minute>=Open&&Minute<Evening;
 }
 /// <summary>Condizioni per un colpo, da mostrare e da rispettare. Il gioielliere è un traguardo, non un inizio.</summary>
 public List<(string text,bool met)> Needs(string shop){
  bool shut=!ShopOpen(shop);var l=new List<(string,bool)>();
  if(shop=="market"){if(shut)l.Add(("Piede di porco",Held("crowbar")>0));}
  else if(shop=="fashion"){l.Add(("Di notte, a negozio chiuso",shut));l.Add(("Piede di porco",Held("crowbar")>0));l.Add(("Un colpo riuscito al minimarket",Done("rob")>0));}
  else if(shop=="jewel"){l.Add(("Di notte, a negozio chiuso",shut));l.Add(("Piede di porco",Held("crowbar")>0));l.Add(("Tagliavetro",Held("cutter")>0));l.Add(("Due colpi già riusciti",Done("rob")>1));l.Add(("Sala sul retro aperta, per far sparire la merce",Has("backroom")));}
  return l;
 }
 public bool Robbable(string shop)=>shop=="market"||shop=="jewel"||shop=="fashion";
 public bool Restocked(string shop)=>!robbed.TryGetValue(shop,out int d)||Day-d>=2;
 public bool CanRob(string shop)=>Robbable(shop)&&Restocked(shop)&&Needs(shop).All(n=>n.met);

 void Applicants(){
  Candidates.Clear();
  for(int i=0;i<3;i++){
   string role=Roles[(i+Day)%3],trait=traits[random.Next(traits.Length)];
   int wage=(role=="Manager"?90:role=="Bodyguard"?60:45)+random.Next(-2,4)*5+(trait=="Pigro"||trait=="Mano lesta"?-15:0);
   Candidates.Add(new Worker{Name=names[(random.Next(4)+i*5+Day)%names.Length],Role=role,Trait=trait,Wage=wage});
  }
 }
 void Warm(float v)=>Heat=Math.Max(0,Math.Min(1,Heat+v));
 void Gain(int v){Cash+=v;if(v>0)Earned+=v;if(Cash<0)Cash=0;}

 /// <summary>Tempo di gioco: un secondo reale vale un minuto.</summary>
 public void Tick(float minutes){
  while(minutes>0){
   float step=Math.Min(minutes,10);minutes-=step;Minute+=step;clock+=step;
   Income(step/60);
   if(clock>=60){clock-=60;Hour();}
   if(Minute>=24*60){Minute-=24*60;NewDay();}
  }
 }
 public bool FortunaOpen=>Has("fortuna")&&(Night?NightShift:Minute>=Open);
 public bool BackroomOpen=>Has("backroom")&&Day>=RaidUntil&&(Night?NightShift:Minute>=Open);
 /// <summary>Incasso orario attuale, utile anche al pannello di gestione.</summary>
 public float Rate(){
  float sum=0;
  if(Has("laundry")&&Minute>=7*60&&Minute<21*60)sum+=14;
  if(BackroomOpen)sum+=Night?62:38;
  if(FortunaOpen){
   float hall=Number("slot")*hourly["slot"]+Number("bar")*hourly["bar"];
   // un tavolo rende solo se ha il suo croupier: prima i giochi migliori
   var tables=new List<int>();
   foreach(string k in new[]{"roulette","baccarat","blackjack"})for(int i=0;i<Number(k);i++)tables.Add(hourly[k]);
   var dealers=Staff.Where(w=>w.Role=="Croupier").ToList();
   for(int i=0;i<Math.Min(tables.Count,dealers.Count);i++)hall+=tables[i]*Skill(dealers[i]);
   hall*=1+Charm.Sum(c=>c.Value*Number(c.Key));
   foreach(var w in Staff.Where(w=>w.Role=="Manager").Take(1))hall*=1+.22f*Skill(w);
   sum+=hall*(Night?1.6f:.8f);
  }
  if(Staff.Any(w=>w.Trait=="Mano lesta"))sum*=Hired("Bodyguard")>0?.96f:.88f;
  foreach(var t in Turf)if(Lost!=Array.FindIndex(Fate.Districts,d=>d.Id==t.Key))sum+=Fate.Districts.First(d=>d.Id==t.Key).Income*(1+.6f*(t.Value-1));
  return sum*boost*Paper.Income*(1+.09f*Rank("conti"));
 }
 static float Skill(Worker w)=>w.Trait=="Veloce"?1.25f:w.Trait=="Carismatico"?1.15f:w.Trait=="Pigro"?.75f:1;
 void Income(float hours){
  carry+=Rate()*hours;int whole=(int)carry;if(whole>0){carry-=whole;Gain(whole);LastIncome+=whole;}
 }
 void Hour(){
  float cool=.012f+(Has("laundry")?.01f:0)+.008f*Hired("Bodyguard")+.005f*Staff.Count(w=>w.Trait=="Discreto");
  Warm(-cool*Paper.Cool);foreach(var t in Turf)Warm(Fate.Districts.First(d=>d.Id==t.Key).Heat);
  // un imprevisto ogni tanto, mai due insieme
  if(Trouble==""&&Day>1&&(calm-=1)<0&&Minute>8*60&&Minute<23*60&&random.Next(4)==0){
   var able=Fate.Dilemmas.Where(d=>d.When(this)&&Done("d_"+d.Id)<=Day/9).ToList();if(able.Count>0){Trouble=able[random.Next(able.Count)].Id;calm=9;}}
  if(BackroomOpen)Warm(Night?.026f:.034f);
  if(Heat<.55f)return;
  if(random.NextDouble()<(Heat-.45f)*.42f)Check();
 }
 /// <summary>Controllo o retata, secondo il sospetto accumulato.</summary>
 void Check(){
  bool raid=Heat>.82f;
  float share=raid?.25f:.08f;if(Has("safe1"))share*=.5f;
  int fine=Math.Min(Cash,(int)(Cash*share)+(raid?120:40));
  Cash-=fine;Loot=0;
  if(raid){RaidUntil=Day+1;Say("RETATA   ·   Sequestrati $"+fine+". Sala sul retro chiusa fino a domani.");}
  else Say("CONTROLLO   ·   Multa di $"+fine+". Merce rubata sequestrata.");
  Warm(raid?-.5f:-.28f);
 }
 void NewDay(){
  Day++;
  int wages=Staff.Sum(w=>w.Wage);
  if(wages>0){
   if(Cash>=wages){Cash-=wages;Say("Giorno "+Day+"   ·   Incassi $"+LastIncome+", paghe $"+wages);}
   else{var gone=Staff[Staff.Count-1];Staff.RemoveAt(Staff.Count-1);Cash=0;Say(gone.Name+" se ne va: paghe non coperte.");}
  }else Say("Giorno "+Day+(LastIncome>0?"   ·   Incassi $"+LastIncome:""));
  LastIncome=0;Owned.Remove("compare");Applicants();boost=1;DaresDone=0;dawn.Clear();foreach(var p in Stat)dawn[p.Key]=p.Value;
  // il Barone prova a riprendersi un quartiere: i bodyguard lo scoraggiano
  Lost=-1;if(Turf.Count>0&&random.Next(100)<Math.Max(6,14+Turf.Count*7-Hired("Bodyguard")*16)){string id=Turf.Keys.ElementAt(random.Next(Turf.Count));Lost=Array.FindIndex(Fate.Districts,d=>d.Id==id);Say("Gli uomini del Barone bloccano "+Fate.Districts[Lost].Name+" per oggi");}
  if(Day>1&&Paper!=Fate.Papers[0])Say("Oggi: "+Paper.Title);
 }

 public float FenceShare=>.7f+.06f*Rank("amici");
 public int BribeCost=>(int)((60+Heat*340)*(1-.18f*Rank("amici")));
 bool Pay(int price){if(price<0||Cash<price){Say("Servono $"+price);return false;}Cash-=price;return true;}
 /// <summary>Unico ingresso per modificare lo stato. Restituisce vero se il comando è valido.</summary>
 public bool Execute(string line){
  var a=line.Split(' ');
  int Num(int i)=>a.Length>i&&int.TryParse(a[i],NumberStyles.Integer,CultureInfo.InvariantCulture,out int n)?n:0;
  string Arg(int i)=>a.Length>i?a[i]:"";
  switch(a[0]){
   case "can":Gain(2);Mark("can");return true;
   case "hand":{ // hand <importo con segno> <scoperto> <in borghese>
    int v=Num(1);if(-v>Cash)v=-Cash;Gain(v);
    bool caught=Num(2)==1,cop=Num(3)==1;Mark("hand");if(v>0)Mark("won");if(caught)Mark("caught");
    bool rich=Num(3)==2;int crowd=Num(4);
    if(caught)Streak=0;else if(v>0){Streak++;Stat["best"]=Math.Max(Done("best"),Streak);if(Streak%3==0)Mark("streak3");Mark("clean");if(cop)Mark("cop");if(rich)Mark("rich");if(crowd>0)Mark("side",crowd);Learn(9+Math.Min(40,v/12)+Math.Min(20,Streak*2));}else{Streak=0;Learn(3);}
    if(caught)Learn(2);
    Warm(caught?(cop?.34f:.13f)*(1-.2f*Rank("bronzo")):v>0?(cop?.05f:.013f):-.01f);
    if(cop&&caught)Say("Era un poliziotto in borghese. Il sospetto sale.");
    return true;}
   case "bet":{int v=Num(1);if(v<=0||v>Cash)return false;Cash-=v;return true;}
   case "win":if(Num(1)<0)return false;Gain(Num(1));Mark("luck");return true;
   case "buy":{
    string id=Arg(1);if(!Price.TryGetValue(id,out int price))return false;
    if(id=="coffee"||id=="crowbar"||id=="cutter"){
     if(id!="coffee"&&Held(id)>0||id=="coffee"&&Held(id)>=5||id=="cutter"&&!Has("laundry"))return false;
     if(!Pay(price))return false;Bag[id]=Held(id)+1;Mark("tool");return true;
    }
    if(id=="backroom"&&!Has("laundry")){Say("Prima serve la lavanderia.");return false;}
    if(Room.TryGetValue(id,out int room)){
     if(!Has("fortuna")||Number(id)>=room){Say("Non c'è più posto in sala.");return false;}
     if(!Pay(price))return false;Count[id]=Number(id)+1;return true;
    }
    if(Has(id)||!Pay(price))return false;
    Owned.Add(id);
    if(id=="laundry")Say("La lavanderia è vostra. Il sospetto scende più in fretta.");
    if(id=="backroom")Say("La porta sul retro è aperta. Rende molto, ma si nota.");
    if(id=="fortuna")Say("Sala Fortuna è vostra. Arredatela e assumete personale.");
    return true;}
   case "sell":{string id=Arg(1);if(Number(id)<1)return false;Count[id]--;Gain(Price[id]/2);return true;}
   case "pay":return Pay(Num(1));
   case "hire":{int i=Num(1);if(i<0||i>=Candidates.Count||!Has("fortuna")||Staff.Count>=8)return false;
    var w=Candidates[i];if(!Pay(w.Wage))return false;Candidates.RemoveAt(i);Staff.Add(w);Mark("hired");return true;}
   case "fire":{int i=Num(1);if(i<0||i>=Staff.Count)return false;Staff.RemoveAt(i);return true;}
   case "rob":{string s=Arg(1);if(!CanRob(s))return false;
    bool shut=!ShopOpen(s);int v=(s=="jewel"?420:s=="fashion"?170:80)+random.Next(60);
    robbed[s]=Day;Mark("rob");if(s=="jewel")Mark("jewel");v=(int)(v*(1+.15f*Rank("ombra")));Learn(s=="jewel"?160:55);Loot+=v;Warm((shut?.2f:.36f)*(1-.2f*Rank("ombra")));Say("Merce per $"+v+". Portala al banco dei pegni.");return true;}
   case "fence":if(Loot<=0)return false;{int paid=(int)(Loot*FenceShare);Gain(paid);Say("Ricettato per $"+paid);}Loot=0;Mark("fence");return true;
   case "drink":if(Held("coffee")<1)return false;Bag["coffee"]--;Warm(-.04f);Mark("coffee");return true;
   case "hurt":{int v=Math.Min(Cash,Math.Min(15,Cash/10));Cash-=v;Mark("hurt");if(v>0)Say("Pronto soccorso: $"+v);return true;}
   case "theme":{int n=Num(1);if(n<0||n>=Themes||n==Theme||!Has("fortuna")||!Pay(200))return false;Theme=n;Mark("theme");return true;}
   case "claim":return Claim();
   case "talent":{string id=Arg(1);if(!Fate.Talents.Any(q=>q.Id==id)||Points<1||Rank(id)>=3)return false;Gifts[id]=Rank(id)+1;return true;}
   case "dare":{int i=Num(1);if(i<0||i>2||DareTaken(i))return false;var d=Today()[i];if(DareProgress(d)<d.Need)return false;DaresDone|=1<<i;int m=DareMoney(d);Gain(m);Learn(45);Mark("dare");Say("Sfida completata: "+d.Text+"  ·  +$"+m);return true;}
   case "choose":{var d=Pending;if(d==null)return false;Trouble="";Mark("choice");Mark("d_"+d.Id);Say((Num(1)==0?d.Left:d.Right)(this,random));return true;}
   case "job":case "taxi":{int v=Num(1);if(v<=0||v>400)return false;v=(int)(v*(1+.2f*Rank("volante")));Gain(v);Learn(28);Mark(a[0]);Say(a[0]=="job"?"Consegna fatta  ·  +$"+v:"Corsa pagata  ·  +$"+v);return true;}
   case "turf":{string id=Arg(1);var d=Fate.Districts.FirstOrDefault(q=>q.Id==id);if(d==null||!Has("fortuna"))return false;int l=Turf.TryGetValue(id,out int n)?n:0;if(l>=3||!Pay(TurfPrice(d)))return false;Turf[id]=l+1;Learn(150);Say(l==0?d.Name+" è vostro":d.Name+" sale al livello "+(l+1));return true;}
   case "bribe":{if(!Pay(BribeCost))return false;Warm(-.3f);Mark("bribe");Say("Qualcuno ha chiuso un occhio.");return true;}
   case "shift":NightShift=Num(1)==1;Say(NightShift?"Stanotte si resta aperti.":"Stanotte si chiude.");return true;
   case "sleep":{
    float wake=7*60,left=(wake-Minute+24*60)%(24*60);if(left<60)left+=24*60;
    if(!Night&&Minute>=wake&&Minute<17*60){Say("È presto per dormire.");return false;}
    Tick(left);Mark("slept");Warm(Has("bed1")?-.14f:-.07f);return true;}
  }
  return false;
 }
 public int TurfPrice(District d)=>Turf.TryGetValue(d.Id,out int l)?(int)(d.Price*(.7f+.5f*l)):d.Price;
 /// <summary>Nuovi traguardi raggiunti, da festeggiare una volta sola.</summary>
 public string Unlock(){foreach(var q in Fate.Trophies)if(!Trophies.Contains(q.Name)&&q.Won(this)){Trophies.Add(q.Name);Learn(35);return q.Name;}return null;}
 public Mission Current=>Story<Tale.Missions.Length?Tale.Missions[Story]:null;
 bool Claim(){
  var m=Current;if(m==null||!m.Met(this))return false;
  Story++;Gain(m.Reward);Learn(70);Say("Missione compiuta: "+m.Title+(m.Reward>0?"   ·   +$"+m.Reward:""));return true;
 }
 public string Goal()=>Current!=null?Current.Task:"La città è vostra. Siete il banco.";

 static string F(float v)=>v.ToString("R",CultureInfo.InvariantCulture);
 public string Save(){
  var b=new StringBuilder("v1");
  b.Append(";cash=").Append(Cash).Append(";day=").Append(Day).Append(";min=").Append(F(Minute)).Append(";heat=").Append(F(Heat));
  b.Append(";loot=").Append(Loot).Append(";shift=").Append(NightShift?1:0).Append(";raid=").Append(RaidUntil).Append(";sum=").Append(Earned).Append(";inc=").Append(LastIncome);
  string Join(Dictionary<string,int> q)=>string.Join("|",q.Select(p=>p.Key+","+p.Value));
  b.Append(";xp=").Append(Xp).Append(";run=").Append(Streak).Append(";dares=").Append(DaresDone).Append(";lost=").Append(Lost).Append(";boost=").Append(F(boost)).Append(";calm=").Append(F(calm)).Append(";trouble=").Append(Trouble);
  b.Append(";gifts=").Append(Join(Gifts)).Append(";turf=").Append(Join(Turf)).Append(";dawn=").Append(Join(dawn)).Append(";won=").Append(string.Join("|",Trophies));
  b.Append(";theme=").Append(Theme).Append(";story=").Append(Story);
  b.Append(";bag=").Append(string.Join("|",Bag.Select(p=>p.Key+","+p.Value))).Append(";stat=").Append(string.Join("|",Stat.Select(p=>p.Key+","+p.Value)));
  b.Append(";own=").Append(string.Join("|",Owned));
  b.Append(";cnt=").Append(string.Join("|",Count.Select(p=>p.Key+","+p.Value)));
  b.Append(";rob=").Append(string.Join("|",robbed.Select(p=>p.Key+","+p.Value)));
  b.Append(";staff=").Append(string.Join("|",Staff.Select(w=>w.Pack())));
  b.Append(";cand=").Append(string.Join("|",Candidates.Select(w=>w.Pack())));
  return b.ToString();
 }
 /// <summary>Carica in modo atomico: con dati non validi lo stato resta com'era.</summary>
 public bool Load(string text){
  if(string.IsNullOrEmpty(text)||!text.StartsWith("v1;"))return false;
  try{
   var d=text.Split(';').Skip(1).Select(p=>p.Split(new[]{'='},2)).ToDictionary(p=>p[0],p=>p[1]);
   string[] List(string k)=>d.TryGetValue(k,out var s)&&s.Length>0?s.Split('|'):new string[0];
   int I(string k)=>int.Parse(d[k],CultureInfo.InvariantCulture);
   float R(string k)=>float.Parse(d[k],CultureInfo.InvariantCulture);
   int cash=I("cash"),day=I("day"),loot=I("loot"),raid=I("raid"),sum=I("sum"),inc=I("inc");bool shift=I("shift")==1;
   float min=R("min"),heat=R("heat");
   var own=List("own");
   var cnt=List("cnt").Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>int.Parse(s[1]));
   var rob=List("rob").Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>int.Parse(s[1]));
   var staff=List("staff").Select(Worker.Unpack).ToList();var cand=List("cand").Select(Worker.Unpack).ToList();
   Dictionary<string,int> Map(string k)=>List(k).Select(s=>s.Split(',')).ToDictionary(s=>s[0],s=>int.Parse(s[1]));
   var bag=Map("bag");var stat=Map("stat");int theme=d.ContainsKey("theme")?I("theme"):0,story=d.ContainsKey("story")?I("story"):0;
   var gifts=Map("gifts");var turf=Map("turf");var morning=Map("dawn");var cups=List("won");int xp=d.ContainsKey("xp")?I("xp"):0,run=d.ContainsKey("run")?I("run"):0,dares=d.ContainsKey("dares")?I("dares"):0,lost=d.ContainsKey("lost")?I("lost"):-1;float k=d.ContainsKey("boost")?R("boost"):1,rest=d.ContainsKey("calm")?R("calm"):8;string trouble=d.TryGetValue("trouble",out var q)?q:"";
   if(turf.Keys.Any(id=>!Fate.Districts.Any(z=>z.Id==id))||xp<0)return false;
   if(theme<0||theme>=Themes||story<0||story>Tale.Missions.Length)return false;
   if(cash<0||day<1||min<0||min>=1440)return false;
   Cash=cash;Day=day;Loot=loot;RaidUntil=raid;Earned=sum;LastIncome=inc;NightShift=shift;Minute=min;Heat=Math.Max(0,Math.Min(1,heat));
   Xp=xp;Streak=run;DaresDone=dares;Lost=lost;boost=k;calm=rest;Trouble=trouble;void Put(Dictionary<string,int> a,Dictionary<string,int> z){a.Clear();foreach(var p in z)a[p.Key]=p.Value;}Put(Gifts,gifts);Put(Turf,turf);Put(dawn,morning);Trophies.Clear();Trophies.UnionWith(cups);
   Theme=theme;Story=story;Bag.Clear();foreach(var p in bag)Bag[p.Key]=p.Value;Stat.Clear();foreach(var p in stat)Stat[p.Key]=p.Value;
   Owned.Clear();Owned.UnionWith(own);Count.Clear();foreach(var p in cnt)Count[p.Key]=p.Value;
   robbed.Clear();foreach(var p in rob)robbed[p.Key]=p.Value;
   Staff.Clear();Staff.AddRange(staff);Candidates.Clear();Candidates.AddRange(cand);return true;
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
  o.attention=Math.Max(.1f,o.attention+Math.Min(.1f,Done("won")*.0012f)-.055f*Rank("bronzo"));
  // chi si siede ha in tasca più del minimo: la puntata massima cresce con la fama del banco
  int fame=Math.Min(10,Done("won")/3);
  float v=c switch{Client.Distratto=>15+random.Next(6)*5,Client.Curioso=>20+random.Next(8)*5,Client.Attento=>35+random.Next(8)*5,Client.Riccone=>140+random.Next(8)*40,_=>50+random.Next(6)*10}+fame*(c==Client.Riccone?45:11);
  v*=Offers;if(Has("compare"))v*=1.5f;o.stake=Math.Max(5,(int)(v/5)*5);
  return o;
 }
}
}
