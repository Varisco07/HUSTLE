using System.Linq;
using NUnit.Framework;
using Hustle;
public class SquadraTest {
 static Sim Rich(params string[] venues){var s=new Sim(6);s.Share(false);for(int i=0;i<30;i++)s.Execute("win 30000");foreach(var v in venues)s.Execute("venue "+v);return s;}
 [Test] public void EveryVenueHasItsOwnFullQueue(){
  var s=Rich("laundry","garage","pizzeria","gym");foreach(var v in s.Mine.ToList()){foreach(var g in v.Room)for(int i=0;i<g.Value;i++)Assert.True(s.Execute("fit "+v.Id+" "+g.Key),v.Id+" "+g.Key);}
  foreach(var v in s.Mine)foreach(var r in Sim.Roles)Assert.AreEqual(s.Posts(v,r),s.Queue(v).Count(w=>w.Role==r),v.Id+" "+r);
  var gym=Venues.Find("gym");Assert.AreEqual(s.Tables(gym)-1,s.Posts(gym,"Croupier"));Assert.AreEqual(1,s.Posts(gym,"Barista"));Assert.AreEqual(s.Candidates.Count,s.Candidates.Select(w=>w.Name).Distinct().Count(),"nomi tutti diversi");
  foreach(var v in s.Mine.ToList())Assert.True(s.Execute("crew "+v.Id));Assert.AreEqual(0,s.Candidates.Count);foreach(var v in s.Mine)foreach(var r in Sim.Roles)Assert.AreEqual(s.Posts(v,r),s.Hired(v,r));
  foreach(var v in s.Mine.Where(v=>s.Tables(v)>1)){var free=s.Desks(v).Where(d=>d.dealer==null).ToList();Assert.AreEqual(1,free.Count);Assert.That(free[0].good.Id,Is.EqualTo("blackjack").Or.EqualTo("roulette"));}
  var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());
 }
 [Test] public void WhoLeavesIsReplacedAndNobodyExceeds(){
  var s=Rich("laundry","garage");var v=Venues.Find("garage");int at=s.Candidates.FindIndex(w=>w.Place=="garage"&&w.Role=="Manager");Assert.False(s.Execute("hire "+at+" laundry"),"ognuno per il suo locale");Assert.True(s.Execute("hire "+at+" garage"));Assert.AreEqual(0,s.Queue(v).Count(w=>w.Role=="Manager"));
  Assert.True(s.Execute("fire 0"));Assert.AreEqual(1,s.Queue(v).Count(w=>w.Role=="Manager"));Assert.AreEqual(0,s.Posts(v,"Croupier"));Assert.True(s.Execute("fit garage blackjack"));Assert.AreEqual(1,s.Queue(v).Count(w=>w.Role=="Croupier"));Assert.True(s.Execute("fit garage blackjack"));Assert.AreEqual(1,s.Queue(v).Count(w=>w.Role=="Croupier"),"il secondo resta libero");
 }
 [Test] public void TheBarPaysWithABarista(){
  var s=Rich("laundry","garage","pizzeria");s.Execute("fit pizzeria bar");var v=Venues.Find("pizzeria");float Bar()=>s.Units(v).First(u=>u.unit=="bar0").rate;float alone=Bar();int at=s.Candidates.FindIndex(w=>w.Role=="Barista");Assert.True(s.Execute("hire "+at+" pizzeria"));Assert.Greater(Bar(),alone*2.5f);
 }
 [Test] public void NothingFallsOutOfTheBelt(){
  var s=Rich("laundry","garage");foreach(var id in new[]{"skate","crowbar","cutter","kit","coffee","panino","energy","gomme","camomilla","mela"})s.Execute("buy "+id);s.Execute("buy CarCity");s.Execute("lab used 100");var all=s.Pockets;Assert.Greater(all.Count,9);Assert.True(all.Contains("key"));
  var seen=new System.Collections.Generic.HashSet<string>();for(int p=0;p<4;p++){s.BeltPage=p;var b=s.Belt;Assert.LessOrEqual(b.Count,9);Assert.AreEqual(Sim.More,b[b.Count-1]);foreach(var id in b)seen.Add(id);}foreach(var id in all)Assert.True(seen.Contains(id),id);
  foreach(var id in all){int i=s.Reveal(id);Assert.AreEqual(id,s.Belt[i]);}
 }
}
