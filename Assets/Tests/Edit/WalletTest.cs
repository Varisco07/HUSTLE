using System;
using NUnit.Framework;
using Hustle;
public class WalletTest {
 [Test] public void AvailableCash(){
  var l=new Ledger(100,80);
  Assert.True(l.Open(1,10));Assert.AreEqual(90,l.Bank);
  Assert.True(l.Settle(1,true));Assert.AreEqual(90,l.Bank);
  Assert.True(l.Open(2,10));Assert.AreEqual(80,l.Bank);
  Assert.AreEqual(20,l.Pot);Assert.AreEqual(80,l.Guest);
  Assert.True(l.Settle(2,false));Assert.AreEqual(100,l.Bank);Assert.AreEqual(80,l.Guest);
 }
 [Test] public void ForfeitOnlyOnce(){
  var l=new Ledger(100,80);var r=new Round(l,new Observer());
  r.Enter();r.Exit();Assert.AreEqual(100,l.Bank);r.Next();
  r.Enter();r.Next();r.Next();r.Accept();r.Exit();r.Exit();
  Assert.AreEqual(90,l.Bank);Assert.AreEqual(90,l.Guest);Assert.AreEqual(0,l.Pot);Assert.AreEqual(2,l.History.Count);
 }
 [Test] public void ClearSuspicionOnDeal(){
  var o=new Observer{ suspicion=1 };var r=new Round(new Ledger(100,80),o);
  r.Enter();r.Next();r.Next();r.Accept();Assert.AreEqual(0,o.suspicion);
  r.Swap(0,2,.8f);r.Pulse(4,.05f);r.Next();Assert.True(r.Caught);
  r.Exit();r.Next();r.Enter();r.Next();r.Next();r.Accept();Assert.AreEqual(0,o.suspicion);Assert.False(r.Caught);
 }
 [Test] public void AWorkingTrickNeverHidesTheDieUnderTheChosenCup(){
  for(int k=0;k<4000;k++){var r=new Random(k);var o=new Observer((Observer.Tier)(k%5),k);var g=new Round(new Ledger(500,300),o,k);g.Enter();g.Next();g.Next();Assert.True(g.Accept());
   for(int m=0;m<1+k%5;m++)g.Swap(r.Next(3),r.Next(3),.9f);if(g.Moves==0)g.Swap(0,1,.4f);g.Pulse(.4f,0);Assert.False(g.Caught);for(int m=0;m<k%4;m++)g.Swap(r.Next(3),r.Next(3),.9f);g.Finish();g.Next();Assert.AreNotEqual(g.Die,g.Pick);}
 }
}
