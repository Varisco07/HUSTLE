using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Quello che la chat promette e la città mostra: gruppi che aspettano coi soldi in mano, debitori, il Barone e i suoi uomini.</summary>
public partial class Town {
 // ---------------------------------------------------------------- chi vi ha invitato si fa trovare
 sealed class Party {public readonly List<Puppet> all=new List<Puppet>();public Vector3 at;public float quip;}
 readonly Dictionary<int,Party> parties=new Dictionary<int,Party>();readonly List<(Puppet body,Vector3 to,float age)> bye=new List<(Puppet,Vector3,float)>();float partyIn;
 public static Look Portrait(Regular r){var l=Look.Any(new System.Random(r.Seed*131+9),r.Sex);l.tool=0;return l;}
 static Look Friend(Regular r,int i){if(i==0)return Portrait(r);var l=Look.Any(new System.Random(r.Seed*977+i*37));l.tool=0;return l;}
 public Vector3 SpotOf(string who){var s=People.Spots[People.Who(who).Place];return crowd.Corner(s.x,s.z);}
 bool Shows(Invite o)=>o.Kind=="bicchieri"&&(o.State==1||o.State==2)&&sim.Now>=o.From-12&&sim.Now<=o.To||o.State==4&&sim.Minute>9*60&&sim.Minute<21*60;
 void Evenings(float dt){
  if((partyIn-=dt)<0){partyIn=.35f;var me=player.transform.position;
   foreach(var o in sim.Invites)if(Shows(o)&&!parties.ContainsKey(o.Id)){var at=SpotOf(o.Who);if((at-me).sqrMagnitude>75*75)continue;var p=new Party{at=at};var r=People.Who(o.Who);int n=o.State==4?1:o.N;
     for(int i=0;i<n;i++){float a=i*Mathf.PI*2/n+.6f,rad=n==1?0:.62f+.08f*n;var q=City.Slide(at,at+new Vector3(Mathf.Cos(a)*rad,0,Mathf.Sin(a)*rad));q.y=City.Near(q);var b=Cast1(i==0?r.Name:"Amico di "+r.Name,Friend(r,i),q);b.transform.rotation=Quaternion.LookRotation(at-q+Vector3.forward*.01f);p.all.Add(b);}parties[o.Id]=p;}
   foreach(var id in parties.Keys.ToList()){var o=sim.Invites.Find(q=>q.Id==id);var p=parties[id];if(o!=null&&Shows(o)&&(p.at-me).sqrMagnitude<95*95)continue;if(street.Gig==id)continue;parties.Remove(id);foreach(var b in p.all){if(!b)continue;b.gameObject.SetActive(true);if((b.transform.position-me).sqrMagnitude<40*40)bye.Add((b,b.transform.position+(b.transform.position-me).normalized*14,0));else Destroy(b.gameObject);}}}
  foreach(var q in parties){var p=q.Value;bool play=street.Gig==q.Key&&player.seated;p.quip-=dt;
   for(int i=0;i<p.all.Count;i++){var b=p.all[i];if(!b)continue;bool turn=play&&i==street.GigTurn%p.all.Count;if(b.gameObject.activeSelf==turn)b.gameObject.SetActive(!turn);if(turn)continue;
    // durante la mano gli amici si stringono attorno al cartone e guardano
    var goal=play?street.Desk+Quaternion.Euler(0,(i%2==0?-1:1)*(34+i*13),0)*Vector3.forward*(1.75f+.12f*i):b.transform.position;var d=goal-b.transform.position;d.y=0;
    if(play&&d.sqrMagnitude>.03f){var n=City.Slide(b.transform.position,b.transform.position+d.normalized*Mathf.Min(d.magnitude,dt*1.7f));n.y=City.Near(n);b.speed=1.6f;b.pose=Motion.Pose.Stand;b.transform.position=n;Turn1(b,d,dt);continue;}
    b.speed=0;var eye=play?street.Desk:player.transform.position;var to=eye-b.transform.position;to.y=0;bool near1=to.sqrMagnitude<60;b.pose=play&&cheer>0?Motion.Pose.Cheer:i%3==1?Motion.Pose.Cross:Motion.Pose.Stand;if(play||near1)Turn1(b,to,dt);
    if(i==0&&near1&&!play&&p.quip<0){p.quip=9+(float)dice.NextDouble()*6;var o=sim.Invites.Find(z=>z.Id==q.Key);if(o!=null)crowd.Say(b.transform,o.State==4?"Ah. Sei tu. Che piacere.":sim.Now<o.From?"Siamo in anticipo, ma scalpitiamo":new[]{"Eccolo! Tira fuori i bicchieri","Chi comincia? Comincio io","Ce l'hai la pallina buona, vero?"}[dice.Next(3)]);}}}
  if(cheer>0)cheer-=dt;
  for(int i=bye.Count-1;i>=0;i--){var (b,to,age)=bye[i];age+=dt;if(!b){bye.RemoveAt(i);continue;}if(age>1.4f){b.pose=Motion.Pose.Stand;var p=b.transform.position;var n=City.Slide(p,Vector3.MoveTowards(p,to,dt*1.5f));n.y=City.Near(n);var d=n-p;b.speed=d.sqrMagnitude>1e-6f?1.5f:0;Turn1(b,d,dt);b.transform.position=n;}bye[i]=(b,to,age);if(age>9){Destroy(b.gameObject);bye.RemoveAt(i);}}
 }
 float cheer;public void Applaud()=>cheer=1.6f;
 static void Turn1(Puppet b,Vector3 d,float dt){d.y=0;if(d.sqrMagnitude>1e-5f)b.transform.rotation=Quaternion.Slerp(b.transform.rotation,Quaternion.LookRotation(d),1-Mathf.Exp(-7*dt));}
 /// <summary>Davanti al gruppo si comincia; davanti a un debitore si riscuote.</summary>
 void Company(Vector3 p,Transform eye){
  if(hot!=null||street.Gig>0)return;foreach(var q in parties){var o=sim.Invites.Find(z=>z.Id==q.Key);if(o==null)continue;var host1=q.Value.all.Count>0?q.Value.all[0]:null;if(!host1)continue;var d=q.Value.at-p;if(Mathf.Abs(d.y)>1.5f)continue;d.y=0;if(d.sqrMagnitude>10||d.sqrMagnitude>.4f&&Vector3.Dot(eye.forward,d.normalized)<.4f)continue;var r=People.Who(o.Who);near=null;
   if(o.State==4){hotText="Riscuoti da "+r.Name+"  ·  "+Ui.Money(o.Pay*12/10);hot=()=>{if(!Send("collect "+o.Id))return;Sound.Play("cassa",.8f);host1.pose=Motion.Pose.Stand;crowd.Say(host1.transform,"Va bene, va bene! Tieni. Non ci parliamo più.");};return;}
   if(sim.Now<o.From){hotText=r.Name+" e i suoi  ·  si comincia alle "+Sim.Hourly(o.From);hot=()=>crowd.Say(host1.transform,"Aspettiamo gli ultimi, un attimo");return;}
   hotText=(o.State==2?"Riprendi la serata":"Gioca con "+r.Name+" e i suoi")+"  ·  "+o.Left+(o.Left==1?" mano da ":" mani da ")+Ui.Money(o.Pay);hot=()=>{if(sim.Cash<2){Tell("Servono almeno $2 per tenere banco");return;}if(o.State==1&&!Send("gig "+o.Id))return;var looks=new List<Look>();for(int i=0;i<o.N;i++)looks.Add(Friend(r,i));if(!street.Pitch(o.Id,looks,r.Name,o.Pay,o.Left,q.Value.at))Tell("Qui non c'è posto per il cartone: spostati di qualche passo");};return;}
 }
 /// <summary>Il gruppo che ha prenotato e adesso aspetta le carte in questo locale.</summary>
 public Invite Booked=>hallNow!=null&&sim.TableAt==hallNow?sim.Invites.Find(o=>o.Kind=="tavolo"&&o.State==1&&sim.Now>=o.From):null;
 // ---------------------------------------------------------------- il Barone di persona
 sealed class Limo {public Traffic.Car car;public List<Vector3> lane=new List<Vector3>();public float at,wait;public int stage;public Puppet boss;public bool done;public Vector3 door;}
 Limo limo;float baronIn=6;static readonly (string says,string soft,string hard)[] scenes={
  ("Così lei è il nipote. Suo zio si metteva in quell'angolo, con quei bicchieri. Bravo, anche. Non abbastanza. Sa quanto mi deve la sua famiglia?","Lo so. Pagherò tutto.","Lo so. Poi verrò a riprendermi il resto."),
  ("Una lavanderia con le slot nel retro. Originale. Ne ho viste aprire dodici. Ne ho viste chiudere dodici.","C'è posto per tutti e due, in città.","La tredicesima porta fortuna."),
  ("Lei comincia a costarmi. Io ai costi do un nome, e i nomi li ricordo. Quando avrà finito di giocare, mi trova al Royal. Al solito tavolo.","Spero che non serva.","Mi tenga il posto.")};
 int Scene=>sim.Done("baron0")==0?sim.Done("won")>=2?0:-1:sim.Done("baron1")==0?sim.Has("laundry")&&sim.Done("fit")>0?1:-1:sim.Done("baron2")==0&&sim.Has("pizzeria")?2:-1;
 void Baron(float dt){
  if(limo==null){if(coop.Guest||SkipLobby||Capture.Enabled||!Street0||Scene<0||sim.Night&&Scene>0||driving||chance!=Chance.None||reel.Count>0||Sheltered(player.transform.position)||(baronIn-=dt)>0)return;baronIn=20;Arrive1();return;}
  var l=limo;var t=l.car.root;int stop=l.lane.Count/2;float gap=Mathf.Abs(l.at-stop),speed=Mathf.Lerp(1.4f,11,Mathf.Clamp01(gap/10));bool wait=!l.done&&l.at>=stop-.2f;
  if(wait){speed=0;l.wait+=dt;
   if(!l.boss){l.boss=Cast1(Tale.Baron,Look.Role("Barone",new System.Random(5)),l.door);l.boss.transform.rotation=Quaternion.LookRotation(player.transform.position-l.door+Vector3.up*.001f);Meet(Tale.Baron);crowd.Say(l.boss.transform,l.stage==0?"Nipote! Un minuto del suo tempo.":"Ancora lei. Che piacere.");Sound.At("clacson",l.door,player.transform.position,.25f,50);}
   l.boss.pose=Motion.Pose.Cross;Turn1(l.boss,player.transform.position-l.boss.transform.position,dt);
   if(sim.Done("baron"+l.stage)>0&&panel!="barone"||l.wait>70&&panel!="barone"){l.done=true;if(sim.Done("baron"+l.stage)==0)baronIn=90;Destroy(l.boss.gameObject);l.boss=null;Sound.At("urto",l.door,player.transform.position,.2f,30);}}
  l.at+=speed*dt;if(l.at>=l.lane.Count-2){Destroy(t.gameObject);limo=null;return;}
  int j=Mathf.Clamp((int)l.at,0,l.lane.Count-2);var p=Vector3.Lerp(l.lane[j],l.lane[j+1],l.at-j);p.y=City.Road(p.x,p.z);var way1=l.lane[Mathf.Min(l.lane.Count-1,j+2)]-l.lane[Mathf.Max(0,j-1)];way1.y=0;t.SetPositionAndRotation(p,Quaternion.LookRotation(way1));Traffic.Spin(l.car,speed*dt,0);
 }
 void Arrive1(){
  var me=player.transform.position;float best=1e9f;Vector3[] loop=null;int k=0;foreach(var l in city.plan.loops){var p=Flow.Even(System.Array.ConvertAll(l.p,q=>q.Pos));for(int i=0;i<p.Length;i++){float d=(p[i]-me).sqrMagnitude;if(d<best){best=d;loop=p;k=i;}}}
  if(loop==null||best>34*34||best<9)return;var o=new Limo{stage=Scene};for(int i=-46;i<=46;i++)o.lane.Add(loop[((k+i)%loop.Length+loop.Length)%loop.Length]);var dir=o.lane[47]-o.lane[45];dir.y=0;var side=Vector3.Cross(Vector3.up,dir.normalized);if(Vector3.Dot(side,me-o.lane[46])<0)side=-side;
  for(float r=1.7f;r<4.6f;r+=.3f){o.door=o.lane[46]+side*r;if(City.Walk(o.door.x,o.door.z))break;}o.door.y=City.Near(o.door);o.car=Traffic.Dress(city,"CarLimo",transform,"CarB");limo=o;
 }
 void Audience1(Vector3 p,Transform eye){
  if(hot!=null||limo==null||!limo.boss||sim.Done("baron"+limo.stage)>0)return;var d=limo.boss.transform.position-p;d.y=0;if(d.sqrMagnitude>10||Vector3.Dot(eye.forward,d.normalized)<.4f)return;near=null;hotText="Parla col Barone";hot=()=>Show("barone");
 }
 void BaronPage(){
  if(limo==null){Close();return;}var s=scenes[limo.stage];int stage1=limo.stage;const float w=760;float h=330;px=(Ui.W-w)/2;py=Ui.H-h-56;pw=w;Ui.Sheet(px,py,w,h);Screens.Avatar(px+30,py+30,116,Tale.Baron);Ui.Text(px+176,py+26,Tale.Baron,26,Ui.Ivory,true);Ui.Block(px+176,py+66,s.says,19,Ui.Ivory,w-212);
  void Say1(int i,string text){if(!Ui.Button(px+30,py+204+i*54,w-60,46,text,true,i==0?(Color?)null:Ui.Gold,18))return;Send("baron "+stage1+" "+i);if(limo.boss)crowd.Say(limo.boss.transform,i==0?"Educato. Mi piace. Per ora.":"Ah. Allora c'è speranza di divertirsi.");Close();}
  Say1(0,s.soft);Say1(1,s.hard);
 }
 // ---------------------------------------------------------------- i suoi uomini in strada
 Puppet thug;Foe brawler;string thugFor="";float thugIn;static readonly string[] shouts={"I bicchieri sono truccati! Tutti!","Io c'ero! La pallina sparisce!","Non giocate! Venite al Royal!"},lures={"Al Royal si beve gratis, signori!","Qui dentro? Solo polvere. Venga di là.","Per il Royal, da questa parte!"};
 Vector3 ThugAt(){if(sim.Plot=="esca"){var p=Spot(sim.PlotAt);var q=new Vector3(p.x,p.y,p.z)+Quaternion.Euler(0,p.r,0)*new Vector3(2.4f,0,-2.6f);q.y=City.Near(q);return q;}return crowd.Corner(-14,16);}
 void Thugs(float dt){
  bool on=(sim.Plot=="strillone"||sim.Plot=="esca")&&(ThugAt()-player.transform.position).sqrMagnitude<70*70;string key=sim.Plot+sim.PlotAt;
  if(brawler!=null){if(brawler.down>=0||brawler.flee){Send("foil "+sim.Plot);brawler=null;thugIn=6;}else if(!foes.Contains(brawler)){brawler=null;thugIn=4;}return;}
  if(thug&&(!on||key!=thugFor)){if(on||(thug.transform.position-player.transform.position).sqrMagnitude>40*40)Destroy(thug.gameObject);else bye.Add((thug,thug.transform.position+Vector3.right*12,1));thug=null;}
  if((thugIn-=dt)>0)return;if(on&&!thug){thugFor=key;thug=Cast1("Uomo del Barone",Look.Role("Bodyguard",new System.Random(sim.Day*7+3)),ThugAt());thugIn=1;return;}
  if(!thug)return;var d=player.transform.position-thug.transform.position;d.y=0;thug.pose=Time.time%9<5?Motion.Pose.Wave:Motion.Pose.Stand;Turn1(thug,d.sqrMagnitude<50?d:new Vector3(Mathf.Sin(Time.time*.4f),0,Mathf.Cos(Time.time*.4f)),dt);thugIn=5.5f;crowd.Say(thug.transform,(sim.Plot=="esca"?lures:shouts)[dice.Next(3)]);
 }
 int Payoff=>15+sim.Mine.Count()*45;
 void Bouncer(Vector3 p,Transform eye){if(hot!=null||!thug)return;var d=thug.transform.position-p;d.y=0;if(d.sqrMagnitude>8||Vector3.Dot(eye.forward,d.normalized)<.4f)return;near=null;hotText="Affronta l'uomo del Barone";hot=()=>Show("sgherro");}
 void ThugPage(){
  if(!thug){Close();return;}Window("Uomo del Barone",sim.Plot=="esca"?"Porta via i clienti davanti a "+Venues.Find(sim.PlotAt).Name:"Grida che i tuoi bicchieri sono truccati",620,290);
  if(Offer("Un lavoro migliore","Lo paghi tu, e cambia marciapiede",Payoff,false)&&Send("pay "+Payoff)){Send("foil "+sim.Plot);Sound.Play("cassa",.7f);if(thug)crowd.Say(thug.transform,"Il Barone paga meno. Buona serata!");Close();return;}
  if(Offer("Le maniere forti","Sinistro per colpire, destro per la guardia, Ctrl per schivare",0,false)){var at=thug.transform.position;var l=thug.look;Destroy(thug.gameObject);thug=null;Close();brawler=Challenge(l,at,null,"");crowd.Say(brawler.body.transform,"Il Barone mi paga anche per questo");}
 }
 // ---------------------------------------------------------------- barare in due
 float decoyIn;static readonly (string shout,string sound)[] decoys={("Un piccione! Enorme!","esulta"),("Al fuoco! Ah no, è il forno","delusione"),("Ma quella è tua moglie?","tocco"),("Ho perso una lente a contatto! Fermi tutti!","urto"),("Guarda là! Il Barone in bicicletta!","clacson")};
 /// <summary>Accanto a un amico che sta giocando: una sceneggiata, e chi ha davanti smette di guardare le mani.</summary>
 void Decoy(Vector3 p,float dt){
  decoyIn-=dt;if(hot!=null||!coop.Online)return;int id=coop.Busy(p,4.6f,out string friend);if(id<0)return;near=null;if(decoyIn>0){hotText="Fra poco puoi distrarre di nuovo";hot=()=>{};return;}
  hotText="Distrai chi gioca con "+friend;hot=()=>{decoyIn=16;int k=dice.Next(decoys.Length);coop.Decoy(id,k);Tell("«"+decoys[k].shout+"»");Sound.Play(decoys[k].sound,.6f);};
 }
 /// <summary>Un amico sta facendo la sceneggiata per me: qualche secondo di mani libere.</summary>
 public void Covered(string friend,Transform body,int k){k=Mathf.Clamp(k,0,decoys.Length-1);if(body)crowd.Say(body,decoys[k].shout);Sound.Play(decoys[k].sound,.5f);if(street.Dazzle(body?body.position:player.transform.position,3.4f)||game=="deal"||duello){covered=4.5f;Tell(friend+" li distrae: adesso!");}}
 float covered;
}
}
