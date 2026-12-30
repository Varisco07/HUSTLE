using System;
using System.Collections.Generic;
using System.Linq;
namespace Hustle {
/// <summary>Curiosi attorno al tavolo che puntano di lato. Il banco non accetta mai più di quanto può pagare.</summary>
public sealed class Punters {
 public sealed class Bet {public int Amount;public double Follow;public int Rolled;}
 readonly Random random;readonly List<Bet> bets=new List<Bet>();
 static readonly int[] sizes={5,5,10,10,15,20,25,40,60,100};
 public Punters(Random r)=>random=r;
 public int Total=>bets.Sum(b=>b.Amount);
 public int Count=>bets.Count;
 /// <summary>room: contanti ancora scoperti. fame: 0..8, alza le puntate. Restituisce l'importo o zero.</summary>
 public int Join(int room,int fame){
  int v=sizes[Math.Min(sizes.Length-1,random.Next(5)+random.Next(1+Math.Min(8,Math.Max(0,fame))))];
  room-=Total;while(v>room)v-=5;if(v<=0)return 0;
  bets.Add(new Bet{Amount=v,Follow=random.NextDouble(),Rolled=random.Next(3)});return v;
 }
 /// <summary>Guadagno del banco: chi segue il cliente sceglie il suo bicchiere, gli altri tirano a caso.</summary>
 public int Settle(int die,int clientPick,bool caught){
  int sum=0;foreach(var b in bets){int pick=b.Follow<.45?clientPick:b.Rolled;sum+=caught||pick==die?-b.Amount:b.Amount;}return sum;
 }
 public void Clear()=>bets.Clear();
}
}
