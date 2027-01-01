using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Regole dei giochi da casinò, senza grafica né saldo: restituiscono solo quanto rientra.</summary>
public static class Games {
 public static readonly string[] Reel={"SETTE","DIAMANTE","CAMPANA","CILIEGIE","QUADRIFOGLIO","LIMONE"};
 static readonly int[] weight={2,3,5,7,8,8};
 public static int[] Spin(Random r){
  var o=new int[3];int all=weight.Sum();
  for(int i=0;i<3;i++){int v=r.Next(all);while(v>=weight[o[i]])v-=weight[o[i]++];}
  return o;
 }
 /// <summary>Moltiplicatore della puntata restituito dalle tre ruote.</summary>
 public static int Slot(int[] s){
  if(s[0]==s[1]&&s[1]==s[2])return new[]{120,45,20,11,8,8}[s[0]];
  int seven=s.Count(v=>v==0);if(seven==2)return 6;
  if(s[0]==s[1]||s[1]==s[2])return 1;
  return 0;
 }
 public static readonly int[] Wheel={0,32,15,19,4,21,2,25,17,34,6,27,13,36,11,30,8,23,10,5,24,16,33,1,20,14,31,9,22,18,29,7,28,12,35,3,26};
 static readonly HashSet<int> red=new HashSet<int>{1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36};
 public static bool Red(int n)=>red.Contains(n);
 /// <summary>choice: "n17", "rosso", "nero", "pari", "dispari", "d1".."d3".</summary>
 public static int Roulette(string choice,int n){
  if(choice[0]=='n'&&int.TryParse(choice.Substring(1),out int k))return k==n?36:0;
  if(n==0)return 0;
  switch(choice){
   case "rosso":return Red(n)?2:0;case "nero":return Red(n)?0:2;
   case "pari":return n%2==0?2:0;case "dispari":return n%2==1?2:0;
   case "d1":case "d2":case "d3":return (n-1)/12+1==choice[1]-'0'?3:0;
  }
  return 0;
 }
}
/// <summary>Carta: 0..51, seme = /13, valore = %13+1.</summary>
public sealed class Shoe {
 readonly List<int> cards=new List<int>();readonly Random random;readonly int decks;
 public Shoe(Random r,int decks=6){random=r;this.decks=decks;}
 public int Draw(){
  if(cards.Count<20){cards.Clear();for(int d=0;d<decks;d++)for(int i=0;i<52;i++)cards.Add(i);}
  int k=random.Next(cards.Count),c=cards[k];cards[k]=cards[cards.Count-1];cards.RemoveAt(cards.Count-1);return c;
 }
 public static int Rank(int c)=>c%13+1;
}
public sealed class Blackjack {
 public readonly List<int> Player=new List<int>(),Dealer=new List<int>();
 public bool Done{get;private set;}
 public bool Doubled{get;private set;}
 readonly Shoe shoe;
 public Blackjack(Shoe s){shoe=s;Player.Add(s.Draw());Dealer.Add(s.Draw());Player.Add(s.Draw());Dealer.Add(s.Draw());if(Natural(Player)||Natural(Dealer))Done=true;}
 /// <summary>Partita con carte scelte, per le verifiche.</summary>
 public Blackjack(Shoe s,int[] player,int[] dealer){shoe=s;Player.AddRange(player);Dealer.AddRange(dealer);if(Natural(Player)||Natural(Dealer))Done=true;}
 public static int Total(List<int> h){int t=h.Sum(c=>Math.Min(10,Shoe.Rank(c)));if(h.Any(c=>Shoe.Rank(c)==1)&&t<=11)t+=10;return t;}
 static bool Natural(List<int> h)=>h.Count==2&&Total(h)==21;
 public void Hit(){if(Done)return;Player.Add(shoe.Draw());if(Total(Player)>21)Done=true;else if(Total(Player)==21)Stand();}
 public void Double(){if(Done||Player.Count!=2)return;Doubled=true;Player.Add(shoe.Draw());if(Total(Player)>21)Done=true;else Stand();}
 public void Stand(){if(Done)return;while(Total(Dealer)<17)Dealer.Add(shoe.Draw());Done=true;}
 /// <summary>Rientro in mezzi della puntata iniziale: 2 = pari, 4 = vinta, 5 = blackjack 3 a 2.</summary>
 public int HalfReturn(){
  if(!Done)return 0;int k=Doubled?2:1,p=Total(Player),d=Total(Dealer);
  if(p>21)return 0;bool a=Natural(Player),b=Natural(Dealer);
  if(a||b)return a&&b?2:a?5:0;
  return d>21||p>d?4*k:p==d?2*k:0;
 }
}
public sealed class Baccarat {
 public readonly List<int> Punto=new List<int>(),Banco=new List<int>();
 public static int Total(List<int> h)=>h.Sum(c=>Shoe.Rank(c)>9?0:Shoe.Rank(c))%10;
 public Baccarat(Shoe s){
  for(int i=0;i<2;i++){Punto.Add(s.Draw());Banco.Add(s.Draw());}
  if(Total(Punto)>7||Total(Banco)>7)return;
  int third=-1;
  if(Total(Punto)<6){int c=s.Draw();Punto.Add(c);third=Shoe.Rank(c)>9?0:Shoe.Rank(c);}
  if(BancoDraws(Total(Banco),third))Banco.Add(s.Draw());
 }
 public static bool BancoDraws(int b,int third){
  if(third<0)return b<6;
  return b<=2||b==3&&third!=8||b==4&&third>=2&&third<=7||b==5&&third>=4&&third<=7||b==6&&(third==6||third==7);
 }
 /// <summary>0 punto, 1 banco, 2 pari.</summary>
 public int Winner{get{int p=Total(Punto),b=Total(Banco);return p>b?0:b>p?1:2;}}
 /// <summary>Rientro in ventesimi: il banco paga 0,95.</summary>
 public int Return20(int side){int w=Winner;if(w==2)return side==2?180:20;return side!=w?0:w==1?39:40;}
}
}
