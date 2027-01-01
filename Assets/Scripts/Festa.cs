using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
namespace Hustle {
/// <summary>
/// Una partita di tombola. Dal seme e dall'ora di partenza escono estrazione e cartelle: su ogni computer sono le stesse, e si manda solo questo.
/// </summary>
public sealed class Tombola {
 public const float Wait=20,Beat=2;public const int Rivals=4,Slow=2;
 public static readonly string[] Prizes={"Ambo","Terno","Quaterna","Cinquina","Tombola"};public static readonly int[] Worth={1,1,2,3,6};
 public static readonly string[] Neighbours={"Il fornaio","La sarta","Don Fausto","Ada"};
 public float Start;public int Seed,Stake;public readonly List<string> Cards=new List<string>();public readonly string[] Won={"","","","",""};
 int[] order;
 public int[] Order{get{if(order!=null)return order;var r=new Random(Seed);order=Enumerable.Range(1,90).ToArray();for(int i=89;i>0;i--){int k=r.Next(i+1);(order[i],order[k])=(order[k],order[i]);}return order;}}
 public bool Begun(float now)=>now>=Start;
 public int Drawn(float now)=>now<Start?0:Math.Min(90,(int)((now-Start)/Beat)+1);
 /// <summary>Il premio in palio adesso, o 5 se è finita.</summary>
 public int Next{get{int i=Array.IndexOf(Won,"");return i<0?5:i;}}
 static int Hash(string s){int h=23;foreach(char c in s)h=unchecked(h*31+c);return h&0x7fffffff;}
 /// <summary>Tre righe, cinque numeri per riga, una colonna per decina.</summary>
 public int[,] Card(string who){
  var r=new Random(unchecked(Seed*7919+Hash(who)));var c=new int[3,9];var room=new int[9];
  for(int row=0;row<3;row++)foreach(int k in Enumerable.Range(0,9).OrderBy(_=>r.Next()).Take(5)){c[row,k]=-1;room[k]++;}
  for(int k=0;k<9;k++){int low=k==0?1:k*10,high=k==8?90:k*10+9;var pick=Enumerable.Range(low,high-low+1).OrderBy(_=>r.Next()).Take(room[k]).OrderBy(n=>n).ToArray();int i=0;for(int row=0;row<3;row++)if(c[row,k]<0)c[row,k]=pick[i++];}
  return c;
 }
 /// <summary>Dopo tante estrazioni, la cartella ha fatto quel premio?</summary>
 public bool Reached(int[,] card,int drawn,int prize){
  if(prize>4||drawn<1)return false;int all=0;var o=Order;for(int row=0;row<3;row++){int n=0;for(int k=0;k<9;k++)if(card[row,k]>0&&Array.IndexOf(o,card[row,k],0,drawn)>=0)n++;all+=n;if(prize<4&&n>=prize+2)return true;}return prize==4&&all==15;
 }
 public int Pay(int prize)=>Stake*Worth[prize];
 public string Pack()=>string.Join("~",new[]{Start.ToString("0.##",CultureInfo.InvariantCulture),Seed.ToString(),Stake.ToString()}.Concat(Won).Concat(Cards));
 public static Tombola Unpack(string s){
  if(string.IsNullOrEmpty(s))return null;var a=s.Split('~');var t=new Tombola{Start=float.Parse(a[0],CultureInfo.InvariantCulture),Seed=int.Parse(a[1]),Stake=int.Parse(a[2])};for(int i=0;i<5;i++)t.Won[i]=a[3+i];t.Cards.AddRange(a.Skip(8));return t;
 }
 /// <summary>I nomi dei numeri, come li grida chi li estrae.</summary>
 public static readonly string[] Names={"","L'Italia","La bambina","La gatta","Il maiale","La mano","Quella che guarda in terra","Il vaso","La Madonna","La figliata","I fagioli","I topolini","Il soldato","Sant'Antonio","L'ubriaco","Il ragazzo","Il didietro","La disgrazia","Il sangue","La risata","La festa",
  "La signora","Il pazzo","Lo scemo","Le guardie","Natale","Nannina","Il vaso da notte","La nonna","Il padre","Il tenente","Il padrone di casa","Il capitone","Gli anni di Cristo","La testa","L'uccellino","Le nacchere","Il monaco","Le botte","Il nodo","La noia","Il coltello","Il caffè","La donna al balcone","La prigione","Il vino buono",
  "I denari","Il morto","Il morto che parla","La carne","Il pane","Il giardino","La mamma","Il vecchio","Il cappello","La musica","La caduta","Il gobbo","Il pacco","I peli","Il lamento","Il cacciatore","Il colpo","La sposa","La giacca buona","Il pianto","Le due zitelle","Il totano nella chitarra","La zuppa cotta","Sottosopra",
  "Il palazzo","L'omaccio","Lo stupore","L'ospedale","La grotta","Pulcinella","La fontana","Le gambe delle donne","La bella figliola","Il ladro","La bocca","I fiori","La tavola imbandita","Il maltempo","La chiesa","Le anime","La bottega","I pidocchi","I caciocavalli","La vecchia","La paura"};
}
/// <summary>La festa alla Rotonda: ogni quattro giorni, dal tramonto a mezzanotte. Si balla, si gioca a tombola, alle undici i fuochi.</summary>
public sealed partial class Sim {
 public const float FestaFrom=18*60,LastCards=20*60+30,Fireworks=23*60;
 public static bool FestaDay(int day)=>day>=3&&(day-3)%4==0;
 public bool Festa=>FestaDay(Day)&&Minute>=FestaFrom;
 public Tombola Game{get;private set;}
 public int CardPrice=>3*(1+3*Mine.Count());
 public bool AtTombola=>Game!=null&&Game.Cards.Contains(Who);
 public bool CardsOpen=>Festa&&(Game==null?Minute<=LastCards:!Game.Begun(Now));
 bool Feast(string[] a){
  if(a[0]=="ballo"){if(!Festa||Done("ballo")==Day)return false;Stat["ballo"]=Day;Mark("balli");Warm(-.1f);return true;}
  string w=a.Length>1?a[1]:"";
  if(w=="buy"){if(!CardsOpen||AtTombola||!Pay(Game?.Stake??CardPrice))return false;if(Game==null)Game=new Tombola{Start=Now+Tombola.Wait,Seed=random.Next(1,1000000),Stake=CardPrice};Game.Cards.Add(Who);return true;}
  if(w=="say"){int p=Game?.Next??5;if(!AtTombola||p>4||!Game.Reached(Game.Card(Who),Game.Drawn(Now),p))return false;Won(p,Who);return true;}
  return false;
 }
 void Won(int prize,string who){
  Game.Won[prize]=who==""?"io":who;bool rival=who.StartsWith("@");string name=rival?Tombola.Neighbours[who[1]-'0']:Shared&&Purses.TryGetValue(who,out var p)&&p.Name!=""?p.Name:"Tu";
  if(!rival){Gain(Game.Pay(prize));Mark("tombola");if(prize==4)Warm(-.1f);}Say(Tombola.Prizes[prize]+"!  ·  "+name+"  ·  "+(rival?"$":"+$")+Game.Pay(prize));
 }
 /// <summary>I vicini di tavolo ci mettono un attimo ad accorgersene: è il tempo che avete per gridare prima di loro.</summary>
 void Numbers(){
  if(Game==null)return;if(!Festa||Now>Game.Start+90*Tombola.Beat+14||Game.Next>4&&Now>finishAt){Game=null;return;}
  int k=Math.Min(90,(int)((Now-Game.Start)/Tombola.Beat)+1-Tombola.Slow),p=Game.Next;if(p>4||k<1)return;
  for(int i=0;i<Tombola.Rivals;i++)if(Game.Reached(Game.Card("@"+i),k,p)){Won(p,"@"+i);break;}
  if(Game.Next>4)finishAt=Now+14;
 }
 float finishAt;
}
}
