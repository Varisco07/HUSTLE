using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Curiosi attorno al tavolo: puntano sul bicchiere del cliente, dentro lo stesso tetto della mano.</summary>
public sealed class Punters {
 public sealed class Bet {public int Amount;}
 /// <summary>Tetto di una mano ai tre bicchieri, cliente e curiosi insieme: si vince o si perde quello che c'è sul tavolo.</summary>
 public const int Limit=50;
 readonly Random random;readonly List<Bet> bets=new List<Bet>();
 static readonly int[] sizes={5,5,10,10,15,20,25,40,60,100};
 public Punters(Random r)=>random=r;
 public int Total=>bets.Sum(b=>b.Amount);
 public int Count=>bets.Count;
 /// <summary>room: contanti ancora scoperti. fame: 0..8, alza le puntate. Restituisce l'importo o zero.</summary>
 public int Join(int room,int fame){
  int v=sizes[Math.Min(sizes.Length-1,random.Next(5)+random.Next(1+Math.Min(8,Math.Max(0,fame))))];
  room-=Total;while(v>room)v-=5;if(v<=0)return 0;
  bets.Add(new Bet{Amount=v});return v;
 }
 /// <summary>Guadagno del banco: tutto il piatto dei curiosi, o tutto da pagare.</summary>
 public int Settle(int die,int clientPick,bool caught){
  return caught||clientPick==die?-Total:Total;
 }
 public void Clear()=>bets.Clear();
}
}
