using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Oggetti che si usano, sedute, ruota panoramica, sonno, cibo in mano e telefono.</summary>
public partial class Town {
 struct Thing {public string model,use;public Vector3 at;public Quaternion turn;public float size;public string place;}
 readonly List<Thing> things=new List<Thing>();Thing? thing;float useAge=9;string useText="";
 /// <summary>Una volta sola: elenca gli oggetti utili della città col locale a cui appartengono.</summary>
 void Catalogue(){
  foreach(var i in city.plan.items){
   if(!Uses.Model.TryGetValue(i.m,out var u))continue;var at=new Vector3(i.x,i.y,i.z);string place="";float best=15*15;
   foreach(var p in city.plan.places){if(p.w<=0)continue;float d=(new Vector3(p.cx,0,p.cz)-new Vector3(i.x,0,i.z)).sqrMagnitude;if(d<best){best=d;place=p.id;}}
   things.Add(new Thing{model=i.m,use=u,at=at,turn=Quaternion.Euler(0,i.r,0),size=i.s,place=place});
  }
 }
 /// <summary>L'oggetto più vicino davanti al giocatore, arredi montati compresi.</summary>
 void Reach(Vector3 p,Transform eye){
  thing=null;if(Perched||nap>=0||near!=null||hot!=null||canAt)return;float best=2.6f;var head=p+Vector3.up*1.5f;var view=eye.forward;view.y=0;view.Normalize();
  void Try(Thing t){
   var d=t.at-p;if(Mathf.Abs(d.y)>1.7f)return;d.y=0;float m=d.magnitude;if(m>best||m>.6f&&Vector3.Dot(view,d/m)<.55f)return;
   if(t.use=="!shop"&&!Shelves.Shops.ContainsKey(t.place)||t.use[0]=='!'&&t.use!="!slot"&&t.use!="!bus"&&!sim.ShopOpen(t.use=="!barber"?"barber":t.use=="!fashion"?"fashion":t.place))return;best=m;thing=t;
  }
  foreach(var t in things)Try(t);
  if(hallNow!=null)foreach(var (kind,at) in city.Fitted(hallNow.Id))if(Uses.Mount.TryGetValue(kind,out var u))Try(new Thing{model=kind,use=u,at=at.position,turn=at.rotation,size=1,place=hallNow.Id});
 }
 string ThingText(){
  if(thing==null)return null;var t=thing.Value;if(t.use[0]!='!')return Uses.All[t.use].Verb;
  return t.use switch{"!slot"=>"Gioca alla slot","!barber"=>"Siediti dal barbiere","!fashion"=>t.model=="MirrorStand"?"Guardati allo specchio":"Prova qualcosa","!bus"=>"Chiama l'autobus  ·  $5",_=>"Guarda gli scaffali"};
 }
 void UseThing(){
  var t=thing.Value;switch(t.use){case "!slot":Play("slot",city.Nearest("SlotMachine",t.at));return;case "!barber":case "!fashion":Fit(t.use.Substring(1));return;case "!shop":Show("shop:"+t.place);return;case "!bus":Show("bus:"+townIds[Mathf.Max(0,TownAt(Here))]);return;}
  if(t.use=="sit"){Sit(t);return;}var c=Uses.All[t.use];if(sim.Cash<c.Price){Tell("Servono $"+c.Price);return;}
  if(!Send("use "+t.use))return;useAge=0;useText=t.use;
  switch(t.use){
   case "punch":Sound.Play("urto",.5f);break;case "juke":Sound.Play("tocco",.8f);party=45;crowd.React(false);break;case "wash":life.Spin(t.at);Sound.Play("moneta",.7f);break;case "spin":Sound.Play("slot",.8f);life.Burst(t.at+Vector3.up*1.6f,16,3);break;
   case "coin":Sound.Play("moneta",.7f);life.Burst(t.at+Vector3.up*1.1f,2,0);break;case "coins":Sound.Play("cassa",.6f);break;case "draw":Sound.Play("dado",.8f);life.Stir(t.at);break;case "dance":party=20;break;default:Sound.Play("tocco",.6f);break;}
 }
 float party;
 // ---------------------------------------------------------------- appoggiati a qualcosa: panchina, divano, cabina
 System.Func<Vector3> perch;float perchYaw,perchPitch,perchBase,perchAge,perchEnd;bool perchSit;Vector3 perchFeet;
 public bool Perched=>perch!=null;
 bool lounging;
 void Sit(Thing t){
  lounging=t.model=="Sunbed";if(lounging){var bed=t.at;Hold(()=>bed+t.turn*new Vector3(0,.99f,-.62f),t.turn.eulerAngles.y,0);perchPitch=6;perchSit=true;perchFeet=bed;Send("use sit");Tell("E o un passo per alzarti");return;}
  // le sedute hanno lo schienale verso +z; ai tavolini si prende la sedia più vicina
  var local=new Vector3(0,0,-.06f);float yaw=180;var me=Quaternion.Inverse(t.turn)*(player.transform.position-t.at);
  if(t.model=="CafeSet"){float s=me.x>0?1:-1;local=new Vector3(.74f*s,0,0);yaw=s>0?-90:90;}else if(t.model=="PizzaTable"){float s=me.z>0?1:-1;local=new Vector3(0,0,.98f*s);yaw=s>0?180:0;}
  else if(t.model=="Sofa"||t.model=="sofa")local.x=Mathf.Clamp(me.x,-.45f,.45f);else if(t.model=="ParkBench"||t.model=="LaundryBench")local.x=Mathf.Clamp(me.x,-.5f,.5f);
  var seat=t.at+t.turn*(local*t.size);Hold(()=>seat+Vector3.up*1.17f,t.turn.eulerAngles.y+yaw,0);perchSit=true;perchFeet=seat;Send("use sit");Tell("E o un passo per alzarti");
 }
 void Hold(System.Func<Vector3> eye,float yaw,float lasts){perch=eye;perchBase=yaw;perchYaw=0;perchPitch=4;perchAge=0;perchEnd=lasts;perchSit=false;player.busy=player.gazing=true;}
 void Stand(){if(perch==null)return;perch=null;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);}
 /// <summary>Vero finché si è seduti: ci si guarda attorno, un passo per alzarsi.</summary>
 bool PerchTick(Controls input,float dt){
  if(perch==null)return false;perchAge+=dt;perchYaw=perchSit?Mathf.Clamp(perchYaw+input.look.x*player.sensitivity,-115,115):perchYaw+input.look.x*player.sensitivity;perchPitch=Mathf.Clamp(perchPitch-input.look.y*player.sensitivity,-75,70);
  if(perchSit&&perchAge>7){perchAge=0;Send("use sit");}if(perchEnd>0&&perchAge>perchEnd||perchAge>.4f&&(input.use||input.escape||perchSit&&input.move.sqrMagnitude>.2f))Stand();return true;
 }
 bool PerchView(){
  if(perch==null)return false;var eye=player.eye.transform;var look=Quaternion.Euler(perchPitch,perchBase+perchYaw,0);
  if(Third&&perchSit){
   if(!self){self=new GameObject("Il mio omino").AddComponent<Puppet>();self.Build(look0);}self.Reveal(true);self.transform.SetPositionAndRotation(perchFeet,Quaternion.Euler(0,perchBase,0));self.speed=0;self.low=false;self.pose=lounging?Motion.Pose.Lounge:Motion.Pose.Sit;self.move.seat=lounging?.4f:.46f;
   var pivot=perchFeet+Vector3.up*1.15f;var want=pivot-look*Vector3.forward*2.5f;if(Physics.SphereCast(pivot,.18f,want-pivot,out var hit,(want-pivot).magnitude,1,QueryTriggerInteraction.Ignore))want=pivot+(want-pivot).normalized*hit.distance;eye.SetPositionAndRotation(want,look);return true;
  }
  if(self){Destroy(self.gameObject);self=null;}eye.SetPositionAndRotation(Vector3.Lerp(eye.position,perch(),perchAge<.6f?1-Mathf.Exp(-9*Time.deltaTime):1),look);return true;
 }
 Look look0=>look;
 void Ride(){
  if(!Send("use ferris"))return;int c=life.Lowest();Hold(()=>life.Seat(c),life.WheelYaw+90,life.Turn);Tell("Un giro intero. E per scendere prima");
 }
 // ---------------------------------------------------------------- sonno
 float nap=-1,napYaw,napHigh;Vector3 napBed;bool napped;Vector3 napFrom,napTo;Quaternion napLook,napUp;int napDay;
 void Sleep(){
  if(!sim.Night&&sim.Minute>=7*60&&sim.Minute<17*60){Tell("È presto per dormire");return;}
  nap=0;napped=false;napDay=sim.Day;player.busy=player.gazing=true;napFrom=player.eye.transform.position;napLook=player.eye.transform.rotation;var bed=sim.Has("bed1")?city.MountAt("bed1"):city.MountAt("bed0");if(bed==Vector3.zero)bed=near.Pos;napTo=bed+Vector3.up*(sim.Has("bed1")?.92f:.52f);napUp=Quaternion.Euler(-68,napLook.eulerAngles.y+150,8);napBed=bed;napYaw=city.TurnAt(sim.Has("bed1")?"bed1":"bed0")+180;napHigh=sim.Has("bed1")?.66f:.24f;Sound.Play("passo1",.5f);
 }
 bool NapTick(float dt){
  if(nap<0)return false;nap+=dt;
  if(nap>3.4f&&!napped){napped=true;if(Send("sleep")){foreach(var c in city.cans)c.gameObject.SetActive(true);Save();}}
  if(nap>7.4f){nap=-1;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;Tell(sim.Paper.Title+": "+sim.Paper.Text);}return true;
 }
 bool NapView(){
  if(nap<0)return false;var eye=player.eye.transform;
  if(Third){ // da fuori: l'omino si stende davvero e la camera gli gira piano attorno
   if(!self){self=new GameObject("Il mio omino").AddComponent<Puppet>();self.Build(look);}self.Reveal(true);bool down=nap>.5f&&nap<6.7f;self.speed=0;self.low=false;self.pose=down?Motion.Pose.Lie:Motion.Pose.Stand;self.move.seat=napHigh;self.transform.SetPositionAndRotation(down?napBed:player.transform.position,Quaternion.Euler(0,napYaw,0));
   float w=napYaw+150+nap*7;var aim=napBed+Vector3.up*.5f;var from=aim+Quaternion.Euler(0,w,0)*new Vector3(0,1.35f,2.1f);if(Physics.SphereCast(aim+Vector3.up*.5f,.15f,from-aim-Vector3.up*.5f,out var hit,(from-aim-Vector3.up*.5f).magnitude,1,QueryTriggerInteraction.Ignore))from=aim+Vector3.up*.5f+(from-aim-Vector3.up*.5f).normalized*Mathf.Max(.5f,hit.distance);eye.SetPositionAndRotation(from,Quaternion.LookRotation(aim-from));return true;
  }
  float a=Mathf.SmoothStep(0,1,nap/1.7f),b=Mathf.SmoothStep(0,1,(nap-6.1f)/1.2f);var lie=napTo+Vector3.up*.012f*Mathf.Sin(nap*1.6f);
  eye.SetPositionAndRotation(Vector3.Lerp(Vector3.Lerp(napFrom,lie,a),napFrom,b),Quaternion.Slerp(Quaternion.Slerp(napLook,napUp,a),napLook,b));return true;
 }
 /// <summary>Palpebre: si chiudono in due tempi, si riaprono al mattino.</summary>
 void Lids(){
  if(nap<0)return;float shut=nap<3.2f?Mathf.SmoothStep(0,1,(nap-1.5f)/.9f)*.72f-.3f*Mathf.Sin(Mathf.Clamp01((nap-2.3f)/.5f)*Mathf.PI)+.28f*Mathf.SmoothStep(0,1,(nap-2.7f)/.5f):nap<5.2f?1:1-Mathf.SmoothStep(0,1,(nap-5.2f)/1.1f);
  float h=Ui.H*.62f*Mathf.Clamp01(shut);var c=new Color(.02f,.018f,.03f,1);if(h>0)for(int i=0;i<16;i++){float w=Ui.W/16,u=(i+.5f)/8-1,bow=(1-u*u)*70*(1-Mathf.Clamp01(shut));Ui.Panel(i*w-1,-10,w+2,h-bow+10,c,0);Ui.Panel(i*w-1,Ui.H-h+bow,w+2,h+10,c,0);}
  float k=Mathf.Clamp01((nap-3.2f)*2)*Mathf.Clamp01((5.3f-nap)*2);if(k<=0)return;for(int i=0;i<3;i++)Ui.Text(Ui.W/2+30+i*34,Ui.H*.36f-i*30-10*Mathf.Sin(nap*2+i),"z",26+i*12,Ui.A(Ui.Soft,k*(.4f+.3f*i)),true);
  Ui.Text(Ui.W/2-400,Ui.H*.46f,Screens.Week[(sim.Day-1)%7]+", giorno "+sim.Day,46,Ui.A(Ui.Ivory,k*(napped?1:0)),true,TextAnchor.MiddleCenter,800);Ui.Text(Ui.W/2-400,Ui.H*.46f+58,"Le sette in punto",19,Ui.A(Ui.Gold,k*(napped?1:0)),true,TextAnchor.MiddleCenter,800);
 }
 // ---------------------------------------------------------------- cibo e bevande in mano
 string snack;float snackAge;Transform snackView;HandPair palm;Transform rig;static readonly HashSet<string> sips=new HashSet<string>{"coffee","spritz","energy","camomilla"};
 const float Bite=2.7f;
 void Eat(string id){
  if(snack!=null||sim.Held(id)<1)return;snack=id;snackAge=0;Sound.Play("tocco",.5f);var eye=player.eye.transform;
  if(!rig){rig=new GameObject("Mani in vista").transform;rig.SetParent(eye,false);palm=new HandPair(rig,city);palm.Tint(Look.Tone(Look.Skins[look.skin]),Look.Tone(Look.Tops[look.top]));}
  var o=city.Spawn("Food_"+id,rig,Vector3.zero,0,.075f);foreach(var r in o.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;snackView=o.transform;if(self)self.Hold(city.Spawn("Food_"+id,transform,Vector3.zero,0,.07f));
 }
 void SnackTick(float dt){
  if(snack==null)return;float before=snackAge;snackAge+=dt;bool sip=sips.Contains(snack);float t=snackAge/Bite;
  // sale, tre sorsi o tre morsi, scende
  float up=Mathf.SmoothStep(0,1,t*4.5f)*(1-Mathf.SmoothStep(0,1,(t-.86f)*7)),beat=Mathf.Clamp01((t-.2f)/.62f)*3,near1=Mathf.Pow(Mathf.Abs(Mathf.Sin(beat*Mathf.PI)),.6f)*(t>.2f&&t<.82f?1:0);
  if(Mathf.FloorToInt(Mathf.Clamp01((before/Bite-.2f)/.62f)*3+.5f)<Mathf.FloorToInt(beat+.5f))Sound.Play(sip?"bicchiere":"striscio",.3f);
  var rest=new Vector3(.24f,-.5f,.44f);var hold=Vector3.Lerp(rest,new Vector3(.12f,-.17f,.45f),up);hold=Vector3.Lerp(hold,new Vector3(.02f,sip?-.115f:-.09f,.29f),near1);
  bool third=Third||!player.eye;rig.gameObject.SetActive(!third);
  if(snackView){float tip=(sip?-44:-12)*near1;palm.Tip=tip;snackView.localRotation=Quaternion.Euler(tip,sip?0:-20,0);snackView.localPosition=hold-snackView.localRotation*new Vector3(0,.052f,0);if(!sip)snackView.localScale=Vector3.one*.075f*Mathf.Lerp(1,.45f,Mathf.Floor(beat+.5f)/3);}
  palm.Show(true);palm.hands[0].gameObject.SetActive(false);palm.Drive(1,hold,HandPair.Grip.Hold,new Vector3(.4f,-.6f,-.02f),dt,60);
  if(self){self.eating=Mathf.Max(up*.35f,near1);}
  if(t<1)return;string id=snack;snack=null;if(snackView)Destroy(snackView.gameObject);palm.Show(false);if(self){self.eating=0;self.Hold(null);}
  Send("eat "+id);if(id=="energy")boostLeft=120;
 }
 // ---------------------------------------------------------------- acqua
 void Drowned(){Stand();if(driving)Leave();player.Teleport(new Vector3(0,.3f,-46),0);curtain="Bagno fuori stagione";prize="Ti risvegli nella grotta, coi vestiti stesi";curtainAge=0;soaked=1.6f;Sound.Play("striscio",.9f);}
 float soaked;
}
}
