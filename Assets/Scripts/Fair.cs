using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Luna park in piazza: martello della forza e tiro ai barattoli, giocati sul posto con oggetti veri.</summary>
public partial class Town {
 string fair;Vector3 stand;Quaternion standTurn;Transform puck,mallet;float swing,strike=-1,power,fairAge;int balls;readonly List<Rigidbody> tins=new List<Rigidbody>(),thrown=new List<Rigidbody>();readonly List<Vector3> tinAt=new List<Vector3>();bool counted;string fairSays;
 public bool AtFair=>fair!=null;public void TryFair(string kind)=>Attend(kind,null);
 const float Column=3.95f;
 /// <summary>Pezzi mobili dei baracconi: il peso, la mazza, i barattoli e i ripiani che li reggono.</summary>
 void RaiseFair(){
  foreach(var i in city.plan.items){
   var at=new Vector3(i.x,i.y,i.z);var turn=Quaternion.Euler(0,i.r,0);
   if(i.m=="FairHammer"){var h=Pivot("Martello",at,turn);puck=city.Spawn("FairPuck",h,new Vector3(0,.62f,.31f),0).transform;mallet=city.Spawn("FairMallet",h,new Vector3(.62f,.02f,-.45f),0).transform;mallet.localRotation=Quaternion.Euler(0,0,-14);}
   if(i.m=="FairShoot"){
    var h=Pivot("Barattoli",at,turn);foreach(var (y,z,d) in new[]{(1.05f,.7f,.4f),(1.75f,.75f,.3f)}){var b=h.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,y,z);b.size=new Vector3(3.2f,.06f,d);}
    string[] tone={"Red","White","Teal"};for(int q=0;q<3;q++)for(int j=0;j<3;j++)for(int k=0;k<3-j;k++){var o=city.Spawn("FairCan",h,new Vector3(-1.05f+q*1.05f+(k-(2-j)*.5f)*.19f,1.081f+j*.201f,.66f),0,1,tone[(k+j)%3]);var c=o.AddComponent<BoxCollider>();c.center=Vector3.up*.1f;c.size=new Vector3(.15f,.2f,.15f);var r=o.AddComponent<Rigidbody>();r.mass=.18f;r.isKinematic=true;tins.Add(r);tinAt.Add(o.transform.localPosition);foreach(var t in o.GetComponentsInChildren<Transform>())t.gameObject.layer=1;}
   }
  }
 }
 Transform Pivot(string label,Vector3 at,Quaternion turn){var t=new GameObject(label).transform;t.SetParent(transform,false);t.SetPositionAndRotation(at,turn);return t;}
 void Attend(string which,Layout.Act a){
  Layout.Item home=System.Array.Find(city.plan.items,i=>i.m==(which=="forza"?"FairHammer":"FairShoot"));if(home==null)return;fair=which;standTurn=Quaternion.Euler(0,home.r,0);stand=new Vector3(home.x,home.y,home.z)+standTurn*new Vector3(0,.05f,which=="forza"?-1.75f:-1.95f);fairAge=0;strike=-1;balls=0;fairSays=null;glance=Vector2.zero;
  player.busy=player.gazing=true;player.Teleport(stand,home.r);if(which=="tiro")Restack();
 }
 void Restack(){counted=false;for(int i=0;i<tins.Count;i++){var r=tins[i];r.isKinematic=true;r.transform.localPosition=tinAt[i];r.transform.localRotation=Quaternion.identity;}foreach(var b in thrown)if(b)Destroy(b.gameObject);thrown.Clear();}
 void LeaveFair(){fair=null;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;}
 int Fallen(){int n=0;for(int i=0;i<tins.Count;i++){var t=tins[i].transform;if((t.localPosition-tinAt[i]).sqrMagnitude>.012f||Vector3.Dot(t.up,Vector3.up)<.7f)n++;}return n;}
 void FairTick(Controls input,float dt){
  fairAge+=dt;glance.x=Mathf.Clamp(glance.x+input.look.x*player.sensitivity,-50,50);glance.y=Mathf.Clamp(glance.y-input.look.y*player.sensitivity,-45,40);
  if(input.escape){LeaveFair();return;}bool go=(input.use||input.press)&&fairAge>.35f;
  if(fair=="forza"){
   swing+=dt;
   if(strike<0){puck.localPosition=Vector3.Lerp(puck.localPosition,new Vector3(0,.62f,.31f),dt*4);if(go){if(sim.Cash<3){Tell("Servono $3");return;}Send("bet 3");power=1-Mathf.Abs(Mathf.PingPong(swing*1.35f,2)-1);strike=0;fairSays=null;}}
   else{
    float before=strike;strike+=dt;float down=Mathf.SmoothStep(0,1,strike/.26f);if(before<.26f&&strike>=.26f){Sound.Play("urto",.9f);life.Burst(mallet.parent.TransformPoint(new Vector3(0,.4f,-.25f)),4,0);}
    if(strike>=.26f){float t=(strike-.26f)/.62f,top=Mathf.Clamp01(power*1.04f);float y=t<1?1-(1-t)*(1-t):Mathf.Max(0,1-(t-1)*(t-1)*1.4f);puck.localPosition=new Vector3(0,.62f+Column*top*y,.31f);
     if(before-.26f<.62f&&strike-.26f>=.62f){int win=power>.955f?25:power>.86f?8:power>.7f?3:0;fairSays=power>.955f?"Campana! +$25":win>0?"Bel colpo! +$"+win:power>.4f?"Quasi. Riprova":"Hai accarezzato la molla";if(power>.955f){Sound.Play("vittoria",.9f);life.Burst(puck.position,24,2);crowd.React(false);}else Sound.Play(win>0?"cassa":"delusione",.6f);if(win>0)Send("win "+win);}}
    mallet.localRotation=Quaternion.Slerp(Quaternion.Euler(-40*Mathf.Clamp01(1-strike*9),0,-14),Quaternion.Euler(78,0,0),strike<.7f?down:1-Mathf.Clamp01((strike-.7f)*2));mallet.localPosition=Vector3.Lerp(new Vector3(.62f,.02f,-.45f),new Vector3(0,.12f,-1.22f),strike<.7f?down:1-Mathf.Clamp01((strike-.7f)*2));
    if(strike>2.4f)strike=-1;
   }
   return;
  }
  if(balls==0){if(go&&(!counted||fairAge>1)){if(sim.Cash<4){Tell("Servono $4");return;}Send("bet 4");Restack();balls=3;fairAge=0;fairSays="Tre palle. Mira ai barattoli";}return;}
  if(balls>0&&thrown.Count<3&&go){
   var eye=player.eye.transform;var o=GameObject.CreatePrimitive(PrimitiveType.Sphere);o.name="Palla";o.layer=1;o.transform.localScale=Vector3.one*.11f;o.transform.position=eye.position+eye.forward*.35f+eye.right*.12f-eye.up*.1f;o.GetComponent<Renderer>().sharedMaterial=city.Mat("White");
   var r=o.AddComponent<Rigidbody>();r.mass=.42f;r.collisionDetectionMode=CollisionDetectionMode.ContinuousDynamic;var hit=eye.position+eye.forward*2.6f;r.linearVelocity=(hit-o.transform.position).normalized*13+Vector3.up*.9f;Physics.IgnoreCollision(o.GetComponent<Collider>(),player.GetComponent<CharacterController>());
   foreach(var t in tins)t.isKinematic=false;thrown.Add(r);Destroy(o,14);fairAge=0;Sound.Play("striscio",.6f);
  }
  if(thrown.Count==3&&fairAge>2.2f&&!counted){
   counted=true;balls=0;fairAge=0;int n=Fallen(),win=n>=18?30:n>=14?12:n>=9?5:0;fairSays=n+" su 18"+(win>0?"  ·  +$"+win:"");if(win>0){Send("win "+win);Sound.Play(win>=30?"vittoria":"cassa",.8f);life.Burst(player.eye.transform.position+player.eye.transform.forward*1.8f,18,2);}else Sound.Play("delusione",.5f);
  }
 }
 bool FairView(){
  if(fair==null)return false;var eye=player.eye.transform;var goal=stand+Vector3.up*1.6f;var turn=standTurn*Quaternion.Euler((fair=="forza"?-14:4)+glance.y,glance.x,0);float k=fairAge<.5f&&balls==0&&strike<0?1-Mathf.Exp(-10*Time.deltaTime):1;eye.SetPositionAndRotation(Vector3.Lerp(eye.position,goal,k),Quaternion.Slerp(eye.rotation,turn,k));if(self){Destroy(self.gameObject);self=null;}return true;
 }
 void FairHud(){
  if(fairSays!=null){float w=Ui.Measure(fairSays,40,true);Ui.Veil(Ui.W/2-w/2-160,Ui.H*.62f-60,w+320,190,.6f);Ui.Text(Ui.W/2-500,Ui.H*.62f,fairSays,40,fairSays.Contains("+")?Ui.Mint:Ui.Ivory,true,TextAnchor.MiddleCenter,1000);}
  if(fair=="forza"){
   if(strike<0){const float w=420;float x=(Ui.W-w)/2,y=Ui.H-118,c=Mathf.PingPong(swing*1.35f,2)/2;Ui.Veil(x-110,y-60,w+220,170,.5f);Ui.Panel(x,y,w,8,Ui.A(Ui.Ivory,.16f),4);Ui.Panel(x+w*.35f,y,w*.3f,8,Ui.A(Ui.Amber,.7f),4);Ui.Panel(x+w*.478f,y,w*.044f,8,Ui.Mint,4);Ui.Panel(x+w*c-2,y-9,4,26,Ui.Ivory,2);}
   Hints(("E","Colpisci  ·  $3"),("Esc","Lascia"));
  }else{Ui.Panel(Ui.W/2-2,Ui.H/2-2,5,5,Ui.Ivory,2.5f);if(balls==0)Hints(("E","Tre palle  ·  $4"),("Esc","Lascia"));else Hints(("E","Lancia  ·  "+(3-thrown.Count)),("Esc","Lascia"));}
 }
}
}
