using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Oggetti che si usano, sedute, ruota panoramica, sonno, cibo in mano e telefono.</summary>
public partial class Town {
 struct Thing {public string model,use;public Vector3 at;public Quaternion turn;public float size;public string place,unit;}
 readonly List<Thing> things=new List<Thing>();Thing? thing;float useAge=9;string useText="";
 /// <summary>Una volta sola: elenca gli oggetti utili della città col locale a cui appartengono.</summary>
 void Catalogue(){
  foreach(var i in city.plan.items){
   // sedute che fanno parte di qualcosa di più grande
   foreach(var (whole,part,x,z,r) in Uses.Parts)if(whole==i.m)things.Add(new Thing{model=part,use="sit",at=new Vector3(i.x,i.y,i.z)+Quaternion.Euler(0,i.r,0)*new Vector3(x,0,z)*i.s,turn=Quaternion.Euler(0,i.r+r,0),size=i.s,place=""});
   if(!Uses.Model.TryGetValue(i.m,out var u))continue;var at=new Vector3(i.x,i.y,i.z);string place="";float best=15*15;
   foreach(var p in city.plan.places){if(p.w<=0)continue;float d=(new Vector3(p.cx,0,p.cz)-new Vector3(i.x,0,i.z)).sqrMagnitude;if(d<best){best=d;place=p.id;}}
   things.Add(new Thing{model=i.m,use=u,at=at,turn=Quaternion.Euler(0,i.r,0),size=i.s,place=place});
  }
 }
 /// <summary>L'oggetto più vicino davanti al giocatore, arredi montati compresi.</summary>
 void Reach(Vector3 p,Transform eye){
  thing=null;if(Perched||nap>=0||near!=null||hot!=null||canAt)return;float best=2.6f;var head=p+Vector3.up*1.5f;var view=eye.forward;view.y=0;view.Normalize();
  void Try(Thing t){
   var d=t.at-p;if(Mathf.Abs(d.y)>1.7f)return;d.y=0;float far=d.magnitude,m=Mathf.Max(.01f,far-(t.model=="Fountain"?3.2f*t.size:0));if(m>best||m>1.9f&&t.model=="Fountain"||far>.6f&&Vector3.Dot(view,d/far)<.55f)return;
   if(t.use=="!shop"&&!Shelves.Shops.ContainsKey(t.place)||t.use[0]=='!'&&t.use!="!slot"&&t.use!="!bus"&&t.use!="!pong"&&t.use!="!arcade"&&t.use!="!till"&&t.use!="!scope"&&!sim.ShopOpen(t.use=="!barber"?"barber":t.use=="!fashion"?"fashion":t.place))return;best=m;thing=t;
  }
  foreach(var t in things)Try(t);
  if(hallNow!=null){bool boss=sim.Hired(hallNow,"Manager")>0;seats1.Clear();foreach(var (kind,at) in city.Fitted(hallNow.Id)){seats1.TryGetValue(kind,out int n);seats1[kind]=n+1;if(!Uses.Mount.TryGetValue(kind,out var u)||u=="!till"&&(boss||!sim.Has(hallNow.Id)))continue;Try(new Thing{model=kind,use=u,at=at.position,turn=at.rotation,size=1,place=hallNow.Id,unit=kind+n});}}
 }
 readonly Dictionary<string,int> seats1=new Dictionary<string,int>();
 string DrawerText(Thing t){int sum=sim.Till(hallNow,t.unit),room=Sim.Drawer(hallNow,t.unit);return sum<1?"Cassetta vuota":"Svuota la cassetta  ·  "+Ui.Money(sum)+(sum>=room?"  ·  piena":"");}
 string ThingText(){
  if(thing==null)return null;var t=thing.Value;if(t.use[0]!='!')return Uses.All[t.use].Verb;
  return t.use switch{"!slot"=>"Gioca alla slot","!barber"=>"Siediti dal barbiere","!fashion"=>t.model=="MirrorStand"?"Guardati allo specchio":"Prova qualcosa","!scope"=>"Guarda nel cannocchiale","!arcade"=>"Gioca a "+cabinNames[Mathf.Max(0,System.Array.IndexOf(cabins,t.model))]+"  ·  $1","!pong"=>heardDesk>=0&&Time.unscaledTime-heardAt<2.5f?"Ping pong  ·  sfida chi sta giocando":"Gioca a ping pong","!till"=>DrawerText(t),"!bus"=>"Chiama l'autobus  ·  $5",_=>"Guarda gli scaffali"};
 }
 void UseThing(){
  var t=thing.Value;switch(t.use){case "!slot":Play("slot",city.Nearest("SlotMachine",t.at));return;case "!barber":case "!fashion":Fit(t.use.Substring(1));return;case "!shop":Show("shop:"+t.place);return;case "!bus":Show("bus:"+townIds[Mathf.Max(0,TownAt(Here))]);return;}
  if(t.use=="!pong"){SitPong(t.at);return;}if(t.use=="!arcade"){SitArcade(t);return;}if(t.use=="!scope"){var q=t.at+Vector3.up*1.56f+t.turn*new Vector3(0,0,.55f);Hold(()=>q,t.turn.eulerAngles.y,0);scope=true;Tell("Rotella per avvicinare. E per smettere");return;}if(t.use=="!till"){int sum=sim.Till(hallNow,t.unit);if(sum<1){Tell("La cassetta è ancora vuota: lascia giocare la gente");return;}if(Send("till "+hallNow.Id+" "+t.unit)){Sound.Play("cassa",.9f);life.Burst(t.at+Vector3.up,8,3);if(sim.Shared)Tell(Ui.Money(sum)+" in tasca tua");}return;}if(t.use=="sit"||t.use=="pool"){Sit(t);return;}var c=Uses.All[t.use];if(sim.Cash<c.Price){Tell("Servono $"+c.Price);return;}
  if(t.use=="balloon"&&Sailing){Tell("È in volo: torna fra poco");return;}
  if(!Send("use "+t.use))return;useAge=0;useText=t.use;
  switch(t.use){
   case "juke":Sound.Play("tocco",.8f);party=45;crowd.React(false);break;case "wash":life.Spin(t.at);Sound.Play("moneta",.7f);break;case "balloon":Launch1();break;case "dry":Sound.Play("moneta",.6f);break;case "air":Sound.Play("soffio",.9f);life.Puff(t.at+Vector3.up*.5f,5,.1f,.5f);break;case "press":StartCoroutine(Lift10());break;case "stretch":Sound.Play("soffio",.5f);player.Jolt(.3f);break;case "weigh":Sound.Play("moneta",.7f);Sound.Play("tocco",.5f);break;case "spin":Sound.Play("slot",.8f);life.Burst(t.at+Vector3.up*1.6f,16,3);break;
   case "coin":Sound.Play("moneta",.7f);life.Toss(player.eye.transform.position+player.eye.transform.forward*.45f+Vector3.down*.25f,t.at+(Here-t.at).normalized*1.7f*t.size+Vector3.up*.5f*t.size);break;case "moka":Cure("moka");Sound.Play("soffio",.5f);life.Puff(t.at+Vector3.up*1.05f,3,.05f,.12f);break;case "sip":Cure("sip");Sound.Play("soffio",.6f);break;case "draw":Sound.Play("dado",.8f);life.Stir(t.at);break;case "dance":party=20;break;default:Sound.Play("tocco",.6f);break;}
 }
 /// <summary>Dieci alzate: a ogni spinta un colpo di reni e il tonfo dei pesi.</summary>
 System.Collections.IEnumerator Lift10(){for(int i=0;i<10;i++){player.Jolt(.12f);Sound.Play(i%2==0?"urto":"soffio",.22f);yield return new WaitForSeconds(.34f);}}
 float party;bool scope;float zoom=16;
 // ---------------------------------------------------------------- appoggiati a qualcosa: panchina, divano, cabina
 System.Func<Vector3> perch;float perchYaw,perchPitch,perchBase,perchAge,perchEnd;bool perchSit;Vector3 perchFeet;
 public bool Perched=>perch!=null;
 bool lounging;/* altezza della seduta e della pancia dei piedi, inclinazione, scorrimento, gambe giù */float seat1=.46f,hang1,recline1=46,slide1;
 string Pose1=>Mathf.RoundToInt(seat1*100)+":"+Mathf.RoundToInt(hang1*100)+":"+Mathf.RoundToInt(recline1)+":"+Mathf.RoundToInt(slide1*100);
 /// <summary>Mette un omino come chi è seduto o sdraiato davvero, anche visto da un amico.</summary>
 public static void Settle(Puppet b,string s){
  var q=(s??"").Split(':');float N(int i,float other)=>i<q.Length&&int.TryParse(q[i],out int v)?Mathf.Clamp(v,-90,120):other;
  b.move.seat=N(0,46)*.01f;b.move.hang=N(1,0)*.01f;b.move.recline=N(2,46);b.move.slide=N(3,0)*.01f;
 }
 /// <summary>Dove ci si siede su ogni mobile, nelle sue coordinate: schienale verso +z. high è la cima del cuscino, floor la pedana su cui stanno i piedi.</summary>
 static void Seat(string model,Vector3 me,out Vector3 at,out float yaw,out float high,out float floor){
  at=new Vector3(0,0,-.06f);yaw=180;high=.475f;floor=0;float x=me.x>0?1:-1,z=me.z>0?1:-1;
  switch(model){
   case "CafeSet":at=new Vector3(.74f*x,0,0);yaw=-90*x;break;
   case "PizzaTable":at=new Vector3(0,0,.98f*z);yaw=z>0?180:0;high=.485f;break;
   case "TavoloPicnic":at=new Vector3(Mathf.Clamp(me.x,-.55f,.55f),0,.8f*z);yaw=z>0?180:0;high=.465f;break;
   case "Gazebo":at=new Vector3(0,0,.88f*z);yaw=z>0?180:0;high=.6f;floor=.12f;break;
   case "Dondolo":at=new Vector3(Mathf.Clamp(Mathf.Round(me.x/.56f),-1,1)*.56f,0,-.06f);high=.585f;break;
   case "DiscoPanca":at=new Vector3(Mathf.Clamp(me.x,-1.3f,1.3f),0,-.07f);high=.54f;break;
   case "Sofa":case "sofa":at=new Vector3(Mathf.Clamp(me.x,-.45f,.45f),0,-.12f);high=.555f;break;
   case "FilaCinema":at=new Vector3(Mathf.Round(Mathf.Clamp(me.x,-1.24f,1.24f)/.62f)*.62f,0,-.06f);high=.49f;break;
   case "ParkBench":at.x=Mathf.Clamp(me.x,-.5f,.5f);break;
   case "LaundryBench":at=new Vector3(Mathf.Clamp(me.x,-.6f,.12f),0,-.02f);high=.485f;break;
  }
 }
 bool TakenSeat(Vector3 p){if(floor&&floor.Seated(p))return true;foreach(var w in crowd.people){var d=w.t.position-p;if(!w.inside&&w.body.pose==Motion.Pose.Sit&&Mathf.Abs(d.y)<1&&d.x*d.x+d.z*d.z<.52f*.52f)return true;}return false;}
 void Sit(Thing t){
  lounging=t.model=="Sunbed"||t.model=="Sdraio"||t.model=="Amaca";hang1=slide1=0;
  if(lounging){
   // il materasso e lo schienale di ognuno: lettino, tela che scende, amaca che avvolge
   var bed=t.at;if(t.model=="Sdraio"){t.turn*=Quaternion.Euler(0,180,0);seat1=.23f;recline1=56;slide1=.31f;hang1=1;}else if(t.model=="Amaca"){t.turn*=Quaternion.Euler(0,90,0);seat1=.5f;recline1=27;}else{seat1=.415f;recline1=40;}
   float a=recline1*Mathf.Deg2Rad;var eye=bed+t.turn*new Vector3(0,seat1+.19f+.76f*Mathf.Sin(a),slide1-.12f-.76f*Mathf.Cos(a));Hold(()=>eye,t.turn.eulerAngles.y,0);perchPitch=6;perchSit=true;perchFeet=bed;Send("use sit");Tell("E o un passo per alzarti");return;}
  var me=Quaternion.Inverse(t.turn)*(player.transform.position-t.at)/Mathf.Max(.1f,t.size);Seat(t.model,me,out var local,out float yaw,out float high,out float low);Vector3 Spot1(Vector3 l,float up)=>t.at+t.turn*(l*t.size)+Vector3.up*up*t.size;
  // se il posto è preso ci si mette di fianco o di fronte; se è tutto pieno, pazienza
  if(TakenSeat(Spot1(local,low))){bool free=false;foreach(float x in new[]{.5f,-.5f,0,1.24f,-1.24f}){foreach(float z in new[]{me.z,-me.z}){Seat(t.model,new Vector3(x,0,z),out local,out yaw,out high,out low);if(free=!TakenSeat(Spot1(local,low)))break;}if(free)break;}if(!free){Tell("È già occupato");return;}}
  var seat=Spot1(local,low);seat1=(high-low)*t.size;hang1=Mathf.Max(0,seat1-.46f);Hold(()=>seat+Vector3.up*(seat1+.71f),t.turn.eulerAngles.y+yaw,0);perchSit=true;perchFeet=seat;Send("use sit");Tell("E o un passo per alzarti");
 }
 void Hold(System.Func<Vector3> eye,float yaw,float lasts){perch=eye;perchBase=yaw;perchYaw=0;perchPitch=4;perchAge=0;perchEnd=lasts;perchSit=false;player.busy=player.gazing=true;}
 void Stand(){if(perch==null)return;perch=null;scope=false;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;player.eye.fieldOfView=PlayerPrefs.GetFloat("fov",60);}
 /// <summary>Vero finché si è seduti: ci si guarda attorno, un passo per alzarsi.</summary>
 bool PerchTick(Controls input,float dt){
  if(perch==null)return false;perchAge+=dt;float fine=scope?zoom/60:1;if(scope)zoom=Mathf.Clamp(zoom-input.wheel*2,6,34);perchYaw=perchSit?Mathf.Clamp(perchYaw+input.look.x*player.sensitivity,-115,115):perchYaw+input.look.x*player.sensitivity*fine;perchPitch=Mathf.Clamp(perchPitch-input.look.y*player.sensitivity*fine,-75,70);if(scope)player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,zoom,1-Mathf.Exp(-9*dt));
  if(perchSit&&perchAge>7){perchAge=0;Send("use sit");}if(perchEnd>0&&perchAge>perchEnd||perchAge>.4f&&(input.use||input.escape||perchSit&&input.move.sqrMagnitude>.2f))Stand();return true;
 }
 bool PerchView(){
  if(perch==null)return false;var eye=player.eye.transform;var look=Quaternion.Euler(perchPitch,perchBase+perchYaw,0);
  if(Third&&perchSit){
   if(!self){self=new GameObject("Il mio omino").AddComponent<Puppet>();self.mine=true;self.Build(look0);}self.Reveal(true);self.transform.SetPositionAndRotation(perchFeet,Quaternion.Euler(0,perchBase,0));self.speed=0;self.low=false;self.pose=lounging?Motion.Pose.Lounge:Motion.Pose.Sit;Settle(self,Pose1);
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
  bunk=BedOf(near);waiting=false;sleptSeen=sim.Done("slept");nap=0;napped=false;napDay=sim.Day;player.busy=player.gazing=true;napFrom=player.eye.transform.position;napLook=player.eye.transform.rotation;var bed=city.MountAt(BedKind);if(bed==Vector3.zero)bed=near.Pos;napTo=bed+Vector3.up*(sim.Has("bed1")?.92f:.52f);napUp=Quaternion.Euler(-68,napLook.eulerAngles.y+150,8);napBed=bed;napYaw=city.TurnAt(BedKind)+180;napHigh=sim.Has("bed1")?.66f:.24f;Sound.Play("passo1",.5f);
 }
 bool NapTick(Controls input,float dt){
  if(nap<0)return false;nap+=dt;if(!napped&&!startled&&!waiting&&sim.Crowded>1&&nap>1.9f){waiting=true;Send("sleep");}Doze(input);if(nap<0)return true;if(waiting)return true;
  if(nap>3.4f&&!napped){napped=true;if(sim.Crowded<2&&Send("sleep"))Rested();}
  if(startled&&nap-dt<5.15f&&nap>=5.15f){player.Jolt(1.2f);Sound.Play("soffio",.9f);}
  if(startled&&nap>6.3f){nap=-1;startled=false;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;Tell("Ti svegli di soprassalto. Penalità: "+Ui.Money(lostCash));Save();return true;}
  if(nap>7.4f){nap=-1;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;}return true;
 }
 bool NapView(){
  if(nap<0)return false;var eye=player.eye.transform;
  if(Third){ // da fuori: l'omino si stende davvero e la camera gli gira piano attorno
   if(!self){self=new GameObject("Il mio omino").AddComponent<Puppet>();self.mine=true;self.Build(look);}self.Reveal(true);bool down=nap>.5f&&nap<6.7f;self.speed=0;self.low=false;self.pose=down?Motion.Pose.Lie:Motion.Pose.Stand;self.move.seat=napHigh;self.transform.SetPositionAndRotation(down?napBed:player.transform.position,Quaternion.Euler(0,napYaw,0));
   float w=napYaw+150+nap*7;var aim=napBed+Vector3.up*.5f;var from=aim+Quaternion.Euler(0,w,0)*new Vector3(0,1.35f,2.1f);if(Physics.SphereCast(aim+Vector3.up*.5f,.15f,from-aim-Vector3.up*.5f,out var hit,(from-aim-Vector3.up*.5f).magnitude,1,QueryTriggerInteraction.Ignore))from=aim+Vector3.up*.5f+(from-aim-Vector3.up*.5f).normalized*Mathf.Max(.5f,hit.distance);eye.SetPositionAndRotation(from,Quaternion.LookRotation(aim-from));return true;
  }
  float a=Mathf.SmoothStep(0,1,nap/1.7f),b=startled?1-Mathf.Pow(1-Mathf.Clamp01((nap-5.2f)/.75f),3):Mathf.SmoothStep(0,1,(nap-6.1f)/1.2f);var lie=napTo+Vector3.up*.012f*Mathf.Sin(nap*1.6f);
  eye.SetPositionAndRotation(Vector3.Lerp(Vector3.Lerp(napFrom,lie,a),napFrom,b),Quaternion.Slerp(Quaternion.Slerp(napLook,napUp,a),napLook,b));return true;
 }
 /// <summary>Palpebre: si chiudono in due tempi, si riaprono al mattino.</summary>
 void Lids(){
  if(nap<0)return;if(waiting){int all=sim.Crowded;Ui.Veil(Ui.W/2-360,Ui.H*.4f-60,720,230,.7f);Ui.Text(Ui.W/2-400,Ui.H*.4f,sim.Abed.Count+" su "+all+" a dormire",34,Ui.Ivory,true,TextAnchor.MiddleCenter,800);Ui.Text(Ui.W/2-400,Ui.H*.4f+52,"Il giorno passa quando siete tutti a letto",17,Ui.Soft,false,TextAnchor.MiddleCenter,800);Ui.Key(Ui.W/2-50,Ui.H*.4f+96,"E","Alzati");}float shut=startled?(nap<5.15f?1:1-Mathf.SmoothStep(0,1,(nap-5.15f)/.22f)):nap<3.2f?Mathf.SmoothStep(0,1,(nap-1.5f)/.9f)*.72f-.3f*Mathf.Sin(Mathf.Clamp01((nap-2.3f)/.5f)*Mathf.PI)+.28f*Mathf.SmoothStep(0,1,(nap-2.7f)/.5f):nap<5.2f?1:1-Mathf.SmoothStep(0,1,(nap-5.2f)/1.1f);
  float h=Ui.H*.62f*Mathf.Clamp01(shut);var c=new Color(.02f,.018f,.03f,1);if(h>0)for(int i=0;i<16;i++){float w=Ui.W/16,u=(i+.5f)/8-1,bow=(1-u*u)*70*(1-Mathf.Clamp01(shut));Ui.Panel(i*w-1,-10,w+2,h-bow+10,c,0);Ui.Panel(i*w-1,Ui.H-h+bow,w+2,h+10,c,0);}
  float k=Mathf.Clamp01((nap-3.2f)*2)*Mathf.Clamp01((5.3f-nap)*2);if(k<=0)return;if(startled){Ui.Text(Ui.W/2-400,Ui.H*.44f,downText,46,Ui.A(Ui.Loss,k),true,TextAnchor.MiddleCenter,800);Ui.Text(Ui.W/2-400,Ui.H*.44f+60,"Penalità  −"+Ui.Money(lostCash),24,Ui.A(Ui.Gold,k),true,TextAnchor.MiddleCenter,800);return;}for(int i=0;i<3;i++)Ui.Text(Ui.W/2+30+i*34,Ui.H*.36f-i*30-10*Mathf.Sin(nap*2+i),"z",26+i*12,Ui.A(Ui.Soft,k*(.4f+.3f*i)),true);
  Ui.Text(Ui.W/2-400,Ui.H*.46f,Screens.Week[(sim.Day-1)%7]+", giorno "+sim.Day,46,Ui.A(Ui.Ivory,k*(napped?1:0)),true,TextAnchor.MiddleCenter,800);Ui.Text(Ui.W/2-400,Ui.H*.46f+58,"Le sette in punto",19,Ui.A(Ui.Gold,k*(napped?1:0)),true,TextAnchor.MiddleCenter,800);
 }
 // ---------------------------------------------------------------- cibo e bevande in mano
 string snack,shown0,bought;float snackAge,shownAge;Transform snackView;HandPair palm;Transform rig;static readonly HashSet<string> sips=new HashSet<string>{"coffee","spritz","energy","camomilla"};
 const float Bite=2.7f;
 /// <summary>Quanto il boccone sta sopra la mano: bicchieri poco, dolci sullo stecco molto.</summary>
 static float Lift(string id)=>id switch{"filato"=>.15f,"mela"=>.1f,"camomilla"=>.03f,"spritz"=>.125f,"gomme"=>.03f,_=>.062f};
 /// <summary>Prepara la mano e ci mette l'oggetto, nel punto e col verso giusto per quella forma.</summary>
 bool Grasp(string id){
  if(!HandPair.Ways.TryGetValue(id,out var w))return false;Release();var eye=player.eye.transform;
  if(!rig){rig=new GameObject("Mani in vista").transform;rig.SetParent(eye,false);palm=new HandPair(rig,city);}palm.Tint(look);palm.Tip=0;
  snackView=new GameObject("Oggetto in mano").transform;snackView.SetParent(rig,false);var o=city.Spawn("Food_"+id,snackView,Vector3.zero,0,w.size).transform;o.localRotation=Quaternion.Euler(w.turn);var at=w.two?new Vector3(0,w.at.y,w.at.z):w.at;o.localPosition=-(o.localRotation*(at*w.size));
  foreach(var r in o.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;if(self)self.Hold(city.Spawn("Food_"+id,transform,Vector3.zero,0,w.size*.9f));return true;
 }
 /// <summary>Una o due mani sull'oggetto, ognuna con la presa giusta per la sua forma.</summary>
 void Carry(string id,Vector3 p,Quaternion q,float dt){
  var w=HandPair.Ways[id];float span=HandPair.Span(w);bool known=HandPair.Styles.TryGetValue(w.grip,out var style);palm.Show(true);if(!w.two)palm.hands[0].gameObject.SetActive(false);
  for(int i=w.two?0:1;i<2;i++){int s=i*2-1;var arm=known?style.arm:new Vector3(.4f,-.6f,-.02f);palm.Drive(i,p+q*new Vector3(span*s,0,0),w.grip,p+new Vector3(arm.x*s,arm.y,arm.z-.48f),dt,60);}
 }
 void Release(){if(snackView)Destroy(snackView.gameObject);snackView=null;palm?.Show(false);shown0=null;if(self){self.eating=0;self.Hold(null);}}
 void Eat(string id){if(snack!=null||sim.Held(id)<1||!Grasp(id))return;snack=id;snackAge=0;Sound.Play("tocco",.5f);}
 /// <summary>Mostra per un attimo ciò che si è appena comprato o preso dalla barra.</summary>
 void Present(string id){if(snack!=null||id==null||!Grasp(id))return;shown0=id;shownAge=0;Sound.Play("tocco",.4f);}
 void SnackTick(float dt){
  if(shown0!=null&&snack==null){
   shownAge+=dt;float a=Mathf.SmoothStep(0,1,shownAge*3.6f)*(1-Mathf.SmoothStep(0,1,(shownAge-1.75f)*4)),turn=Mathf.Sin(shownAge*2.2f)*3;var way=HandPair.Ways[shown0];bool hang=way.grip==HandPair.Grip.Cup||way.grip==HandPair.Grip.Case||shown0=="loot",out3=Third;rig.gameObject.SetActive(!out3);
   var p=Vector3.Lerp(new Vector3(.26f,-.56f,.42f),new Vector3(way.two?0:.13f,hang?-.12f:shown0=="giornale"?-.3f:-.17f,way.two?.56f:.5f),a);snackView.localPosition=p;snackView.localRotation=Quaternion.Euler(0,turn,0);Carry(shown0,p,snackView.localRotation,dt);if(self)self.eating=.28f*a;if(shownAge>2.1f)Release();return;
  }
  if(snack==null)return;float before=snackAge;snackAge+=dt;bool sip=sips.Contains(snack);float t=snackAge/Bite;
  // sale, tre sorsi o tre morsi, scende
  float up=Mathf.SmoothStep(0,1,t*4.5f)*(1-Mathf.SmoothStep(0,1,(t-.86f)*7)),beat=Mathf.Clamp01((t-.2f)/.62f)*3,near1=Mathf.Pow(Mathf.Abs(Mathf.Sin(beat*Mathf.PI)),.6f)*(t>.2f&&t<.82f?1:0);
  if(Mathf.FloorToInt(Mathf.Clamp01((before/Bite-.2f)/.62f)*3+.5f)<Mathf.FloorToInt(beat+.5f))Sound.Play(sip?"bicchiere":"striscio",.3f);
  bool pair=HandPair.Ways[snack].two;var rest=new Vector3(pair?0:.24f,-.52f,.46f);var hold=Vector3.Lerp(rest,new Vector3(pair?0:.12f,-.16f,.48f),up);hold=Vector3.Lerp(hold,new Vector3(pair?0:snack=="camomilla"?.1f:.025f,-.055f-Lift(snack),.31f),near1);
  rig.gameObject.SetActive(!Third);float tip=(sip?-44:-14)*near1;palm.Tip=tip;if(snackView){snackView.localPosition=hold;snackView.localRotation=Quaternion.Euler(tip,0,0);if(!sip)snackView.localScale=Vector3.one*Mathf.Lerp(1,.5f,Mathf.Floor(beat+.5f)/3);}
  Carry(snack,hold,Quaternion.Euler(tip,0,0),dt);if(self)self.eating=Mathf.Max(up*.35f,near1);
  if(t<1)return;string id=snack;snack=null;Release();Send("eat "+id);if(id=="banana")Arm("buccia");Cure(id);if(id=="energy")boostLeft=120;
 }
 // ---------------------------------------------------------------- acqua
 void Drowned(){Stand();if(driving)Leave();player.Teleport(new Vector3(0,.3f,-46),0);News("Ops","Bagno fuori stagione","Ti risvegli nella grotta, coi vestiti stesi",Ui.Amber);soaked=1.6f;Sound.Play("striscio",.9f);}
 float soaked;
}
}
