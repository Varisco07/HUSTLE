using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
namespace Hustle {
/// <summary>Pomodori, torte e bucce di banana: si tengono in mano, si tirano, e chi le prende se le tiene in faccia per un po'.</summary>
public partial class Town {
 sealed class Flying {public string id;public Transform t;public Vector3 v,spin;public float age;public int from;}
 sealed class Peel {public int id;public Transform t;public float age;}
 sealed class Stain {public Transform t;public float age,life,size;}
 readonly List<Flying> air=new List<Flying>();readonly List<Peel> peels=new List<Peel>();readonly List<Stain> stains=new List<Stain>();readonly Dictionary<Crowd.Walker,float> tripped=new Dictionary<Crowd.Walker,float>();
 /// <summary>Cosa c'è in mano pronto a volare; "buccia" non sta nella borsa, resta dopo la banana.</summary>
 string armed;float rearm,splatAge=99;bool splatCream;int splatSeed,peelIds,thugHits;
 static readonly string[] hitLines={"Ma è un pomodoro!","Chi è stato?!","La giacca! Era nuova!","Roba da matti","Io ti denuncio","Bravo. Bravo davvero.","Mia madre la lava a mano!"},creamLines={"Mmm. Panna vera.","Una torta?! A me?!","Non ci vedo più!","È il mio compleanno?","Ci voleva la ciliegina"},slipLines={"Oooh!","La schiena…","Chi lascia le bucce in giro?!","Non ho visto niente, voi neanche"};
 static bool Creamy(string id)=>id=="torta";
 static string N1(float v)=>v.ToString("F2",CultureInfo.InvariantCulture);
 void Arm(string id){if(armed==id){Stow();return;}if(snack!=null||!Grasp(id))return;armed=shown0=id;shownAge=0;Sound.Play("tocco",.4f);Tell(id=="buccia"?"La buccia è tua: clic per buttarla dove vuoi":"Clic per tirare  ·  di nuovo il numero per rimetterlo via");}
 void Stow(){if(armed!=null&&shown0==armed)Release();armed=null;rearm=0;}
 /// <summary>Vero mentre in mano c'è qualcosa da tirare: il clic non è un pugno.</summary>
 bool Tossing(Controls input,float dt){
  if(rearm>0&&(rearm-=dt)<=0&&armed!=null){string id=armed;armed=null;if(sim.Held(id)>0&&snack==null&&Grasp(id)){armed=shown0=id;shownAge=0;}}
  if(armed==null)return false;if(shown0!=armed&&rearm<=0){armed=null;return false;}if(shown0==armed)shownAge=Mathf.Min(shownAge,.9f);if(!input.press||rearm>0||shown0!=armed)return true;
  var eye=player.eye.transform;string what=armed;var from=player.transform.position+Vector3.up*(player.Height-.12f)+eye.forward*.45f+eye.right*.16f;var v=eye.forward*(what=="torta"?11:what=="buccia"?8:15)+Vector3.up*(what=="torta"?2.2f:1.3f);
  if(what!="buccia")Send("toss "+what);Release();Hurl(what,from,v,coop.Me1);coop.Cast("t,"+what+","+N1(from.x)+","+N1(from.y)+","+N1(from.z)+","+N1(v.x)+","+N1(v.y)+","+N1(v.z));
  player.Sway(-1.5f);if(self&&Third)self.move.Throw(1,1,Wind);coop.Swing(1,1);Sound.Play("soffio",.55f);if(what=="buccia")armed=null;else rearm=.42f;return true;
 }
 static float Bulk1(string id)=>id switch{"torta"=>.15f,"buccia"=>.16f,_=>.065f};
 void Hurl(string id,Vector3 p,Vector3 v,int from){if(air.Count>24)return;var o=city.Spawn("Food_"+id,transform,p,0,Bulk1(id)).transform;foreach(var q in o.GetComponentsInChildren<Transform>())q.gameObject.layer=1;air.Add(new Flying{id=id,t=o,v=v,from=from,spin=new Vector3(id=="torta"?90:520,90,id=="buccia"?400:120)});}
 /// <summary>Notizie dagli amici: un lancio, una buccia posata o calpestata, un urlo.</summary>
 public void Heard(int from,string s){
  var a=s.Split(',');float N(int i)=>i<a.Length&&float.TryParse(a[i],NumberStyles.Float,CultureInfo.InvariantCulture,out float v)&&!float.IsNaN(v)?Mathf.Clamp(v,-400,400):0;if(Lobbying)return;
  switch(a[0]){
   case "t":if(a.Length>7&&(Sim.Toss.ContainsKey(a[1])||a[1]=="buccia")){Hurl(a[1],new Vector3(N(2),N(3),N(4)),Vector3.ClampMagnitude(new Vector3(N(5),N(6),N(7)),30),from);Sound.At("soffio",new Vector3(N(2),N(3),N(4)),Here,.5f,18);}break;
   case "b":if(a.Length>4)Lay1((int)N(4),new Vector3(N(1),N(2),N(3)));break;
   case "r":if(a.Length>1)Lift1((int)N(1));break;
   case "m":Cast0();break;
   case "n":HeardBaron(a);break;
   case "s":Shout1(new Vector3(N(1),N(2),N(3)),coop.NameOf(from));break;
  }
 }
 void Lay1(int id,Vector3 p){if(peels.Count>=14){Destroy(peels[0].t.gameObject);peels.RemoveAt(0);}var o=city.Spawn("Food_buccia",transform,p+Vector3.up*.005f,id*67%360,.19f).transform;foreach(var q in o.GetComponentsInChildren<Transform>())q.gameObject.layer=1;peels.Add(new Peel{id=id,t=o});}
 void Lift1(int id){int i=peels.FindIndex(q=>q.id==id);if(i<0)return;Destroy(peels[i].t.gameObject);peels.RemoveAt(i);}
 /// <summary>Distanza del punto da un corpo in piedi, metà bacino e testa compresi.</summary>
 static bool Touches(Vector3 p,Vector3 feet,float r=.36f){float y=p.y-feet.y;if(y<.05f||y>1.95f)return false;p.y=feet.y;return (p-feet).sqrMagnitude<r*r;}
 void Lanci(float dt){
  splatAge+=dt;
  for(int i=air.Count-1;i>=0;i--){
   var f=air[i];f.age+=dt;var p=f.t.position;f.v+=Vector3.down*(9.8f*dt);var q=p+f.v*dt;bool mine=f.from==coop.Me1,done=false;
   if(f.age>.06f||!mine){
    for(int k=1;k<=3&&!done;k++){var m=Vector3.Lerp(p,q,k/3f);
     if(!mine&&!driving&&nap<0&&Touches(m,player.transform.position)){done=true;if(f.id!="buccia")Faced(f);}
     else if(coop.Touch(m,f.from,out var friend)){done=true;if(f.id!="buccia"){Smear(friend,f.id,f.v);if(mine){Send("gag hit");Sound.Play("esulta",.3f);}}}
     else if(mine&&Strike1(m,f)){done=true;}}}
   float g=City.Near(q);if(!done&&q.y<=g+.03f){done=true;q.y=g;Land1(f,q,Vector3.up,mine);}
   else if(!done&&Physics.SphereCast(p,.05f,f.v.normalized,out var wall,f.v.magnitude*dt+.05f,1,QueryTriggerInteraction.Ignore)&&!(wall.collider is CharacterController)){done=true;if(f.id=="buccia"){var down=p;down.y=City.Near(p);Land1(f,down,Vector3.up,mine);}else Land1(f,wall.point,wall.normal,mine);}
   if(done||f.age>5){Destroy(f.t.gameObject);air.RemoveAt(i);continue;}f.t.position=q;f.t.Rotate(f.spin*dt);
  }
  for(int i=stains.Count-1;i>=0;i--){var s=stains[i];s.age+=dt;if(!s.t){stains.RemoveAt(i);continue;}if(s.age>s.life){Destroy(s.t.gameObject);stains.RemoveAt(i);continue;}s.t.localScale=Vector3.one*(s.size*Mathf.Min(1,s.age*14)*Mathf.Clamp01((s.life-s.age)*1.5f));}
  for(int i=peels.Count-1;i>=0;i--){
   var b=peels[i];b.age+=dt;if(b.age>150){Destroy(b.t.gameObject);peels.RemoveAt(i);continue;}if(b.age<.5f)continue;var at=b.t.position;var d=player.transform.position-at;
   if(Mathf.Abs(d.y)<.5f&&d.x*d.x+d.z*d.z<.15f&&player.Speed>1.5f&&!player.Low&&!player.Down&&!driving&&!player.busy&&!player.seated){int id=b.id;player.Knock(player.transform.forward*4.2f);Sound.Play("urto",.8f);Sound.Play("delusione",.4f);downText="Buccia!";downTip="Chi l'ha lasciata lì?";Send("gag slip");Lift1(id);coop.Cast("r,"+id);break;}
   if(coop.Guest)continue;foreach(var w in crowd.people){if(w.lent||w.inside||w.clerk||w.body.speed<.4f||tripped.ContainsKey(w))continue;var e=w.t.position-at;if(Mathf.Abs(e.y)>.5f||e.x*e.x+e.z*e.z>.1f)continue;int id=b.id;tripped[w]=2.6f;w.held=Time.time+3.2f;w.body.pose=Motion.Pose.Lie;w.body.move.seat=.12f;crowd.Say(w.t,slipLines[dice.Next(slipLines.Length)]);Sound.At("urto",at,Here,.7f,25);Lift1(id);coop.Cast("r,"+id);i=Mathf.Min(i,peels.Count);break;}
  }
  if(tripped.Count>0)foreach(var w in new List<Crowd.Walker>(tripped.Keys)){if((tripped[w]-=dt)>0)continue;tripped.Remove(w);if(w.body)w.body.pose=Motion.Pose.Stand;}
 }
 /// <summary>Per terra o su un muro: la buccia resta lì ad aspettare, il resto fa una macchia.</summary>
 void Land1(Flying f,Vector3 p,Vector3 normal,bool mine){
  if(f.id=="buccia"){if(!mine)return;int id=coop.Me1*1000+(++peelIds%1000);Lay1(id,p);coop.Cast("b,"+N1(p.x)+","+N1(p.y)+","+N1(p.z)+","+id);return;}
  Stain1(null,p+normal*.012f,Quaternion.FromToRotation(Vector3.up,normal)*Quaternion.Euler(0,f.age*900,0),f.id,Creamy(f.id)?.3f:.2f,14);Sound.At("urto",p,Here,.35f,20);if(mine)Startle(p);
 }
 void Stain1(Transform on,Vector3 p,Quaternion q,string id,float size,float life){if(stains.Count>26){if(stains[0].t)Destroy(stains[0].t.gameObject);stains.RemoveAt(0);}var o=city.Spawn(Creamy(id)?"Food_panna":"Food_spruzzo",on?on:transform,Vector3.zero,0,size).transform;foreach(var t in o.GetComponentsInChildren<Transform>())t.gameObject.layer=1;if(on){o.localPosition=p;o.localRotation=q;}else o.SetPositionAndRotation(p,q);stains.Add(new Stain{t=o,life=life,size=size});}
 /// <summary>Dritto in faccia a qualcuno: resta appiccicato qualche secondo.</summary>
 void Smear(Puppet b,string id,Vector3 v){if(!b||!b.Face)return;Stain1(b.Face,new Vector3(0,.19f,.215f),Quaternion.Euler(90,0,0),id,Creamy(id)?.2f:.135f,Creamy(id)?11:8);b.move.flinch=1;Sound.At("striscio",b.transform.position,Here,.8f,24);Sound.At("urto",b.transform.position,Here,.5f,24);}
 /// <summary>L'hanno tirato a me: panna o pomodoro sullo schermo.</summary>
 void Faced(Flying f){splatAge=0;splatCream=Creamy(f.id);splatSeed=dice.Next(1000);player.Jolt(splatCream?1.2f:.8f);player.Shove(f.v.normalized*.6f);Sound.Play("striscio",.9f);Sound.Play("urto",.6f);Send("gag got");if(self)Smear(self,f.id,f.v);if(phone.Open){phone.Toggle();player.busy=false;}}
 /// <summary>Solo chi ha tirato decide se ha preso qualcuno della città, e che cosa succede.</summary>
 bool Strike1(Vector3 p,Flying f){
  bool peel=f.id=="buccia",cream=Creamy(f.id);if(peel)return false;
  foreach(var c in cops)if(c&&Touches(p,c.transform.position)){Smear(c,f.id,f.v);dazed[c]=cream?4.5f:2;Send("gag hit");crowd.Say(c.transform,cream?"Agente a terra! È panna!":"Non vedo niente!");return true;}
  foreach(var e in foes)if(e.body&&e.down<0&&Touches(p,e.body.transform.position)){Smear(e.body,f.id,f.v);e.daze=cream?2.6f:1.1f;e.shove=f.v.normalized*2;Send("gag hit");return true;}
  if(thug&&Touches(p,thug.transform.position)){Smear(thug,f.id,f.v);Send("gag hit");if((thugHits+=cream?3:1)>=3){thugHits=0;crowd.Say(thug.transform,"Il Barone non mi paga abbastanza!");Send("foil "+sim.Plot);}else crowd.Say(thug.transform,"Ehi! Sto lavorando!");return true;}
  if((sim.Brawl!=""&&hallNow?.Id==sim.Brawl||Drunk1()!=null)&&Touches(p,floor.Drunk,.6f)){Send("gag hit");Sound.Play("esulta",.5f);if(sim.Brawl!="")Send("bounce "+sim.Brawl);else Send("rush do "+Drunk1().Id);floor.Refresh();return true;}
  foreach(var w in crowd.people){if(w.lent||w.inside||!w.body||!w.body.gameObject.activeSelf||!Touches(p,w.t.position))continue;
   Smear(w.body,f.id,f.v);Send("gag hit");w.held=Time.time+1.6f;bool angry=!w.clerk&&!Fighting&&dice.Next(100)<(cream?22:34);crowd.Say(w.t,cream?creamLines[dice.Next(creamLines.Length)]:hitLines[dice.Next(hitLines.Length)]);
   if(angry){var l=w.body.look;var at=w.t.position;crowd.Lend(w);var g=Challenge(l,at,w,"");Smear(g.body,f.id,f.v);crowd.Say(g.body.transform,"Questa me la paghi!");}Startle(p);return true;}
  return LabHit(p,f);
 }
 /// <summary>Un lancio vicino al tavolo di un amico: chi gioca con lui si volta a guardare.</summary>
 void Startle(Vector3 p){if(!coop.Online||decoyIn>0)return;int id=coop.Busy(p,4,out string friend);if(id<0)return;decoyIn=10;coop.Decoy(id,dice.Next(decoys.Length));Tell("Il cliente di "+friend+" si è voltato: bel lancio");}
 /// <summary>Macchie sugli occhi: colano e si tolgono in qualche secondo.</summary>
 void SplatHud(){
  float life=splatCream?4.6f:2.8f;if(splatAge>life)return;float a=Mathf.Clamp01((life-splatAge)*.9f),pop=Mathf.Max(.02f,1-Mathf.Pow(1-Mathf.Clamp01(splatAge*7),3));var r=new System.Random(splatSeed);string what=splatCream?"macchia_panna":"macchia_rossa";var drip=splatCream?new Color(.93f,.89f,.8f,a):new Color(.72f,.13f,.08f,a);
  for(int i=0;i<(splatCream?9:6);i++){
   float u=(float)r.NextDouble(),v=(float)r.NextDouble(),s=(i==0?620:splatCream?400:290)*(.6f+.6f*(float)r.NextDouble()),x=Ui.W*(.5f+(u-.5f)*(i==0?.12f:1)),y=Ui.H*(.46f+(v-.5f)*(i==0?.15f:1)),slow=Mathf.Max(0,splatAge-.35f),run=slow*(18+50*(float)r.NextDouble()),turn=(float)r.NextDouble()*360,w=s*.035f;
   for(int k=-1;k<2;k++)Ui.Panel(x+k*s*.17f-w/2,y,w,s*.22f+run*(1.4f-.5f*Mathf.Abs(k)),drip,w/2);
   var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y+run*.25f,0),Quaternion.Euler(0,0,turn),Vector3.one*pop);Ui.Picture(-s/2,-s/2,s,s,what,a);GUI.matrix=old;}
 }
 // ---------------------------------------------------------------- chi urla si fa sentire
 float shoutIn;
 /// <summary>La mia voce è salita di colpo: in negozio fa rumore, in piazza fa pubblico.</summary>
 public void Shouted(){
  if(shoutIn>Time.unscaledTime||Lobbying)return;shoutIn=Time.unscaledTime+7;Send("gag shout");var p=Here;coop.Cast("s,"+N1(p.x)+","+N1(p.y)+","+N1(p.z));
  if(Raiding&&!sim.Alarm){noise+=.3f;Tell("Sottovoce! Ti hanno sentito");}Shout1(p,"");
 }
 void Shout1(Vector3 p,string friend){
  if(!coop.Guest)foreach(var w in crowd.people){if(w.clerk||w.lent||w.inside||w.watch>=0||(w.t.position-p).sqrMagnitude>150)continue;w.held=Mathf.Max(w.held,Time.time+1.8f);}
  if(friend!=""&&street.Pitched&&(street.Desk-p).sqrMagnitude<15*15){crowd.Gather(street.Desk,Mathf.Min(9,crowd.Watching+3));Tell(friend+" grida come al mercato: arriva gente");}
 }
}
}
