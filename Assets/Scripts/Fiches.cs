using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
namespace Hustle {
/// <summary>Il laboratorio delle fiches: stampanti, macchina del colore, scorte e scarti.</summary>
public sealed class Lab {
 public const int Batch=250,Hopper=500,Bins=4,Sacks=4,Reels=24,Shelf=6000;
 /// <summary>Minuti di gioco per una stampata e per una passata di colore.</summary>
 public const float Print=60,Paint=30;
 /// <summary>Quanto costa ogni stampante e da che livello si compra.</summary>
 public static readonly (int price,int level)[] Printers={(4500,1),(9000,10),(18000,17),(34000,24)};
 /// <summary>Home1 è il vecchio magazzino del molo: le macchine si montano solo lì.</summary>
 public const int Painter=3500,Reel=35,Home1=5000;
 /// <summary>Per ogni stampante: minuti mancanti; zero spenta, meno uno finita.</summary>
 public readonly List<float> Jobs=new List<float>();
 public bool Colour;public int Spools,Raw,Mix,Done,Stock,Bin;public float Dry;
 /// <summary>Il magazzino è vostro; macchine comprate e ancora imballate: stampanti, e quella del colore.</summary>
 public bool Home,Tint;public int Crates;public int Owned=>Jobs.Count+Crates;
 static string F(float v)=>v.ToString("R",CultureInfo.InvariantCulture);
 public string Pack()=>string.Join(",",Colour?1:0,Spools,Raw,Mix,Done,Stock,Bin,F(Dry),Home?1:0,Crates,Tint?1:0)+"|"+string.Join(",",Jobs.Select(F));
 public static Lab Unpack(string s){
  var l=new Lab();if(string.IsNullOrEmpty(s))return l;var p=s.Split('|');var a=p[0].Split(',');float R(string t)=>float.Parse(t,CultureInfo.InvariantCulture);int I(int i)=>int.Parse(a[i],CultureInfo.InvariantCulture);
  l.Colour=a[0]=="1";l.Spools=I(1);l.Raw=I(2);l.Mix=I(3);l.Done=I(4);l.Stock=I(5);l.Bin=I(6);l.Dry=R(a[7]);if(p[1]!="")l.Jobs.AddRange(p[1].Split(',').Select(R));
  // partite di prima del magazzino: chi aveva già macchine o scorte le ritrova lì, senza pagare
  if(a.Length>10){l.Home=a[8]=="1";l.Crates=I(9);l.Tint=a[10]=="1";}else l.Home=l.Colour||l.Jobs.Count>0||l.Raw+l.Mix+l.Done+l.Stock>0;
  if(l.Crates<0||l.Owned>Printers.Length||l.Tint&&l.Colour||!l.Home&&(l.Colour||l.Jobs.Count>0)||l.Jobs.Any(j=>!(j>=-1&&j<=Print))||!(l.Dry>=0&&l.Dry<=Paint)||new[]{l.Spools,l.Raw,l.Mix,l.Done,l.Stock,l.Bin}.Any(n=>n<0||n>999999))throw new FormatException();return l;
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
 public const int Tray=500,Low=100,Starter=200,Case=1000;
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
 // ---------------------------------------------------------------- il laboratorio
 /// <summary>Il Principale apre a chi ha il secondo locale: l'officina, la prima coi tavoli.</summary>
 public bool LabOpen=>Has("garage");
 /// <summary>Gli operai li presta più avanti, quando avete anche la palestra.</summary>
 public bool HandsOpen=>Has("gym");
 /// <summary>Operaio del molo, se c'è.</summary>
 public Worker Hand(string role)=>Staff.FirstOrDefault(w=>w.Place=="molo"&&w.Role==role);
 public static readonly (string role,string name,int price,int wage,string text)[] Yard={("Stampatore","Ulisse",15000,190,"Ordina il filo, stampa, colora e butta gli scarti. Da solo, giorno e notte"),("Fattorino","Zeno",12000,150,"Porta le fiches dallo scaffale ai tavoli che stanno finendo")};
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
   case "depot":if(l.Home||!Charge(Lab.Home1,"Vecchio magazzino"))return false;l.Home=true;Learn(40);return true;
   case "printer":{int n=l.Owned;if(n>=Lab.Printers.Length||Level<Lab.Printers[n].level||!Charge(Lab.Printers[n].price,"Stampante"))return false;l.Crates++;Learn(30);return true;}
   case "colour":if(l.Colour||l.Tint||!Charge(Lab.Painter,"Macchina del colore"))return false;l.Tint=true;Learn(30);return true;
   case "place":{string m=a.Length>2?a[2]:"";if(!l.Home)return false;if(m=="printer"&&l.Crates>0){l.Crates--;l.Jobs.Add(0);return true;}if(m=="colour"&&l.Tint){l.Tint=false;l.Colour=true;return true;}return false;}
   case "reel":{int n=N(2);if(n<1||n>8||l.Spools+n>Lab.Reels||!Either(n*Lab.Reel,"Filo per stampanti"))return false;l.Spools+=n;return true;}
   case "load":{int i=N(2);if(i<0||i>=l.Jobs.Count||l.Jobs[i]!=0||l.Spools<1||l.Bin>=Lab.Bins)return false;l.Spools--;l.Jobs[i]=Lab.Print;Mark("printed");Learn(3);return true;}
   case "take":{int i=N(2);if(i<0||i>=l.Jobs.Count||l.Jobs[i]!=-1)return false;l.Jobs[i]=0;l.Raw+=Lab.Batch;l.Bin++;Learn(4);return true;}
   case "mix":{int n=Math.Min(Lab.Hopper,l.Raw);if(!l.Colour||l.Mix>0||l.Done>0||n<1)return false;l.Raw-=n;l.Mix=n;l.Dry=Lab.Paint;Learn(3);return true;}
   case "rack":if(l.Done<1)return false;l.Stock+=l.Done;Mark("made",l.Done);l.Done=0;Learn(5);return true;
   case "pack":{int n=Math.Min(l.Stock,Case-Carried);if(n<1)return false;l.Stock-=n;Bag["fiches"]=Carried+n;return true;}
   case "store":{int n=Carried;if(n<1||!l.Home)return false;Bag["fiches"]=0;l.Stock+=n;return true;}
   case "bin":{int n=Math.Min(l.Bin,Lab.Sacks-Sacks);if(n<1)return false;l.Bin-=n;Bag["scarti"]=Sacks+n;return true;}
   case "hire":{int i=N(2);if(i<0||i>=Yard.Length||!HandsOpen||Hand(Yard[i].role)!=null||!Charge(Yard[i].price,"Assunzioni"))return false;Staff.Add(new Worker{Name=Yard[i].name,Role=Yard[i].role,Trait="Onesto",Wage=Yard[i].wage,Place="molo"});Mark("hired");Learn(40);Say(Yard[i].name+" comincia subito");return true;}
   case "leave":{var w=Hand(Yard[Math.Max(0,Math.Min(1,N(2)))].role);return w!=null&&Staff.Remove(w);}
  }
  return false;
 }
 float handIn;
 void LabTick(float step){
  var l=Works;for(int i=0;i<l.Jobs.Count;i++)if(l.Jobs[i]>0&&(l.Jobs[i]-=step)<=0)l.Jobs[i]=-1;
  if(l.Mix>0&&(l.Dry-=step)<=0){l.Dry=0;l.Done+=l.Mix;l.Mix=0;}
  if((handIn+=step)<10)return;handIn=0;
  var p=Hand("Stampatore");if(p!=null&&!p.Idle){
   l.Bin=0;if(l.Done>0){l.Stock+=l.Done;l.Done=0;}int busy=l.Stock+l.Raw+l.Mix+l.Jobs.Count(j=>j!=0)*Lab.Batch;
   for(int i=0;i<l.Jobs.Count;i++){if(l.Jobs[i]==-1){l.Jobs[i]=0;l.Raw+=Lab.Batch;}if(l.Jobs[i]!=0||busy>=Lab.Shelf/2)continue;if(l.Spools<1&&Bank>=Lab.Reel*4){Post(-Lab.Reel*4,"Filo per stampanti");l.Spools+=4;}if(l.Spools>0){l.Spools--;l.Jobs[i]=Lab.Print;busy+=Lab.Batch;}}
   if(l.Colour&&l.Mix==0&&l.Done==0&&l.Raw>0){int n=Math.Min(Lab.Hopper,l.Raw);l.Raw-=n;l.Mix=n;l.Dry=Lab.Paint;}}
  var c=Hand("Fattorino");if(c!=null&&!c.Idle&&l.Stock>0){string worst=null;float least=Low+60;foreach(var v in Mine)foreach(var d in Desks(v))if(d.dealer!=null&&Pool(v.Id+"."+d.unit)<least){worst=v.Id+"."+d.unit;least=Pool(worst);}
   if(worst!=null){float n=Math.Min(l.Stock,Tray-least);l.Stock-=(int)n;chips[worst]=least+(int)n;told.Remove(worst);told.Remove(worst+"!");}}
 }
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
