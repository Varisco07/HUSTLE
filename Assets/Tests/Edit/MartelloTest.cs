using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using Hustle;
/// <summary>Quattro giocatori che premono tutto a caso: le regole non devono mai rompersi, i soldi mai andare sotto zero, ogni salvataggio deve tornare identico.</summary>
public class MartelloTest {
 static readonly string[] shops=Shelves.Shops.Keys.Concat(new[]{"jewel","fashion","cars","pawn","nulla"}).ToArray();
 static string One(Random r,Sim s){
  string V()=>r.Next(12)==0?"nulla":Venues.All[r.Next(Venues.All.Length)].Id;string G()=>Venues.Goods.Keys.ElementAt(r.Next(Venues.Goods.Count));string P()=>Shelves.All[r.Next(Shelves.All.Length)].Id;string N(int a=-5,int b=400)=>r.Next(a,b).ToString();
  string Inv()=>s.Invites.Count>0?s.Invites[r.Next(s.Invites.Count)].Id.ToString():N();string U()=>Uses.All.Keys.ElementAt(r.Next(Uses.All.Count));
  switch(r.Next(50)){
   case 46:return "rush go "+V();case 47:case 48:return "rush do "+(s.Party!=null&&s.Party.Asks.Count>0?s.Party.Asks[0].Id:r.Next(9));case 49:return r.Next(2)==0?"gag "+new[]{"hit","got","slip","shout","boh"}[r.Next(5)]:"toss "+(r.Next(2)==0?"torta":"pomodoro");
   case 0:return "can "+r.Next(0,4);case 1:case 2:case 3:return "hand "+r.Next(-30,31)+" "+r.Next(2)+" "+r.Next(2)+" "+r.Next(0,40);case 4:return "win "+r.Next(-50,600);case 5:return "buy "+P();case 6:return "buy "+Phone1[r.Next(Phone1.Length)];case 7:return "venue "+V();
   case 8:return "fit "+V()+" "+G();case 9:return "hire "+r.Next(0,6)+" "+V()+" "+r.Next(0,3);case 10:return "fire "+r.Next(0,6);case 11:return "move "+r.Next(0,6)+" "+V();case 12:return "bank in "+N();case 13:return "bank out "+N();case 14:return "till "+V()+" "+(r.Next(2)==0?"front":G()+r.Next(4));
   case 15:return "pack "+V()+" "+G();case 16:return "load "+(r.Next(2)==0?"depot":V())+" "+G();case 17:return "unload "+V();case 18:return "set "+V()+" "+G();case 19:return "order "+G();case 20:return "open "+V()+" "+r.Next(2);case 21:return "raid "+new[]{"pay","hide","close","boh"}[r.Next(4)];
   case 22:return "chat "+Inv()+" "+new[]{"yes","no","more","boh"}[r.Next(4)];case 23:return "gig "+Inv();case 24:return "collect "+Inv();case 25:return "baron "+r.Next(0,4)+" "+r.Next(2);case 26:return "foil "+(r.Next(2)==0?"esca":"strillone");case 27:return "duel "+new[]{"open","win","lose"}[r.Next(3)];
   case 28:return "deal "+r.Next(-200,400)+" "+r.Next(2)+" "+Inv();case 29:return "use "+U();case 30:return "eat "+P();case 31:return "rob "+shops[r.Next(shops.Length)];case 32:return "breach "+shops[r.Next(shops.Length)]+" "+r.Next(0,7);case 33:return "grab "+r.Next(0,45)+" "+r.Next(0,200);case 34:return "flee "+r.Next(2);
   case 35:return "fence";case 36:return "turf "+Fate.Districts[r.Next(Fate.Districts.Length)].Id;case 37:return "style "+V()+" "+r.Next(0,8);case 38:return "debt "+(r.Next(2)==0?"pay":"open");case 39:return "sleep";case 40:return "tombola "+(r.Next(2)==0?"buy":"say");case 41:return "ballo";case 42:return "choose "+(r.Next(2)==0?"a":"b");case 43:return "ko";case 44:return "side "+r.Next(0,30);default:return "claim";}
 }
 static readonly string[] Phone1={"phone","skate","Scooter","Apetta","CarCity","Van","CarClassic","CarSpider","CarSport","CarLimo","crowbar","cutter","bed1","light1","safe1","compare"};
 static void Whole(Sim s,string last,int seed){
  Assert.True(s.Bank>=0,"banca sotto zero dopo "+last+" seme "+seed);foreach(var p in s.Purses.Values){Assert.True(p.Cash>=0,"tasca sotto zero dopo "+last+" seme "+seed);Assert.True(p.Bag.Values.All(n=>n>=0),"borsa sotto zero dopo "+last+" seme "+seed);}
  Assert.True(s.Heat>=0&&s.Heat<=1&&!float.IsNaN(s.Heat),"sospetto "+s.Heat+" dopo "+last);Assert.True(s.Minute>=0&&s.Minute<1440,"ora "+s.Minute);Assert.True(s.Crates("van")<=Sim.VanRoom,"furgone pieno oltre dopo "+last);
  foreach(var v in Venues.All)foreach(var r in v.Room)Assert.True(s.Number(v,r.Key)>=0&&s.Number(v,r.Key)<=r.Value,v.Id+" "+r.Key+" "+s.Number(v,r.Key)+" dopo "+last+" seme "+seed);
  foreach(var w in s.Staff)Assert.NotNull(Venues.Find(w.Place),"posto di lavoro "+w.Place+" dopo "+last);Assert.True(s.Story>=0&&s.Story<=Tale.Missions.Length);
 }
 public static void Run(int seed,int steps){
  var r=new Random(seed);var s=new Sim(seed);bool shared=seed%4!=0;s.Who="pid0";var keys=new List<string>{"pid0"};if(shared){s.Share(true);s.Enter("pid0","Nico");for(int i=1;i<2+seed%3;i++)keys.Add(s.Enter("pid"+i,"Amico"+i));s.Roll(keys);}if(seed%3==1){s.Execute("win 900000");s.Execute("bank in 700000");}if(seed%3==2){s.Execute("win 30000");s.Execute("bank in 25000");}
  if(seed%5==0){var late=new Sim(seed);Assert.True(late.Load(System.Text.RegularExpressions.Regex.Replace(s.Save(),";story=\\d+",";story="+(Tale.Missions.Length-1))));late.Who=s.Who;late.Execute("win 9000");s=late;}
  string last="";for(int i=0;i<steps;i++){
   s.Who=keys[r.Next(keys.Count)];last=One(r,s);try{if(s.Execute(last)){string q=last.Split(' ')[0];took.TryGetValue(q,out int n);took[q]=n+1;}if(r.Next(3)==0){float m=r.Next(1,r.Next(20)==0?400:25);last+=" poi "+m+" minuti";s.Tick(m);}if(shared&&r.Next(150)==0){s.Roll(keys.Take(r.Next(1,keys.Count+1)));}while(s.Notice(out _)!=null){}s.Unlock();}
   catch(Exception e){Assert.Fail("seme "+seed+" passo "+i+" comando «"+last+"»: "+e);}
   Whole(s,last,seed);
   if(i%40==0){string a=s.Save();longest=Math.Max(longest,a.Length);var t=new Sim(1);Assert.True(t.Load(a),"non si ricarica, seme "+seed+" passo "+i+" dopo «"+last+"»\n"+a);string b=t.Save();if(a!=b){var x=a.Split(';');var y=b.Split(';');for(int k=0;k<x.Length;k++)Assert.AreEqual(x[k],y[k],"seme "+seed+" passo "+i);}if(r.Next(4)==0){t.Who=s.Who;s=t;}}
  }
 }
 [Test] public void RandomGangNeverBreaksTheRules(){
  // MARTELLO=semi,passi da riga di comando per una prova lunga
  var e=(Environment.GetEnvironmentVariable("MARTELLO")??"36,1500,0").Split(',').Select(int.Parse).ToArray();for(int k=e[2];k<e[2]+e[0];k++)Run(k,e[1]);
  foreach(var q in new[]{"venue","fit","hire","load","unload","raid","chat","gig","tombola","breach","flee","duel","sleep","turf","rush","toss","gag"})Assert.True(took.TryGetValue(q,out int n)&&n>0,"mai riuscito: "+q);Assert.Less(longest,Wire.Limit-200,"lo stato non entra più in una riga di rete");if(e[0]>24)Console.WriteLine("salvataggio più lungo "+longest);if(e[0]>24)Console.WriteLine(string.Join(" ",took.OrderBy(q=>q.Value).Select(q=>q.Key+":"+q.Value)));}
 static int longest;static readonly Dictionary<string,int> took=new Dictionary<string,int>();
 /// <summary>Messaggi rovinati o scritti apposta per far danni: non devono mai lanciare errori né regalare soldi.</summary>
 [Test] public void GarbageFromTheNetworkIsHarmless(){
  var r=new Random(9);var s=new Sim(3){Who="a"};s.Share(true);s.Enter("a","Nico");s.Roll(new[]{"a"});var words=new[]{"hand","win","buy","venue","fit","hire","till","bank","chat","gig","deal","set","load","raid","grab","tombola","use","turf","name","style","debt","sleep","move","meet","find","note","bump","mend","fight","baron","duel","rob","breach","cone","ledger","street","taxi","fix","side","order","rush","toss","gag"};
  for(int i=0;i<30000;i++){string l=words[r.Next(words.Length)];for(int k=0;k<r.Next(5);k++)l+=" "+new[]{"","-1","999999999","-999999999","99999999999999","NaN","laundry","slot","null","è","||","~~",";;","in","out","pay","laundry.slot0","0.5","\t"}[r.Next(19)];if(!Guard.Allow(l))continue;try{s.Execute(l);if(i%50==0)s.Tick(5);}catch(Exception e){Assert.Fail("«"+l+"»: "+e);}Whole(s,l,0);}
  Assert.True(new Sim(1).Load(s.Save()));
  string good=s.Save();for(int i=0;i<4000;i++){var c=good.ToCharArray();for(int k=0;k<1+r.Next(4);k++)c[r.Next(c.Length)]=(char)r.Next(32,126);string bad=new string(c);if(r.Next(5)==0)bad=bad.Substring(0,r.Next(bad.Length));try{var t=new Sim(1);if(t.Load(bad)){t.Tick(30);t.Execute("hand 5");}}catch(Exception e){Assert.Fail("salvataggio rovinato: "+e);}}
 }
}
