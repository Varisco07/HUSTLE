using System;
using System.Collections.Generic;
namespace Hustle {
public sealed class Ledger {
 public int Bank{get;private set;}
 public int Guest{get;private set;}
 public int Pot{get;private set;}
 public int Id{get;private set;}
 readonly List<string> history=new List<string>();
 public IReadOnlyList<string> History=>history.AsReadOnly();
 public Ledger(int bank,int guest){
  if(bank<0||guest<0||(long)bank+guest>int.MaxValue)throw new ArgumentOutOfRangeException();
  Bank=bank;Guest=guest;
 }
 public bool Open(int id,int stake){
  if(id<=Id||stake<=0||Pot!=0||stake>Bank||stake>Guest)return false;
  Id=id;Pot=2*stake;Bank-=stake;Guest-=stake;history.Add(id+" escrow "+Pot);return true;
 }
 public bool Settle(int id,bool guestWon){
  if(id!=Id||Pot==0)return false;
  if(guestWon)Guest+=Pot;else Bank+=Pot;
  history.Add(id+(guestWon?" Milo ":" bank ")+Pot);Pot=0;return true;
 }
}
public enum Phase {Idle,ApproachTable,Observe,PlaceBet,FollowCups,ChooseCup,ReactToResult,Leave}
[Serializable] public class Observer {
 public enum Tier {Principiante,Occasionale,Abituale,Esperto,Professionista}
 public Tier tier;
 public float attention,skill,risk,suspicion,recall;
 public int stake;
 public int memory{get;private set;}
 readonly Random random;
 public Observer():this(Tier.Principiante,Environment.TickCount){}
 public Observer(Tier level,int seed){
  random=new Random(seed);tier=level;int i=(int)level;
  attention=.25f+.16f*i;skill=.22f+.18f*i;recall=.55f+.105f*i;risk=.88f-.155f*i;
  stake=new[]{10,15,20,30,50}[i];
 }
 public void See(int cup){memory=cup;suspicion=0;}
 public float Focus(float time)=>Math.Max(0,Math.Min(1,attention*.71f+.33f*(float)Math.Sin(time*2.35)+suspicion*.14f));
 public float Limit=>.35f+risk*.35f;
 /// <summary>avoid: il bicchiere in cui il trucco ha nascosto il dado. Chi è stato fregato non ci finisce sopra per caso.</summary>
 public void Track(int a,int b,float speed,int avoid=-1){
  int before=memory;
  float loss=(1-recall)*.52f+Math.Max(0,speed-skill)*.38f*(1-attention);
  if(speed>.12f&&random.NextDouble()<loss)
   memory=memory==a?b:memory==b?a:random.Next(3);
  if(memory==avoid)memory=before;
 }
 public int Choose()=>memory;
}
public sealed class Round {
 public Phase State{get;private set;}
 public int Die{get;private set;}
 public int Pick{get;private set;}
 public bool Caught{get;private set;}
 public bool Used{get;private set;}
 public int Moves{get;private set;}
 public readonly Ledger funds;
 public readonly Observer npc;
 public float window=.75f;
 readonly Random random;
 public Round(Ledger ledger,Observer observer,int? seed=null){random=new Random(seed??Guid.NewGuid().GetHashCode());funds=ledger;npc=observer;}
 public int Stake{get;private set;}
 public int Bet=>Math.Min(npc.stake,Math.Min(funds.Bank,funds.Guest));
 public void Enter(){if(State==Phase.Idle)State=Phase.ApproachTable;}
 public void Next(){
  switch(State){
   case Phase.ApproachTable:State=Phase.Observe;break;
   case Phase.Observe:State=Phase.PlaceBet;break;
   case Phase.ChooseCup:
    Pick=npc.Choose();funds.Settle(funds.Id,Caught||Pick==Die);
    State=Phase.ReactToResult;break;
   case Phase.Leave:State=Phase.Idle;break;
  }
 }
 public void Exit(){
  if(funds.Pot>0)funds.Settle(funds.Id,true);
  State=Phase.Leave;
 }
 public bool Accept(){
  if(State!=Phase.PlaceBet||!funds.Open(funds.Id+1,Bet))return false;
  Stake=funds.Pot/2;State=Phase.FollowCups;Die=random.Next(3);npc.See(Die);Moves=0;Used=Caught=false;return true;
 }
 public void Swap(int a,int b,float speed){
  if(State!=Phase.FollowCups||a==b||a<0||b<0||a>2||b>2)return;
  npc.Track(a,b,speed,Used&&!Caught?Die:-1);Moves++;
 }
 public void Pulse(float elapsed,float focus){
  if(Used||State!=Phase.FollowCups||Moves==0)return;
  Used=true;Caught=elapsed<window*.22f||elapsed>window||focus>npc.Limit;
  if(Caught){npc.suspicion=1;Finish();}
  // il dado va in un bicchiere che il cliente non ha in mente: trucco riuscito, mano vinta
  else {int from=Die;Die=npc.Choose()==from?(from+1+random.Next(2))%3:3-from-npc.Choose();npc.suspicion=Math.Min(1,npc.suspicion+.24f);}
 }
 public void Finish(){if(State==Phase.FollowCups&&Moves>0)State=Phase.ChooseCup;}
}
}