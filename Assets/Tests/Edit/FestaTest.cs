using System;
using System.Linq;
using NUnit.Framework;
using Hustle;
public class FestaTest {
 static Sim Evening(int seed){var s=new Sim(seed);s.Execute("win 500");s.Tick(2*1440+(Sim.FestaFrom+5)-s.Minute);return s;}
 [Test] public void PartyComesEveryFourDaysFromTheThird(){Assert.False(Sim.FestaDay(1));Assert.False(Sim.FestaDay(2));Assert.True(Sim.FestaDay(3));Assert.False(Sim.FestaDay(4));Assert.True(Sim.FestaDay(7));var s=Evening(4);Assert.AreEqual(3,s.Day);Assert.True(s.Festa);}
 [Test] public void CardsHaveFiveNumbersPerRowInTheRightColumns(){
  for(int k=1;k<300;k++){var t=new Tombola{Seed=k,Stake=3};var c=t.Card("socio"+k%7);Assert.AreEqual(15,c.Cast<int>().Where(n=>n>0).Distinct().Count());
   for(int r=0;r<3;r++){int n=0;for(int q=0;q<9;q++)if(c[r,q]!=0){n++;Assert.True(c[r,q]>=(q==0?1:q*10)&&c[r,q]<=(q==8?90:q*10+9));}Assert.AreEqual(5,n);}
   Assert.AreEqual(90,t.Order.Distinct().Count());Assert.AreEqual(c.Cast<int>().Sum(),new Tombola{Seed=k}.Card("socio"+k%7).Cast<int>().Sum());}
 }
 [Test] public void EveryRoundHandsOutAllPrizesInOrder(){
  for(int k=0;k<40;k++){var s=Evening(k);Assert.True(s.Execute("tombola buy"));Assert.False(s.Execute("tombola buy"));Assert.False(s.Execute("tombola say"));int last=0;var g=s.Game;
   for(int i=0;i<230&&s.Game!=null;i++){s.Tick(1);if(s.Game==null)break;Assert.True(s.Game.Next>=last);last=s.Game.Next;}
   Assert.AreEqual(5,g.Next);Assert.True(g.Won.All(w=>w.StartsWith("@")));Assert.Null(s.Game);Assert.True(s.Festa,"la partita finisce prima della festa");}
 }
 [Test] public void AttentivePlayerWinsButOnlyWithTheRealNumbers(){
  int won=0,said=0;for(int k=0;k<60;k++){var s=Evening(k);int before=s.Cash;s.Execute("tombola buy");while(s.Game!=null){s.Tick(1);if(s.Game==null)break;bool real=s.Game.Next<5&&s.Game.Reached(s.Game.Card(s.Who),s.Game.Drawn(s.Now),s.Game.Next);Assert.AreEqual(real,s.Execute("tombola say"));if(real)said++;}won+=s.Cash-before;}
  Assert.True(said>45&&said<200,"premi "+said);Assert.True(won>0&&won<60*30,"saldo "+won);
 }
 [Test] public void RoundSurvivesSavingAndIsSharedByFriends(){
  var s=Evening(9);s.Share(true);string a=s.Enter("amico","Marta");s.Execute("win 50");string mine=s.Who;s.Execute("tombola buy");s.Who=a;s.Execute("win 50");Assert.True(s.Execute("tombola buy"));s.Who=mine;Assert.AreEqual(2,s.Game.Cards.Count);s.Tick(60);
  var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Game.Pack(),t.Game.Pack());Assert.True(t.Game.Order.SequenceEqual(s.Game.Order));
 }
 [Test] public void DancingCoolsTheCityOncePerParty(){var s=Evening(2);s.Execute("bump 40");float h=s.Heat;Assert.True(s.Execute("ballo"));Assert.True(s.Heat<=h);Assert.False(s.Execute("ballo"));Assert.False(new Sim(3).Execute("ballo"));}
}
