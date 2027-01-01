using System;
using Vector3=UnityEngine.Vector3;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using Hustle;
public class SimTest {
 /// <summary>In tasca quanto chiesto, e altrettanto sul conto comune.</summary>
 static Sim Rich(int cash=20000){var s=new Sim(5);s.Share(true);if(cash>0){s.Execute("win "+cash);s.Execute("bank in "+cash);s.Execute("win "+cash);}while(s.Notice()!=null){}return s;}
 [Test] public void StartsFromNothing(){
  var s=new Sim(1);Assert.AreEqual(0,s.Cash);Assert.False(s.Execute("bet 5"));Assert.False(s.Execute("venue laundry"));
  for(int i=0;i<5;i++)Assert.True(s.Execute("can"));Assert.AreEqual(10,s.Cash);
  Assert.That(new Round(new Ledger(s.Cash,300),s.Observe(Client.Distratto,3)).Bet,Is.InRange(2,10));
 }
 [Test] public void MoneyNeverNegative(){
  var s=new Sim(2);s.Execute("can");Assert.True(s.Execute("hand -50 0 0"));Assert.AreEqual(0,s.Cash);
  Assert.False(s.Execute("bet -5"));Assert.False(s.Execute("win -5"));Assert.False(s.Execute("pay -10"));Assert.False(s.Execute("boh"));Assert.False(s.Execute(""));Assert.AreEqual(0,s.Cash);
 }
 /// <summary>Compra locale e retro fino a quello indicato.</summary>
 static Sim Up(string last,int cash=900000){var s=Rich(cash);foreach(var v in Venues.All){Assert.True(s.Execute("venue "+v.Id),v.Id);if(v.Id==last)break;}return s;}
 static void Hire(Sim s,string role,string at){for(int d=0;d<9;d++){int i=s.Candidates.FindIndex(w=>w.Role==role&&w.Place==at);if(i>=0){Assert.True(s.Execute("hire "+i+" "+at));return;}s.Execute("sleep");s.Tick(1440);}Assert.Fail("nessun "+role);}
 static void Calm(Sim s){for(int i=0;i<4;i++)s.Execute("bribe");}
 [Test] public void LadderIsClimbedInOrder(){
  var s=Rich();int c=s.Bank;Assert.False(s.Execute("venue garage"));Assert.AreEqual(c,s.Bank);
  Assert.True(s.Execute("venue laundry"));Assert.False(s.Execute("venue laundry"));Assert.True(s.Back(Venues.All[0]),"il retro è compreso");Assert.AreEqual(1400,Venues.All[0].Price);Assert.AreEqual(c-1400,s.Bank);Assert.True(s.Execute("venue garage"));
  int price=0,seats=0;foreach(var v in Venues.All){Assert.Greater(v.Price,price);Assert.Greater(v.Seats,seats);price=v.Price;seats=v.Seats;foreach(var g in v.Room.Keys)Assert.True(Venues.Goods.ContainsKey(g));}
 }
 [Test] public void EachBackroomHasItsGames(){
  var s=Up("palace");Assert.False(s.Execute("fit laundry blackjack"));Assert.True(s.Execute("fit laundry slot"));Assert.True(s.Execute("fit garage blackjack"));Assert.False(s.Execute("fit garage roulette"));Assert.True(s.Execute("fit gym dice"));Assert.True(s.Execute("fit palace poker"));
  for(int i=1;i<Venues.Find("laundry").Room["slot"];i++)Assert.True(s.Execute("fit laundry slot"));Assert.False(s.Execute("fit laundry slot"),"sgabuzzino pieno");Assert.False(s.Execute("style laundry 5"));Assert.True(s.Execute("style palace 4"));
 }
 [Test] public void PoliceAskAndYouAnswer(){
  foreach(var how in new[]{"pay","close","hide"}){
   var s=Up("garage",30000);for(int i=0;i<4;i++)s.Execute("fit laundry slot");for(int i=0;i<4;i++)s.Execute("fit garage slot");
   for(int i=0;i<400&&s.Raid==null;i++){s.Execute("hand 1 1 1");s.Tick(30);if(s.Minute<400)s.Tick(300);}
   Assert.NotNull(s.Raid,how);var v=Venues.Find(s.Raid.Venue);int cash=s.Bank,bribe=s.Raid.Bribe;var copy=new Sim(1);Assert.True(copy.Load(s.Save()));Assert.AreEqual(bribe,copy.Raid.Bribe);
   Assert.True(s.Execute("raid "+how));Assert.Null(s.Raid);if(how=="pay"){Assert.AreEqual(cash-bribe,s.Bank);Assert.AreEqual(0,s.Reopens(v));}
   if(how=="close"){Assert.Greater(s.Reopens(v),s.Day);Assert.AreEqual(0,s.Guests(v));Calm(s);s.Tick(1440*(v.Days+1));Assert.AreEqual(0,s.Reopens(v));}
  }
 }
 [Test] public void UnansweredRaidClosesTheDoor(){
  var s=Up("laundry",5000);for(int i=0;i<4;i++)s.Execute("fit laundry slot");for(int i=0;i<400&&s.Raid==null;i++){s.Execute("hand 1 1 1");s.Tick(30);}Assert.NotNull(s.Raid);s.Tick(100);Assert.Null(s.Raid);Assert.Greater(s.Reopens(Venues.All[0]),0);
 }
 [Test] public void DrunksNeedSomeone(){
  var s=Up("laundry",9000);for(int i=0;i<4;i++)s.Execute("fit laundry slot");int seen=0;
  for(int i=0;i<900;i++){Calm(s);s.Execute("win 400");s.Tick(20);if(s.Brawl!=""){seen++;Assert.False(s.Execute("bounce club"));Assert.True(s.Execute("bounce laundry"));}if(s.Raid!=null)s.Execute("raid pay");}
  Assert.Greater(seen,2);Hire(s,"Bodyguard","laundry");Calm(s);for(int i=0;i<200;i++){s.Execute("win 400");s.Tick(20);Calm(s);Assert.AreEqual("",s.Brawl);if(s.Raid!=null)s.Execute("raid pay");}
 }
 [Test] public void VanMovesTheMachines(){
  var s=Up("pizzeria");Assert.False(s.Execute("order slot"));s.Execute("buy Van");Assert.True(s.Execute("order slot"));Assert.True(s.Execute("order baccarat"));Assert.AreEqual(2,s.Crates("depot"));Assert.True(s.Execute("load depot slot"));Assert.True(s.Execute("load depot baccarat"));Assert.False(s.Execute("load depot slot"));
  Assert.True(s.Execute("unload pizzeria"));Assert.True(s.Execute("unload pizzeria"));Assert.False(s.Execute("unload pizzeria"));Assert.AreEqual(1,s.Number(Venues.Find("pizzeria"),"slot"));Assert.AreEqual(1,s.Number(Venues.Find("pizzeria"),"baccarat"));
  Assert.True(s.Execute("pack pizzeria slot"));Assert.True(s.Execute("load pizzeria slot"));Assert.True(s.Execute("unload laundry"));Assert.AreEqual(1,s.Number(Venues.Find("laundry"),"slot"));
  for(int i=0;i<8;i++)s.Execute("order palm");for(int i=0;i<8;i++)s.Execute("load depot palm");Assert.AreEqual(Sim.VanRoom,s.Crates("van"));var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());
 }
 [Test] public void TablesNeedCroupier(){
  var s=Up("garage");var v=Venues.Find("garage");float idle=s.Rate(v);Assert.True(s.Execute("fit garage blackjack"));Assert.AreEqual(idle,s.Rate(v),.01f);Assert.AreEqual(0,s.Guests(v));
  Hire(s,"Croupier","garage");s.Execute("raid pay");while(!s.BackOpen(v))s.Tick(30);Assert.Greater(s.Rate(v),idle+8);Assert.Greater(s.Guests(v),0);float alone=s.Rate(v);Hire(s,"Manager","garage");while(!s.BackOpen(v)||s.Night)s.Tick(30);Assert.Greater(s.Rate(v),alone);
  int before=s.Cash;Assert.True(s.Execute("deal 40 0"));Assert.AreEqual(before+40,s.Cash);
 }
 [Test] public void FrontEarnsAndBackCanStayShut(){
  var s=Rich(5000);s.Execute("venue laundry");var v=Venues.All[0];s.Tick(60);Assert.That(s.Till(v,"front"),Is.InRange(v.Front-2,v.Front+1));for(int i=0;i<50;i++){s.Tick(60);s.Execute("can 1");}while(!s.FrontOpen(v))s.Tick(30);Assert.AreEqual(v.Front*12,s.Till(v,"front"),"la cassa piena si ferma");s.Execute("fit laundry slot");Assert.True(s.BackOpen(v));s.Execute("open laundry 0");Assert.False(s.BackOpen(v));s.Execute("open laundry 1");Assert.True(s.BackOpen(v));
 }
 [Test] public void ApplicantsChangeEverySixHoursAndThePocketCanPay(){
  var s=Up("laundry",5000);string List()=>string.Join("|",s.Candidates.Select(w=>w.Pack()));s.Tick(6*60-s.Minute%360+1);string now=List();s.Tick(60);Assert.AreEqual(now,List());int next=s.FreshAt;s.Tick(300);Assert.AreNotEqual(now,List());Assert.AreEqual(next,(int)(s.Minute/60));
  Assert.False(s.Execute("hire 0 laundry Nessuno"),"chi se n'è andato non si assume al buio");
  s.Share(true);s.Execute("bank out 9999999");Assert.AreEqual(0,s.Bank);int cash=s.Cash,pay=s.Candidates[0].Wage;Assert.True(s.Execute("hire 0 laundry "+s.Candidates[0].Name));Assert.AreEqual(cash-pay,s.Cash);
 }
 [Test] public void StandingStillDoesNotPay(){
  int Earn(bool lazy){var s=Up("laundry",9000);for(int i=0;i<4;i++)s.Execute("fit laundry slot");Hire(s,"Manager","laundry");int b=s.Bank+s.Cash,w=s.Staff[0].Wage;for(int h=0;h<14;h++){if(!lazy)s.Execute("can 1");s.Tick(60);if(s.Raid!=null)s.Execute("raid close");}return s.Bank+s.Cash-b;}
  int busy=Earn(false),idle=Earn(true);Assert.Greater(busy,200);Assert.Less(idle,busy*.62f,"fermo "+idle+" attivo "+busy);
  var t=Up("laundry",9000);t.Tick(500);Assert.Less(t.Bustle,.5f);var u=new Sim(1);Assert.True(u.Load(t.Save()));Assert.AreEqual(t.Bustle,u.Bustle,.01f);Assert.True(t.Execute("can 1"));Assert.AreEqual(1f,t.Bustle);
 }
 [Test] public void UnpaidStaffStopsButStays(){
  var s=Up("laundry",3500);Hire(s,"Manager","laundry");void Broke(){s.Execute("till laundry");s.Execute("bank out 9999999");s.Execute("open laundry 0");}void Dawn(){Broke();s.Tick(1440-s.Minute-1);Broke();s.Tick(2);}var v=Venues.All[0];
  Dawn();var w=s.Staff[0];Assert.AreEqual(w.Wage,w.Owed);Assert.False(w.Idle);Assert.AreEqual(1,s.Hired(v,"Manager"),"un giorno di avviso");Assert.AreEqual((int)Math.Ceiling(w.Wage*1.1),w.Settle);
  Dawn();Assert.AreEqual(1,s.Staff.Count,"non se ne va");Assert.True(w.Idle);Assert.AreEqual(0,s.Hired(v,"Manager"));int due=w.Settle;Dawn();Assert.AreEqual(due,w.Settle,"fermo non matura altro");
  var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.True(t.Staff[0].Idle);int mine=t.Cash;Assert.True(t.Execute("settle 0"),"conto vuoto: paga la tasca");Assert.AreEqual(mine-due,t.Cash);s.Execute("win 5000");s.Execute("bank in 5000");int b=s.Bank;Assert.True(s.Execute("settle 0"));Assert.AreEqual(b-due,s.Bank);Assert.AreEqual(1,s.Hired(v,"Manager"));
  // chi paga il giorno dopo versa la giornata nuova più l'arretrato maggiorato
  Dawn();int owed=w.Settle;s.Execute("bank in 9999999");b=s.Bank;s.Execute("open laundry 0");s.Tick(1440);Assert.That(s.Bank,Is.InRange(b-owed-w.Wage,b-owed-w.Wage+v.Front*15));Assert.AreEqual(0,w.Owed);
 }
 [Test] public void SleepSkipsToMorning(){
  var s=new Sim(3);Assert.False(s.Execute("sleep"));s.Tick(12*60);Assert.True(s.Night);Assert.True(s.Execute("sleep"));Assert.AreEqual(2,s.Day);Assert.AreEqual(7*60,s.Minute,1);
 }
 [Test] public void CrowdsRaiseSuspicion(){
  var s=Up("club");for(int i=0;i<6;i++)s.Execute("fit club slot");s.Execute("fit club wheel");s.Tick(600);Calm(s);float h=s.Heat;s.Tick(120);Assert.Greater(s.Heat,h);s.Execute("open club 0");if(s.Brawl!="")s.Execute("bounce "+s.Brawl);h=s.Heat;s.Tick(120);Assert.Less(s.Heat,h);
 }
 [Test] public void RobberyAndFence(){
  var s=new Sim(4);Assert.False(s.Execute("rob jewel"));Assert.True(s.Execute("rob market"));Assert.False(s.Execute("rob market"));Assert.False(s.Execute("rob cave"));int l=s.Loot;Assert.Greater(l,0);
  Assert.True(s.Execute("fence"));Assert.AreEqual((int)(l*.7f),s.Cash);Assert.False(s.Execute("fence"));
 }
 [Test] public void JewelIsLateGame(){
  var s=Rich(60000);while(!s.Night)s.Tick(10);Assert.False(s.CanRob("market"),"di notte serve il piede di porco");
  Assert.False(s.Execute("buy cutter"));Assert.True(s.Execute("buy crowbar"));Assert.False(s.Execute("buy crowbar"));
  Assert.False(s.CanRob("fashion"));Assert.True(s.Execute("rob market"));Assert.True(s.Execute("rob fashion"));Assert.False(s.CanRob("jewel"));
  s.Execute("venue laundry");Assert.False(s.CanRob("jewel"));Assert.True(s.Execute("buy cutter"));Assert.True(s.CanRob("jewel"));
  s.Execute("sleep");s.Tick(3*60);Assert.False(s.CanRob("jewel"),"di giorno no");
 }
 [Test] public void StoryRunsToTheEnd(){
  var s=Rich(900000);Assert.False(s.Execute("claim"));int guard=0;var seen=new HashSet<string>();
  while(s.Current!=null&&guard++<600){
   Assert.True(s.Current.Text.Length>40&&s.Current.Task.Length>5);seen.Add(s.Current.Title);
   foreach(var c in new[]{"can","hand 5 0 0","win 1","buy phone","find Tram","find Faro","find Domino","buy coffee","drink","buy Van","order slot","load depot slot","unload garage","deal 20 0","hand 9 0 1","bribe","bribe"})s.Execute(c);
   foreach(var o in s.Invites.ToList()){s.Execute("chat "+o.Id+" yes");if(o.Kind=="bicchieri"&&s.Execute("gig "+o.Id))for(int k=0;k<6;k++)s.Execute("hand 5 0 0 0 "+o.Id);}if(s.Current.Place=="@duello"&&s.Execute("duel open"))s.Execute("duel win");
   foreach(var v in Venues.All){s.Execute("venue "+v.Id);s.Execute("till "+v.Id);foreach(var g in v.Room.Keys)s.Execute("fit "+v.Id+" "+g);}
   int shop=s.Candidates.FindIndex(w=>w.Role=="Commesso");if(shop>=0&&s.Has("garage")&&s.Hired(Venues.Find("garage"),"Commesso")==0)s.Execute("hire "+shop+" garage");foreach(var v1 in s.Mine.ToList())s.Execute("crew "+v1.Id);if(s.Has("palace"))foreach(var d in Fate.Districts)s.Execute("turf "+d.Id);
   if(s.Cash<200000)s.Execute("win 900000");if(s.Bank<900000)s.Execute("bank in 400000");if(s.Raid!=null)s.Execute("raid pay");if(s.Brawl!="")s.Execute("bounce "+s.Brawl);
   s.Execute("claim");s.Tick(120);if(guard%7==0)s.Execute("sleep");
  }
  Assert.Null(s.Current,"ferma a: "+s.Current?.Title);Assert.AreEqual(Tale.Missions.Length,seen.Count);Assert.False(s.Execute("claim"));
  var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Story,t.Story);
 }
 [Test] public void AlwaysOutAndAboutAndTheOldCartIsRefunded(){
  // niente bancarella: gente e puntate crescono con le mani vinte
  var s=Rich(900);Assert.False(s.Execute("buy cart"));int few=s.Audience;Assert.AreEqual(Punters.Street,s.Cap);int low=0,high=0;for(int i=0;i<60;i++)low+=s.Observe(Client.Attento,i).stake;
  for(int i=0;i<60;i++)s.Execute("hand 5 0 0");Assert.AreEqual(Punters.Limit,s.Cap);Assert.Greater(s.Audience,few);for(int i=0;i<60;i++)high+=s.Observe(Client.Attento,i).stake;Assert.Greater(high,low);
  // un salvataggio della versione prima: una cassa sola, retri a parte, carretto già comprato
  var old=Rich(100);string had=System.Text.RegularExpressions.Regex.Replace(old.Save(),";purse=[^;]*",";cash=100;bag=coffee,2").Replace(";ed=17",";ed=16");int k=had.IndexOf(";own=")+5;had=had.Substring(0,k)+"cart|phone|skate"+had.Substring(k);var t=new Sim(1);Assert.True(t.Load(had),had.Substring(0,200));Assert.AreEqual(600,t.Cash);Assert.False(t.Has("cart"));Assert.True(t.HasPhone);Assert.AreEqual(2,t.Held("coffee"));var u=new Sim(1);Assert.True(u.Load(t.Save()));Assert.AreEqual(600,u.Cash);Assert.AreEqual(t.Save(),u.Save());
  Assert.AreEqual("Chi gira, trova",Tale.Missions[Tale.CartStep].Title);
 }
 [Test] public void PlacesAreFoundOnce(){var s=Rich(10);foreach(var f in Tale.Finds.Keys){int c=s.Cash;Assert.True(s.Execute("find "+f));Assert.AreEqual(c+5,s.Cash);Assert.False(s.Execute("find "+f));}Assert.False(s.Execute("find Luna"));Assert.AreEqual(13,s.Done("find"));}

 [Test] public void ThreeCupsStayCheap(){
  // cliente e curiosi stanno sotto lo stesso tetto: si vince ciò che c'è sul tavolo, né più né meno
  var r=new Random(8);foreach(bool known in new[]{false,true}){var s=Rich(5000);if(known)for(int q=0;q<60;q++)s.Execute("hand 1 0 0");Assert.AreEqual(known?30:15,s.Cap);for(int i=0;i<60;i++)s.Execute("hand 5 0 0");
   foreach(Client c in Enum.GetValues(typeof(Client)))for(int i=0;i<80;i++){int main=s.Observe(c,i).stake;Assert.That(main,Is.InRange(2,s.Cap));var p=new Punters(r);for(int k=0;k<12;k++)p.Join(s.Cap-main,8);Assert.LessOrEqual(main+p.Total,s.Cap);Assert.AreEqual(p.Total,p.Settle(0,1,false));Assert.AreEqual(-p.Total,p.Settle(1,1,false));}
   int cash=s.Cash;s.Execute("hand 325 0 0");Assert.AreEqual(cash+s.Cap,s.Cash);}
  Assert.False(Guard.Allow("hand 325 0 0"));
 }
 static Sim Burglar(){var s=Rich(3000);s.Execute("buy crowbar");while(s.ShopOpen("market")||!s.CanRob("market"))s.Tick(30);return s;}
 [Test] public void QuietHeistPaysAndLoudOneHurts(){
  var s=Burglar();Assert.False(s.Execute("grab 0 10"));Assert.False(s.Execute("flee 1"));Assert.False(s.Execute("breach cafe 5"));Assert.True(s.Execute("breach market 5"));Assert.AreEqual("market",s.Breach);Assert.False(s.Alarm);Assert.False(s.Execute("breach market 5"));
  Assert.True(s.Execute("grab 0 20"));Assert.False(s.Execute("grab 0 20"),"due volte la stessa cosa");Assert.False(s.Execute("grab 1 9999"));for(int i=1;i<12;i++)s.Execute("grab "+i+" 40");Assert.AreEqual(Sim.HaulMax("market"),s.Haul);
  var guest=new Sim(0);Assert.True(guest.Load(s.Save()));Assert.AreEqual("market",guest.Breach);Assert.AreEqual(s.Haul,guest.Haul);Assert.True(guest.Taken.Contains(0));
  int loot=s.Loot;Assert.True(s.Execute("flee 1"));Assert.Greater(s.Loot,loot);Assert.AreEqual(1,s.Done("rob"));Assert.AreEqual("",s.Breach);Assert.False(s.CanRob("market"));
  var b=Burglar();Assert.True(b.Execute("breach market 3"));Assert.False(b.Alarm,"tre su cinque: si entra, ma con le ronde");Assert.AreEqual(3,b.Finesse);Assert.True(b.Execute("alarm"));b.Execute("grab 0 20");int cash=b.Cash;float heat=b.Heat;Assert.True(b.Execute("flee 0"));Assert.Less(b.Cash,cash);Assert.Greater(b.Heat,heat);Assert.AreEqual(0,b.Loot);Assert.AreEqual(0,b.Done("rob"));
  var late=Burglar();late.Execute("breach market 5");late.Tick(400);Assert.AreEqual("",late.Breach,"dopo troppo tempo il colpo sfuma");
 }
 [Test] public void DebtComesDueAndCanBeCleared(){
  var s=Rich(100);Assert.AreEqual(0,s.Debt);Assert.False(s.Execute("debt pay"));Assert.True(s.Execute("debt open"));Assert.False(s.Execute("debt open"));Assert.AreEqual(Sim.Rates.Sum(),s.Debt);Assert.False(s.DebtDue);Assert.False(s.Execute("debt pay"));
  s.Tick(2*1440);Assert.True(s.DebtDue);int rate=s.Rate1,cash=s.Cash;Assert.True(s.Execute("debt pay"));Assert.AreEqual(cash-rate,s.Cash);Assert.False(s.DebtDue);
  s.Execute("win 900");s.Tick(3*1440);Assert.AreEqual(1,s.Missed);Assert.Greater(s.Rate1,Sim.Rates[1]);var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Debt,t.Debt);Assert.AreEqual(s.DueDay,t.DueDay);
  s.Execute("win 90000");for(int g=0;g<60&&s.Debt>0;g++){if(s.DebtDue)Assert.True(s.Execute("debt pay"));else s.Tick(1440);}Assert.AreEqual(0,s.Debt);Assert.AreEqual(1,s.Done("free"));
 }
 static string Ended(Sim s)=>s.Save().Replace(";story="+s.Story+";",";story="+Tale.Missions.Length+";");
 [Test] public void UncleLeavesATrailAndTheStoryForks(){
  var s=new Sim(2);Assert.IsFalse(s.Execute("ledger"));for(int i=0;i<Tale.Notes.Length;i++){Assert.IsTrue(s.Execute("note "+i));Assert.IsFalse(s.Execute("note "+i));}
  Assert.AreEqual(Tale.Notes.Length,s.Done("note"));Assert.IsFalse(s.Execute("end 1"),"la storia non è finita");Assert.IsTrue(s.Execute("ledger"));Assert.IsFalse(s.Execute("ledger"));
  var t=new Sim(3);Assert.IsTrue(t.Load(Ended(s)));Assert.AreEqual(1,t.Done("ledger"));Assert.IsTrue(t.Execute("end 3"));Assert.IsFalse(t.Execute("end 2"));Assert.AreEqual(3,t.Done("end"));
  var u=new Sim(4);u.Load(Ended(new Sim(4)));Assert.IsFalse(u.Execute("end 3"),"serve il registro");Assert.IsTrue(u.Execute("end 2"));Assert.Greater(u.Heart,0);}
 [Test] public void CheatedClientsFightOnce(){
  var s=Rich(200);Assert.False(s.Execute("fight start"),"nessuno beffato");Assert.False(s.Execute("fight win"));s.Execute("hand -5 1 0");float h=s.Heat;Assert.True(s.Execute("fight start"));Assert.Less(s.Heat,h);Assert.False(s.Execute("fight start"));
  int c=s.Cash;Assert.True(s.Execute("fight win"));Assert.That(s.Cash-c,Is.InRange(6,20));Assert.False(s.Execute("fight win"));s.Execute("hand -5 1 1");Assert.False(s.Execute("fight start"),"in borghese chiama i colleghi");h=s.Heat;Assert.True(s.Execute("fight bully"));Assert.Greater(s.Heat,h);
 }
 [Test] public void HealthNumbersMakeSense(){
  Assert.AreEqual(100,Vigor.Heal("kit"));foreach(var f in Sim.Food){Assert.Greater(Vigor.Heal(f),0,f);Assert.Less(Vigor.Heal(f),50,f);}for(int r=0;r<20;r++){Assert.Less(Vigor.Taken(r,true,false),Vigor.Taken(r,false,false));Assert.AreEqual(0,Vigor.Taken(r,false,true));}
  int hits=0,life=Vigor.Stamina(1);for(int i=0;life>0;i++,hits++)life-=Vigor.Punch(i,i);Assert.That(hits,Is.InRange(3,8));Assert.That(Vigor.Stamina(1.4f),Is.GreaterThan(Vigor.Stamina(.7f)));
 }
 [Test] public void StreetEncountersPayAndAreLimited(){var s=new Sim(6);Assert.IsFalse(s.Execute("street gift"),"nessuno vi conosce");int c=s.Cash;Assert.IsTrue(s.Execute("street thief"));Assert.Greater(s.Cash,c);Assert.AreEqual(1,s.Heart);for(int i=0;i<7;i++)Assert.IsTrue(s.Execute("street guide"));Assert.IsFalse(s.Execute("street guide"));Assert.IsFalse(s.Execute("street altro"));}
 [Test] public void EveryChoiceIsWritten(){var ids=new System.Collections.Generic.HashSet<string>();foreach(var d in Fate.Dilemmas){Assert.IsTrue(ids.Add(d.Id),d.Id);Assert.Less(d.Text.Length,230,d.Id);var s=new Sim(1);s.Execute("win 5000");Assert.IsNotEmpty(d.Left(s,new System.Random(1)));Assert.IsNotEmpty(d.Right(s,new System.Random(1)));}foreach(var k in Fate.Souls.Keys)Assert.IsTrue(ids.Contains(k),k);}
 [Test] public void PeopleAreMetOnce(){var s=new Sim(1);Assert.True(s.Execute("meet rosa"));Assert.False(s.Execute("meet rosa"));Assert.False(s.Execute("meet nessuno"));}
 [Test] public void LitterPaysWholeDollars(){var s=new Sim(1);Assert.True(s.Execute("can 1"));Assert.True(s.Execute("can 2"));Assert.False(s.Execute("can 50"));Assert.AreEqual(3,s.Cash);Assert.AreEqual(2,s.Done("can"));}
 [Test] public void TaxiPaysPocketMoney(){var s=new Sim(1);Assert.False(s.Execute("job 20"),"le consegne non ci sono più");Assert.False(s.Execute("taxi 400"));Assert.True(s.Execute("taxi 20"));Assert.AreEqual(20,s.Cash);}
 [Test] public void SideQuestsShowUpAndPayOnce(){
  var s=new Sim(3);Assert.False(s.HasPhone);var first=s.Extra();Assert.That(first.Count,Is.InRange(1,3));Assert.False(s.Execute("side "+first[0].index));for(int i=0;i<15;i++)s.Execute("can");int c=s.Cash;Assert.True(s.Execute("side 0"));Assert.AreEqual(c+s.Prize(Tale.Sides[0].Reward),s.Cash);Assert.False(s.Execute("side 0"));Assert.False(s.Execute("side 99"));
  Assert.True(s.Execute("buy phone"));Assert.True(s.HasPhone);Assert.AreEqual(3,s.Extra().Count);Assert.AreEqual(Tale.Sides.Length,Tale.Sides.Select(q=>q.Title).Distinct().Count());
 }
 [Test] public void StreaksAndCrowdsAreCounted(){var s=new Sim(3);Assert.False(s.Execute("talent mano"));Assert.False(s.Execute("dare 0"));Assert.False(s.Execute("tool dadi"),"la produzione non c'è più");for(int i=0;i<40;i++)s.Execute("hand 30 0 0 10");Assert.AreEqual(40,s.Streak);Assert.AreEqual(400,s.Done("side"));}
 /// <summary>Esegue come fa l'host: per conto di qualcuno, poi torna sé stesso.</summary>
 static bool By(Sim s,string who,string line){string me=s.Who;s.Who=who;bool ok=s.Execute(line);s.Who=me;return ok;}
 static Sim Two(){var s=new Sim(5){Who="anna"};s.Enter("anna","Anna");s.Enter("bea","Bea;|~");s.Roll(new[]{"anna","bea"});s.Share(true);return s;}
 [Test] public void PocketsArePersonalAndTheAccountIsShared(){
  var s=Two();Assert.AreEqual("Bea",s.Purses["bea"].Name);Assert.True(s.Execute("win 500"));Assert.True(By(s,"bea","win 80"));Assert.AreEqual(500,s.Cash);Assert.AreEqual(80,s.Purses["bea"].Cash);
  Assert.True(By(s,"bea","buy phone"));Assert.False(s.HasPhone);Assert.True(By(s,"bea","buy coffee"));Assert.AreEqual(0,s.Held("coffee"));Assert.False(By(s,"bea","pay 500"));Assert.AreEqual(500,s.Cash);
  Assert.False(s.Execute("venue laundry"),"si paga dal conto");Assert.True(s.Execute("bank in 450"));Assert.True(By(s,"bea","bank in 20"));Assert.AreEqual(470,s.Bank);Assert.AreEqual("Bea",s.Moves[0].who);Assert.False(s.Execute("bank in 0"));Assert.False(s.Execute("bank in -5"));Assert.AreEqual(50,s.Cash);
  Assert.True(By(s,"bea","bank out 9999"));Assert.AreEqual(0,s.Bank);Assert.False(s.Execute("bank out 1"));var t=new Sim(1){Who="bea"};Assert.True(t.Load(s.Save()));Assert.True(t.HasPhone);Assert.AreEqual(s.Purses["bea"].Cash,t.Cash);Assert.AreEqual(s.Save(),t.Save());
 }
 [Test] public void MissionsPayEveryoneButOnlyWhoIsThere(){
  var s=Two();for(int i=0;i<5;i++)By(s,i%2==0?"anna":"bea","can 1");int a=s.Cash,b=s.Purses["bea"].Cash;Assert.True(s.Execute("claim"));int each=s.Prize(Tale.Missions[0].Reward);Assert.LessOrEqual(each,Tale.Missions[0].Reward,"in due ognuno non di più");Assert.Greater(each*2,Tale.Missions[0].Reward,"ma insieme di più");Assert.AreEqual(a+each,s.Cash);Assert.AreEqual(b+each,s.Purses["bea"].Cash);
  s.Roll(new[]{"anna"});for(int i=0;i<3;i++)s.Execute("hand 1 0 0");b=s.Purses["bea"].Cash;Assert.True(s.Execute("claim"));Assert.AreEqual(b,s.Purses["bea"].Cash);
 }
 [Test] public void TheNightPassesOnlyWhenEveryoneSleeps(){
  var s=Two();s.Tick(3000);Assert.AreEqual(1,s.Day,"fermi a mezzanotte");Assert.True(s.Late);Assert.True(s.Execute("sleep"));Assert.AreEqual(1,s.Day);Assert.AreEqual(1,s.Abed.Count);Assert.True(s.Execute("rise"));Assert.AreEqual(0,s.Abed.Count);
  s.Execute("sleep");Assert.True(By(s,"bea","sleep"));Assert.AreEqual(2,s.Day);Assert.AreEqual(0,s.Abed.Count);Assert.That(s.Minute,Is.InRange(419,421));
  s.Tick(700);s.Execute("sleep");s.Roll(new[]{"anna"});Assert.AreEqual(3,s.Day,"chi se ne va non tiene sveglio nessuno");
  s.Roll(new string[0]);s.Tick(1440);Assert.AreEqual(4,s.Day,"da soli il tempo scorre");
 }
 [Test] public void SlotMoneyWaitsForSomeone(){
  var s=Up("laundry",9000);for(int i=0;i<4;i++)s.Execute("fit laundry slot");var v=Venues.All[0];s.Tick(120);Assert.Greater(s.Till(v,"slot0"),3);string told="",said;for(int i=0;i<60&&!s.Full(v,"slot0");i++){s.Tick(30);s.Execute("can 1");if(s.Raid!=null)s.Execute("raid pay");while((said=s.Notice())!=null)told+=said;}s.Tick(60);while((said=s.Notice())!=null)told+=said;Assert.True(told.Contains("piene"),told);Assert.AreEqual(160,s.Till(v,"slot0"));int one=s.Cash;Assert.True(s.Execute("till laundry slot0"));Assert.AreEqual(one+160,s.Cash);Assert.False(s.Execute("till laundry slot0"));Assert.Greater(s.Till(v,"slot1"),0,"una macchina alla volta");int till=s.Till(v);var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(till,t.Till(v));int c=s.Cash;Assert.True(s.Execute("till laundry"));Assert.AreEqual(c+till,s.Cash);Assert.AreEqual(0,s.Till(v));Assert.False(s.Execute("till laundry"));
  Hire(s,"Manager","laundry");s.Execute("till laundry");int b=s.Bank;while(!s.BackOpen(v))s.Tick(30);s.Execute("till laundry");s.Tick(120);Assert.AreEqual(0,s.Till(v),"ci pensa il manager");Assert.Greater(s.Bank,b-400);
 }
 [Test] public void AloneThereIsOneBalance(){
  var s=new Sim(4);s.Execute("win 3000");Assert.False(s.Shared);Assert.AreEqual(3000,s.Bank);Assert.False(s.Execute("bank in 10"));Assert.True(s.Execute("venue laundry"));Assert.AreEqual(1600,s.Cash);Assert.AreEqual(1600,s.Bank);var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.False(t.Shared);Assert.AreEqual(1600,t.Cash);
  var c=Rich(500);string saved=c.Save().Replace(";shr=1",";shr=0");Assert.True(t.Load(saved));Assert.AreEqual(1000,t.Cash,"i due saldi si uniscono");
 }
