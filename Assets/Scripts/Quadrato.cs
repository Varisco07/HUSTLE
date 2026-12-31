using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>La palestra vera: sul ring c'è sempre qualcuno che si allena, si può salire a sfidarlo, e il sacco prende i pugni.</summary>
public partial class Town {
 const float Round1=44,Stop=35;const float Deck1=.61f;
 Layout.Item ring;readonly Puppet[] boxers=new Puppet[2];Puppet coach;int boutSeen=-1,beatSeen=-1;float boutClock,coachIn;Foe champ;bool bout;float boutAge;
 static readonly string[] yells={"Alza quella guardia!","Le gambe, le gambe!","Respira, che è gratis!","Così! Ancora!","Mia nonna picchiava meglio","Sinistro! L'altro sinistro!"};
 Vector3 InRing(float x,float z)=>new Vector3(ring.x,ring.y+Deck1,ring.z)+Quaternion.Euler(0,ring.r,0)*new Vector3(x,0,z);
 /// <summary>L'incontro dipende solo da giorno e ora: chi gioca insieme vede gli stessi due darsele.</summary>
 void Sparring(float dt){
  if(ring==null){ring=System.Array.Find(city.plan.items,i=>i.m=="BoxingRing");if(ring==null)return;}
  Bags(dt);bool near=(InRing(0,0)-player.transform.position).sqrMagnitude<42*42&&sim.ShopOpen("gym")&&!bout;
  if(!near){if(boutSeen>=0){boutSeen=-1;for(int i=0;i<2;i++)if(boxers[i])Destroy(boxers[i].gameObject);if(coach&&!bout)Destroy(coach.gameObject);}if(bout)Contest(dt);return;}
  float now=sim.Day%50*1440+sim.Minute;boutClock+=dt;if(Mathf.Abs(boutClock-now)>1.2f)boutClock=now;int n=Mathf.FloorToInt(boutClock/Round1);float u=boutClock-n*Round1;
  if(n!=boutSeen){boutSeen=n;beatSeen=-1;for(int i=0;i<2;i++){if(boxers[i])Destroy(boxers[i].gameObject);boxers[i]=Fighter(n*2+i,i);}}
  if(!coach){coach=new GameObject("Allenatore").AddComponent<Puppet>();coach.transform.SetParent(transform,false);var l=Look.Any(new System.Random(41),0);l.style=8;l.tool=0;l.size=1;coach.Build(l);var c=InRing(3.1f,-1.6f);c.y=ring.y;coach.transform.position=c;coach.pose=Motion.Pose.Cross;}
  var face=InRing(0,0)-coach.transform.position;face.y=0;coach.transform.rotation=Quaternion.LookRotation(face);if((coachIn-=dt)<0){coachIn=7+(float)dice.NextDouble()*8;if((coach.transform.position-player.transform.position).sqrMagnitude<120)crowd.Say(coach.transform,yells[dice.Next(yells.Length)]);}
  var r=new System.Random(n*71+3);int loser=r.Next(2);bool over=u>Stop;float turn=boutClock*.35f,gap=.62f+.1f*Mathf.Sin(boutClock*1.7f);
  for(int i=0;i<2;i++){
   var b=boxers[i];if(!b)continue;float s=i==0?1:-1;var at=InRing(Mathf.Sin(turn)*gap*s+.5f*Mathf.Sin(boutClock*.21f),Mathf.Cos(turn)*gap*s+.4f*Mathf.Cos(boutClock*.17f));
   if(over&&i!=loser)at=InRing(-1.1f,.9f);if(!(over&&i==loser)){var d=at-b.transform.position;d.y=0;b.speed=d.magnitude/Mathf.Max(dt,.001f)>.25f?.8f:0;b.transform.position=Vector3.MoveTowards(b.transform.position,at,dt*1.5f);}
   var o=boxers[1-i];if(o&&!over){var look=o.transform.position-b.transform.position;look.y=0;if(look.sqrMagnitude>.01f)b.transform.rotation=Quaternion.Slerp(b.transform.rotation,Quaternion.LookRotation(look),1-Mathf.Exp(-9*dt));}
   b.pose=!over?Motion.Pose.Box:i==loser?Motion.Pose.Lie:Motion.Pose.Cheer;if(over){b.move.flinch=0;b.move.cover=false;if(i==loser)b.move.seat=-.02f;b.speed=0;}else b.move.flinch=Mathf.MoveTowards(b.move.flinch,0,dt*3);
  }
  if(over)return;int beat=Mathf.FloorToInt(u/.72f);if(beat==beatSeen)return;beatSeen=beat;var q=new System.Random(n*997+beat*13);if(q.Next(100)<24)return;int a=q.Next(2);boxers[a].move.Throw(q.Next(2),q.Next(3)==0?2:1,.14f);bool land=q.Next(100)<62;boxers[1-a].move.cover=!land;if(land){boxers[1-a].move.flinch=.9f;Sound.At("urto",boxers[a].transform.position,player.transform.position,.45f,16);}
 }
 Puppet Fighter(int seed,int corner){
  var p=new GameObject("Pugile").AddComponent<Puppet>();p.transform.SetParent(transform,false);var l=Look.Any(new System.Random(seed*131+17));l.style=10;l.tool=0;l.extra=0;l.neck=0;l.pants=seed%Look.Bottoms.Length;l.top=(seed*5+corner)%Look.Tops.Length;p.transform.position=InRing(corner==0?1.2f:-1.2f,0);p.Build(l);p.pose=Motion.Pose.Box;return p;
 }
 string RingText()=>bout||!sim.ShopOpen("gym")?null:health<40?"Ring  ·  rimettiti in sesto prima di salire":"Sali sul ring  ·  sfida un pugile";
 /// <summary>Si sale fra le corde: niente polizia, niente soldi persi, solo l'orgoglio.</summary>
 void Step(){
  if(bout||health<40||!sim.ShopOpen("gym"))return;var l=boxers[0]?boxers[0].look:Look.Any(dice);Sparring0();player.Teleport(InRing(1.4f,0)+Vector3.up*.05f,ring.r-90);champ=Challenge(l,InRing(-1.4f,0),null,"");champ.legs.enabled=false;champ.body.transform.position=InRing(-1.4f,0)+Vector3.up*.03f;champ.legs.enabled=true;champ.paid=true;champ.life+=30+Mathf.Min(60,sim.Done("u_spar")*6);champ.cool=2;bout=true;boutAge=0;fistsUp=4;
  Tell("Sinistro per colpire, destro per la guardia, Ctrl per schivare");Sound.Play("missione",.5f);
 }
 void Sparring0(){for(int i=0;i<2;i++){if(boxers[i])Destroy(boxers[i].gameObject);boxers[i]=null;}boutSeen=-1;}
 void Contest(float dt){
  boutAge+=dt;var o=player.transform.position-InRing(0,0);if(health<=14||player.Down){Finish1("Ti fermano prima che sia tardi. Bel match, però");health=Mathf.Max(health,30);return;}
  if(champ==null||!foes.Contains(champ)||champ.down>=0){if(champ!=null&&champ.down>=0){Send("use spar");Sound.Play("esulta",.7f);Finish1("Al tappeto! La palestra parla di te");}else Finish1("L'altro ha preferito la doccia");return;}
  if(Mathf.Abs(o.x)>3.4f||Mathf.Abs(o.z)>3.4f)Finish1("Sei sceso dal ring");
 }
 void Finish1(string s){Card(new Frame{kind=5,who="Ring",big=s});if(champ!=null&&foes.Contains(champ)&&champ.down<0)Release(champ);champ=null;bout=false;var p=InRing(0,-3.2f);p.y=ring.y+.1f;if((player.transform.position-InRing(0,0)).sqrMagnitude<9)player.Teleport(p,ring.r);}
 // ---------------------------------------------------------------- il sacco
 sealed class Bag {public Transform t;public Vector3 home;public Quaternion turn;public Vector2 lean,rate;}
 List<Bag> bags;int bagHits;float bagAge=9;
 void Bags(float dt){
  if(bags==null){bags=new List<Bag>();foreach(var t in city.bags)bags.Add(new Bag{t=t,home=t.position,turn=t.rotation});}
  bagAge+=dt;if(bagAge>4&&bagHits>0){if(bagHits>=5)Tell("Serie da "+bagHits+" colpi"+(bagHits>=20?": domani le senti tutte":""));bagHits=0;}
  foreach(var b in bags){if(b.lean.sqrMagnitude<1e-6f&&b.rate.sqrMagnitude<1e-6f)continue;b.rate+=(-b.lean*11-b.rate*.9f)*dt;b.lean+=b.rate*dt;var q=Quaternion.Euler(b.lean.y*Mathf.Rad2Deg,0,-b.lean.x*Mathf.Rad2Deg);var top=b.home+Vector3.up*3.62f*b.t.localScale.y;b.t.SetPositionAndRotation(top+q*(b.home-top),q*b.turn);}
 }
 /// <summary>Un pugno al sacco: dondola dal lato giusto, fa rumore di cuoio e conta la serie.</summary>
 bool Thump(Vector3 from,Vector3 view){
  if(bags==null)return false;foreach(var b in bags){var d=b.home-from;d.y=0;float m=d.magnitude;if(m>1.7f||m>.3f&&Vector3.Dot(view,d/m)<.7f)continue;float k=combo%3==2?1.5f:1;b.rate+=new Vector2(view.x,view.z)*1.05f*k;bagHits++;bagAge=0;Sound.Play("urto",.55f*k,.15f);life.Puff(from+view*(m-.25f)+Vector3.up*1.3f,3,.08f,.8f);player.Jolt(.25f*k);if(bagHits%10==0)Send("use punch");return true;}
  return false;
 }
 void BagHud(){if(bagHits>1&&bagAge<2.2f)Ui.Text(Ui.W/2-200,Ui.H*.3f,bagHits+" colpi",28,Ui.A(Ui.Ivory,Mathf.Clamp01((2.2f-bagAge)*2)),true,TextAnchor.MiddleCenter,400);}
}
}
