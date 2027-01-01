using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Le mani, quelle vere: vita, pugni e clienti che si sono accorti del trucco.</summary>
public partial class Town {
 class Foe {public Puppet body;public CharacterController legs;public Crowd.Walker from;public float life,cool,wind=-1,daze,down=-1,age,drop;public bool flee,paid,law;public Vector3 shove;public int side;}
 readonly List<Foe> foes=new List<Foe>();readonly Dictionary<Puppet,float> dazed=new Dictionary<Puppet,float>();
 public float health=100;float healthAge=99,calmFor,ouch;string downText="",downTip="";
 readonly float[] fist={9,9};readonly int[] blow=new int[2];float raised;int combo,nextFist=1;float lastPunch=9,fistsUp=-1;bool guarding,landedHit;
 /// <summary>Quanto carica il colpo chi attacca: è il tempo per alzare la guardia.</summary>
 const float Charge=.33f,Wind=.05f;
 static readonly string[] insults={"La pallina era nella manica!","Mi hai preso per scemo?","Ridammi i soldi!","Adesso il trucco te lo faccio io!","Con me non funziona, baro!"},
  beaten={"Va bene, va bene… hai vinto tu","Mamma che destro","Non è finita! Cioè, sì, è finita","Tieniti i soldi, tieniti tutto"},boast={"Così impari!","E salutami lo zio!","La prossima volta gioca pulito"};
 /// <summary>Qualcuno vuole fare a pugni nei paraggi.</summary>
 bool Fighting{get{foreach(var f in foes)if(!f.flee&&f.down<0)return true;return false;}}
 public void LoadHealth(bool fresh){health=fresh?Vigor.Max:Mathf.Clamp(PlayerPrefs.GetFloat("vita",Vigor.Max),20,Vigor.Max);healthAge=99;}
 public void Cure(string id){int v=Vigor.Heal(id);if(v<=0||health>=Vigor.Max)return;health=Vigor.Clamp(health+v);healthAge=0;PlayerPrefs.SetFloat("vita",health);}
 /// <summary>Un amico vi ha centrato: dieci danni tondi, con la guardia tre.</summary>
 public void Punched(Vector3 dir){if(player.Down||nap>=0||floored>=0||driving||Lobbying)return;if(player.Low){Sound.Play("soffio",.5f);return;}if(player.seated)return;fistsUp=Mathf.Max(fistsUp,2);Wound(guarding?3:Vigor.Friend,dir*(guarding?.6f:1.5f),guarding);}
 /// <summary>Il cliente ha visto la mano: niente polizia, se la sbriga da solo.</summary>
 public void Offend(Look l,Vector3 at,Crowd.Walker from){
  if(from!=null)crowd.Lend(from);var f=Challenge(l,at,from,"");Send("fight start");crowd.Say(f.body.transform,insults[dice.Next(insults.Length)]);Tell("Vuole le mani: sinistro per colpire, destro per la guardia, Ctrl per schivare");Sound.Play("sconfitta",.5f);
 }
 Foe Challenge(Look l,Vector3 at,Crowd.Walker from,string livery){
  l.tool=0;var o=new GameObject("Avversario");o.transform.SetParent(transform,false);at.y=City.Near(at)+.03f;o.transform.position=at;o.layer=1;
  var f=new Foe{body=o.AddComponent<Puppet>(),from=from,cool=.7f+(float)dice.NextDouble()*.6f,law=livery!=""};f.body.Build(l,livery);f.life=Vigor.Stamina(Look.Heights[l.size]*Look.Widths[l.girth]);var d=player.transform.position-at;d.y=0;if(d.sqrMagnitude>.01f)o.transform.rotation=Quaternion.LookRotation(d);
  f.legs=o.AddComponent<CharacterController>();f.legs.radius=.24f;f.legs.height=1.7f;f.legs.center=Vector3.up*.88f;f.legs.stepOffset=.3f;f.legs.minMoveDistance=0;foes.Add(f);return f;
 }
 void Release(Foe f){foes.Remove(f);var p=f.body.transform.position;Destroy(f.body.gameObject);if(f.from!=null)crowd.Return(f.from,p);}
 public void ClearFoes(){for(int i=foes.Count-1;i>=0;i--)Release(foes[i]);}
 void Foes(float dt){
  healthAge+=dt;ouch=Mathf.MoveTowards(ouch,0,dt*2.2f);calmFor+=dt;
  // chi non prende botte da un po' si riprende da solo, ma soltanto fino a metà
  if(calmFor>14&&health<Vigor.Max*.5f)health=Mathf.Min(Vigor.Max*.5f,health+dt*.8f);
  if(dazed.Count>0)foreach(var c in cops)if(c&&dazed.TryGetValue(c,out float left)){left-=dt;if(left<=0)dazed.Remove(c);else dazed[c]=left;}
  var me=player.transform.position;bool reachable=!player.Down&&!driving&&nap<0;
  for(int i=foes.Count-1;i>=0;i--){
   var f=foes[i];f.age+=dt;var t=f.body.transform;var to=me-t.position;to.y=0;float far=to.magnitude;var dir=far>.01f?to/far:t.forward;var go=Vector3.zero;f.shove=Vector3.Lerp(f.shove,Vector3.zero,1-Mathf.Exp(-7*dt));f.daze=Mathf.MoveTowards(f.daze,0,dt);
   if(far>60||!f.law&&!bout&&Sheltered(me)&&far>2.5f){Release(f);continue;}
   if(f.down>=0){f.down+=dt;f.body.speed=0;if(f.down>3.4f){f.down=-1;f.flee=true;f.age=0;f.body.pose=Motion.Pose.Stand;crowd.Say(t,beaten[dice.Next(beaten.Length)]);}if(f.legs.enabled)f.legs.Move((f.shove+Vector3.down*4)*dt);continue;}
   if(f.flee){f.body.pose=Motion.Pose.Stand;f.body.move.flinch=0;if(f.age>.8f)go=-dir*3.3f;if(f.age>7||far>20){Release(f);continue;}}
   else{
    f.body.pose=Motion.Pose.Box;f.body.move.flinch=Mathf.Lerp(f.body.move.flinch,Mathf.Clamp01(f.daze*3),1-Mathf.Exp(-22*dt));
    if(far>26||f.age>6&&!reachable&&far>9){crowd.Say(t,"Scappa, scappa!");Release(f);continue;}
    if(f.daze<=0){
     if(f.wind>=0){ // carica, colpisce, ritira: il braccio che va indietro avverte
      f.wind+=dt;float w=f.wind;const float hit=Charge+Motion.Snap;
      if(w-dt<hit&&w>=hit&&reachable&&far<1.45f&&Vector3.Dot(t.forward,dir)>.6f){int v=Vigor.Taken(dice.Next(100),guarding,player.Low);if(v==0){Sound.Play("soffio",.5f);}else{Wound(v,dir*(guarding?.6f:1.6f),guarding);if(health<=0){crowd.Say(t,boast[dice.Next(boast.Length)]);}}}
      if(w>.8f){f.wind=-1;f.cool=(health<25?1.5f:.75f)+(float)dice.NextDouble()*.8f;}
     }else{
      f.cool-=dt;if(far>1.12f)go=dir*(far>4?3.4f:2.2f);else if(far<.8f)go=-dir*1.1f;else go=Vector3.Cross(Vector3.up,dir)*.45f*Mathf.Sin(f.age*1.3f);
      if(f.cool<=0&&far<1.4f&&reachable){f.wind=0;f.side=dice.Next(2);f.body.move.Throw(f.side,dice.Next(3)==0?2:1,Charge);}
     }
    }else f.wind=-1;
   }
   if(f.legs.enabled)f.legs.Move((go+f.shove+Vector3.down*5)*dt);f.body.speed=go.magnitude;
   var face=f.flee?go:dir;face.y=0;if(face.sqrMagnitude>.01f)t.rotation=Quaternion.Slerp(t.rotation,Quaternion.LookRotation(face),1-Mathf.Exp(-9*dt));
  }
 }
 /// <summary>Danno subito: contraccolpo, lampo ai bordi e, a zero, al tappeto.</summary>
 void Wound(int v,Vector3 push,bool blocked=false){
  health=Vigor.Clamp(health-v);healthAge=0;calmFor=0;ouch=blocked?.25f:1;PlayerPrefs.SetFloat("vita",health);player.Jolt(blocked?.5f:1.5f);Sound.Play(blocked?"striscio":"urto",blocked?.6f:.8f);if(push!=Vector3.zero)player.Shove(push);
  if(phone.Open){phone.Toggle();player.busy=false;}map=false;if(health<=0)Floored("Al tappeto","Si spengono le luci…");
 }
 /// <summary>Buio, e ci si risveglia di soprassalto nel proprio letto con qualche soldo in meno.</summary>
 void Floored(string text,string tip){
  if(floored>=0)return;downText=text;downTip=tip;arrested=false;if(take!=null)take=null;player.busy=false;player.Knock(-player.transform.forward*2.2f);Sound.Play("sconfitta",.7f);foreach(var f in foes){f.flee=true;f.age=0;f.wind=-1;}floored=0;
 }
 float floored=-1;int lostCash;bool startled,arrested;
 void Faint(float dt){
  if(floored<0)return;floored+=dt;if(floored<1.35f)return;floored=-1;if(!arrested){int before=sim.Cash;Send("ko");lostCash=coop.Guest?Vigor.Bill(before):before-sim.Cash;}arrested=false;ClearFoes();if(Raiding)Clear();if(driving)Leave();
  health=Vigor.Max;healthAge=0;PlayerPrefs.SetFloat("vita",health);bool good=sim.Has("bed1");bunk=Mathf.Min(coop.Desk,sim.Crowded-1);waiting=false;var bed=city.MountAt(BedKind);if(bed==Vector3.zero){bunk=0;bed=city.MountAt(BedKind);}var stand=new Vector3(0,.3f,-46);if(bed!=Vector3.zero){var d=stand-bed;d.y=0;stand=bed+d.normalized*Mathf.Min(1.25f,d.magnitude);stand.y=.3f;}
  player.Teleport(stand,0);player.Revive();player.eye.transform.localPosition=Vector3.up*1.65f;player.busy=player.gazing=true;napFrom=player.eye.transform.position;napLook=player.eye.transform.rotation;napBed=bed;napYaw=city.TurnAt(BedKind)+180;napHigh=good?.66f:.24f;napTo=bed+Vector3.up*(good?.92f:.52f);napUp=Quaternion.Euler(-68,napYaw-30,8);nap=3.6f;napped=startled=true;
 }

