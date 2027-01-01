using System.Linq;
using NUnit.Framework;
using Hustle;
public class SerataTest {
 static Sim Ready(int seed=4,int crew=1){var s=new Sim(seed){Who="a"};if(crew>1){s.Share(true);for(int i=0;i<crew;i++)s.Enter(((char)('a'+i)).ToString(),"Amico"+i);s.Roll(Enumerable.Range(0,crew).Select(i=>((char)('a'+i)).ToString()));}s.Execute("win 29000");if(crew>1)s.Execute("bank in 28000");Assert.True(s.Execute("venue laundry"));for(int i=0;i<4;i++)Assert.True(s.Execute("fit laundry slot"));s.Tick((18*60-s.Minute+1440)%1440);return s;}
 [Test] public void ARushPaysWhoKeepsUp(){
  var s=Ready();Assert.AreEqual("",s.RushBar(Venues.Find("laundry")));Assert.True(s.Execute("rush go laundry"));Assert.False(s.Execute("rush go laundry"));int before=s.Bank;
  for(int i=0;i<200&&s.Party!=null;i++){s.Tick(1);if(i%3==0&&s.Party!=null&&s.Party.Asks.Count>0)Assert.True(s.Execute("rush do "+s.Party.Asks[0].Id));}
  Assert.Null(s.Party);var r=s.LastRush.Split(',');Assert.AreEqual("3",r[4],s.LastRush);Assert.Greater(int.Parse(r[1]),12);Assert.Greater(s.Bank,before+int.Parse(r[3])-1);Assert.AreEqual(3,s.StarsOf("laundry"));Assert.False(s.Execute("rush go laundry"),"una al giorno");}
 [Test] public void NobodyServedMeansNoStars(){var s=Ready();s.Execute("rush go laundry");for(int i=0;i<200;i++)s.Tick(1);Assert.Null(s.Party);Assert.AreEqual("0",s.LastRush.Split(',')[4]);Assert.AreEqual("0",s.LastRush.Split(',')[3]);}
 [Test] public void MoreFriendsMoreWork(){int Count(int crew){int sum=0;for(int k=0;k<6;k++){var s=Ready(k+1,crew);s.Execute("rush go laundry");int last=0;while(s.Party!=null){last=s.Party.Serial;s.Tick(1);if(s.Party?.Asks.Count>0)s.Execute("rush do "+s.Party.Asks[0].Id);}sum+=last;}return sum;}Assert.Greater(Count(4),Count(1)*1.4f);}
 [Test] public void RushSurvivesSaving(){var s=Ready();s.Execute("rush go laundry");s.Tick(20);var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());Assert.AreEqual(s.Party.Asks.Count,t.Party.Asks.Count);}
 [Test] public void TomatoesComeInThreesAndFly(){var s=new Sim(2){Who="a"};s.Execute("win 50");Assert.True(s.Execute("buy pomodoro"));Assert.AreEqual(3,s.Held("pomodoro"));s.Execute("buy pomodoro");s.Execute("buy pomodoro");Assert.False(s.Execute("buy pomodoro"));Assert.True(s.Execute("toss pomodoro"));Assert.AreEqual(8,s.Held("pomodoro"));Assert.False(s.Execute("toss torta"));}
 [Test] public void TheMorningHandsOutPrizes(){
  var s=Ready(3,2);s.Who="a";for(int i=0;i<5;i++)s.Execute("gag hit");s.Who="b";for(int i=0;i<5;i++)s.Execute("gag got");s.Execute("gag slip");Assert.False(s.Execute("gag soldi"));
  s.Tick(3*60);s.Who="a";s.Execute("sleep");s.Who="b";s.Execute("sleep");Assert.True(s.Honors.Any(h=>h.who=="Amico0"&&h.title=="Braccio d'oro"));Assert.True(s.Honors.Any(h=>h.who=="Amico1"&&h.title=="Parafulmine"));Assert.LessOrEqual(s.Honors.Count,4);
  var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Honors.Count,t.Honors.Count);Assert.True(s.Purses.Values.All(p=>p.Today.Count==0));}
 [Test] public void ThereIsAlwaysANextGoal(){var s=new Sim(1){Who="a"};Assert.AreEqual("Lavanderia",s.Ahead.Value.name);foreach(var v in Venues.All)s.Owned.Add(v.Id);Assert.Null(s.Ahead);}
 [Test] public void TheFirstRushIsARehearsal(){
  var s=Ready();Assert.True(s.Execute("rush go laundry prova"));for(int k=0;k<4;k++){s.Tick(40);Assert.AreEqual(k,s.Party.Drill);Assert.AreEqual(1,s.Party.Asks.Count);Assert.AreEqual(k,s.Party.Asks[0].Kind);Assert.AreEqual(Rush.Length,s.Party.Left,.01f,"il tempo è fermo");var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());Assert.True(s.Execute("rush do "+s.Party.Asks[0].Id));}
  Assert.AreEqual(-1,s.Party.Drill);Assert.AreEqual(0,s.Party.Made);while(s.Party!=null)s.Tick(1);Assert.AreEqual(1,s.Done("rush"));}
 [Test] public void AnAbandonedRehearsalDoesNotCount(){var s=Ready();s.Execute("rush go laundry prova");s.Tick(310);Assert.Null(s.Party);Assert.AreEqual(0,s.Done("rush"));Assert.True(s.Execute("rush go laundry"));}
 [Test] public void TheGangVotesTheEnding(){
  var s=new Sim(3){Who="a"};s.Share(true);s.Enter("a","Nico");s.Enter("b","Lia");s.Enter("c","Pino");s.Roll(new[]{"a","b","c"});typeof(Sim).GetProperty("Story").SetValue(s,Tale.Missions.Length);
  bool As(string who,int n){s.Who=who;return s.Execute("end "+n);}Assert.True(As("b",1));Assert.AreEqual(0,s.Done("end"));Assert.True(As("b",2),"si può cambiare idea");Assert.True(As("a",1));Assert.AreEqual(0,s.Done("end"));Assert.True(As("c",2));Assert.AreEqual(2,s.Done("end"));Assert.False(As("a",1));
 }
}
