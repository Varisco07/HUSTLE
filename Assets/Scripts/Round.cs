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
 public float attention=.68f,skill=.65f,risk=.55f,suspicion;
 public int stake=10;
 public int memory{get;private set;}
 public void See(int cup){memory=cup;}
 public void Track(int a,int b,float speed){
  if(speed>attention+skill*.45f+suspicion*.3f)memory=memory==a?b:memory==b?a:memory;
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
 public Round(Ledger ledger,Observer observer){funds=ledger;npc=observer;}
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
  State=Phase.FollowCups;Die=funds.Id%3;npc.See(Die);Moves=0;Used=Caught=false;return true;
 }
 public void Swap(int a,int b,float speed){
  if(State!=Phase.FollowCups||a==b||a<0||b<0||a>2||b>2)return;
  npc.Track(a,b,speed);Moves++;
 }
 public void Pulse(float elapsed,float focus){
  if(Used||State!=Phase.FollowCups||Moves==0)return;
  Used=true;Caught=elapsed<window*.3f||elapsed>window||focus>.35f+npc.risk*.35f;
  if(Caught){npc.suspicion=1;Finish();}
  else {Die=(Die+1)%3;npc.suspicion=Math.Min(1,npc.suspicion+.24f);}
 }
 public void Finish(){if(State==Phase.FollowCups&&Moves>0)State=Phase.ChooseCup;}
}
}