 // ---------------------------------------------------------------- i propri pugni
 void Boxing(Controls input,float dt){
  lastPunch+=dt;for(int i=0;i<2;i++)fist[i]+=dt;bool free=snack==null&&ride==null||snack==null&&!driving;guarding=free&&input.lift&&(Fighting||lastPunch<4);if(guarding)fistsUp=1.2f;
  if(free&&input.press&&fist[1-nextFist]>.26f&&fist[nextFist]>.4f){
   if(shown0!=null)Release();combo=lastPunch<.85f?combo+1:0;if(combo==0)nextFist=0;lastPunch=0;fist[nextFist]=0;blow[nextFist]=combo%3==2?2:nextFist;coop.Swing(nextFist,blow[nextFist]);if(self&&Third)self.move.Throw(nextFist,blow[nextFist],Wind);player.Sway(nextFist==0?.9f:-1.3f);nextFist=1-nextFist;landedHit=false;fistsUp=3;Sound.Play("soffio",.35f);
  }
  if(!landedHit&&lastPunch>=Wind+Motion.Snap*.8f&&lastPunch<.3f){landedHit=true;Land();}
  fistsUp-=dt;if(Fighting)fistsUp=Mathf.Max(fistsUp,.4f);
 }
 bool Boxed=>fistsUp>0&&snack==null&&!player.Down&&!driving&&!player.busy&&!player.seated;
 bool handsUp;
 /// <summary>
 /// Le proprie mani: salgono aperte, si chiudono a pugno, poi il colpo parte dalla spalla con un arco,
 /// il polso gira mentre il braccio si stende e l'altra mano torna a coprire il mento.
 /// </summary>
 void FistView(float dt){
  if(self&&Third&&Boxed){self.pose=Motion.Pose.Box;self.move.cover=guarding;}
  bool show=Boxed&&!Third;raised=Mathf.MoveTowards(raised,show?1:0,dt*(show?4.2f:3f));if(raised<=0){if(handsUp){handsUp=false;if(snack==null&&shown0==null)palm?.Show(false);}return;}
  if(snack!=null||shown0!=null||Third){raised=0;return;}
  if(!rig){rig=new GameObject("Mani in vista").transform;rig.SetParent(player.eye.transform,false);palm=new HandPair(rig,city);}if(!handsUp){handsUp=true;palm.Tint(look);palm.Tip=0;for(int i=0;i<2;i++)palm.hands[i].localPosition=new Vector3(i*.5f-.25f,-.6f,.3f);}
  rig.gameObject.SetActive(true);palm.Show(true);float up=Mathf.SmoothStep(0,1,raised),k0=Motion.Punch(fist[0],Wind),k1=Motion.Punch(fist[1],Wind);cover1=Mathf.MoveTowards(cover1,guarding?1:0,dt*7);
  for(int i=0;i<2;i++){FistPose(i,i==0?k0:k1,i==0?k1:k0,blow[i],Mathf.SmoothStep(0,1,cover1),up,Time.time,out var goal,out var shoulder,out float roll);palm.Roll[i]=roll;palm.Drive(i,goal,raised<.45f?HandPair.Grip.Rest:HandPair.Grip.Punch,shoulder,dt,raised<1?20:70);}
 }
 float cover1;
 /// <summary>Punto, spalla e rotazione del polso di una mano: k è lo slancio suo, other quello dell'altra.</summary>
 public static void FistPose(int i,float k,float other,int kind,float cover,float up,float t,out Vector3 goal,out Vector3 shoulder,out float roll){
  int s=i*2-1;float push=Mathf.Max(0,k),pull=Mathf.Max(0,-k),busy=Mathf.Max(0,other);
  var rest=Vector3.Lerp(new Vector3(.17f*s,-.185f,i==0?.37f:.33f),new Vector3(.078f*s,-.1f,.31f),cover);rest+=new Vector3(.004f*Mathf.Sin(t*2.6f+i),.007f*Mathf.Sin(t*5.2f+i*1.3f),0);
  rest=Vector3.Lerp(rest,new Vector3(.12f*s,-.145f,.3f),busy*.8f);rest+=new Vector3(.03f*s,-.03f,-.06f)*pull;rest.y-=.42f*(1-up);
  Vector3 end=kind==2?new Vector3(-.07f*s,-.065f,.42f):new Vector3(.012f*s,-.055f,.55f),mid=kind==2?new Vector3(.32f*s,-.09f,.37f):Vector3.Lerp(rest,end,.5f)+new Vector3(.03f*s,-.03f,0);
  goal=Vector3.Lerp(Vector3.Lerp(rest,mid,push),Vector3.Lerp(mid,end,push),push);shoulder=Vector3.Lerp(new Vector3(.33f*s,-.52f,-.1f),kind==2?new Vector3(.5f*s,-.3f,.06f):new Vector3(.23f*s,-.36f,.08f),push);roll=Mathf.Lerp(52,0,push);
 }
 void Land(){
  var eye=player.eye.transform;var from=player.transform.position;var view=eye.forward;view.y=0;view.Normalize();float best=1.75f;
  bool Aim(Vector3 p){var d=p-from;if(Mathf.Abs(d.y)>1.1f)return false;d.y=0;float m=d.magnitude;if(m>=best||m>.35f&&Vector3.Dot(view,d/m)<.68f)return false;best=m;return true;}
  if(Thump(from,view))return;
  if(coop.Punch(from,view,1.75f,out var friend)){life.Puff(friend+Vector3.up*1.35f-view*.2f,5,.13f,1.6f);Sound.Play("urto",.75f,.12f);player.Jolt(.4f);return;}
  Foe foe=null;Crowd.Walker walker=null;Puppet cop=null;bool thief=false;
  foreach(var f in foes)if(f.down<0&&Aim(f.body.transform.position))foe=f;
  foreach(var c in cops)if(c&&Aim(c.transform.position)){cop=c;foe=null;}
  if(chance==Chance.Thief&&figure&&!settled&&Aim(figure.transform.position)){thief=true;foe=null;cop=null;}
  foreach(var w in crowd.people)if(!w.clerk&&!w.inside&&!w.lent&&w.t.gameObject.activeInHierarchy&&Aim(w.t.position)){walker=w;foe=null;cop=null;thief=false;}
  if(foe==null&&walker==null&&cop==null&&!thief)return;
  var at=foe!=null?foe.body.transform.position:walker!=null?walker.t.position:cop?cop.transform.position:figure.transform.position;life.Puff(at+Vector3.up*1.35f-view*.2f,5,.13f,1.6f);Sound.Play("urto",.75f,.12f);player.Jolt(combo%3==2?.8f:.4f);
  if(thief){settled=true;chanceAge=0;crowd.Say(figure.transform,"Ahia! Tenga, tenga la borsa!");if(Send("street thief"))Tell("Borsa restituita. La città se lo ricorda");return;}
  if(cop){dazed[cop]=1.6f;cop.transform.position+=view*.5f;Send("fight law");return;}
  if(walker!=null){bool law=walker.body.uniform!="";var l=walker.body.look;var p=walker.t.position;string livery=walker.body.uniform;crowd.Lend(walker);foe=Challenge(l,p,walker,livery);Send(law?"fight law":"fight bully");
   if(!law&&dice.Next(100)<50){foe.flee=true;foe.paid=true;foe.age=0;foe.shove=view*2.4f;crowd.Say(foe.body.transform,new[]{"Ma è matto?!","Aiuto! Mi mena!","Chiamo mio cugino!"}[dice.Next(3)]);return;}
   foe.paid=true;crowd.Say(foe.body.transform,law?"Aggressione a pubblico ufficiale!":"Ah, vuoi fare a botte?");}
  foe.life-=Vigor.Punch(dice.Next(100),combo);foe.daze=combo%3==2?.62f:.3f;foe.shove=view*(combo%3==2?3.6f:2f);foe.flee=false;
  if(foe.life>0)return;
  foe.down=0;foe.daze=0;foe.body.move.flinch=0;foe.body.move.seat=-.02f;foe.body.pose=Motion.Pose.Lie;foe.shove=view*2.5f;player.Jolt(1.1f);life.Puff(at+Vector3.up*.2f,9,.2f,2);Sound.Play("vittoria",.6f);if(!foe.paid){foe.paid=true;if(Send("fight win"))life.Burst(at+Vector3.up*.8f,8,2);}
 }
 void Medikit(){if(health>=Vigor.Max){Tell("Stai benissimo: tienilo per dopo");return;}if(!Send("mend"))return;Present("kit");Cure("kit");Sound.Play("livello",.5f);Tell("Come nuovo: 100 di vita");}
 void LifeHud(){Screens.Life(health,healthAge,Fighting);if(ouch>0)Screens.Ouch(ouch);}
}
}
