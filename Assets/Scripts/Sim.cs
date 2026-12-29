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
  {"bed1",150},{"light1",120},{"safe1",250},{"laundry",400},{"backroom",900},{"fortuna",3000},
  {"slot",350},{"blackjack",900},{"roulette",1400},{"baccarat",1200},{"bar",800},{"decor",300},
  {"CarCity",1200},{"CarClassic",3800},{"CarSport",9500},{"compare",20}};
 /// <summary>Posti disponibili in sala per ogni arredo, come nella planimetria.</summary>
 public static readonly Dictionary<string,int> Room=new Dictionary<string,int>{{"slot",10},{"blackjack",2},{"roulette",2},{"baccarat",2},{"bar",1},{"decor",4}};
 static readonly Dictionary<string,int> hourly=new Dictionary<string,int>{{"slot",12},{"blackjack",32},{"roulette",46},{"baccarat",40},{"bar",14}};
 static readonly string[] names={"Rita","Gino","Sole","Berto","Lia","Oscar","Nives","Tullio","Ines","Dario","Mara","Elvio","Cleo","Rocco","Vera","Pino"};
 static readonly string[] traits={"Veloce","Carismatico","Discreto","Onesto","Pigro","Mano lesta"};
 public static readonly string[] Roles={"Croupier","Manager","Bodyguard"};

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
 public bool CanRob(string shop)=>(shop=="market"||shop=="jewel"||shop=="fashion")&&(!robbed.TryGetValue(shop,out int d)||Day-d>=2);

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
   hall*=1+.08f*Number("decor");
   foreach(var w in Staff.Where(w=>w.Role=="Manager").Take(1))hall*=1+.22f*Skill(w);
   sum+=hall*(Night?1.6f:.8f);
  }
  if(Staff.Any(w=>w.Trait=="Mano lesta"))sum*=Hired("Bodyguard")>0?.96f:.88f;
  return sum;
 }
 static float Skill(Worker w)=>w.Trait=="Veloce"?1.25f:w.Trait=="Carismatico"?1.15f:w.Trait=="Pigro"?.75f:1;
 void Income(float hours){
  carry+=Rate()*hours;int whole=(int)carry;if(whole>0){carry-=whole;Gain(whole);LastIncome+=whole;}
 }
 void Hour(){
  float cool=.012f+(Has("laundry")?.01f:0)+.008f*Hired("Bodyguard")+.005f*Staff.Count(w=>w.Trait=="Discreto");
  Warm(-cool);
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
  LastIncome=0;Owned.Remove("compare");Applicants();
 }

 bool Pay(int price){if(price<0||Cash<price){Say("Servono $"+price);return false;}Cash-=price;return true;}
 /// <summary>Unico ingresso per modificare lo stato. Restituisce vero se il comando è valido.</summary>
 public bool Execute(string line){
  var a=line.Split(' ');
  int Num(int i)=>a.Length>i&&int.TryParse(a[i],NumberStyles.Integer,CultureInfo.InvariantCulture,out int n)?n:0;
  string Arg(int i)=>a.Length>i?a[i]:"";
  switch(a[0]){
   case "can":Gain(2);return true;
   case "hand":{ // hand <importo con segno> <scoperto> <in borghese>
    int v=Num(1);if(-v>Cash)v=-Cash;Gain(v);
    bool caught=Num(2)==1,cop=Num(3)==1;
    Warm(caught?(cop?.34f:.12f):v>0?(cop?.05f:.014f):-.01f);
    if(cop&&caught)Say("Era un poliziotto in borghese. Il sospetto sale.");
    return true;}
   case "bet":{int v=Num(1);if(v<=0||v>Cash)return false;Cash-=v;return true;}
   case "win":if(Num(1)<0)return false;Gain(Num(1));return true;
   case "buy":{
    string id=Arg(1);if(!Price.TryGetValue(id,out int price))return false;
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
    var w=Candidates[i];if(!Pay(w.Wage))return false;Candidates.RemoveAt(i);Staff.Add(w);return true;}
   case "fire":{int i=Num(1);if(i<0||i>=Staff.Count)return false;Staff.RemoveAt(i);return true;}
   case "rob":{string s=Arg(1);if(!CanRob(s))return false;
    bool shut=!ShopOpen(s);int v=(s=="jewel"?420:s=="fashion"?170:80)+random.Next(60);
    robbed[s]=Day;Loot+=v;Warm(shut?.2f:.36f);Say("Merce per $"+v+". Portala al banco dei pegni.");return true;}
   case "fence":if(Loot<=0)return false;Gain((int)(Loot*.7f));Say("Ricettato per $"+(int)(Loot*.7f));Loot=0;return true;
   case "coffee":if(!Pay(3))return false;Warm(-.04f);return true;
   case "bribe":{int cost=60+(int)(Heat*340);if(!Pay(cost))return false;Warm(-.3f);Say("Qualcuno ha chiuso un occhio.");return true;}
   case "shift":NightShift=Num(1)==1;Say(NightShift?"Stanotte si resta aperti.":"Stanotte si chiude.");return true;
   case "sleep":{
    float wake=7*60,left=(wake-Minute+24*60)%(24*60);if(left<60)left+=24*60;
    if(!Night&&Minute>=wake&&Minute<17*60){Say("È presto per dormire.");return false;}
    Tick(left);Warm(Has("bed1")?-.14f:-.07f);return true;}
  }
  return false;
 }
 /// <summary>Prossima tappa: caverna, banchetti, lavanderia, retro, casinò, impero.</summary>
 public string Goal(){
  if(!Has("laundry")&&Cash<10&&Earned<20)return "Raccogli lattine in giro: servono $10 per la prima puntata";
  if(!Has("laundry"))return "Banchetti nel vicolo: metti da parte $"+Price["laundry"]+" per la lavanderia";
  if(!Has("backroom"))return "Apri la sala sul retro della lavanderia  ·  $"+Price["backroom"];
  if(!Has("fortuna"))return "Compra Sala Fortuna sul Corso  ·  $"+Price["fortuna"];
  if(Count.Values.Sum()<4)return "Arreda Sala Fortuna: slot, tavoli, bar";
  if(Hired("Croupier")<1)return "Assumi un croupier: senza, i tavoli restano fermi";
  if(!Has("CarSport"))return "Mostra che sei arrivato: vestiti, auto, sala piena";
  return "La città è vostra. Siete il banco.";
 }

 static string F(float v)=>v.ToString("R",CultureInfo.InvariantCulture);
 public string Save(){
  var b=new StringBuilder("v1");
  b.Append(";cash=").Append(Cash).Append(";day=").Append(Day).Append(";min=").Append(F(Minute)).Append(";heat=").Append(F(Heat));
  b.Append(";loot=").Append(Loot).Append(";shift=").Append(NightShift?1:0).Append(";raid=").Append(RaidUntil).Append(";sum=").Append(Earned).Append(";inc=").Append(LastIncome);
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
   if(cash<0||day<1||min<0||min>=1440)return false;
   Cash=cash;Day=day;Loot=loot;RaidUntil=raid;Earned=sum;LastIncome=inc;NightShift=shift;Minute=min;Heat=Math.Max(0,Math.Min(1,heat));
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
  if(c==Client.Riccone)o.stake=Math.Max(60,Math.Min(400,Cash/4/10*10));
  else if(Cash>150)o.stake=Math.Min(120,o.stake+Cash/60*5);
  if(Has("compare"))o.stake=o.stake*3/2;
  return o;
 }
}
}
