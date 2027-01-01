using System.Linq;
using NUnit.Framework;
namespace Hustle.Tests {
/// <summary>Fiches ai tavoli, laboratorio, livelli e operai del molo.</summary>
public class FichesTest {
 static Sim Hall(){
  var s=new Sim(4);s.Share(false);for(int i=0;i<9;i++)s.Execute("win 30000");s.Execute("venue laundry");s.Execute("venue garage");s.Execute("fit garage blackjack");
  for(int i=0;i<60&&s.Hired("Croupier")<1;i++){int k=s.Candidates.FindIndex(w=>w.Role=="Croupier"&&w.Place=="garage");if(k>=0)s.Execute("hire "+k+" garage");else s.Tick(360);}return s;
 }
 /// <summary>Compra dal Principale e sistema tutto al magazzino.</summary>
 static void Fit(Sim s,bool colour=true){Assert.That(s.Execute("lab printer"));if(colour)Assert.That(s.Execute("lab colour"));Assert.That(s.Execute("lab depot"));Assert.That(s.Execute("lab place printer"));if(colour)Assert.That(s.Execute("lab place colour"));}
 static Venue G=>Venues.Find("garage");
 [Test] public void ATableWarnsAtOneHundredAndStopsAtZero(){
  var s=Hall();Assert.That(s.Chips(G,"blackjack0"),Is.InRange(1,Sim.Starter));bool rate=false,dry=false;
  for(int h=0;h<400&&!dry;h++){if(s.BackOpen(G)&&s.Chips(G,"blackjack0")>0)rate|=s.Takings(G)>0;s.Tick(60);dry=s.Chips(G,"blackjack0")==0;}
  Assert.That(rate);Assert.That(dry);Assert.That(s.Chats.Count(c=>c.Room==Sim.Floor1),Is.EqualTo(2));while(!s.BackOpen(G))s.Tick(30);Assert.That(s.Takings(G),Is.EqualTo(0));
  Assert.That(s.Execute("lab used 500"));Assert.That(s.Execute("lab feed garage blackjack0"));Assert.That(s.Chips(G,"blackjack0"),Is.EqualTo(Sim.Tray));Assert.That(s.Takings(G),Is.GreaterThan(0));
 }
 [Test] public void PrintPaintScrapAndCarry(){
  var s=Hall();Assert.That(new Sim(1).Execute("lab printer"),Is.False);Assert.That(s.Execute("lab load 0"),Is.False);Fit(s);Assert.That(s.Execute("lab load 0"),Is.False);Assert.That(s.Execute("lab reel 8"));
  for(int i=0;i<Lab.Bins;i++){Assert.That(s.Execute("lab load 0"));Assert.That(s.Execute("lab take 0"),Is.False);s.Tick(Lab.Print+1);Assert.That(s.Execute("lab take 0"));}
  Assert.That(s.Execute("lab load 0"),Is.False,"bidone pieno");Assert.That(s.Execute("lab bin"));Assert.That(s.Execute("lab load 0"));Assert.That(s.Execute("lab dump"));Assert.That(s.Execute("lab dump"),Is.False);
  Assert.That(s.Execute("lab mix"));Assert.That(s.Execute("lab rack"),Is.False);s.Tick(Lab.Paint+1);Assert.That(s.Execute("lab rack"));Assert.That(s.Works.Stock,Is.EqualTo(Lab.Hopper));Assert.That(s.Execute("lab pack"));Assert.That(s.Carried,Is.EqualTo(500));
 }
 [Test] public void WorkersComeWithTheGymAndKeepTablesFull(){
  var s=Hall();Fit(s);Assert.That(s.Execute("lab hire 0"),Is.False);for(int i=0;i<4;i++)s.Execute("win 30000");s.Execute("venue pizzeria");s.Execute("venue gym");Assert.That(s.Execute("lab hire 0"));Assert.That(s.Execute("lab hire 1"));Assert.That(s.Execute("lab hire 1"),Is.False);
  for(int i=0;i<96;i++){s.Tick(60);if(i>10)Assert.That(s.Chips(G,"blackjack0"),Is.GreaterThan(50));}Assert.That(s.Works.Stock,Is.LessThanOrEqualTo(Lab.Shelf));
 }
 [Test] public void MachinesOnlyRunInTheWarehouse(){
  Assert.That(new Sim(1).Execute("lab depot"),Is.False,"prima dell'officina");
  var s=Hall();Assert.That(s.Execute("lab place printer"),Is.False);Assert.That(s.Execute("lab printer"));Assert.That(s.Execute("lab colour"));Assert.That(s.Execute("lab colour"),Is.False);Assert.That(s.Execute("lab reel 4"));
  Assert.That(s.Works.Crates,Is.EqualTo(1));Assert.That(s.Works.Jobs.Count,Is.EqualTo(0));Assert.That(s.Execute("lab load 0"),Is.False,"dal Principale non si monta niente");Assert.That(s.Execute("lab place printer"),Is.False,"serve il magazzino");
  string packed=s.Save();var b=new Sim(1);Assert.That(b.Load(packed));Assert.That(b.Save(),Is.EqualTo(packed));Assert.That(b.Works.Tint);
  int bank=s.Bank;Assert.That(s.Execute("lab depot"));Assert.That(s.Bank,Is.EqualTo(bank-Lab.Home1));Assert.That(s.Execute("lab depot"),Is.False);
  Assert.That(s.Execute("lab place printer"));Assert.That(s.Execute("lab place printer"),Is.False);Assert.That(s.Execute("lab place colour"));Assert.That(s.Execute("lab load 0"));
 }
 [Test] public void OldWorkshopsMoveToTheWarehouseForFree(){
  var old=Lab.Unpack("1,3,0,0,0,250,1,0|0,-1");Assert.That(old.Home);Assert.That(old.Colour);Assert.That(old.Jobs.Count,Is.EqualTo(2));Assert.That(old.Crates,Is.EqualTo(0));
  Assert.That(Lab.Unpack("0,0,0,0,0,0,0,0|").Home,Is.False);Assert.Throws<System.FormatException>(()=>Lab.Unpack("0,0,0,0,0,0,0,0,0,0,0|0"));Assert.Throws<System.FormatException>(()=>Lab.Unpack("0,0,0,0,0,0,0,0,1,4,0|0"));
 }
 [Test] public void DealingYourselfLosesChipsFirst(){
  var s=new Sim(4);s.Share(false);for(int i=0;i<9;i++)s.Execute("win 30000");s.Execute("venue laundry");s.Execute("venue garage");s.Execute("fit garage blackjack");Assert.That(s.Chips(G,"blackjack0"),Is.EqualTo(0));
  int cash=s.Cash;s.Execute("deal -50 0 0 garage.blackjack0");Assert.That(s.Cash,Is.EqualTo(cash-50));s.Execute("lab used 100");Assert.That(s.Execute("lab feed garage blackjack0"));cash=s.Cash;
  s.Execute("deal -60 0 0 garage.blackjack0");Assert.That(s.Cash,Is.EqualTo(cash));Assert.That(s.Chips(G,"blackjack0"),Is.EqualTo(40));s.Execute("deal -60 0 0 garage.blackjack0");Assert.That(s.Cash,Is.EqualTo(cash-20));s.Execute("deal 30 0 0 garage.blackjack0");Assert.That(s.Cash,Is.EqualTo(cash+10));
 }
 [Test] public void TheFirstHourStaysPoor(){int sum=0;for(int i=0;i<4;i++)sum+=Tale.Missions[i].Reward;Assert.That(sum,Is.LessThan(40));}
 [Test] public void SavesAndOldGames(){
  var s=Hall();Fit(s,false);s.Execute("lab reel 4");Assert.That(s.Execute("lab load 0"));s.Tick(20);string text=s.Save();var b=new Sim(1);Assert.That(b.Load(text));Assert.That(b.Save(),Is.EqualTo(text));
  string old=string.Join(";",text.Split(';').Where(p=>!p.StartsWith("lab=")&&!p.StartsWith("chips=")&&!p.StartsWith("told=")));var c=new Sim(1);Assert.That(c.Load(old));Assert.That(c.Chips(G,"blackjack0"),Is.EqualTo(Sim.Tray));
  Assert.That(new Sim(1).Load(text.Replace("chips=garage","chips=nulla")),Is.False);
 }
}
}
