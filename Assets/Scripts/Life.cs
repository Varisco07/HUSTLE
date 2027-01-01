using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Piccola vita di contorno: piccioni, monete che volano, fasci di luce sul Royal, segnali a terra.</summary>
public class Life:MonoBehaviour {
 class Bird {public Transform t;public Transform[] wings=new Transform[2];public Vector3 home,goal,speed;public float wait,air,phase;}
 class Bit {public Transform t;public Vector3 speed,spin;public float age,life;}
 readonly List<Bird> birds=new List<Bird>();readonly List<Bit> bits=new List<Bit>();readonly List<Transform> beams=new List<Transform>();
 Tetti walls;
 /// <summary>Dove becchettano gli stormi: sempre in strada, mai dentro un locale.</summary>
 public static readonly Vector3[] Flocks={new Vector3(-22,0,45.6f),new Vector3(-29,0,52),new Vector3(7.5f,0,71),new Vector3(-9,0,71),new Vector3(.6f,0,-20),new Vector3(30,0,28),new Vector3(-15.6f,0,17),new Vector3(197,0,68.4f),new Vector3(135,0,-12),new Vector3(190,0,12),new Vector3(3.6f,0,71)};
 /// <summary>Quanti piccioni e gabbiani stanno dentro un edificio o attraverso un tetto: deve essere sempre zero.</summary>
 public string Trapped(){foreach(var b in birds)if(walls.Blocked(b.t.position))return "piccione "+b.t.position+" casa "+b.home+" aria "+b.air;foreach(var g in gulls)if(walls.Under(g.t.position))return "gabbiano "+g.t.position+" centro "+g.center+" raggio "+g.radius+" quota "+g.high;return "";}
 City city;Transform me;System.Random random=new System.Random(31);Transform beacon,arrow;float flutter;
 float R(float a,float b)=>a+(float)random.NextDouble()*(b-a);
 public void Begin(City c,Transform player){
  city=c;me=player;walls=new Tetti(c.plan);
  foreach(var p in Flocks)
   for(int i=0;i<5;i++){
    var at=p;for(int k=0;k<12;k++){at=p+new Vector3(R(-2.4f,2.4f),0,R(-1.2f,1.2f));if(!walls.Blocked(at))break;at=p;}at.y=City.Ground(at.x,at.z);var b=new Bird{t=c.Spawn("Pigeon",transform,at,R(0,360),1.15f).transform,home=at,goal=at,wait=R(0,4),phase=R(0,9)};
    for(int k=0;k<2;k++){var w=new GameObject("Ala").transform;w.SetParent(b.t,false);w.localPosition=new Vector3((k*2-1)*.045f,.165f,.01f);var q=c.Spawn("PigeonWing",w,Vector3.zero,0).transform;q.localScale=new Vector3(k*2-1,1,1);b.wings[k]=w;}
    birds.Add(b);
   }
  Machinery();
  beacon=c.Spawn("Beacon",transform,Vector3.zero,0).transform;arrow=c.Spawn("Arrow",transform,Vector3.zero,0).transform;Mark(null,false);
 }
 // ---------------------------------------------------------------- ruota panoramica e lavatrici
 Transform hub;readonly Transform[] cabins=new Transform[12];float wheelSize=1,wheelTurn;const float Radius=11,Degrees=7.5f;
 public float Turn=>360/Degrees;public float WheelYaw=>hub?hub.eulerAngles.y:0;
 /// <summary>Pale del mulino, col vento che cambia, e lanterna del faro: il fascio si accende di notte.</summary>
 readonly List<Transform> sails=new List<Transform>();Transform lantern;GameObject ray;
 void Winds(float dt){
  float wind=16+7*Mathf.Sin(Time.time*.13f)+3*Mathf.Sin(Time.time*.41f);foreach(var s in sails)if(s)s.Rotate(0,0,wind*dt,Space.Self);
  if(lantern){lantern.Rotate(0,24*dt,0,Space.Self);if(ray&&ray.activeSelf!=city.night)ray.SetActive(city.night);}
 }
 class Tub {public Transform drum;public Vector3 at;public float left,speed;public int seed;}
 readonly List<Tub> tubs=new List<Tub>();
 void Machinery(){
  string[] tones={"CarA","CarB","CarC","CarF","CarG","CarE"};int n=0;
  foreach(var i in city.plan.items){
   var turn=Quaternion.Euler(0,i.r,0);var at=new Vector3(i.x,i.y,i.z);
   if(i.m=="FerrisWheel"&&!hub){
    wheelSize=i.s;hub=new GameObject("Ruota").transform;hub.SetParent(transform,false);hub.SetPositionAndRotation(at+Vector3.up*14.2f*i.s,turn);city.Spawn("FerrisRim",hub,Vector3.zero,0,i.s);
    for(int k=0;k<12;k++)cabins[k]=city.Spawn("FerrisCabin",transform,Vector3.zero,i.r,i.s,tones[k%tones.Length]).transform;
   }else if(i.m=="Windmill"){var o=new GameObject("Pale").transform;o.SetParent(transform,false);o.SetPositionAndRotation(at+turn*new Vector3(0,8.15f,-2.75f)*i.s,turn);city.Spawn("PaleMulino",o,Vector3.zero,0,i.s);sails.Add(o);
   }else if(i.m=="Faro"){lantern=new GameObject("Lanterna").transform;lantern.SetParent(transform,false);lantern.position=at+Vector3.up*13.1f*i.s;city.Spawn("LampadaFaro",lantern,Vector3.zero,0,i.s);ray=city.Spawn("RaggioFaro",lantern,Vector3.zero,0,i.s);foreach(var r in ray.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
   }else if(i.m=="LottoWheel"){var o=city.Spawn("LottoDrum",transform,at+Vector3.up*1.36f,i.r).transform;foreach(var w in o.GetComponentsInChildren<Transform>())w.gameObject.layer=1;urns.Add(o);
   }else if(i.m=="Washer"){var d=new GameObject("Bucato").transform;d.SetParent(transform,false);d.SetPositionAndRotation(at+turn*new Vector3(0,.59f,-.27f),turn);var q=city.Spawn("Drum",d,Vector3.zero,0);foreach(var w in q.GetComponentsInChildren<Transform>())w.gameObject.layer=1;tubs.Add(new Tub{drum=d,at=at,seed=n++});}
  }
 }
 /// <summary>Metà delle macchine lavora sempre quando la lavanderia è aperta; quella avviata dal giocatore gira per un po'.</summary>
 public void Launder(float minute,bool open){
  float dt=Time.deltaTime;foreach(var t in tubs){t.left-=dt;bool on=t.left>0||open&&(t.seed*7+(int)(minute/40))%5<3;float wave=Mathf.Sin(Time.time*.7f+t.seed)>.55f?1050:300;t.speed=Mathf.MoveTowards(t.speed,on?wave:0,dt*420);if(t.speed>1&&(t.at-me.position).sqrMagnitude<900)t.drum.Rotate(0,0,t.speed*dt,Space.Self);}
 }
 readonly List<Transform> urns=new List<Transform>();float stir;/// <summary>L'urna del lotto gira piano, veloce quando si gioca.</summary>
 public void Stir(Vector3 at)=>stir=4;
 public void Spin(Vector3 at){foreach(var t in tubs)if((t.at-at).sqrMagnitude<.1f)t.left=40;}
 Vector3 Pivot(int k){float a=(wheelTurn+k*30)*Mathf.Deg2Rad;return hub.TransformPoint(new Vector3(Mathf.Cos(a),Mathf.Sin(a),0)*Radius*wheelSize);}
 /// <summary>Cabina che sta per arrivare in basso: è quella su cui si sale.</summary>
 public int Lowest(){int best=0;for(int k=1;k<12;k++)if(Pivot(k).y<Pivot(best).y)best=k;return best;}
 public Vector3 Seat(int k)=>hub?Pivot(k)+Vector3.down*1.22f*wheelSize:me.position+Vector3.up*1.6f;
 void Wheel(float dt){stir=Mathf.MoveTowards(stir,0,dt);foreach(var u in urns)if((u.position-me.position).sqrMagnitude<500)u.Rotate(Mathf.Lerp(16,520,Mathf.Clamp01(stir)*Mathf.Clamp01(stir))*dt,0,0,Space.Self);if(!hub)return;wheelTurn=Mathf.Repeat(wheelTurn+dt*Degrees,360);hub.GetChild(0).localRotation=Quaternion.Euler(0,0,wheelTurn);for(int k=0;k<12;k++){cabins[k].position=Pivot(k);cabins[k].rotation=Quaternion.Euler(0,hub.eulerAngles.y,2.4f*Mathf.Sin(Time.time*.9f+k));}}
 /// <summary>Freccia sospesa sulla destinazione, con anello se bisogna fermarsi lì.</summary>
 public void Mark(Vector3? at,bool ring){
  bool on=at.HasValue;if(arrow.gameObject.activeSelf!=on)arrow.gameObject.SetActive(on);if(beacon.gameObject.activeSelf!=(on&&ring))beacon.gameObject.SetActive(on&&ring);if(!on)return;
  var p=at.Value;p.y=City.Ground(p.x,p.z);float far=Mathf.Clamp((p-me.position).magnitude/26,1,4);beacon.position=p;beacon.localScale=Vector3.one*(1.3f+.12f*Mathf.Sin(Time.time*3));
  arrow.position=p+Vector3.up*(ring?1.9f:4.2f)+Vector3.up*(.22f*Mathf.Sin(Time.time*2.6f));arrow.rotation=Quaternion.Euler(0,Time.time*80,0);arrow.localScale=Vector3.one*far;
 }
 /// <summary>Freccia del tutorial: esattamente sopra la cosa da usare, piccola da vicino, visibile da lontano.</summary>
 public void Point(Vector3 at){if(!arrow.gameObject.activeSelf)arrow.gameObject.SetActive(true);if(beacon.gameObject.activeSelf)beacon.gameObject.SetActive(false);float far=(at-me.position).magnitude;arrow.position=at+Vector3.up*(.1f+.13f*Mathf.Sin(Time.time*3.4f));arrow.rotation=Quaternion.Euler(0,Time.time*110,0);arrow.localScale=Vector3.one*Mathf.Lerp(.42f,3.4f,Mathf.InverseLerp(4,90,far));}
 class Gull {public Transform t;public Transform[] wings=new Transform[2];public Vector3 center;public float radius,high,speed,phase;}
 readonly List<Gull> gulls=new List<Gull>();readonly List<(Transform t,Vector3 at,Quaternion turn,float k)> hulls=new List<(Transform,Vector3,Quaternion,float)>();readonly Transform[] mist=new Transform[14];
 /// <summary>Barche che dondolano, gabbiani in volo sulla baia, vapore ai piedi della cascata.</summary>
 void Sea(float dt){
  if(hulls.Count==0&&city.afloat.Count>0){
   foreach(var a in city.afloat)hulls.Add((a,a.position,a.rotation,a.name=="NoteBuoy"?2.2f:1));
   for(int i=0;i<9;i++){var (center,radius,high)=walls.Loop(R);var g=new Gull{t=city.Spawn("Pigeon",transform,Vector3.zero,0,1.9f,null).transform,center=center,radius=radius,high=high,speed=R(5,8)*(i%2==0?1:-1),phase=R(0,6.28f)};foreach(var r in g.t.GetComponentsInChildren<Renderer>())Pale(r);for(int k=0;k<2;k++){var w=new GameObject("Ala").transform;w.SetParent(g.t,false);w.localPosition=new Vector3((k*2-1)*.045f,.165f,.01f);var q=city.Spawn("PigeonWing",w,Vector3.zero,0).transform;q.localScale=new Vector3((k*2-1)*1.7f,1,1.15f);foreach(var r in q.GetComponentsInChildren<Renderer>())Pale(r);g.wings[k]=w;}gulls.Add(g);}
   for(int i=0;i<mist.Length;i++){var o=GameObject.CreatePrimitive(PrimitiveType.Sphere);Destroy(o.GetComponent<Collider>());o.name="Vapore";o.transform.SetParent(transform,false);var r=o.GetComponent<Renderer>();r.sharedMaterial=city.Mat("Cloud");r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;mist[i]=o.transform;}
  }
  float t=Time.time;foreach(var (h,at,turn,k) in hulls){if(!h||(at-me.position).sqrMagnitude>150*150)continue;float p=at.x*.7f+at.z;h.position=at+Vector3.up*(.07f*k*Mathf.Sin(t*1.05f+p)+.03f*Mathf.Sin(t*2.3f+p));h.rotation=turn*Quaternion.Euler(1.5f*k*Mathf.Sin(t*.8f+p),1.2f*Mathf.Sin(t*.31f+p),2.6f*k*Mathf.Sin(t*.95f+p*1.7f));}
  foreach(var g in gulls){g.phase+=g.speed/g.radius*dt;var p=g.center+new Vector3(Mathf.Cos(g.phase)*g.radius,g.high+1.6f*Mathf.Sin(t*.5f+g.radius),Mathf.Sin(g.phase)*g.radius*.7f);var d=p-g.t.position;if(d.sqrMagnitude>1e-6f&&d.sqrMagnitude<9)g.t.rotation=Quaternion.LookRotation(d)*Quaternion.Euler(0,0,g.speed>0?16:-16);g.t.position=p;float beat=Mathf.Sin(t*.9f+g.radius)>.1f?Mathf.Sin(t*11+g.phase*3)*30:7;for(int k=0;k<2;k++)g.wings[k].localRotation=Quaternion.Euler(0,0,(k*2-1)*beat);}
  for(int i=0;i<mist.Length;i++){if(!mist[i])continue;float u=Mathf.Repeat(t*.16f+i/(float)mist.Length,1),x=90.8f+5.4f*Mathf.Sin(i*2.4f);mist[i].position=new Vector3(x+Mathf.Sin(t*.4f+i)*.5f,-1.3f+u*3.4f,-55.2f+1.3f*Mathf.Cos(i*1.7f)+u*2.2f);mist[i].localScale=new Vector3(1.6f,1.1f,1.4f)*(1.1f*Mathf.Sin(u*Mathf.PI)+.05f);}
 }
 Material plume;void Pale(Renderer r){if(!plume){plume=new Material(city.Mat("White"));plume.SetColor("_BaseColor",new Color(.93f,.94f,.96f));}var l=r.sharedMaterials;for(int i=0;i<l.Length;i++)if(l[i]&&l[i].name.StartsWith("Feather"))l[i]=plume;r.sharedMaterials=l;}
 class Ripple {public LineRenderer line;public float age;public Vector3 at;public Color tone;}
 readonly List<Ripple> ripples=new List<Ripple>();Material glow;
 /// <summary>Onda luminosa che si allarga sul tavolo: è l'impulso che parte.</summary>
 public void Wave(Vector3 at,Color tone){
  if(!glow){glow=new Material(city.Mat("Beam"));glow.SetColor("_BaseColor",new Color(1,1,1,.8f));}
  for(int k=0;k<3;k++){var o=new GameObject("Onda");o.transform.SetParent(transform,false);var l=o.AddComponent<LineRenderer>();l.material=glow;l.material.SetColor("_EmissionColor",tone*2.2f);l.material.SetColor("_BaseColor",new Color(tone.r,tone.g,tone.b,.8f));l.useWorldSpace=true;l.loop=true;l.positionCount=40;l.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;ripples.Add(new Ripple{line=l,age=-k*.09f,at=at,tone=tone});}
 }
 void Ripples(float dt){for(int i=ripples.Count-1;i>=0;i--){var r=ripples[i];r.age+=dt;float t=r.age/.55f;if(t>1){Destroy(r.line.material);Destroy(r.line.gameObject);ripples.RemoveAt(i);continue;}r.line.enabled=t>0;if(t<=0)continue;float e=1-(1-t)*(1-t),q=.05f+.5f*e;r.line.widthMultiplier=.022f*(1-t);for(int k=0;k<40;k++){float a=k*Mathf.PI*2/40;r.line.SetPosition(k,r.at+new Vector3(Mathf.Cos(a)*q,.006f+.03f*Mathf.Sin(a*6+t*9)*(1-t),Mathf.Sin(a)*q));}}}
 /// <summary>Una moneta lanciata ad arco da un punto a un altro.</summary>
 public void Toss(Vector3 from,Vector3 to){const float time=.85f;var c=city.Spawn("Coin",transform,from,0,.42f).transform;bits.Add(new Bit{t=c,speed=(to-from)/time+Vector3.up*(8.5f*time*.5f),spin=new Vector3(720,90,0),life=time});}
 class Fluff {public Transform t;public Vector3 speed;public float age,life,size;}readonly List<Fluff> fluff=new List<Fluff>();Mesh round;
 /// <summary>Sbuffi di polvere da fumetto: palline che si gonfiano, rallentano e spariscono.</summary>
 public void Puff(Vector3 at,int count,float size=.16f,float push=1.4f){
  if(!round){var probe=GameObject.CreatePrimitive(PrimitiveType.Sphere);round=probe.GetComponent<MeshFilter>().sharedMesh;Destroy(probe);}
  for(int i=0;i<count&&fluff.Count<48;i++){var o=new GameObject("Sbuffo",typeof(MeshFilter),typeof(MeshRenderer));o.transform.SetParent(transform,false);o.GetComponent<MeshFilter>().sharedMesh=round;var r=o.GetComponent<MeshRenderer>();r.sharedMaterial=city.Mat("Cream");r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;float a=i*Mathf.PI*2/count+R(-.3f,.3f);o.transform.position=at+new Vector3(Mathf.Cos(a),.1f,Mathf.Sin(a))*.12f;o.transform.localScale=Vector3.zero;fluff.Add(new Fluff{t=o.transform,speed=new Vector3(Mathf.Cos(a)*push,R(.3f,.9f),Mathf.Sin(a)*push),life=R(.38f,.62f),size=size*R(.6f,1.25f)});}
 }
 void Fluffs(float dt){for(int i=fluff.Count-1;i>=0;i--){var f=fluff[i];f.age+=dt;float u=f.age/f.life;if(u>=1){Destroy(f.t.gameObject);fluff.RemoveAt(i);continue;}f.speed*=1-Mathf.Min(1,4.5f*dt);f.t.position+=f.speed*dt;f.t.localScale=Vector3.one*f.size*Mathf.Sin(Mathf.Pow(u,.45f)*Mathf.PI);}}
 public void Burst(Vector3 at,int coins,int bills){
  for(int i=0;i<coins+bills&&bits.Count<90;i++){bool bill=i>=coins;var t=city.Spawn(bill?"Bill":"Coin",transform,at,R(0,360),bill?1:.42f).transform;bits.Add(new Bit{t=t,speed=new Vector3(R(-1.3f,1.3f),R(1.7f,3.4f)*(bill?.75f:1),R(-.9f,1.1f)),spin=new Vector3(R(-500,500),R(-300,300),R(-500,500)),life=bill?R(1.8f,2.8f):R(1,1.7f)});}
 }
 void Update(){
  if(!city)return;float dt=Time.deltaTime;flutter-=dt;Fluffs(dt);Ripples(dt);Wheel(dt);Sea(dt);
  for(int i=bits.Count-1;i>=0;i--){
   var b=bits[i];b.age+=dt;if(b.age>b.life){Destroy(b.t.gameObject);bits.RemoveAt(i);continue;}
   bool bill=b.life>1.75f;b.speed+=Vector3.down*(bill?2.6f:8.5f)*dt;if(bill)b.speed*=1-1.6f*dt;b.t.position+=b.speed*dt;b.t.Rotate(b.spin*dt,Space.Self);if(b.age>b.life-.25f)b.t.localScale*=1-6*dt;
  }
  foreach(var b in birds){
   var p=b.t.position;var away=p-me.position;away.y=0;float d2=away.sqrMagnitude;if(d2>60*60)continue;
   if(b.air<=0&&d2<11&&me.gameObject.activeInHierarchy){b.air=R(7,12);b.speed=away.normalized*R(2,3.4f)+new Vector3(R(-1,1),R(2.6f,3.8f),R(-1,1));if(flutter<0){flutter=1.2f;Sound.At("ali",p,me.position,.7f,16);}}
   if(b.air>0){
    b.air-=dt;bool back=b.air<3.2f;var to=back?b.home+Vector3.up*Mathf.Max(0,(b.air-.4f)*2.4f):p+b.speed;if(back)b.speed=Vector3.Lerp(b.speed,(to-p)*1.6f,dt*2.5f);else if(p.y>9)b.speed.y=Mathf.Lerp(b.speed.y,0,dt*2);
    p=walls.Glide(p,ref b.speed,dt);if(b.air<=0){p=b.home;b.goal=p;}b.t.position=p;var flat=b.speed;flat.y*=.3f;if(flat.sqrMagnitude>.01f)b.t.rotation=Quaternion.Slerp(b.t.rotation,Quaternion.LookRotation(flat),dt*6);
    float flap=Mathf.Sin((Time.time+b.phase)*34)*58;for(int k=0;k<2;k++)b.wings[k].localRotation=Quaternion.Euler(0,0,(k*2-1)*flap);continue;
   }
   for(int k=0;k<2;k++)b.wings[k].localRotation=Quaternion.Euler(0,0,(k*2-1)*-72);
   b.wait-=dt;var step=b.goal-p;step.y=0;
   if(step.sqrMagnitude>.004f&&walls.Blocked(p+step.normalized*Mathf.Min(step.magnitude,.42f*dt)))b.goal=p;
   else if(step.sqrMagnitude>.004f){p+=step.normalized*Mathf.Min(step.magnitude,.42f*dt);p.y=b.home.y;b.t.position=p;b.t.rotation=Quaternion.Slerp(b.t.rotation,Quaternion.LookRotation(step)*Quaternion.Euler(Mathf.Sin(Time.time*17+b.phase)*5,0,0),dt*8);}
   else{float peck=Mathf.Max(0,Mathf.Sin(Time.time*6+b.phase*3))*(Mathf.Sin(Time.time*.7f+b.phase)>0?34:0);b.t.rotation=Quaternion.Euler(peck,b.t.eulerAngles.y,0);if(b.wait<0){b.wait=R(1.5f,5);b.goal=b.home+new Vector3(R(-1.5f,1.5f),0,R(-1.1f,1.1f));if(walls.Blocked(b.goal))b.goal=b.home;}}
  }
  Winds(dt);for(int i=0;i<beams.Count;i++){bool on=city.night;if(beams[i].gameObject.activeSelf!=on)beams[i].gameObject.SetActive(on);if(on)beams[i].rotation=Quaternion.Euler(24+9*Mathf.Sin(Time.time*.31f+i*2),Time.time*(i==0?13:-16)+i*140,0);}
 }
}
}
