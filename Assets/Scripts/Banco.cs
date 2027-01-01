using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>
/// Il mestiere del croupier, senza grafica: si serve chi chiede, si passa chi sta, il banco segue le regole, si paga il giusto.
/// Il servizio parte da cento e cala a ogni errore: decide le mance.
/// </summary>
public abstract class House {
 public readonly int[] Stakes=new int[3];
 public int Service{get;private set;}=100;public int Mistakes{get;private set;}
 protected void Slip(int n){Mistakes++;Service=Math.Max(0,Service-n);}public void Fumble(int n)=>Slip(n);
 /// <summary>Mancia: fino al quindici per cento di quello che c'era sul tavolo.</summary>
 public int Tip=>(int)Math.Round(Stakes.Sum()*.15*Service/100);
}
public sealed class HouseBlackjack:House {
 public readonly List<int>[] Hands={new List<int>(),new List<int>(),new List<int>()};public readonly List<int> Own=new List<int>();
 /// <summary>A chi tocca: 0-2 i clienti, 3 il banco, 4 i conti, 5 finita.</summary>
 public int Turn{get;private set;}public int Paying{get;private set;}
 readonly Shoe shoe;readonly int[] nerve=new int[3];
 public HouseBlackjack(Shoe s,Random r,int[] stakes){shoe=s;for(int i=0;i<3;i++){Stakes[i]=stakes[i];nerve[i]=15+r.Next(3);}for(int k=0;k<2;k++){for(int i=0;i<3;i++)Hands[i].Add(s.Draw());Own.Add(s.Draw());}Skip();}
 /// <summary>Il cliente di turno vuole un'altra carta?</summary>
 public bool Wants=>Turn<3&&Blackjack.Total(Hands[Turn])<nerve[Turn];
 void Skip(){while(Turn<3&&Blackjack.Total(Hands[Turn])>=21)Turn++;if(Turn==3&&Hands.All(h=>Blackjack.Total(h)>21))Turn=4;}
 /// <summary>Carta a chi tocca. Vero se era quello che voleva.</summary>
 public bool Card(){bool right=Wants;if(!right)Slip(18);Hands[Turn].Add(shoe.Draw());int t=Turn;if(!right&&Turn==t){Turn++;Skip();return false;}Skip();return right;}
 /// <summary>Si passa al prossimo. Vero se il cliente stava davvero.</summary>
 public bool Pass(){bool right=!Wants;if(!right)Slip(18);Turn++;Skip();return right;}
 /// <summary>Il banco tira fino a sedici e sta da diciassette.</summary>
 public bool MustDraw=>Blackjack.Total(Own)<17;
 public bool Draw(){if(Turn!=3)return false;if(!MustDraw){Slip(25);return false;}Own.Add(shoe.Draw());if(!MustDraw&&Blackjack.Total(Own)>21)Turn=4;return true;}
 public bool Stay(){if(Turn!=3)return false;if(MustDraw){Slip(25);return false;}Turn=4;return true;}
 /// <summary>La mano svelta: l'ultima carta del banco diventa quella che serve.</summary>
 public int Switch(){int need=21-Blackjack.Total(Own.Take(Own.Count-1).ToList()),card=Math.Max(1,Math.Min(10,need))-1;Own[Own.Count-1]=card;return card;}
 /// <summary>1 si ritira la puntata, -1 si paga, 0 pari.</summary>
 public int Verdict(int g){int a=Blackjack.Total(Hands[g]),b=Blackjack.Total(Own);return a>21?1:b>21?-1:b>a?1:b<a?-1:0;}
 /// <summary>Si chiude un conto alla volta. Chi sbaglia paga comunque il giusto, ma il cliente se lo ricorda.</summary>
 public bool Settle(int call){if(Turn!=4||Paying>2)return false;bool right=call==Verdict(Paying);if(!right)Slip(22);if(++Paying>2)Turn=5;return right;}
 public int Sum=>Enumerable.Range(0,3).Sum(g=>Verdict(g)*Stakes[g]);
}
public sealed class HouseRoulette:House {
 public sealed class Bet {public int Who,Amount;public string Cell;public bool Late,Done;}
 public readonly List<Bet> Bets=new List<Bet>();public int Number=-1;readonly Random random;
 static readonly string[] outside={"rosso","nero","pari","dispari","d1","d2","d3"};
 public HouseRoulette(Random r,int[] stakes){random=r;for(int i=0;i<3;i++)Stakes[i]=stakes[i];}
 /// <summary>Una puntata nuova: fuori si mette tutto, su un numero secco un nono, perché paga trentacinque volte.</summary>
 public Bet Place(int who,bool late=false){bool straight=random.Next(3)==0;var b=new Bet{Who=who,Late=late,Cell=straight?"n"+random.Next(1,37):outside[random.Next(outside.Length)]};b.Amount=Math.Max(1,straight?Stakes[who]/18:Stakes[who]/2);Bets.Add(b);return b;}
 /// <summary>Dopo «rien ne va plus» le puntate tardive si rimandano indietro. Lasciarle passare è un errore.</summary>
 public bool Refuse(){var b=Bets.FirstOrDefault(q=>q.Late);if(b==null){Slip(10);return false;}Bets.Remove(b);return true;}
 public void Overlook(){if(Bets.Any(b=>b.Late))Slip(20);foreach(var b in Bets)b.Late=false;}
 public int Pays(Bet b)=>b.Amount*(Games.Roulette(b.Cell,Number)-1);
 public bool Wins(Bet b)=>Games.Roulette(b.Cell,Number)>0;
 public bool Announce(string cell){if(cell=="n"+Number)return true;Slip(15);return false;}
 /// <summary>Si toccano le puntate che vincono, poi si rastrella il resto.</summary>
 public bool Pick(Bet b){if(b.Done)return false;b.Done=true;if(Wins(b))return true;Slip(18);return false;}
 public void Rake(){foreach(var b in Bets)if(!b.Done&&Wins(b))Slip(25);}
 public int Sum=>-Bets.Sum(b=>Pays(b));
}
}
