using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
namespace Hustle {
/// <summary>Dove sta una macchina nel magazzino: metri dal portone (x di lato, z verso il fondo) e verso, a quarti di giro.</summary>
public struct Bay {
 public float X,Z;public int Turn;public Bay(float x,float z,int turn){X=x;Z=z;Turn=((turn%360)+360)%360/90*90;}
 /// <summary>Mezzo ingombro visto dall'alto, già girato.</summary>
 public (float x,float z) Half(string kind){var (w,d)=Lab.Size(kind);return Turn%180==0?(w,d):(d,w);}
}
/// <summary>Il laboratorio delle fiches: stampanti, macchina del colore, scorte e scarti.</summary>
public sealed partial class Lab {
 public const int Batch=250,Hopper=500,Bins=4,Sacks=4,Reels=24,Places=12,Board=Places*Batch,Boards=8,Box=500,Cases=24;
 /// <summary>Minuti di gioco per una stampata e per una passata di colore.</summary>
 public const float Print=60,Paint=30;
 /// <summary>Quanto costa ogni stampante e da che livello si compra.</summary>
 public static readonly (int price,int level)[] Printers={(4500,1),(9000,10),(18000,17),(34000,24),(48000,28),(65000,32)};
 /// <summary>Lo stesso per le macchine del colore.</summary>
 public static readonly (int price,int level)[] Painters={(3500,1),(7000,8),(14000,16),(24000,23)};
 /// <summary>Home1 è il vecchio magazzino del molo: le macchine si montano solo lì.</summary>
 public const int Reel=35,Home1=5000,Rack=600,CasePrice=25,Desk1=900;
 /// <summary>Per ogni stampante: minuti mancanti; zero spenta, meno uno finita.</summary>
 public readonly List<float> Jobs=new List<float>();
 public int Raw,Stock,Bin;
 /// <summary>Sugli scaffali, oltre alle fiches sciolte: bobine, valigette vuote e valigette già piene.</summary>
 public int Spools,Empties,Packs;
 /// <summary>Una macchina del colore: dove sta, cosa ha dentro, quanto manca.</summary>
 public sealed class Pot {public Bay At;public int Mix,Done;public float Dry;}
 public readonly List<Pot> Pots=new List<Pot>();
 public bool Colour=>Pots.Count>0;public int Mix=>Pots.Sum(p=>p.Mix);public int Done=>Pots.Sum(p=>p.Done);public Bay Tone=>Pots[0].At;
 /// <summary>Il banco per imbustare: montato, o ancora da montare.</summary>
 public Bay? Bench;public bool Flat;public bool Veteran;
 /// <summary>Il magazzino è vostro; macchine comprate e ancora imballate: stampanti, e quella del colore.</summary>
 public bool Home;public int Crates,Tints;public bool Tint=>Tints>0;public int Owned=>Jobs.Count+Crates;
 /// <summary>Dove avete messo ogni cosa: una piazzola per stampante, la macchina del colore, gli scaffali. Planks sono gli scaffali ancora da montare.</summary>
 public readonly List<Bay> Bays=new List<Bay>(),Shelves=new List<Bay>();public int Planks;
 /// <summary>Ogni scaffale ha dodici posti: in uno stanno 250 fiches, due bobine, quattro valigette vuote o una piena.</summary>
 public int Slots=>Shelves.Count*Places;
 static int Up(int n,int per)=>(n+per-1)/per;
 public int Extra=>Up(Spools,2)+Up(Empties,4)+Packs;public int Taken=>Up(Stock,Batch)+Extra;
 /// <summary>Quante fiches sciolte ci stanno, tolto quello che occupa il resto.</summary>
 public int Room=>Math.Max(0,Slots-Extra)*Batch;
 /// <summary>Cosa c'è nel posto i: 0 niente, 1 fiches, 2 bobine, 3 valigette vuote, 4 valigetta piena.</summary>
 public int What(int i){int a=Up(Stock,Batch);if(i<a)return 1;i-=a;a=Up(Spools,2);if(i<a)return 2;i-=a;a=Up(Empties,4);if(i<a)return 3;i-=a;return i<Packs?4:0;}
 /// <summary>Quante bobine o valigette vuote si possono ancora posare.</summary>
 public int Fit2(int have,int per)=>Math.Max(0,(Slots-Taken+Up(have,per))*per-have);
 // ---------------------------------------------------------------- lo spazio del magazzino
 public const float Side=6.7f,Front=.3f,Back=9.7f;
 /// <summary>Mezza larghezza e mezza profondità.</summary>
 public static (float w,float d) Size(string kind)=>kind=="colour"?(.97f,.46f):kind=="shelf"?(.96f,.26f):kind=="bench"?(.95f,.42f):(.56f,.46f);
 /// <summary>Angoli già occupati: il bidone degli scarti e la roba del vecchio padrone.</summary>
 static readonly (float x,float z,float w,float d)[] taken={(6.1f,9.1f,.5f,.5f),(-5.9f,9.1f,.8f,.55f)};
 /// <summary>Ci sta? Dentro i muri, fuori dal passaggio del portone, senza toccare il resto.</summary>
 public bool Fits(string kind,Bay b){
  if(float.IsNaN(b.X)||float.IsNaN(b.Z))return false;var h=b.Half(kind);if(Math.Abs(b.X)+h.x>Side||b.Z-h.z<Front||b.Z+h.z>Back||Math.Abs(b.X)-h.x<2.1f&&b.Z-h.z<2.1f)return false;
  bool Hit(float x,float z,float w,float d)=>Math.Abs(b.X-x)<h.x+w+.04f&&Math.Abs(b.Z-z)<h.z+d+.04f;
  foreach(var t in taken)if(Hit(t.x,t.z,t.w,t.d))return false;
  foreach(var q in Bays){var k=q.Half("printer");if(Hit(q.X,q.Z,k.x,k.z))return false;}
  foreach(var q in Shelves){var k=q.Half("shelf");if(Hit(q.X,q.Z,k.x,k.z))return false;}
  foreach(var q in Pots){var k=q.At.Half("colour");if(Hit(q.At.X,q.At.Z,k.x,k.z))return false;}
  if(Bench is Bay t1){var k=t1.Half("bench");if(Hit(t1.X,t1.Z,k.x,k.z))return false;}return true;
 }
 static readonly Bay[] tidy={new Bay(-6.1f,2.9f,270),new Bay(-6.1f,4.5f,270),new Bay(-6.1f,6.1f,270),new Bay(-6.1f,7.7f,270)},tidy1={new Bay(6.35f,6.3f,90),new Bay(6.35f,4.2f,90),new Bay(0,9.4f,0),new Bay(-2.2f,9.4f,0)};
 /// <summary>Un posto libero lungo i muri, per chi non lo sceglie.</summary>
 public Bay? Spare(string kind){
  foreach(var b in kind=="printer"?tidy:kind=="shelf"?tidy1:kind=="bench"?new[]{new Bay(2.6f,9.2f,0)}:new[]{new Bay(6.1f,2.1f,90)})if(Fits(kind,b))return b;
  for(float z=1;z<9.5f;z+=.25f)for(float x=-6;x<=6;x+=.25f){var b=new Bay(x,z,0);if(Fits(kind,b))return b;}return null;
 }
 static string F(float v)=>v.ToString("R",CultureInfo.InvariantCulture);
 public string Pack()=>string.Join(",",0,Spools,Raw,0,0,Stock,Bin,0,Home?1:0,Crates,Tints,Planks,Empties,Packs,Flat?1:0)+"|"+string.Join(",",Jobs.Select(F))+"|"+Lay(Bays)+"|"+string.Join(",",Pots.Select(p=>Lay(new[]{p.At})+":"+p.Mix+":"+p.Done+":"+F(p.Dry)))+"|"+Lay(Shelves)+"|"+(Bench is Bay b?Lay(new[]{b}):"");
 static string Lay(IEnumerable<Bay> l)=>string.Join(",",l.Select(b=>F(b.X)+":"+F(b.Z)+":"+b.Turn));
 public static Lab Unpack(string s){
  var l=new Lab();if(string.IsNullOrEmpty(s))return l;var p=s.Split('|');var a=p[0].Split(',');float R(string t)=>float.Parse(t,CultureInfo.InvariantCulture);int I(int i)=>int.Parse(a[i],CultureInfo.InvariantCulture);
  bool tone=a[0]=="1",now=a.Length>12;int mix=I(3),done=I(4);float dry=R(a[7]);l.Spools=I(1);l.Raw=I(2);l.Stock=I(5);l.Bin=I(6);l.Veteran=!now;if(p[1]!="")l.Jobs.AddRange(p[1].Split(',').Select(R));
  // partite di prima del magazzino: chi aveva già macchine o scorte le ritrova lì, senza pagare
  if(a.Length>10){l.Home=a[8]=="1";l.Crates=I(9);l.Tints=I(10);}else l.Home=tone||l.Jobs.Count>0||l.Raw+mix+done+l.Stock>0;
  if(a.Length>11)l.Planks=I(11);if(now){l.Empties=I(12);l.Packs=I(13);l.Flat=a[14]=="1";}void Tub(Bay b,int m,int d,float t){if(!l.Fits("colour",b)||m<0||m>Hopper||d<0||d>Hopper||!(t>=0&&t<=Paint))throw new FormatException();l.Pots.Add(new Pot{At=b,Mix=m,Done=d,Dry=t});}
  if(p.Length>4){
   IEnumerable<Bay> Plan(string t)=>t==""?new Bay[0]:t.Split(',').Select(q=>{var z=q.Split(':');return new Bay(R(z[0]),R(z[1]),int.Parse(z[2],CultureInfo.InvariantCulture));});
   var jobs=Plan(p[2]).ToList();if(jobs.Count!=l.Jobs.Count)throw new FormatException();foreach(var b in jobs){if(!l.Fits("printer",b))throw new FormatException();l.Bays.Add(b);}
   if(now){if(p[3]!="")foreach(var q in p[3].Split(',')){var z=q.Split(':');Tub(Plan(q).First(),int.Parse(z[3],CultureInfo.InvariantCulture),int.Parse(z[4],CultureInfo.InvariantCulture),R(z[5]));}}else if(tone)Tub(Plan(p[3]).First(),mix,done,dry);
   foreach(var b in Plan(p[4])){if(!l.Fits("shelf",b))throw new FormatException();l.Shelves.Add(b);}
   if(now&&p[5]!=""){var b=Plan(p[5]).First();if(!l.Fits("bench",b))throw new FormatException();l.Bench=b;}
  }else{ // partite di prima: ogni cosa va in ordine lungo i muri, e i due scaffali di allora restano vostri
   foreach(var _ in l.Jobs)l.Bays.Add(l.Spare("printer").Value);if(tone)Tub(l.Spare("colour").Value,mix,done,dry);
   if(l.Home)while(l.Shelves.Count<2||l.Room<l.Stock&&l.Shelves.Count<Boards)l.Shelves.Add(l.Spare("shelf").Value);
  }
  if(l.Crates<0||l.Owned>Printers.Length||l.Planks<0||l.Planks+l.Shelves.Count>Boards||l.Tints<0||l.Tints+l.Pots.Count>Painters.Length||l.Flat&&l.Bench!=null||!l.Home&&(l.Colour||l.Jobs.Count>0||l.Shelves.Count>0)||l.Jobs.Any(j=>!(j>=-1&&j<=Print))||new[]{l.Spools,l.Raw,l.Stock,l.Bin,l.Empties,l.Packs}.Any(n=>n<0||n>999999))throw new FormatException();return l;
 }
}
public sealed partial class Sim {
 // ---------------------------------------------------------------- livelli della banda
 public int Xp=>Done("xp");
 /// <summary>Esperienza che serve per arrivare a un livello.</summary>
 public static int Toll(int level)=>level<2?0:(int)(24*Math.Pow(level-1,1.72));
 public int Level{get{int n=1;while(n<99&&Xp>=Toll(n+1))n++;return n;}}
 /// <summary>Strada fatta verso il prossimo livello, da zero a uno.</summary>
 public float Climb{get{int n=Level;return (Xp-Toll(n))/(float)Math.Max(1,Toll(n+1)-Toll(n));}}
 /// <summary>Ogni scambio insegna qualcosa: poco le cose piccole, tanto i passi veri.</summary>
 static readonly Dictionary<string,int> lessons=new Dictionary<string,int>{{"can",1},{"deal",5},{"gig",6},{"collect",15},{"fit",8},{"hire",6},{"venue",90},{"turf",70},{"claim",35},{"side",20},{"foil",20},{"taxi",6},{"find",12},{"note",12},{"fence",12},{"unload",6},{"cone",1},{"bounce",8},{"raid",5},{"win",3},{"sell",3},{"buy",1}};
 void Learn(int n){if(n>0)Mark("xp",n);}
 /// <summary>Come vi chiamano in giro: un nome nuovo ogni cinque livelli.</summary>
 public static readonly string[] Ranks={"Signor nessuno","Spiantato","Furbetto","Mano lesta","Uno che conta","Pezzo grosso","Mezza città","Il banco"};
 public static string Rank(int level)=>Ranks[Math.Min(Ranks.Length-1,level/5)];
 // ---------------------------------------------------------------- le fiches ai tavoli
 public Lab Works{get;private set;}=new Lab();
 public const int Tray=500,Low=100,Starter=200,Case=6*Lab.Box;
 readonly Dictionary<string,float> chips=new Dictionary<string,float>();readonly HashSet<string> told=new HashSet<string>();
 /// <summary>Fiches rimaste a un tavolo. Le prime duecento le porta il primo croupier, poi tocca a voi.</summary>
 public int Chips(Venue v,string unit)=>(int)Math.Ceiling(Pool(v.Id+"."+unit));
 float Pool(string key)=>chips.TryGetValue(key,out float n)?n:0;
 void Seed(){foreach(var v in Mine)foreach(var d in Desks(v))if(d.dealer!=null&&!chips.ContainsKey(v.Id+"."+d.unit))chips[v.Id+"."+d.unit]=Starter;}
 /// <summary>Fiches che i clienti si portano via in un'ora: i tavoli ricchi ne bevono di più.</summary>
 public static float Thirst(Good g)=>4+g.Hour/10f;
 /// <summary>Tavoli di un locale con chi li tiene, nell'ordine in cui si riempiono: il tavolo 1 è il più ricco.</summary>
 public IEnumerable<(string unit,Good good,int number,Worker dealer)> Desks(Venue v){
  var crew=Staff.Where(w=>w.Role=="Croupier"&&w.Place==v.Id&&!w.Idle).OrderByDescending(Skill).ToList();var all=new List<(string unit,Good good)>();
  foreach(var g in Venues.Goods.Values.Where(g=>g.Table).OrderByDescending(g=>g.Hour))for(int i=0;i<Number(v,g.Id);i++)all.Add((g.Id+i,g));
  int spare=SpareDesk(all),k=0;for(int i=0;i<all.Count;i++){var who=i==spare?crew.ElementAtOrDefault(all.Count-1):crew.ElementAtOrDefault(k++);yield return (all[i].unit,all[i].good,i+1,who);}
 }
 /// <summary>Croupier che possono davvero dare le carte: presenti e con fiches.</summary>
 public int Dealing(Venue v)=>Desks(v).Count(d=>d.dealer!=null&&Chips(v,d.unit)>0);
 void Spend(float hours){
  foreach(var v in Mine){if(!BackOpen(v))continue;foreach(var d in Desks(v)){if(d.dealer==null)continue;string key=v.Id+"."+d.unit;float had=Pool(key);if(had<=0)continue;float now=Math.Max(0,had-Thirst(d.good)*hours*Math.Min(1,Bustle));chips[key]=now;
   if(had>Low&&now<=Low)Warn(v,d.dealer,d.number,key,false);else if(now<=0)Warn(v,d.dealer,d.number,key,true);}}
 }
 public const string Floor1="sala";
 void Warn(Venue v,Worker w,int number,string key,bool dry){
  if(!told.Add(key+(dry?"!":"")))return;string where="tavolo "+number+", "+v.Name;
  if(dry){Write(Floor1,w.Name,"Fiches finite. Io qui sono fermo: "+where);Say(w.Name+" ha finito le fiches: "+where);}
  else{Write(Floor1,w.Name,"Mi restano "+Low+" fiches. Me ne porti? "+where);Say(w.Name+" ha solo "+Low+" fiches: "+where);}
 }
 public int Carried=>Bag.TryGetValue("fiches",out int n)?n:0;
 public int Sacks=>Bag.TryGetValue("scarti",out int n)?n:0;
 /// <summary>In mano: bobine e valigette vuote, da posare sugli scaffali.</summary>
 public int Reels=>Bag.TryGetValue("bobina",out int n)?n:0;public int Bare=>Bag.TryGetValue("vuota",out int n)?n:0;
 /// <summary>Valigette piene che si stanno portando: fino a sei.</summary>
 public int Loaded=>(Carried+Lab.Box-1)/Lab.Box;
 // ---------------------------------------------------------------- il laboratorio
 /// <summary>Il Principale apre a chi ha il secondo locale: l'officina, la prima coi tavoli.</summary>
 public bool LabOpen=>Has("garage");
 /// <summary>Gli operai li presta più avanti, quando avete anche la palestra.</summary>
 public bool HandsOpen=>Has("gym");
 /// <summary>Operaio del molo, se c'è.</summary>
 public Worker Hand(string role)=>Staff.FirstOrDefault(w=>w.Place=="molo"&&w.Role==role);
 public static readonly (string role,string name,int price,int wage,string text)[] Yard={("Stampatore","Ulisse",9000,150,"Prende il filo dallo scaffale, lo mette nelle stampanti e butta gli scarti"),("Fattorino","Zeno",12000,150,"Porta le valigette piene ai tavoli che stanno finendo le fiches"),("Coloratore","Mirko",7000,130,"Toglie le fiches grezze dalle stampanti e le mette a colorare"),("Magazziniere","Ada",6000,120,"Prende le fiches asciutte e le mette sugli scaffali"),("Confezionatore","Pino",8000,130,"Al banco riempie le valigette e le rimette sullo scaffale")};
 public static int Used(int n)=>n*6/5;
 bool Lab1(string[] a){
  var l=Works;int N(int i)=>a.Length>i&&int.TryParse(a[i],NumberStyles.Integer,CultureInfo.InvariantCulture,out int n)?n:0;string what=a.Length>1?a[1]:"";
  if(what=="feed"){ // lab feed <locale> <tavolo>: dalla valigetta al tavolo
   var v=Venues.Find(a.Length>2?a[2]:"");string unit=a.Length>3?a[3]:"";if(v==null||!Has(v.Id)||!Desks(v).Any(d=>d.unit==unit))return false;string key=v.Id+"."+unit;int give=Math.Min(Carried,Tray-Chips(v,unit));/* vale anche senza croupier: quel tavolo lo tenete voi */if(give<1)return false;
   Bag["fiches"]-=give;chips[key]=Pool(key)+give;told.Remove(key);told.Remove(key+"!");Mark("fed",give);Learn(3+give/25);return true;}
  if(what=="used"){int n=N(2);if(n!=100&&n!=500||Carried+n>Case||!Either(Used(n),"Fiches usate"))return false;Bag["fiches"]=Carried+n;Mark("usedchips",n);return true;}
  if(what=="dump"){if(Sacks<1)return false;int n=Sacks;Bag["scarti"]=0;Mark("dumped",n);Learn(2*n);return true;}
  if(!LabOpen)return false;
  switch(what){
   case "depot":if(l.Home||!Charge(Lab.Home1,"Vecchio magazzino"))return false;l.Home=true;Bag["vuota"]=Bare+2;Learn(40);return true;
   case "printer":{int n=l.Owned;if(n>=Lab.Printers.Length||Level<Lab.Printers[n].level||!Charge(Lab.Printers[n].price,"Stampante"))return false;l.Crates++;Learn(30);return true;}
   case "colour":{int n=l.Pots.Count+l.Tints;if(n>=Lab.Painters.Length||Level<Lab.Painters[n].level||!Charge(Lab.Painters[n].price,"Macchina del colore"))return false;}l.Tints++;Learn(30);return true;
   case "rackbuy":if(l.Shelves.Count+l.Planks>=Lab.Boards||!Charge(Lab.Rack,"Scaffale"))return false;l.Planks++;Learn(10);return true;
   case "benchbuy":if(l.Bench!=null||l.Flat||!Charge(Lab.Desk1,"Banco delle valigette"))return false;l.Flat=true;Learn(20);return true;
   case "cases":{int n=N(2);if(n<1||n>8||Bare+n>Lab.Cases||!Either(n*Lab.CasePrice,"Valigette vuote"))return false;Bag["vuota"]=Bare+n;return true;}
   case "drop":{ // tutto quello che si ha in mano va sugli scaffali, finché c'è posto
    if(!l.Home||l.Shelves.Count<1)return false;int r=Math.Min(Reels,l.Fit2(l.Spools,2));if(r>0){Bag["bobina"]=Reels-r;l.Spools+=r;}int e=Math.Min(Bare,l.Fit2(l.Empties,4));if(e>0){Bag["vuota"]=Bare-e;l.Empties+=e;}if(r+e<1)return false;Mark("dropped",r+e);return true;}
   case "place":{ // lab place <cosa> [x z giro]: in centimetri; senza misure si mette in ordine da sola
    string m=a.Length>2?a[2]:"";if(!l.Home||!(m=="printer"&&l.Crates>0||m=="colour"&&l.Tint||m=="bench"&&l.Flat||m=="shelf"&&l.Planks>0))return false;var at=a.Length>5?new Bay(N(3)/100f,N(4)/100f,N(5)):l.Spare(m);if(at==null||!l.Fits(m,at.Value))return false;
    if(m=="printer"){l.Crates--;l.Jobs.Add(0);l.Bays.Add(at.Value);}else if(m=="colour"){l.Tints--;l.Pots.Add(new Lab.Pot{At=at.Value});}else if(m=="bench"){l.Flat=false;l.Bench=at.Value;}else{l.Planks--;l.Shelves.Add(at.Value);}return true;}
   case "lift":{ // lab lift <cosa> <quale>: si riprende in mano, solo se è ferma e vuota
    string m=a.Length>2?a[2]:"";int i=N(3);
    if(m=="printer"){if(i<0||i>=l.Jobs.Count||l.Jobs[i]!=0)return false;l.Jobs.RemoveAt(i);l.Bays.RemoveAt(i);l.Crates++;return true;}
    if(m=="colour"){if(i<0||i>=l.Pots.Count||l.Pots[i].Mix+l.Pots[i].Done>0)return false;l.Pots.RemoveAt(i);l.Tints++;return true;}
    if(m=="bench"){if(l.Bench==null)return false;l.Bench=null;l.Flat=true;return true;}
    if(m=="shelf"){if(i<0||i>=l.Shelves.Count||l.Taken>l.Slots-Lab.Places)return false;l.Shelves.RemoveAt(i);l.Planks++;return true;}return false;}
   case "reel":{int n=N(2);if(n<1||n>8||Reels+n>Lab.Reels||!Either(n*Lab.Reel,"Filo per stampanti"))return false;Bag["bobina"]=Reels+n;return true;}
   case "load":{int i=N(2);if(i<0||i>=l.Jobs.Count||l.Jobs[i]!=0||l.Spools+Reels<1||l.Bin>=Lab.Bins)return false;if(l.Spools>0)l.Spools--;else Bag["bobina"]=Reels-1;l.Jobs[i]=Lab.Print;Mark("printed");Learn(3);return true;}
   case "take":{int i=N(2);if(i<0||i>=l.Jobs.Count||l.Jobs[i]!=-1)return false;l.Jobs[i]=0;l.Raw+=Lab.Batch;l.Bin++;Learn(4);return true;}
   case "mix":{int n=Math.Min(Lab.Hopper,l.Raw);var p=a.Length>2?l.Pots.ElementAtOrDefault(N(2)):l.Pots.Find(q=>q.Mix+q.Done==0);if(p==null||p.Mix+p.Done>0||n<1)return false;l.Raw-=n;p.Mix=n;p.Dry=Lab.Paint;Learn(3);return true;}
   case "rack":{var p=a.Length>2?l.Pots.ElementAtOrDefault(N(2)):l.Pots.Find(q=>q.Done>0);int n=Math.Min(p?.Done??0,l.Room-l.Stock);if(n<1)return false;l.Stock+=n;Mark("made",n);p.Done-=n;Learn(5);return true;}
   case "pack":{ // una valigetta vuota si riempie a mano
    int n=Math.Min(Lab.Box,Math.Min(l.Stock,Case-Carried));if(n<1||l.Empties+Bare<1)return false;if(Bare>0)Bag["vuota"]=Bare-1;else l.Empties--;l.Stock-=n;Bag["fiches"]=Carried+n;Learn(1);return true;}
   case "grab":{int n=Math.Min(l.Packs,(Case-Carried)/Lab.Box);if(n<1)return false;l.Packs-=n;Bag["fiches"]=Carried+n*Lab.Box;return true;}
   case "store":{int full=Math.Min(Carried/Lab.Box,l.Slots-l.Taken),n=Math.Min(Carried-full*Lab.Box,Math.Max(0,l.Room-full*Lab.Batch-l.Stock));if(full*Lab.Box+n<1||!l.Home)return false;Bag["fiches"]-=full*Lab.Box+n;l.Packs+=full;if(n>0){l.Stock+=n;Bag["vuota"]=Math.Min(Lab.Cases,Bare+1);}return true;}
   case "bin":{int n=Math.Min(l.Bin,Lab.Sacks-Sacks);if(n<1)return false;l.Bin-=n;Bag["scarti"]=Sacks+n;return true;}
   case "hire":{int i=N(2);if(i<0||i>=Yard.Length||!HandsOpen||Hand(Yard[i].role)!=null||!Charge(Yard[i].price,"Assunzioni"))return false;Staff.Add(new Worker{Name=Yard[i].name,Role=Yard[i].role,Trait="Onesto",Wage=Yard[i].wage,Place="molo"});Mark("hired");Learn(40);Say(Yard[i].name+" comincia subito");return true;}
   case "leave":{var w=Hand(Yard[Math.Max(0,Math.Min(Yard.Length-1,N(2)))].role);return w!=null&&Staff.Remove(w);}
  }
  return false;
 }
 float handIn;
 void LabTick(float step){
  var l=Works;for(int i=0;i<l.Jobs.Count;i++)if(l.Jobs[i]>0&&(l.Jobs[i]-=step)<=0)l.Jobs[i]=-1;
  foreach(var q in l.Pots)if(q.Mix>0&&(q.Dry-=step)<=0){q.Dry=0;q.Done+=q.Mix;q.Mix=0;}
  if(l.Veteran){l.Veteran=false; /* partite di prima: chi aveva lo stampatore tuttofare ritrova anche i due che ora fanno il resto */
   if(Hand("Stampatore")!=null)foreach(int i in new[]{2,3})if(Hand(Yard[i].role)==null)Staff.Add(new Worker{Name=Yard[i].name,Role=Yard[i].role,Trait="Onesto",Wage=Yard[i].wage,Place="molo"});}
  if((handIn+=step)<10)return;handIn=0;
  Worker On(string role){var w=Hand(role);return w!=null&&!w.Idle?w:null;}
  // ognuno fa il suo pezzo e lo lascia dove lo trova il prossimo
  var p=On("Stampatore");if(p!=null){
   l.Bin=0;int busy=l.Stock+l.Done+l.Raw+l.Mix+l.Packs*Lab.Box+l.Jobs.Count(j=>j!=0)*Lab.Batch;
   for(int i=0;i<l.Jobs.Count;i++){if(l.Jobs[i]==-1&&l.Raw<Lab.Hopper*6){l.Jobs[i]=0;l.Raw+=Lab.Batch;}if(l.Jobs[i]!=0||busy>=l.Slots*Lab.Batch*3/4)continue;if(l.Spools<1){Ask1(p,"filo","Il filo è finito: me ne lasciate sullo scaffale?");break;}told.Remove("op.filo");l.Spools--;l.Jobs[i]=Lab.Print;busy+=Lab.Batch;}}
  if(On("Coloratore")!=null)foreach(var q in l.Pots){if(q.Mix+q.Done>0||l.Raw<1)continue;int n=Math.Min(Lab.Hopper,l.Raw);l.Raw-=n;q.Mix=n;q.Dry=Lab.Paint;}
  var m=On("Magazziniere");if(m!=null)foreach(var q in l.Pots){int n=Math.Max(0,Math.Min(q.Done,l.Room-l.Stock));if(q.Done>0&&n<1){Ask1(m,"posto","Gli scaffali sono pieni: qui non so più dove metterle");break;}if(n>0){told.Remove("op.posto");l.Stock+=n;q.Done-=n;Mark("made",n);}}
  var z=On("Confezionatore");if(z!=null&&l.Bench!=null)for(int k=0;k<2&&l.Stock>=Lab.Box;k++){if(l.Empties<1){Ask1(z,"vuote","Mi servono valigette vuote: le vende Chipnos");break;}told.Remove("op.vuote");l.Empties--;l.Stock-=Lab.Box;l.Packs++;}
  // il fattorino porta valigette; finché nessuno le riempie, prende le fiches sciolte
  if(On("Fattorino")!=null)for(int k=0;k<3&&l.Packs+(z==null?l.Stock:0)>0;k++){
   string worst=null;float least=Low+60;foreach(var v in Mine)foreach(var d in Desks(v))if(d.dealer!=null&&Pool(v.Id+"."+d.unit)<least){worst=v.Id+"."+d.unit;least=Pool(worst);}
   if(worst==null)break;int give=(int)Math.Min(Tray-least,l.Packs>0?Lab.Box:l.Stock);if(l.Packs>0){l.Packs--;l.Stock+=Lab.Box-give;}else l.Stock-=give;chips[worst]=least+give;told.Remove(worst);told.Remove(worst+"!");}
 }
 /// <summary>Un operaio del molo scrive una volta sola che gli manca qualcosa.</summary>
 void Ask1(Worker w,string what,string text){if(told.Add("op."+what))Write(Floor1,w.Name,text);}
 string SaveLab()=>";lab="+Works.Pack()+";chips="+string.Join("|",chips.Select(c=>c.Key+","+F(c.Value)))+";told="+string.Join("|",told);
 Action LoadLab(Dictionary<string,string> d){
  // partite di prima: i tavoli già avviati partono pieni, e l'esperienza si ricava da quello che si è fatto
  bool old=!d.ContainsKey("lab");var l=Lab.Unpack(old?"":d["lab"]);var c=new Dictionary<string,float>();if(!old&&d["chips"]!="")foreach(var q in d["chips"].Split('|')){var z=q.Split(',');float n=float.Parse(z[1],CultureInfo.InvariantCulture);if(!(n>=0&&n<=Tray)||Venues.Find(z[0].Split('.')[0])==null)throw new FormatException();c[z[0]]=n;}
  var t=old||d["told"]==""?new string[0]:d["told"].Split('|');
  return()=>{Works=l;chips.Clear();foreach(var q in c)chips[q.Key]=q.Value;told.Clear();told.UnionWith(t);handIn=0;
   if(old){foreach(var v in Mine)foreach(var k in Desks(v))chips[v.Id+"."+k.unit]=Tray;if(Xp==0)Stat["xp"]=Story*50+Sides.Count*25+Done("won")*3+Done("can")+Done("dealt")*5+Done("gigs")*15+Mine.Count()*90+Done("fit")*8+Done("hired")*6;}};
 }
}
}
