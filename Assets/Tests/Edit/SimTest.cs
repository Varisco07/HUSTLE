using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using Hustle;
public class SimTest {
 static Sim Rich(int cash=20000){var s=new Sim(5);s.Execute("win "+cash);return s;}
 [Test] public void StartsFromNothing(){
  var s=new Sim(1);Assert.AreEqual(0,s.Cash);Assert.False(s.Execute("bet 5"));Assert.False(s.Execute("buy laundry"));
  for(int i=0;i<5;i++)Assert.True(s.Execute("can"));Assert.AreEqual(10,s.Cash);
  Assert.AreEqual(10,new Round(new Ledger(s.Cash,300),s.Observe(Client.Distratto,3)).Bet);
 }
 [Test] public void MoneyNeverNegative(){
  var s=new Sim(2);s.Execute("can");Assert.True(s.Execute("hand -50 0 0"));Assert.AreEqual(0,s.Cash);
  Assert.False(s.Execute("bet -5"));Assert.False(s.Execute("win -5"));Assert.False(s.Execute("pay -10"));Assert.False(s.Execute("boh"));Assert.False(s.Execute(""));Assert.AreEqual(0,s.Cash);
 }
 [Test] public void LaundryBeforeBackroom(){
  var s=Rich();int c=s.Cash;Assert.False(s.Execute("buy backroom"));Assert.AreEqual(c,s.Cash);
  Assert.True(s.Execute("buy laundry"));Assert.False(s.Execute("buy laundry"));Assert.True(s.Execute("buy backroom"));Assert.AreEqual(c-1300,s.Cash);
 }
 [Test] public void TablesNeedCroupier(){
  var s=Rich(60000);Assert.False(s.Execute("buy roulette"));s.Execute("buy fortuna");Assert.True(s.Execute("buy roulette"));Assert.AreEqual(0,s.Rate(),.01f);
  for(int d=0;d<6&&s.Hired("Croupier")==0;d++){int i=s.Candidates.FindIndex(w=>w.Role=="Croupier");if(i>=0)Assert.True(s.Execute("hire "+i));else s.Tick(1440);}
  Assert.AreEqual(1,s.Hired("Croupier"));Assert.Greater(s.Rate(),10);
  Assert.True(s.Execute("buy roulette"));Assert.False(s.Execute("buy roulette"),"sala piena");
 }
 [Test] public void IncomeAndNightShift(){
  var s=Rich(5000);s.Execute("buy laundry");int c=s.Cash;s.Tick(60);Assert.That(s.Cash-c,Is.InRange(13,15));
  while(!s.Night)s.Tick(10);s.Execute("buy backroom");Assert.False(s.BackroomOpen);s.Execute("shift 1");Assert.True(s.BackroomOpen);
 }
 [Test] public void SleepSkipsToMorning(){
  var s=new Sim(3);Assert.False(s.Execute("sleep"));s.Tick(12*60);Assert.True(s.Night);Assert.True(s.Execute("sleep"));Assert.AreEqual(2,s.Day);Assert.AreEqual(7*60,s.Minute,1);
 }
 [Test] public void HeatBringsRaids(){
  var s=Rich(8000);s.Execute("buy laundry");s.Execute("buy backroom");int c=s.Cash;bool hit=false;
  for(int i=0;i<200&&!hit;i++){s.Execute("hand 1 1 1");s.Tick(60);string n;while((n=s.Notice())!=null)hit|=n.StartsWith("RETATA");}
  Assert.True(hit);Assert.False(s.BackroomOpen);Assert.That(s.Heat,Is.InRange(0,1));
 }
 [Test] public void RobberyAndFence(){
  var s=new Sim(4);Assert.False(s.Execute("rob jewel"));Assert.True(s.Execute("rob market"));Assert.False(s.Execute("rob market"));Assert.False(s.Execute("rob cave"));int l=s.Loot;Assert.Greater(l,0);
  Assert.True(s.Execute("fence"));Assert.AreEqual((int)(l*.7f),s.Cash);Assert.False(s.Execute("fence"));
 }
 [Test] public void JewelIsLateGame(){
  var s=Rich(60000);while(!s.Night)s.Tick(10);Assert.False(s.CanRob("market"),"di notte serve il piede di porco");
  Assert.False(s.Execute("buy cutter"));Assert.True(s.Execute("buy crowbar"));Assert.False(s.Execute("buy crowbar"));
  Assert.False(s.CanRob("fashion"));Assert.True(s.Execute("rob market"));Assert.True(s.Execute("rob fashion"));Assert.False(s.CanRob("jewel"));
  s.Execute("buy laundry");s.Execute("buy backroom");Assert.False(s.CanRob("jewel"));Assert.True(s.Execute("buy cutter"));Assert.True(s.CanRob("jewel"));
  s.Execute("sleep");s.Tick(3*60);Assert.False(s.CanRob("jewel"),"di giorno no");
 }
 [Test] public void StoryRunsToTheEnd(){
  var s=Rich(90000);Assert.False(s.Execute("claim"));int guard=0;var seen=new HashSet<string>();
  while(s.Current!=null&&guard++<400){
   Assert.True(s.Current.Text.Length>40&&s.Current.Task.Length>5);seen.Add(s.Current.Title);
   foreach(var c in new[]{"can","hand 5 0 0","win 1","buy crowbar","buy laundry","buy coffee","drink","buy backroom","buy cutter","buy fortuna","buy slot","buy palm","theme 1","buy CarSport","hire 0","hand 9 0 1","turf mercato","turf stazione","turf porto","turf universita","turf lungolago","turf collina"})s.Execute(c);
   if(s.Cash<41000)s.Execute("win 90000");
   if(s.Night){s.Execute("rob market");s.Execute("rob fashion");s.Execute("rob jewel");s.Execute("bribe");}
   s.Execute("claim");s.Tick(180);if(guard%7==0)s.Execute("sleep");
  }
  Assert.Null(s.Current,"ferma a: "+s.Current?.Title);Assert.AreEqual(Tale.Missions.Length,seen.Count);Assert.False(s.Execute("claim"));
  var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Story,t.Story);
 }
 [Test] public void TalentsAndLevels(){
  var s=new Sim(3);Assert.False(s.Execute("talent mano"));for(int i=0;i<40;i++)s.Execute("hand 30 0 0 10");Assert.Greater(s.Level,3);int p=s.Points;Assert.True(s.Execute("talent mano"));Assert.AreEqual(p-1,s.Points);Assert.Greater(s.Window,1.1f);
  s.Execute("talent mano");s.Execute("talent mano");Assert.False(s.Execute("talent mano"));Assert.False(s.Execute("talent volare"));Assert.AreEqual(40,s.Streak);Assert.AreEqual(400,s.Done("side"));
 }
 [Test] public void DaresPayOncePerDay(){
  var s=new Sim(6);s.Tick(1440);var l=s.Today();Assert.AreEqual(3,l.Select(d=>d.Key).Distinct().Count());Assert.False(s.Execute("dare 0"));
  for(int i=0;i<10;i++){s.Execute("hand 40 0 2 200");s.Execute("can");s.Execute("win 1");s.Execute("job 10");s.Execute("buy coffee");s.Execute("drink");}
  Assert.True(s.Execute("dare 0"));Assert.False(s.Execute("dare 0"));Assert.False(s.Execute("dare 7"));s.Tick(1440);Assert.AreEqual(0,s.DareProgress(s.Today()[0]));
 }
 [Test] public void EveryDilemmaResolves(){
  foreach(var d in Fate.Dilemmas)for(int side=0;side<2;side++)for(int seed=0;seed<12;seed++){
   var s=new Sim(seed);s.Execute("win 9000");s.Execute("buy laundry");s.Execute("buy backroom");s.Execute("buy fortuna");Assert.True(s.Load(s.Save().Replace(";trouble=",";trouble="+d.Id)));Assert.AreEqual(d.Id,s.Pending.Id);
   Assert.True(s.Execute("choose "+side));string said=null,n;while((n=s.Notice())!=null)said=n;Assert.True(said.Length>10);Assert.Null(s.Pending);Assert.False(s.Execute("choose 0"));Assert.GreaterOrEqual(s.Cash,0);Assert.That(s.Heat,Is.InRange(0,1));}
 }
 [Test] public void DilemmasAppear(){var s=Rich(3000);s.Execute("buy laundry");int n=0;for(int i=0;i<24*12;i++){s.Tick(60);if(s.Pending!=null){n++;s.Execute("choose 1");}}Assert.That(n,Is.InRange(5,22));}
 [Test] public void EmpirePaysAndIsContested(){
  var s=Rich(400000);Assert.False(s.Execute("turf porto"));s.Execute("buy fortuna");float a=s.Rate();Assert.True(s.Execute("turf porto"));Assert.Greater(s.Rate(),a+90);Assert.True(s.Execute("turf porto"));Assert.True(s.Execute("turf porto"));Assert.False(s.Execute("turf porto"));
  int lost=0;for(int i=0;i<40;i++){s.Tick(1440);if(s.Lost>=0)lost++;}Assert.That(lost,Is.InRange(2,25));var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());
 }
 [Test] public void TrophiesUnlockOnce(){var s=new Sim(2);Assert.Null(s.Unlock());s.Execute("can");Assert.AreEqual("Il primo dollaro",s.Unlock());Assert.Null(s.Unlock());Assert.AreEqual(Fate.Trophies.Length,Fate.Trophies.Select(q=>q.Name).Distinct().Count());}
 [Test] public void CoffeeAndHospital(){
  var s=Rich(100);s.Execute("hand 1 1 0");float h=s.Heat;Assert.False(s.Execute("drink"));Assert.True(s.Execute("buy coffee"));Assert.True(s.Execute("drink"));Assert.Less(s.Heat,h);Assert.AreEqual(0,s.Held("coffee"));
  int c=s.Cash;s.Execute("hurt");Assert.That(c-s.Cash,Is.InRange(1,15));
 }
 [Test] public void CrowdBetsAreCovered(){
  var r=new Random(3);double bank=0;
  for(int i=0;i<4000;i++){
   var p=new Punters(r);for(int k=0;k<6;k++)p.Join(90,8);Assert.LessOrEqual(p.Total,90);
   int d=p.Settle(i%3,i%5==0?i%3:(i+1)%3,false);Assert.That(d,Is.InRange(-90,90));bank+=d;Assert.AreEqual(-p.Total,p.Settle(0,0,true));
  }
  Assert.Greater(bank,0);
 }
 [Test] public void SaveRoundTrip(){
  var s=Rich(30000);foreach(var c in new[]{"buy laundry","buy fortuna","buy slot","buy slot","hire 0","theme 2","buy coffee","rob market","shift 1"})s.Execute(c);s.Tick(333);
  var t=new Sim(9);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());Assert.AreEqual(2,t.Number("slot"));Assert.AreEqual(1,t.Staff.Count);
 }
 [TestCase("")] [TestCase("v1;cash=5")] [TestCase("v1;cash=-5;day=1;min=5;heat=0;loot=0;shift=0;raid=0;sum=0;inc=0")] [TestCase("rotto")]
 public void BadSaveIsRejected(string text){var s=Rich(77);string before=s.Save();Assert.False(s.Load(text));Assert.AreEqual(before,s.Save());}
 [Test] public void ProgressionIsReachable(){
  // un giorno di banchetti a risultati medi porta alla lavanderia senza regalarla
  var s=new Sim(11);var r=new Random(4);for(int i=0;i<10;i++)s.Execute("can");int hands=0;
  while(s.Cash<400&&hands<400){if(s.Cash<10)s.Execute("can");var o=s.Observe(s.Draw(r),r.Next());int b=Math.Min(o.stake,s.Cash);s.Execute("hand "+(r.NextDouble()<.62?b:-b)+" 0 0");hands++;s.Tick(1);}
  Assert.That(hands,Is.InRange(8,120));
 }
 [Test] public void SlotReturn(){
  var r=new Random(1);double back=0;const int n=400000;for(int i=0;i<n;i++)back+=Games.Slot(Games.Spin(r));Assert.That(back/n,Is.InRange(.80,.98),"ritorno "+back/n);
 }
 [Test] public void RouletteEdge(){
  foreach(var c in new[]{"rosso","nero","pari","dispari","d1","d2","d3","n17","n0"})Assert.AreEqual(36,Enumerable.Range(0,37).Sum(n=>Games.Roulette(c,n)),c);
  Assert.AreEqual(37,Games.Wheel.Distinct().Count());Assert.AreEqual(18,Enumerable.Range(0,37).Count(Games.Red));
 }
 [Test] public void BlackjackHands(){
  var shoe=new Shoe(new Random(2));
  Assert.AreEqual(5,new Blackjack(shoe,new[]{0,12},new[]{8,7}).HalfReturn());Assert.AreEqual(2,new Blackjack(shoe,new[]{0,12},new[]{13,25}).HalfReturn());
  var b=new Blackjack(shoe,new[]{9,22},new[]{8,9});b.Stand();Assert.AreEqual(4,b.HalfReturn());
  b=new Blackjack(shoe,new[]{0,13,13},new[]{8,9});Assert.AreEqual(13,Blackjack.Total(b.Player));
  double back=0,put=0;for(int i=0;i<60000;i++){b=new Blackjack(shoe);while(!b.Done&&Blackjack.Total(b.Player)<17)b.Hit();b.Stand();back+=b.HalfReturn()/2.0;put++;}
  Assert.That(back/put,Is.InRange(.90,.99));
 }
 [Test] public void BaccaratRules(){
  Assert.True(Baccarat.BancoDraws(3,7));Assert.False(Baccarat.BancoDraws(3,8));Assert.True(Baccarat.BancoDraws(5,-1));Assert.False(Baccarat.BancoDraws(6,-1));Assert.True(Baccarat.BancoDraws(6,6));Assert.False(Baccarat.BancoDraws(7,6));
  var shoe=new Shoe(new Random(3));var sum=new double[3];const int n=200000;for(int i=0;i<n;i++){var g=new Baccarat(shoe);for(int k=0;k<3;k++)sum[k]+=g.Return20(k)/20.0;}
  Assert.That(sum[0]/n,Is.InRange(.975,1));Assert.That(sum[1]/n,Is.InRange(.975,1));Assert.That(sum[2]/n,Is.InRange(.80,.92));
 }
 [Test] public void GuestCommandsAreFiltered(){
  Assert.True(Guard.Allow("buy slot"));Assert.True(Guard.Allow("theme 2"));Assert.True(Guard.Allow("hand -20 0 0"));Assert.False(Guard.Allow("hand 999999 0 0"));Assert.False(Guard.Allow("cash 5"));Assert.False(Guard.Allow(new string('a',200)));Assert.False(Guard.Allow(null));
 }
 [Test] public void WireDeliversBothWays(){
  var l=new System.Net.Sockets.TcpListener(System.Net.IPAddress.Loopback,0);l.Start();
  var c=new System.Net.Sockets.TcpClient();c.Connect(System.Net.IPAddress.Loopback,((System.Net.IPEndPoint)l.LocalEndpoint).Port);
  using var a=new Wire(l.AcceptTcpClient());using var b=new Wire(c);l.Stop();
  var host=Rich(500);b.Send("C;buy laundry");string got=null;for(int i=0;i<100&&(got=a.Take())==null;i++)System.Threading.Thread.Sleep(10);
  Assert.AreEqual("C;buy laundry",got);host.Execute(got.Substring(2));a.Send("S;"+host.Save());got=null;
  for(int i=0;i<100&&(got=b.Take())==null;i++)System.Threading.Thread.Sleep(10);
  var guest=new Sim(0);Assert.True(guest.Load(got.Substring(2)));Assert.AreEqual(100,guest.Cash);Assert.True(guest.Has("laundry"));
  a.Dispose();for(int i=0;i<100&&!b.Closed;i++)System.Threading.Thread.Sleep(10);Assert.True(b.Closed);
 }
}
