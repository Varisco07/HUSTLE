using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>
/// Il mestiere del croupier, senza grafica: i clienti puntano, si serve chi chiede, il banco segue le regole, si paga il giusto.
/// Chi dirige non deve ricordarsi le regole: preme un tasto e succede la cosa giusta. Barare è una scelta a parte.
/// </summary>
public abstract class House {
 public readonly int[] Stakes=new int[3];
 /// <summary>Mancia: un decimo di quello che c'era sul tavolo.</summary>
 public int Tip=>(int)Math.Round(Stakes.Sum()*.1);
}
public sealed class HouseBlackjack:House {
 public readonly List<int>[] Hands={new List<int>(),new List<int>(),new List<int>()};public readonly List<int> Own=new List<int>();
 /// <summary>A chi tocca: 0-2 i clienti, 3 il banco, 4 i conti.</summary>
 public int Turn{get;private set;}
 /// <summary>Asso e dieci appena dati: si va dritti ai conti.</summary>
 public bool Natural=>Own.Count==2&&Blackjack.Total(Own)==21;
 readonly Shoe shoe;readonly int[] nerve=new int[3];
 static readonly (int a,int b)[] poor={(10,6),(9,7),(10,5),(8,7),(10,4),(9,6)};
 /// <summary>rigged: il mazzo è stato mescolato a dovere, blackjack al banco e carte misere agli altri.</summary>
 public HouseBlackjack(Shoe s,Random r,int[] stakes,bool rigged=false){
  shoe=s;int Of(int value)=>r.Next(4)*13+value-1;
  for(int i=0;i<3;i++){Stakes[i]=stakes[i];nerve[i]=15+r.Next(3);if(rigged){var p=poor[r.Next(poor.Length)];Hands[i].Add(Of(p.a==10?10+r.Next(4):p.a));Hands[i].Add(Of(p.b));}}
  if(rigged){Own.Add(Of(10+r.Next(4)));Own.Add(Of(1));}else for(int k=0;k<2;k++){for(int i=0;i<3;i++)Hands[i].Add(s.Draw());Own.Add(s.Draw());}
  if(Natural)Turn=4;else Skip();
 }
 /// <summary>Il cliente di turno vuole un'altra carta?</summary>
 public bool Wants=>Turn<3&&Blackjack.Total(Hands[Turn])<nerve[Turn];
 void Skip(){while(Turn<3&&Blackjack.Total(Hands[Turn])>=21)Turn++;if(Turn==3&&Hands.All(h=>Blackjack.Total(h)>21))Turn=4;}
 /// <summary>Serve chi è di turno: vero se ha preso una carta, falso se sta e si passa oltre.</summary>
 public bool Serve(){if(Turn>2)return false;bool card=Wants;if(card)Hands[Turn].Add(shoe.Draw());else Turn++;Skip();return card;}
 /// <summary>Il banco tira fino a sedici e sta da diciassette.</summary>
 public bool MustDraw=>Turn==3&&Blackjack.Total(Own)<17;
 /// <summary>Vero se il banco ha pescato, falso se sta e si va ai conti.</summary>
 public bool Bank(){if(!MustDraw){if(Turn==3)Turn=4;return false;}Own.Add(shoe.Draw());return true;}
 /// <summary>1 si ritira la puntata, -1 si paga, 0 pari.</summary>
 public int Verdict(int g){int a=Blackjack.Total(Hands[g]),b=Blackjack.Total(Own);if(Natural)return Hands[g].Count==2&&a==21?0:1;return a>21?1:b>21?-1:b>a?1:b<a?-1:0;}
 public int Sum=>Enumerable.Range(0,3).Sum(g=>Verdict(g)*Stakes[g]);
}
public sealed class HouseRoulette:House {
 public sealed class Bet {public int Who,Amount;public string Cell;}
 public readonly List<Bet> Bets=new List<Bet>();public int Number=-1;readonly Random random;
 static readonly string[] outside={"rosso","nero","rosso","nero","pari","dispari","d1","d2","d3"};
 public HouseRoulette(Random r,int[] stakes){random=r;for(int i=0;i<3;i++)Stakes[i]=stakes[i];}
 /// <summary>Una puntata: fuori si mette il grosso, su un numero secco pochissimo, perché paga trentacinque volte.</summary>
 public Bet Place(int who){
  bool second=Bets.Any(b=>b.Who==who),straight=second;string cell;do cell=straight?"n"+random.Next(1,37):outside[random.Next(outside.Length)];while(Bets.Any(b=>b.Who==who&&b.Cell==cell));
  var q=new Bet{Who=who,Cell=cell,Amount=Math.Max(1,straight?Stakes[who]/18:Stakes[who])};Bets.Add(q);return q;
 }
 public int On(string cell)=>Bets.Where(b=>b.Cell==cell).Sum(b=>b.Amount);
 public int Pays(Bet b)=>b.Amount*(Games.Roulette(b.Cell,Number)-1);
 public bool Wins(Bet b)=>Games.Roulette(b.Cell,Number)>0;
 int If(int n)=>-Bets.Sum(b=>b.Amount*(Games.Roulette(b.Cell,n)-1));
 static IEnumerable<int> Of(string color)=>Enumerable.Range(0,37).Where(n=>color=="zero"?n==0:n>0&&Games.Red(n)==(color=="rosso"));
 /// <summary>Quanto fa il banco, in media, se esce quel colore.</summary>
 public int Expect(string color)=>(int)Math.Round(Of(color).Average(n=>If(n)));
 /// <summary>La ruota truccata cade sul colore scelto, e fra quei numeri su uno che conviene.</summary>
 public int Steer(string color){var l=Of(color).OrderBy(_=>random.Next()).ToList();return l.OrderByDescending(If).First();}
 public int Sum=>If(Number);
}
}