static Sim Known(int seed=6){var s=new Sim(seed);s.Execute("win 5000");s.Execute("buy phone");for(int i=0;i<80&&s.Chats.Count==0;i++)s.Execute("hand 1 0 0");Assert.Greater(s.Done("contact"),0,"chi si diverte lascia il numero");return s;}
 static Invite Ask(Sim s,string kind){for(int i=0;i<4000;i++){var o=s.Invites.FirstOrDefault(q=>q.Kind==kind&&q.State==0);if(o!=null)return o;s.Tick(20);if(s.Raid!=null)s.Execute("raid pay");if(s.Heat>.3f)s.Execute("bribe");if(s.Cash<4000)s.Execute("win 5000");}Assert.Fail(kind);return null;}
 [Test] public void PeopleInviteYouToPlay(){
  var s=Known();var o=Ask(s,"bicchieri");Assert.True(s.Execute("chat "+o.Id+" yes"));Assert.False(s.Execute("chat "+o.Id+" yes"));Assert.False(s.Execute("gig "+o.Id),"troppo presto");while(s.Now<o.From)s.Tick(5);Assert.True(s.Execute("gig "+o.Id));int trust=s.Trust(o.Who),c=s.Cash,n=o.N;Assert.That(o.Pay,Is.InRange(12,50));
  s.Execute("hand 999 0 0 0 "+o.Id);Assert.AreEqual(c+50,s.Cash,"mai più di cinquanta");var t=new Sim(1);Assert.True(t.Load(s.Save()),"si salva a metà serata");Assert.AreEqual(s.Save(),t.Save());for(int i=1;i<n;i++)s.Execute("hand "+o.Pay+" 0 0 0 "+o.Id);
  Assert.False(s.Invites.Contains(o));Assert.AreEqual(1,s.Done("gigs"));Assert.Greater(s.Trust(o.Who),trust);
  o=Ask(s,"bicchieri");s.Execute("chat "+o.Id+" yes");while(s.Now<o.From)s.Tick(5);s.Execute("gig "+o.Id);trust=s.Trust(o.Who);s.Execute("hand -"+o.Pay+" 1 0 0 "+o.Id);Assert.False(s.Invites.Contains(o),"scoperti, serata finita");Assert.Less(s.Trust(o.Who),trust);
 }
 [Test] public void MissedMeetingsCostTrust(){var s=Known();var o=Ask(s,"bicchieri");int t=s.Trust(o.Who),c=s.Cash;s.Execute("chat "+o.Id+" yes");while(s.Now<o.To+30)s.Tick(10);Assert.AreEqual(t-10,s.Trust(o.Who));Assert.False(s.Invites.Contains(o));}
 [Test] public void LoansComeBackOrBecomeAStory(){
  int back=0,late=0;for(int seed=1;seed<14;seed++){var s=Known(seed);var g=Ask(s,"bicchieri");s.Execute("chat "+g.Id+" yes");while(s.Now<g.From)s.Tick(5);s.Execute("gig "+g.Id);for(int i=0;i<6;i++)s.Execute("hand 5 0 0 0 "+g.Id);var o=Ask(s,"prestito");int c=s.Cash;Assert.True(s.Execute("chat "+o.Id+" yes"));Assert.AreEqual(c-o.Pay,s.Cash);while(s.Invites.Contains(o)&&o.State==3)s.Tick(20);if(o.State==4){late++;c=s.Cash;if(seed%2==0){Assert.True(s.Execute("collect "+o.Id));Assert.Greater(s.Cash,c);}else{int h=s.Heart;Assert.True(s.Execute("chat "+o.Id+" forgive"));Assert.Greater(s.Heart,h);}Assert.False(s.Execute("collect "+o.Id));}else{back++;Assert.AreEqual(1,s.Done("loanback"));}}
  Assert.Greater(back,1);Assert.Greater(late,1);
 }
 [Test] public void GroupsComeToYourTable(){
  var s=Up("garage");s.Execute("win 90000");s.Execute("buy phone");s.Execute("fit garage blackjack");for(int i=0;i<90&&s.Chats.Count==0;i++)s.Execute("hand 1 0 0");var o=Ask(s,"tavolo");s.Execute("chat "+o.Id+" yes");while(s.Now<o.From)s.Tick(5);if(s.Raid!=null)s.Execute("raid pay");int g=s.Done("hosted");for(int i=0;i<3;i++)s.Execute("deal 40 0 "+o.Id);Assert.AreEqual(g+1,s.Done("hosted"));
 }
 [Test] public void TheBaronPlaysAgainstYou(){
  var s=Known();Assert.True(s.Execute("baron 0 1"));Assert.False(s.Execute("baron 0 1"));Assert.False(s.Execute("foil strillone"));for(int i=0;i<9000&&s.Plot=="";i++){s.Tick(10);if(s.Raid!=null)s.Execute("raid pay");}Assert.AreEqual("strillone",s.Plot,"la prima è sempre in strada");var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual("strillone",t.Plot);int c=s.Cash;Assert.False(s.Execute("foil esca"));Assert.True(s.Execute("foil strillone"));Assert.Greater(s.Cash,c);Assert.AreEqual("",s.Plot);Assert.AreEqual(1,s.Defied);
  Assert.False(s.Execute("duel win"),"non è ancora il momento");Assert.False(s.Execute("duel open"));
 }
 [Test] public void FirstDaysNeverStall(){
  for(int seed=0;seed<8;seed++){var s=new Sim(seed);s.Execute("win 200");s.Execute("buy phone");s.Execute("baron 0 0");int last=0,quiet=0,worst=0;for(int i=0;i<60*16*2/10;i++){s.Tick(10);if(i%6==0)s.Execute("hand 1 0 0");if(s.Pending!=null)s.Execute("choose 0");if(s.Plot!="")s.Execute("foil "+s.Plot);if(s.Minute>22*60)s.Execute("sleep");int now=s.Done("fresh")+s.Done("contact")+s.Done("plots")+s.Done("choice")+s.Chats.Count;if(now!=last){last=now;quiet=0;}else worst=Math.Max(worst,++quiet);}Assert.LessOrEqual(worst,48,"seme "+seed);}
 }
 [Test] public void CroupierAlwaysDoesTheRightThing(){
  var r=new Random(4);long sum=0,stake=0;for(int k=0;k<4000;k++){var h=new HouseBlackjack(new Shoe(r),r,new[]{10,20,30});int guard=0;while(h.Turn<3&&guard++<60)h.Serve();while(h.Turn==3&&guard++<90)h.Bank();Assert.AreEqual(4,h.Turn);Assert.AreEqual(6,h.Tip);int b=Blackjack.Total(h.Own);Assert.True(b>=17||h.Hands.All(q=>Blackjack.Total(q)>21));sum+=h.Sum;stake+=60;}Assert.That(sum/(double)stake,Is.InRange(.01,.16),"il banco vince poco, ma vince");
  for(int k=0;k<300;k++){var h=new HouseBlackjack(new Shoe(r),r,new[]{10,20,30},true);Assert.True(h.Natural);Assert.AreEqual(4,h.Turn);Assert.AreEqual(60,h.Sum,"mazzo mescolato a dovere");foreach(var q in h.Hands)Assert.Less(Blackjack.Total(q),17);}
  for(int k=0;k<500;k++){var w=new HouseRoulette(r,new[]{40,60,80});for(int i=0;i<6;i++)w.Place(i%3);Assert.AreEqual(6,w.Bets.Count);foreach(var c in new[]{"rosso","nero","zero"}){int n=w.Steer(c);Assert.True(c=="zero"?n==0:n>0&&Games.Red(n)==(c=="rosso"));w.Number=n;Assert.GreaterOrEqual(w.Sum,w.Expect(c));}foreach(var b in w.Bets)Assert.Greater(b.Amount,0);Assert.AreEqual(w.Bets.Sum(b=>b.Amount),new[]{"rosso","nero","pari","dispari","d1","d2","d3"}.Concat(Enumerable.Range(1,36).Select(n=>"n"+n)).Sum(w.On));}
 }
 [Test] public void ShopsNeedAClerk(){var s=Up("garage");var v=Venues.Find("garage");while(!s.FrontOpen(v))s.Tick(30);Assert.True(s.Served(Venues.All[0]));Assert.False(s.Served(v));Assert.AreEqual(0,s.Front(v));Hire(s,"Commesso","garage");while(!s.FrontOpen(v))s.Tick(30);Assert.AreEqual(v.Front,s.Front(v));}
 [Test] public void MissedRateCostsAQuarterMore(){
  var s=Rich(500);s.Execute("debt open");s.Tick(2*1440);int due=s.Rate1,c=s.Cash;s.Tick(1440);Assert.AreEqual((int)(due*1.25f),s.Rate1);Assert.AreEqual(c,s.Cash,"nessuno mette le mani in tasca");for(int i=0;i<9;i++)s.Tick(1440);Assert.AreEqual(due*2,s.Rate1,"mai oltre il doppio");Assert.True(s.DebtDue);Assert.True(s.Execute("debt pay"));Assert.AreEqual(0,s.Missed);
 }
 [Test] public void CarsWearOutAndGetFixed(){
  var s=Rich(9000);Assert.False(s.Execute("dent CarCity 10"),"non è tua");Assert.True(s.Execute("buy CarCity"));Assert.False(s.Execute("fix CarCity"));for(int i=0;i<9;i++)Assert.True(s.Execute("dent CarCity 20"));Assert.AreEqual(100,s.Wear("CarCity"));Assert.False(s.Execute("dent CarCity 500"));int cost=s.FixCost("CarCity"),c=s.Cash;Assert.That(cost,Is.InRange(30,400));Assert.True(s.Execute("fix CarCity"));Assert.AreEqual(c-cost,s.Cash);Assert.AreEqual(0,s.Wear("CarCity"));
 }
 [Test] public void PongIsARealGame(){
  var p=new Pong();var r=new Random(3);int over=0,nets=0;
  for(int i=0;i<4000;i++){int side=i%2;p.Hold(side,(float)r.NextDouble()-.5f);p.Hit(side,(float)r.NextDouble()*2-1,(float)r.NextDouble());int g=0;while(p.Live&&!p.Playable(1-side,p.At.x)&&g++<900)p.Step(.01f);if(p.Live)over++;else nets++;}
  Assert.Greater(over,3900,"i colpi puliti passano: "+nets);p.Hold(0,0);p.Hit(0,0,.5f);for(int i=0;i<600&&p.Point<0;i++)p.Step(.01f);Assert.AreEqual(0,p.Point,"nessuno risponde: punto di chi ha tirato");
  p.V=Vector3.zero;p.Hold(0,0);p.Hit(0,0,.5f);p.V=new Vector3(3,1,.2f);for(int i=0;i<600&&p.Point<0;i++)p.Step(.01f);Assert.AreEqual(1,p.Point,"fuori");p.Reset();for(int i=0;i<7;i++)p.Count(1);Assert.AreEqual(1,p.Winner);
 }
 [Test] public void EveryDilemmaResolves(){
  foreach(var d in Fate.Dilemmas)for(int side=0;side<2;side++)for(int seed=0;seed<12;seed++){
   var s=new Sim(seed);s.Execute("win 9000");s.Execute("venue laundry");Assert.True(s.Load(s.Save().Replace(";trouble=",";trouble="+d.Id)));Assert.AreEqual(d.Id,s.Pending.Id);
   Assert.True(s.Execute("choose "+side));string said=null,n;while((n=s.Notice())!=null)said=n;Assert.True(said.Length>10);Assert.Null(s.Pending);Assert.False(s.Execute("choose 0"));Assert.GreaterOrEqual(s.Cash,0);Assert.That(s.Heat,Is.InRange(0,1));}
 }
 [Test] public void DilemmasAppear(){var s=Rich(3000);s.Execute("venue laundry");int n=0;for(int i=0;i<24*12;i++){s.Tick(60);if(s.Pending!=null){n++;s.Execute("choose 1");}}Assert.That(n,Is.InRange(5,22));}
 [Test] public void EmpirePaysAndIsContested(){
  var s=Rich(400000);Assert.False(s.Execute("turf porto"));s=Up("palace");s.Execute("win 400000");float a=s.Rate();Assert.True(s.Execute("turf porto"));Assert.Greater(s.Rate(),a+90);Assert.True(s.Execute("turf porto"));Assert.True(s.Execute("turf porto"));Assert.False(s.Execute("turf porto"));
  int lost=0;for(int i=0;i<40;i++){s.Tick(1440);if(s.Lost>=0)lost++;}Assert.That(lost,Is.InRange(2,25));var t=new Sim(1);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());
 }
 [Test] public void TrophiesUnlockOnce(){var s=new Sim(2);Assert.Null(s.Unlock());s.Execute("can");Assert.AreEqual("Il primo dollaro",s.Unlock());Assert.Null(s.Unlock());Assert.AreEqual(Fate.Trophies.Length,Fate.Trophies.Select(q=>q.Name).Distinct().Count());}
 [Test] public void CoffeeAndHospital(){
  var s=Rich(100);s.Execute("hand 1 1 0");float h=s.Heat;Assert.False(s.Execute("drink"));Assert.True(s.Execute("buy coffee"));Assert.True(s.Execute("drink"));Assert.Less(s.Heat,h);Assert.AreEqual(0,s.Held("coffee"));
  int c=s.Cash;s.Execute("ko");Assert.AreEqual(Vigor.Bill(c),c-s.Cash);Assert.AreEqual(10,Vigor.Bill(40));Assert.AreEqual(4,Vigor.Bill(4));Assert.AreEqual(2500,Vigor.Bill(900000));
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
  var s=Rich(30000);foreach(var c in new[]{"venue laundry","fit laundry slot","fit laundry slot","hire 0 laundry","style laundry 1","buy coffee","rob market","open laundry 0","name LUCKY 7"})s.Execute(c);s.Tick(333);
  var t=new Sim(9);Assert.True(t.Load(s.Save()));Assert.AreEqual(s.Save(),t.Save());Assert.AreEqual(2,t.Number("slot"));Assert.AreEqual(1,t.Staff.Count);Assert.AreEqual("LUCKY 7",t.Sign);Assert.AreEqual("laundry",t.Staff[0].Place);
 }
 [TestCase("")] [TestCase("v2;cash=5")] [TestCase("v2;cash=-5;day=1;min=5;heat=0;loot=0;shift=0;raid=0;sum=0;inc=0")] [TestCase("rotto")]
 public void BadSaveIsRejected(string text){var s=Rich(77);string before=s.Save();Assert.False(s.Load(text));Assert.AreEqual(before,s.Save());}
 [Test] public void ProgressionIsReachable(){
  // un giorno di banchetti a risultati medi porta alla lavanderia senza regalarla
  var s=new Sim(11);var r=new Random(4);for(int i=0;i<10;i++)s.Execute("can");int hands=0;
  while(s.Cash<150&&hands<400){if(s.Cash<10)s.Execute("can");var o=s.Observe(s.Draw(r),r.Next());int b=Math.Min(o.stake,s.Cash);s.Execute("hand "+(r.NextDouble()<.62?b:-b)+" 0 0");hands++;s.Tick(1);}
  Assert.That(hands,Is.InRange(5,120));
 }
 [Test] public void EveryShopSellsSomethingThatWorks(){
  foreach(var shop in Shelves.Shops){Assert.GreaterOrEqual(shop.Value.Length,3,shop.Key);foreach(var id in shop.Value){var p=Shelves.Find(id);Assert.NotNull(p,id);var s=Rich(9000);s.Execute("hand 1 1 1");int c=s.Cash;Assert.True(s.Execute("buy "+id),id);Assert.That(c-s.Cash,Is.InRange(p.Price-200,p.Price),id);if(p.Once)Assert.False(s.Execute("buy "+id),id);Assert.False(new Sim(1).Execute("buy "+id),id);}}
  var g=Rich(500);float w=g.Window;g.Execute("buy gomme");Assert.AreEqual(w,g.Window,.0001f);Assert.True(g.Execute("eat gomme"));Assert.Greater(g.Window,w);for(int i=0;i<5;i++)g.Execute("hand 1 0 0");Assert.AreEqual(w,g.Window,.0001f);g.Execute("buy kit");c0=g.Cash;g.Execute("hurt");Assert.AreEqual(c0,g.Cash);
 }
 [Test] public void EveryRouletteCellPays(){
  int total=0;foreach(var c in new[]{"rosso","nero","pari","dispari","d1","d2","d3"}){int back=0;for(int n=0;n<37;n++)back+=Games.Roulette(c,n);Assert.AreEqual(36,back,c);total++;}
  for(int k=0;k<37;k++){int back=0;for(int n=0;n<37;n++)back+=Games.Roulette("n"+k,n);Assert.AreEqual(36,back);}Assert.AreEqual(7,total);
 }
 [Test] public void FairSweetsAreFoodYouCanEat(){
  foreach(var id in Shelves.Shops["fiera"]){if(Sim.Toss.ContainsKey(id))continue;Assert.True(Sim.Food.Contains(id),id);Assert.True(Sim.Slots.Contains(id),id);var s=Rich(50);Assert.True(s.Execute("buy "+id),id);Assert.True(s.Execute("eat "+id),id);Assert.AreEqual(0,s.Held(id),id);}
 }
 [Test] public void FoodStaysInTheBagUntilEaten(){
  foreach(var id in Sim.Food){var s=Rich(500);Assert.False(s.Execute("eat "+id),id);for(int i=0;i<5;i++)Assert.True(s.Execute("buy "+id),id);Assert.False(s.Execute("buy "+id),id);Assert.AreEqual(5,s.Held(id));Assert.True(s.Belt.Contains(id));Assert.True(s.Execute("eat "+id));Assert.AreEqual(4,s.Held(id));}
  Assert.False(Rich(50).Execute("eat crowbar"));
 }
 [Test] public void EveryObjectIsUsefulButNotForever(){
  foreach(var c in Uses.All.Values){var s=Rich(3000);s.Execute("hand 1 1 1");Assert.True(s.Execute("use "+c.Id),c.Id);if(c.Max>90||c.Id=="sit")continue;for(int i=1;i<c.Max;i++)Assert.True(s.Execute("use "+c.Id),c.Id+i);int cash=s.Cash;Assert.False(s.Execute("use "+c.Id),c.Id);Assert.AreEqual(cash,s.Cash,c.Id);var copy=new Sim(5);Assert.True(copy.Load(s.Save()));Assert.False(copy.Execute("use "+c.Id),c.Id);}
  foreach(var u in Uses.Model.Values)Assert.True(u[0]=='!'||Uses.All.ContainsKey(u),u);foreach(var u in Uses.Mount.Values)Assert.True(u[0]=='!'||Uses.All.ContainsKey(u),u);Assert.False(Rich(50).Execute("use nulla"));
 }
 static int c0;
 [Test] public void LooksArePricedAndSplit(){Assert.AreEqual(30,Shelves.Cuts.Concat(Shelves.Hats).Distinct().Count());foreach(var k in "shxfctpd")for(int i=0;i<3;i++)Assert.Greater(Shelves.Cost(k,i)+(k=='x'&&i==0?1:0),0);}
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
  Assert.True(Guard.Allow("fit laundry slot"));Assert.True(Guard.Allow("raid pay"));Assert.True(Guard.Allow("hand -20 0 0"));Assert.False(Guard.Allow("hand 999999 0 0"));Assert.False(Guard.Allow("cash 5"));Assert.False(Guard.Allow(new string('a',200)));Assert.False(Guard.Allow(null));
 }
 [Test] public void WireDeliversBothWays(){
  var l=new System.Net.Sockets.TcpListener(System.Net.IPAddress.Loopback,0);l.Start();
  var c=new System.Net.Sockets.TcpClient();c.Connect(System.Net.IPAddress.Loopback,((System.Net.IPEndPoint)l.LocalEndpoint).Port);
  using var a=new Wire(l.AcceptTcpClient());using var b=new Wire(c);l.Stop();
  var host=Rich(3000);b.Send("C;venue laundry");string got=null;for(int i=0;i<100&&(got=a.Take())==null;i++)System.Threading.Thread.Sleep(10);
  Assert.AreEqual("C;venue laundry",got);host.Execute(got.Substring(2));a.Send("S;"+host.Save());got=null;
  for(int i=0;i<100&&(got=b.Take())==null;i++)System.Threading.Thread.Sleep(10);
  var guest=new Sim(0);Assert.True(guest.Load(got.Substring(2)));Assert.AreEqual(3000,guest.Cash);Assert.AreEqual(1600,guest.Bank);Assert.True(guest.Has("laundry"));
  a.Dispose();for(int i=0;i<100&&!b.Closed;i++)System.Threading.Thread.Sleep(10);Assert.True(b.Closed);
 }
}
