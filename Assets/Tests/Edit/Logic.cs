using NUnit.Framework;
using Hustle;
public class Logic {
 [TestCase(true,90,60)] [TestCase(false,110,40)]
 public void Settlement(bool win,int bank,int guest){
  var l=new Ledger(100,50);
  Assert.False(l.Open(1,51));Assert.False(l.Open(1,-1));Assert.True(l.Open(1,10));
  Assert.False(l.Open(2,10));Assert.False(l.Settle(2,true));
  Assert.True(l.Settle(1,win));Assert.False(l.Settle(1,!win));Assert.False(l.Open(1,10));
  Assert.AreEqual(bank,l.Bank);Assert.AreEqual(guest,l.Guest);Assert.AreEqual(2,l.History.Count);
 }
 [TestCase(.41f,.12f,false)] [TestCase(.01f,.1f,true)] [TestCase(.45f,.99f,true)]
 public void Pulse(float time,float focus,bool caught){
  var r=new Round(new Ledger(100,50),new Observer());
  Assert.False(r.Accept());r.Enter();r.Next();r.Next();Assert.True(r.Accept());
  r.Finish();Assert.AreEqual(Phase.FollowCups,r.State);int seen=r.Die;
  r.Swap(0,1,.1f);r.Pulse(time,focus);r.Finish();r.Next();
  Assert.AreEqual(caught,r.Caught);Assert.AreEqual(seen,r.Pick);Assert.AreEqual(caught?90:110,r.funds.Bank);
 }
}