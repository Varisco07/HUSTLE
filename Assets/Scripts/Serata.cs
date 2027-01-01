using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
namespace Hustle {
/// <summary>Qualcosa che un cliente vuole adesso: cosa, a quale macchina o tavolo, e quanto aspetta ancora.</summary>
public sealed class Need {
 public const int Drink=0,Chips=1,Jam=2,Drunk=3;
 public static readonly float[] Patience={21,20,18,17};
 public int Id,Kind;public string At="";public float Left;
}
/// <summary>Due minuti e mezzo di locale pieno: si serve, si ripara, si butta fuori, e la serie moltiplica le mance.</summary>
public sealed class Rush {
 public const float Length=150;
 public string Venue="";public float Left=Length,Next=2;public int Made,Lost,Combo,Best,Tips,Serial;/// <summary>Prova guidata: a che passo siamo, da bere, fiches, slot, ubriaco. Meno uno: si fa sul serio.</summary>
 public int Drill=-1;public readonly List<Need> Asks=new List<Need>();
 public static int Stars(int made,int lost){int n=made+lost;if(made<4||n<1)return 0;float k=made/(float)n;return k>=.9f?3:k>=.7f?2:k>=.45f?1:0;}
 static string F(float v)=>v.ToString("R",CultureInfo.InvariantCulture);static float R(string s)=>float.Parse(s,CultureInfo.InvariantCulture);
 public string Pack()=>string.Join(",",Venue,F(Left),F(Next),Made,Lost,Combo,Best,Tips,Serial,Drill)+string.Concat(Asks.Select(a=>"|"+a.Id+","+a.Kind+","+a.At+","+F(a.Left)));
 public static Rush Unpack(string s){
  if(string.IsNullOrEmpty(s))return null;var p=s.Split('|');var a=p[0].Split(',');var r=new Rush{Venue=a[0],Left=R(a[1]),Next=R(a[2]),Made=int.Parse(a[3]),Lost=int.Parse(a[4]),Combo=int.Parse(a[5]),Best=int.Parse(a[6]),Tips=int.Parse(a[7]),Serial=int.Parse(a[8]),Drill=a.Length>9?int.Parse(a[9]):-1};
  if(Venues.Find(r.Venue)==null||r.Made<0||r.Lost<0||r.Tips<0||!(r.Left>=0&&r.Left<=Length)||!(r.Next>-99&&r.Next<999)||r.Drill<-1||r.Drill>3)throw new FormatException();
  foreach(var q in p.Skip(1)){var b=q.Split(',');var k=new Need{Id=int.Parse(b[0]),Kind=int.Parse(b[1]),At=b[2],Left=R(b[3])};if(k.Kind<0||k.Kind>3||!(k.Left<99))throw new FormatException();r.Asks.Add(k);}return r;
 }
}
public sealed partial class Sim {
 // ---------------------------------------------------------------- serata piena
 public Rush Party;/// <summary>Ultima serata finita: locale, serviti, persi, mance, stelle, serie migliore.</summary>
 public string LastRush{get;private set;}="";public int RushDay{get;private set;}
 public static int Stake(Venue v,Sim s)=>Math.Max(2,(int)Math.Round(Venues.Goods.Values.Sum(g=>g.Hour*s.Number(v,g.Id))*.025f));
 /// <summary>Cosa manca per aprire la serata; vuoto se si può.</summary>
 public string RushBar(Venue v)=>!Has(v.Id)?"Non è vostro":Party!=null?"La serata è già cominciata":RushDay==Day?"Una serata piena al giorno: domani si rifà":Raid!=null||Brawl!=""?"Prima si sistema la sala":Machines(v)<2?"Servono almeno due macchine nel retro":Minute<17*60||Minute>23.4f*60?"Si comincia dalle 17 alle 23":!BackOpen(v)?"Il retro è chiuso":"";
 public int StarsOf(string venue)=>Done("star_"+venue);
 bool RushGo(string id,bool drill){var v=Venues.Find(id);if(v==null||RushBar(v)!="")return false;Party=new Rush{Venue=v.Id,Drill=drill?0:-1};if(drill)Party.Next=0;RushDay=Day;LastRush="";Say(drill?"Prova con calma: il tempo è fermo":"Serata piena  ·  "+v.Name+": il locale è vostro, reggetelo");return true;}
 bool RushDo(int id){
  var a=Party?.Asks.Find(q=>q.Id==id);if(a==null)return false;var v=Venues.Find(Party.Venue);Party.Asks.Remove(a);if(Party.Drill>=0){if(++Party.Drill>3)RushSerious();return true;}Party.Made++;Party.Combo++;Party.Best=Math.Max(Party.Best,Party.Combo);
  // chi arriva subito prende di più, e la serie spinge fino al doppio
  Party.Tips+=(int)Math.Round(Stake(v,this)*(1+Math.Min(10,Party.Combo-1)*.1f)*(.75f+.5f*a.Left/Need.Patience[a.Kind])*(a.Kind==Need.Drunk?1.5f:1));Mark("served");Tally("serve");return true;
 }
 /// <summary>Finita la prova parte il tempo vero; la si può anche saltare.</summary>
 bool RushSerious(){if(Party==null||Party.Drill<0)return false;Party.Drill=-1;Party.Asks.Clear();Party.Left=Rush.Length;Party.Next=3;Say("Adesso si fa sul serio: due minuti e mezzo");return true;}
 /// <summary>Un cliente alla volta, senza fretta. Dopo cinque minuti di nulla si chiude e non conta come fatta.</summary>
 void DrillTick(Venue v,float step){
  var r=Party;if((r.Next+=step)>300){Party=null;RushDay=0;return;}if(r.Asks.Count>0)return;if(r.Drill==Need.Jam&&Number(v,"slot")==0)r.Drill++;
  string at="porta";if(r.Drill!=Need.Drunk){var g=r.Drill==Need.Jam?Venues.Goods["slot"]:Venues.Goods.Values.First(q=>q.Seats>0&&q.Id!="bar"&&Number(v,q.Id)>0);at=g.Id+random.Next(Number(v,g.Id));}
  r.Asks.Add(new Need{Id=++r.Serial,Kind=r.Drill,At=at,Left=Need.Patience[r.Drill]});
 }
 void RushTick(float step){
  if(Party==null)return;var r=Party;var v=Venues.Find(r.Venue);if(Raid!=null&&Raid.Venue==v.Id||!Has(v.Id)){RushEnd();return;}
  if(r.Drill>=0){DrillTick(v,step);return;}r.Left-=step;for(int i=r.Asks.Count-1;i>=0;i--)if((r.Asks[i].Left-=step)<=0){r.Asks.RemoveAt(i);r.Lost++;r.Combo=0;}
  if(r.Left<=0){RushEnd();return;}r.Next-=step;int crew=Crowded;if(r.Next>0)return;
  float pace=Math.Max(1.9f,(5.6f-2.6f*(1-r.Left/Rush.Length))/(.62f+.38f*crew));r.Next=pace*(.75f+.5f*(float)random.NextDouble());
  if(r.Left<7||r.Asks.Count>=4+crew)return;var free=new List<string>();foreach(var g in Venues.Goods.Values)if(g.Seats>0&&g.Id!="bar")for(int i=0;i<Number(v,g.Id);i++)if(!r.Asks.Any(a=>a.At==g.Id+i))free.Add(g.Id+i);
  bool drunk=r.Serial>3&&random.Next(7)==0&&!r.Asks.Any(a=>a.Kind==Need.Drunk);if(free.Count==0&&!drunk)return;string at=drunk?"porta":free[random.Next(free.Count)];
  int kind=drunk?Need.Drunk:at.StartsWith("slot")&&random.Next(5)<2?Need.Jam:random.Next(2);r.Asks.Add(new Need{Id=++r.Serial,Kind=kind,At=at,Left=Need.Patience[kind]});
 }
 void RushEnd(){
  var r=Party;if(r==null)return;Party=null;if(r.Drill>=0){RushDay=0;return;}int stars=Rush.Stars(r.Made,r.Lost),sum=r.Tips+r.Tips*stars/5;var v=Venues.Find(r.Venue);if(sum>0){Post(sum,"Serata piena");Earned+=sum;}
  Mark("rush");Learn(10+r.Made+stars*8);string k="star_"+v.Id;if(stars>Done(k))Stat[k]=stars;LastRush=string.Join(",",v.Id,r.Made,r.Lost,sum,stars,r.Best);
 }
 // ---------------------------------------------------------------- roba da tirare
 /// <summary>Cose fatte per volare: pezzi per acquisto e quanti se ne tengono.</summary>
 public static readonly Dictionary<string,(int buy,int most)> Toss=new Dictionary<string,(int,int)>{{"pomodoro",(3,9)},{"torta",(1,3)}};
 public static int Most(string id)=>Toss.TryGetValue(id,out var t)?t.most:5;
 // ---------------------------------------------------------------- il conto delle figuracce, e i premi del mattino
 static readonly HashSet<string> gags=new HashSet<string>{"hit","got","slip","shout"};
 void Tally(string k,int n=1){var d=Me.Today;d.TryGetValue(k,out int v);d[k]=Math.Min(999999,v+n);}
 /// <summary>Premi dell'ultima giornata: chi, titolo, motivo.</summary>
 readonly List<(string who,int n)> ballot=new List<(string,int)>();
 /// <summary>Il finale lo sceglie la banda. Vero quando hanno votato tutti quelli che ci sono.</summary>
 bool Poll(ref int n){
  if(Here.Count<2)return true;ballot.RemoveAll(q=>q.who==Who||!Here.Contains(q.who));ballot.Add((Who,n));int left=Here.Count(h=>ballot.All(q=>q.who!=h));
  Say(Me.Name+" ha scelto che banco essere"+(left>0?": manca"+(left==1?" un voto":"no "+left+" voti"):""));if(left>0)return false;
  n=ballot.GroupBy(q=>q.n).OrderByDescending(g=>g.Count()).ThenBy(g=>ballot.FindIndex(q=>q.n==g.Key)).First().Key;ballot.Clear();return true;
 }
 public readonly List<(string who,string title,string why)> Honors=new List<(string,string,string)>();
 static readonly (string key,int least,string title,string why)[] prizes={
  ("cups",60,"Mano di velluto","${0} coi tre bicchieri"),("serve",6,"Anima della sala","{0} clienti serviti"),("hit",2,"Braccio d'oro","{0} bersagli centrati"),("got",1,"Parafulmine","{0} in piena faccia"),("slip",1,"Pattinaggio artistico","{0} scivoloni sulle bucce"),
  ("ko",1,"Tappeto persiano","Steso {0} volte"),("caught",1,"Mani di burro","Pallina vista {0} volte"),("box",1,"Gancio destro","{0} avversari al tappeto"),("shout",3,"Megafono","{0} urla, sentite fino al Borgo"),("ate",4,"Stomaco di ferro","{0} spuntini in un giorno"),("spent",250,"Mani bucate","${0} spesi senza battere ciglio"),("can",5,"Spazzino gentiluomo","{0} lattine raccolte")};
 /// <summary>A ognuno un premio diverso, partendo da chi si è distinto di più; da soli se ne possono prendere tre.</summary>
 void Ceremony(){
  Honors.Clear();var got=new Dictionary<string,int>();int each=Purses.Count(p=>p.Value.Today.Count>0)>1?2:3;
  foreach(var z in prizes.Select(z=>{var top=Purses.Where(p=>p.Value.Today.TryGetValue(z.key,out int n)&&n>=z.least).OrderByDescending(p=>p.Value.Today[z.key]).FirstOrDefault();return (z,top,score:top.Value==null?0:top.Value.Today[z.key]/(float)z.least);}).Where(q=>q.score>0).OrderByDescending(q=>q.score)){
   got.TryGetValue(z.top.Key,out int had);if(had>=each||Honors.Count>=4)continue;got[z.top.Key]=had+1;int n=z.top.Value.Today[z.z.key];Honors.Add((z.top.Value.Name,z.z.title,Once(string.Format(z.z.why,n),n)));}
  foreach(var p in Purses.Values)p.Today.Clear();
 }
 static string Once(string s,int n)=>n!=1?s:s.Replace("1 in piena","Uno in piena").Replace("1 scivoloni","Uno scivolone").Replace("bucce","bucce").Replace("1 volte","una volta").Replace("1 avversari","Un avversario");
 // ---------------------------------------------------------------- il prossimo traguardo
 /// <summary>La cosa più vicina che si può comprare: nome, soldi pronti, prezzo.</summary>
 public (string name,int have,int need)? Ahead{get{var v=Venues.All.Where(q=>!Has(q.Id)).OrderBy(q=>q.Price).FirstOrDefault();return v==null?((string,int,int)?)null:(v.Name,Shared?Bank+Cash:Cash,v.Price);}}
 string SaveFun()=>";still="+(int)Still+";rush="+(Party?.Pack()??"")+";rlast="+LastRush+";rday="+RushDay+";hon="+string.Join("|",Honors.Select(h=>h.who+"~"+h.title+"~"+h.why));
 /// <summary>Prima si legge tutto, poi si applica: un testo rovinato non lascia lo stato a metà.</summary>
 Action LoadFun(Dictionary<string,string> d){float quiet=d.TryGetValue("still",out var q0)&&int.TryParse(q0,out int q1)?Math.Max(0,Math.Min(9999,q1)):0;
  string S(string k)=>d.TryGetValue(k,out var s)?s:"";var r=Rush.Unpack(S("rush"));string last=S("rlast");if(last!=""){var a=last.Split(',');if(a.Length!=6||Venues.Find(a[0])==null)throw new FormatException();foreach(var x in a.Skip(1))int.Parse(x);}int day=S("rday")==""?0:int.Parse(S("rday"));
  var h=S("hon")==""?new List<(string,string,string)>():S("hon").Split('|').Select(q=>q.Split('~')).Select(q=>(q[0],q[1],q[2])).ToList();return()=>{Still=quiet;stillTold=quiet>=240;Party=r;LastRush=last;RushDay=day;Honors.Clear();Honors.AddRange(h);};
 }
}
}
