using System;
using Hustle;
class Balance {
 static void Main(){
  Console.WriteLine("tier,mode,n,npc,bank,pulseOK,pulseFail,pick0,pick1,pick2,anomalies");
  for(int tier=0;tier<5;tier++)for(int mode=0;mode<2;mode++){
   int wins=0,ok=0,bad=0;int[] picks=new int[3];
   for(int i=0;i<2000;i++){
    int seed=76421+i;
    var rand=new Random(seed);
    var npc=new Observer((Observer.Tier)tier,seed+31007);
    var l=new Ledger(100,80);var r=new Round(l,npc,seed+7304){window=1.2f};
    r.Enter();r.Next();r.Next();r.Accept();
    for(int j=0;j<3;j++){
     int a=rand.Next(3);r.Swap(a,(a+1+rand.Next(2))%3,.4f+1.15f*(float)rand.NextDouble());
    }
    if(mode==1){
     r.Pulse(.17f+(float)rand.NextDouble(),npc.Focus(2+5*(float)rand.NextDouble()));
     if(!r.Caught)ok++;
    }
    r.Finish();r.Next();picks[r.Pick]++;
    if(l.Guest>80)wins++;
    if(l.Bank+l.Guest!=180||l.Pot!=0||Math.Abs(l.Bank-100)!=npc.stake||l.Settle(1,true))bad++;
   }
   Console.WriteLine("{0},{1},2000,{2},{3},{4},{5},{6},{7},{8},{9}",(Observer.Tier)tier,mode,wins,2000-wins,ok,mode*2000-ok,picks[0],picks[1],picks[2],bad);
   if(bad>0)Environment.Exit(1);
  }
 }
}