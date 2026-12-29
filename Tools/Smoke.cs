using System;
using Hustle;
class Smoke {
 static int count;
 static void Check(bool v){if(!v)throw new Exception("check "+count);count++;}
 static void Main(){
 var l=new Ledger(100,50);
 Check(!l.Open(1,51)&&!l.Open(1,0));Check(l.Open(1,10));Check(!l.Open(1,10));
 Check(l.Bank+l.Guest+l.Pot==150);Check(l.Settle(1,true)&&l.Guest==60);
 Check(!l.Settle(1,true)&&!l.Open(1,10));
 var r=new Round(l,new Observer());
 for(int i=0;i<3;i++){
 r.Enter();r.Next();r.Next();Check(r.Accept());Check(!r.Accept());
 r.Finish();Check(r.State==Phase.FollowCups);
 r.Swap(0,1,0);int before=l.Bank;
 if(i==2){r.Exit();Check(l.Bank==before);}
 else{r.Pulse(.45f,i);r.Finish();r.Next();Check(l.Bank==before+(i==0?20:0));r.Exit();}
 Check(l.Bank+l.Guest==150);r.Next();}
 Console.WriteLine(count+" checks OK");
 }
}