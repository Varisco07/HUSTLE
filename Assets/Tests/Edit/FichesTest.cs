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
 static void Fit(Sim s,bool colour=true){Assert.That(s.Execute("lab printer"));if(colour)Assert.That(s.Execute("lab colour"));Assert.That(s.Execute("lab depot"));Assert.That(s.Execute("lab place printer"));if(colour)Assert.That(s.Execute("lab place colour"));for(int i=0;i<2;i++){Assert.That(s.Execute("lab rackbuy"));Assert.That(s.Execute("lab place shelf"));}}
 static Venue G=>Venues.Find("garage");
 [Test] public void LaSalaRiapertaTornaPiena(){
  var s=Hall();while(s.Minute<15*60||s.Minute>20*60||s.Reopens(G)>0)s.Tick(30);Assert.That(s.Guests(G),Is.GreaterThan(0));
  Assert.That(s.Execute("open garage 0"));Assert.That(s.Guests(G),Is.EqualTo(0));Assert.That(s.BackOpen(G),Is.False);
  Assert.That(s.Execute("open garage 1"));Assert.That(s.BackOpen(G));Assert.That(s.Guests(G),Is.GreaterThan(0));
 }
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
  Assert.That(s.Execute("lab mix"));Assert.That(s.Execute("lab rack"),Is.False);s.Tick(Lab.Paint+1);Assert.That(s.Execute("lab rack"));Assert.That(s.Works.Stock,Is.EqualTo(Lab.Hopper));Assert.That(s.Execute("lab pack"));Assert.That(s.Carried,Is.EqualTo(500));Assert.That(s.Bare,Is.EqualTo(1),"una valigetta se ne va");
 }
 [Test] public void WorkersComeWithTheGymAndKeepTablesFull(){
  var s=Hall();Fit(s);Assert.That(s.Execute("lab hire 0"),Is.False);for(int i=0;i<4;i++)s.Execute("win 30000");s.Execute("venue pizzeria");s.Execute("venue gym");Assert.That(s.Execute("lab hire 0"));Assert.That(s.Execute("lab hire 1"));Assert.That(s.Execute("lab hire 1"),Is.False);for(int i=2;i<5;i++)Assert.That(s.Execute("lab hire "+i));Assert.That(s.Execute("lab benchbuy"));Assert.That(s.Execute("lab place bench"));
  for(int i=0;i<96;i++){if(i%24==0){s.Execute("lab reel 8");s.Execute("lab cases 8");s.Execute("lab drop");}s.Tick(60);if(i>10)Assert.That(s.Chips(G,"blackjack0"),Is.GreaterThan(50));}Assert.That(s.Works.Stock,Is.LessThanOrEqualTo(s.Works.Slots*Lab.Batch));Assert.That(s.Done("made"),Is.GreaterThan(500));
 }
 [Test] public void TheChainWaitsForWireAndCases(){
  var s=Hall();Fit(s);for(int i=0;i<4;i++)s.Execute("win 30000");s.Execute("venue pizzeria");s.Execute("venue gym");for(int i=0;i<5;i++)Assert.That(s.Execute("lab hire "+i));var w=s.Works;
  s.Execute("lab reel 8");s.Tick(600);Assert.That(w.Stock+w.Raw+w.Mix+w.Done,Is.EqualTo(0),"il filo in tasca non lo prende nessuno");Assert.That(s.Reels,Is.EqualTo(8));
  Assert.That(s.Execute("lab drop"));Assert.That(s.Reels,Is.EqualTo(0));Assert.That(w.Spools,Is.EqualTo(8));Assert.That(w.Empties,Is.EqualTo(2));Assert.That(s.Execute("lab drop"),Is.False);
  for(int i=0;i<8;i++)s.Tick(60);Assert.That(w.Spools,Is.LessThan(8));Assert.That(w.Stock,Is.GreaterThan(0));Assert.That(w.Packs,Is.EqualTo(0),"senza banco non si imbusta");
  Assert.That(s.Execute("lab benchbuy"));Assert.That(s.Execute("lab benchbuy"),Is.False);Assert.That(s.Execute("lab place bench"));int had=w.Empties;s.Tick(30);Assert.That(had-w.Empties,Is.GreaterThan(0));
  for(int i=0;i<20;i++)s.Tick(60);Assert.That(w.Empties,Is.EqualTo(0));Assert.That(w.Taken,Is.LessThanOrEqualTo(w.Slots));Assert.That(s.Chats.Any(c=>c.Room==Sim.Floor1&&c.From=="Pino"),"chiede le valigette");
  string text=s.Save();var b=new Sim(1);Assert.That(b.Load(text));Assert.That(b.Save(),Is.EqualTo(text));
 }
 [Test] public void ManyCasesAtOnce(){
  var s=Hall();Fit(s);Assert.That(s.Execute("lab cases 6"));Assert.That(s.Execute("lab cases 9"),Is.False);s.Execute("lab drop");s.Works.Stock=2500;s.Works.Packs=7;
  Assert.That(s.Execute("lab grab"));Assert.That(s.Carried,Is.EqualTo(Sim.Case));Assert.That(s.Loaded,Is.EqualTo(6));Assert.That(s.Works.Packs,Is.EqualTo(1));Assert.That(s.Execute("lab pack"),Is.False,"sei bastano");
  Assert.That(s.Execute("lab store"));Assert.That(s.Carried,Is.EqualTo(0));Assert.That(s.Works.Packs,Is.EqualTo(7));
 }
 [Test] public void MachinesOnlyRunInTheWarehouse(){
  Assert.That(new Sim(1).Execute("lab depot"),Is.False,"prima dell'officina");
  var s=Hall();Assert.That(s.Execute("lab place printer"),Is.False);Assert.That(s.Execute("lab printer"));Assert.That(s.Execute("lab colour"));Assert.That(s.Execute("lab colour"),Is.False);Assert.That(s.Execute("lab reel 4"));
  Assert.That(s.Works.Crates,Is.EqualTo(1));Assert.That(s.Works.Jobs.Count,Is.EqualTo(0));Assert.That(s.Execute("lab load 0"),Is.False,"dal Principale non si monta niente");Assert.That(s.Execute("lab place printer"),Is.False,"serve il magazzino");
  string packed=s.Save();var b=new Sim(1);Assert.That(b.Load(packed));Assert.That(b.Save(),Is.EqualTo(packed));Assert.That(b.Works.Tint);
  int bank=s.Bank;Assert.That(s.Execute("lab depot"));Assert.That(s.Bank,Is.EqualTo(bank-Lab.Home1));Assert.That(s.Execute("lab depot"),Is.False);
  Assert.That(s.Execute("lab place printer"));Assert.That(s.Execute("lab place printer"),Is.False);Assert.That(s.Execute("lab place colour"));Assert.That(s.Execute("lab load 0"));
 }
 [Test] public void ThingsGoWhereYouPutThem(){
  var s=Hall();Assert.That(s.Execute("lab printer"));Assert.That(s.Execute("lab colour"));Assert.That(s.Execute("lab rackbuy"));Assert.That(s.Execute("lab rackbuy"));Assert.That(s.Held("stampante"),Is.EqualTo(1));Assert.That(s.Held("coloratrice"),Is.EqualTo(1));Assert.That(s.Held("scaffale"),Is.EqualTo(2));Assert.That(s.Belt,Does.Contain("stampante"));Assert.That(s.Execute("lab depot"));
  Assert.That(s.Execute("lab place printer 0 100 0"),Is.False,"davanti al portone");Assert.That(s.Execute("lab place printer 690 500 0"),Is.False,"nel muro");Assert.That(s.Execute("lab place printer 610 910 0"),Is.False,"sul bidone");
  Assert.That(s.Execute("lab place printer 100 500 90"));Assert.That(s.Held("stampante"),Is.EqualTo(0));Assert.That(s.Works.Bays[0].X,Is.EqualTo(1f));Assert.That(s.Execute("lab place shelf 120 520 0"),Is.False,"sopra la stampante");Assert.That(s.Execute("lab place shelf -300 600 180"));Assert.That(s.Execute("lab place colour 300 800 0"));
  string text=s.Save();var b=new Sim(1);Assert.That(b.Load(text));Assert.That(b.Save(),Is.EqualTo(text));Assert.That(b.Works.Shelves[0].Turn,Is.EqualTo(180));
  s.Execute("lab reel 1");Assert.That(s.Execute("lab load 0"));Assert.That(s.Execute("lab lift printer 0"),Is.False,"sta stampando");s.Tick(Lab.Print+1);s.Execute("lab take 0");Assert.That(s.Execute("lab mix"));s.Tick(Lab.Paint+1);Assert.That(s.Execute("lab lift colour"),Is.False,"è piena");Assert.That(s.Execute("lab rack"));
  Assert.That(s.Execute("lab lift shelf 0"),Is.False,"ha le fiches sopra");Assert.That(s.Execute("lab place shelf"));Assert.That(s.Execute("lab lift shelf 0"));Assert.That(s.Execute("lab lift printer 0"));Assert.That(s.Execute("lab place printer -400 400 0"));
 }
 [Test] public void WorkersWalkAroundEverything(){
  var s=Hall();Fit(s);s.Execute("dev");foreach(var (x,z) in new[]{(0,500),(200,700)})s.Execute("lab rackbuy");s.Execute("lab place shelf 0 500 0");var w=s.Works;
  foreach(var q in w.Bays.Select(b=>Lab.Before("printer",b)).Concat(w.Shelves.Select(b=>Lab.Before("shelf",b))).Append(Lab.Before("colour",w.Tone))){var way=w.Route((0,.8f),q);Assert.That(way.Count,Is.GreaterThan(0));var end=way[way.Count-1];Assert.That(System.Math.Abs(end.x-q.x)+System.Math.Abs(end.z-q.z),Is.LessThan(.6f));
   for(int i=1;i<way.Count;i++)for(float k=0;k<=1;k+=.05f){float x=way[i-1].x+(way[i].x-way[i-1].x)*k,z=way[i-1].z+(way[i].z-way[i-1].z)*k;foreach(var b in w.Bays){var h=b.Half("printer");Assert.That(System.Math.Abs(x-b.X)<h.x&&System.Math.Abs(z-b.Z)<h.z,Is.False);}foreach(var b in w.Shelves){var h=b.Half("shelf");Assert.That(System.Math.Abs(x-b.X)<h.x&&System.Math.Abs(z-b.Z)<h.z,Is.False);}}}
 }
 [Test] public void OldWorkshopsMoveToTheWarehouseForFree(){
  var old=Lab.Unpack("1,3,0,0,0,250,1,0|0,-1");Assert.That(old.Home);Assert.That(old.Colour);Assert.That(old.Jobs.Count,Is.EqualTo(2));Assert.That(old.Crates,Is.EqualTo(0));Assert.That(old.Shelves.Count,Is.EqualTo(2));Assert.That(Lab.Unpack(old.Pack()).Pack(),Is.EqualTo(old.Pack()));
  Assert.That(Lab.Unpack("0,0,0,0,0,0,0,0|").Home,Is.False);Assert.Throws<System.FormatException>(()=>Lab.Unpack("0,0,0,0,0,0,0,0,0,0,0|0"));Assert.Throws<System.FormatException>(()=>Lab.Unpack("0,0,0,0,0,0,0,0,1,6,0|0"));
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
