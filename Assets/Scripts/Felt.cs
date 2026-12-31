using System;
using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Carte, fiche e dadi veri su un tavolo: volano dalla mano del croupier e restano dove cadono. Coordinate del tavolo.</summary>
public sealed class Felt {
 class Flight {public Transform t;public Vector3 a,b;public Quaternion qa,qb;public float wait,age,time,arc,spins;public string sound;public bool begun;public Action land;}
 readonly City city;readonly Transform table;readonly List<Flight> air=new List<Flight>();readonly List<GameObject> all=new List<GameObject>();
 public bool Busy=>air.Count>0;
 /// <summary>Qualcosa parte: il croupier allunga il braccio verso quel punto.</summary>
 public Action<Vector3,float> handed;
 public Felt(City c,Transform t){city=c;table=t;}
 // ---------------------------------------------------------------- materiali e forme
 static readonly Dictionary<string,Material> prints=new Dictionary<string,Material>();static readonly Dictionary<int,Mesh> faces=new Dictionary<int,Mesh>();
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear0(){prints.Clear();faces.Clear();}
 public static Material Print(City city,string name){
  if(prints.TryGetValue(name,out var m)&&m)return m;var p=Ui.Icon(name);if(p)p.wrapMode=TextureWrapMode.Repeat;
  m=new Material(city.Mat("Cream")){name=name};m.SetColor("_BaseColor",Color.white);m.SetTexture("_BaseMap",p);m.SetFloat("_Smoothness",.34f);prints[name]=m;return m;
 }
 public const float W=.115f,D=.161f;
 static Mesh Face(int id){
  if(faces.TryGetValue(id,out var mesh)&&mesh)return mesh;var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var tri=new List<int>();
  for(int side=0;side<2;side++){
   float y=side==0?.0007f:-.0007f;int col=side==0?id%13:0,row=side==0?id/13:4,first=v.Count;v.Add(new Vector3(0,y,0));uv.Add(new Vector2((col+.5f)/13,1-(row+.5f)/5));n.Add(side==0?Vector3.up:Vector3.down);
   const int k=5;const float r=.009f;int count=4*(k+1);
   for(int c=0;c<4;c++)for(int i=0;i<=k;i++){float a=(c*90+90f*i/k)*Mathf.Deg2Rad;float sx=c==0||c==3?1:-1,sz=c<2?1:-1;var p=new Vector3(sx*(W/2-r)+r*Mathf.Cos(a),y,sz*(D/2-r)+r*Mathf.Sin(a));v.Add(p);n.Add(side==0?Vector3.up:Vector3.down);float u=p.x/W+.5f;uv.Add(new Vector2((col+(side==0?u:1-u))/13,1-(row+.5f-p.z/D)/5));}
   for(int i=0;i<count;i++){int a=first+1+i,b=first+1+(i+1)%count;if(side==0)tri.AddRange(new[]{first,b,a});else tri.AddRange(new[]{first,a,b});}
  }
  mesh=new Mesh{name="Carta "+id};mesh.SetVertices(v);mesh.SetNormals(n);mesh.SetUVs(0,uv);mesh.SetTriangles(tri,0);faces[id]=mesh;return mesh;
 }
 // ---------------------------------------------------------------- pezzi
 GameObject Piece(string name){var o=new GameObject(name){layer=1};o.transform.SetParent(table,false);all.Add(o);return o;}
 void Fly(Transform t,Vector3 b,Quaternion q,float wait,float time,float arc,string sound,Action land=null,float spins=0){
  foreach(var f in air)if(f.t==t){f.land?.Invoke();f.land=null;f.t=null;}air.Add(new Flight{t=t,a=t.localPosition,b=b,qa=t.localRotation,qb=q,wait=wait,time=time,arc=arc,sound=sound,land=land,spins=spins});
 }
 public static Quaternion Lay(float yaw,bool up)=>Quaternion.Euler(0,yaw,0)*(up?Quaternion.identity:Quaternion.Euler(0,0,180));
 /// <summary>Dal sabot al posto, scoperta o coperta.</summary>
 public Transform Card(int id,Vector3 from,Vector3 to,float yaw,bool up,float wait,float grow=1){
  var o=Piece("Carta");o.AddComponent<MeshFilter>().sharedMesh=Face(id);o.AddComponent<MeshRenderer>().sharedMaterial=Print(city,"g_carte");var t=o.transform;t.localPosition=from;t.localRotation=Lay(yaw+70,false);t.localScale=Vector3.one*grow;o.GetComponent<Renderer>().enabled=wait<=0;
  Fly(t,to,Lay(yaw,up),wait,.42f,.09f,"carta");return t;
 }
 public void Flip(Transform t,float yaw,float wait){Fly(t,t.localPosition,Lay(yaw,true),wait,.38f,.13f,"carta");}
 public void Move(Transform t,Vector3 to,float wait,float time=.5f,string sound="carta",Action land=null){if(t)Fly(t,to,t.localRotation,wait,time,.05f,sound,land);}
 static readonly (int value,string tone)[] worth={(500,"Purple"),(100,"Black"),(50,"Orange"),(25,"Green"),(10,"Blue"),(5,"Red"),(1,"White")};
 /// <summary>Pila di fiche dal valore dato; oltre le dodici si affianca un'altra colonna.</summary>
 public Transform Stack(int value,Vector3 from,Vector3 to,float wait,string sound="moneta"){
  var o=Piece("Fiche");var t=o.transform;int n=0;foreach(var (w,tone) in worth)while(value>=w&&n<48){value-=w;var c=city.Spawn("Chip",t,new Vector3(n/12%2*.082f,n%12*.0102f,n/24*.082f),n*37%360,1,tone);foreach(var q in c.GetComponentsInChildren<Transform>())q.gameObject.layer=1;n++;}
  t.localPosition=from;if((from-to).sqrMagnitude>1e-6f)Fly(t,to,Quaternion.identity,wait,.5f,.06f,sound);return t;
 }
 public Transform Die(Vector3 from,Vector3 to,int face,float yaw,float wait){
  var o=Piece("Dado");city.Spawn("Dado",o.transform,Vector3.zero,0);var t=o.transform;t.localPosition=from;var top=face switch{1=>Quaternion.identity,6=>Quaternion.Euler(180,0,0),2=>Quaternion.Euler(90,0,0),5=>Quaternion.Euler(-90,0,0),3=>Quaternion.Euler(0,0,90),_=>Quaternion.Euler(0,0,-90)};
  Fly(t,to,Quaternion.Euler(0,yaw,0)*top,wait,1.15f,.3f,"dado",null,3);return t;
 }
 public void Remove(Transform t){if(!t)return;air.RemoveAll(f=>f.t==t);all.Remove(t.gameObject);UnityEngine.Object.Destroy(t.gameObject);}
 public void Clear(){air.Clear();foreach(var o in all)if(o)UnityEngine.Object.Destroy(o);all.Clear();}
 public void Tick(float dt){
  for(int i=0;i<air.Count;i++){
   var f=air[i];if(!f.t){air.RemoveAt(i--);continue;}if((f.wait-=dt)>0)continue;
   if(!f.begun){f.begun=true;f.a=f.t.localPosition;foreach(var r in f.t.GetComponentsInChildren<Renderer>())r.enabled=true;if(f.sound!=null)Sound.Play(f.sound,.6f);handed?.Invoke(f.b,f.time);}
   f.age+=dt;float u=Mathf.Clamp01(f.age/f.time),e=1-(1-u)*(1-u)*(1-u);var p=Vector3.Lerp(f.a,f.b,e);
   if(f.spins>0){ // il dado rimbalza tre volte prima di fermarsi
    float hop=Mathf.Abs(Mathf.Sin(Mathf.PI*3*Mathf.Pow(u,.8f)))*(1-u)*(1-u);p.y=Mathf.Lerp(f.a.y,f.b.y,Mathf.Clamp01(u*5))+f.arc*hop;f.t.localRotation=Quaternion.Slerp(Quaternion.Euler(u*760+40,u*320,u*540)*f.qb,f.qb,Mathf.SmoothStep(0,1,(u-.62f)/.38f));
   }else{p.y+=f.arc*Mathf.Sin(u*Mathf.PI);f.t.localRotation=Quaternion.Slerp(f.qa,f.qb,Mathf.SmoothStep(0,1,u));}
   f.t.localPosition=p;if(u>=1){air.RemoveAt(i--);f.land?.Invoke();}
  }
 }
}
/// <summary>Ruota della roulette: rotore che gira sempre, pallina che corre sul bordo e cade nella casella.</summary>
public sealed class RouletteWheel:MonoBehaviour {
 Transform rotor,ball;float turn,speed=16,age=-1,start,goal;int landed;Action done;const float Time0=6.4f;public bool Spinning=>age>=0;
 public static readonly Vector3 Center=new Vector3(-1,1,0);
 public void Begin(City city){
  rotor=new GameObject("Rotore").transform;rotor.SetParent(transform,false);rotor.localPosition=Center;
  var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var tri=new List<int>();const int k=74;float[] r={.02f,.25f,.262f,.335f,.41f},y={.012f,.012f,.004f,.01f,.034f};
  for(int j=0;j<r.Length;j++)for(int i=0;i<=k;i++){float a=i*2*Mathf.PI/k;v.Add(new Vector3(r[j]*Mathf.Sin(a),y[j],r[j]*Mathf.Cos(a)));n.Add(new Vector3(-Mathf.Sin(a)*.2f*(j>2?1:0),1,-Mathf.Cos(a)*.2f*(j>2?1:0)).normalized);uv.Add(new Vector2(.5f+.5f*r[j]/.416f*Mathf.Sin(a),.5f+.5f*r[j]/.416f*Mathf.Cos(a)));}
  for(int j=0;j+1<r.Length;j++)for(int i=0;i<k;i++){int a=j*(k+1)+i,b=a+1,c=a+k+1,d=c+1;tri.AddRange(new[]{a,c,d,a,d,b});}
  Sheet("Caselle",rotor,v,n,uv,tri,Felt.Print(city,"g_ruota"));city.Spawn("RouletteHub",rotor,Vector3.up*.012f,0);
  ball=GameObject.CreatePrimitive(PrimitiveType.Sphere).transform;Destroy(ball.GetComponent<Collider>());ball.name="Pallina";ball.SetParent(transform,false);ball.localScale=Vector3.one*.03f;ball.GetComponent<Renderer>().sharedMaterial=city.Mat("White");
  // panno stampato, leggibile dal lato dei giocatori
  Sheet("Panno",transform,new List<Vector3>{new Vector3(-.36f,.9395f,-.39f),new Vector3(-.36f,.9395f,.39f),new Vector3(1.46f,.9395f,.39f),new Vector3(1.46f,.9395f,-.39f)},new List<Vector3>{Vector3.up,Vector3.up,Vector3.up,Vector3.up},new List<Vector2>{new Vector2(0,0),new Vector2(0,1),new Vector2(1,1),new Vector2(1,0)},new List<int>{0,1,2,0,2,3},Felt.Print(city,"g_panno"));
  turn=UnityEngine.Random.value*360;landed=UnityEngine.Random.Range(0,37);foreach(var t in GetComponentsInChildren<Transform>())t.gameObject.layer=1;
 }
 public static void Sheet(string name,Transform parent,List<Vector3> v,List<Vector3> n,List<Vector2> uv,List<int> tri,Material m){
  var mesh=new Mesh{name=name};mesh.SetVertices(v);mesh.SetNormals(n);mesh.SetUVs(0,uv);mesh.SetTriangles(tri,0);var o=new GameObject(name);o.transform.SetParent(parent,false);o.AddComponent<MeshFilter>().sharedMesh=mesh;o.AddComponent<MeshRenderer>().sharedMaterial=m;
 }
 static float Slot(int n)=>Array.IndexOf(Games.Wheel,n)*360f/37;
 public void Spin(int n,Action end){landed=n;done=end;age=0;speed=150;Sound.Play("roulette",.9f);}
 void Update(){
  float dt=Time.deltaTime;if(!rotor||Camera.main&&(Camera.main.transform.position-transform.position).sqrMagnitude>900)return;
  speed=Mathf.MoveTowards(speed,16,dt*22);turn=Mathf.Repeat(turn-speed*dt,360);rotor.localRotation=Quaternion.Euler(0,turn,0);
  float angle=turn+Slot(landed),radius=.338f,y=.026f;
  if(age>=0){
   age+=dt;float u=Mathf.Clamp01(age/Time0),k=1-Mathf.Pow(1-u,2.6f);angle-=360*9*(1-k);
   // corre sul bordo, poi scende a spirale e rimbalza fra le caselle
   float down=Mathf.SmoothStep(0,1,(u-.6f)/.3f);radius=Mathf.Lerp(.475f,.338f,down);y=Mathf.Lerp(.09f,.026f,down)+(u>.7f?.05f*Mathf.Abs(Mathf.Sin((u-.7f)*46))*(1-u)/.3f:0);
   if(u>=1){age=-1;var f=done;done=null;f?.Invoke();}
  }
  float a=angle*Mathf.Deg2Rad;ball.localPosition=Center+new Vector3(radius*Mathf.Sin(a),y,radius*Mathf.Cos(a));
 }
}
/// <summary>Rulli e leva di una slot: girano sulla macchina, davanti agli occhi. Da soli, ogni tanto, per chi passa.</summary>
public sealed class Reels:MonoBehaviour {
 readonly Renderer[] strips=new Renderer[3];readonly float[] at=new float[3],from=new float[3];readonly int[] symbol={0,0,0};Transform lever;MaterialPropertyBlock block;float age=-1,idle,flashing;Action done;Light glow;bool mine;
 public bool Spinning=>age>=0;
 public void Begin(City city){
  block=new MaterialPropertyBlock();const float R=.3f,Pitch=.3f;const int k=12;
  for(int i=0;i<3;i++){
   var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var tri=new List<int>();
   for(int j=0;j<=k;j++){float a=Mathf.Lerp(-44,50,j/(float)k)*Mathf.Deg2Rad;for(int s=0;s<2;s++){v.Add(new Vector3((s-.5f)*.182f,R*Mathf.Sin(a),-R*Mathf.Cos(a)));n.Add(new Vector3(0,Mathf.Sin(a),-Mathf.Cos(a)));uv.Add(new Vector2(s,R*a/Pitch/6));}}
   for(int j=0;j<k;j++){int a=j*2;tri.AddRange(new[]{a,a+2,a+3,a,a+3,a+1});}
   var h=new GameObject("Rullo").transform;h.SetParent(transform,false);h.localPosition=new Vector3(-.198f+i*.198f,1.41f,.075f);h.localRotation=Quaternion.Euler(-7,0,0);RouletteWheel.Sheet("Rullo",h,v,n,uv,tri,Felt.Print(city,"g_rulli"));strips[i]=h.GetComponentInChildren<Renderer>();symbol[i]=UnityEngine.Random.Range(0,6);at[i]=Row(symbol[i]);
  }
  lever=city.Spawn("SlotLever",transform,new Vector3(.41f,1.15f,-.05f),0).transform;idle=UnityEngine.Random.Range(3f,25f);foreach(var t in GetComponentsInChildren<Transform>())t.gameObject.layer=1;Paint();
 }
 static float Row(int s)=>1-(s+.5f)/6;
 void Paint(){for(int i=0;i<3;i++){block.SetVector("_BaseMap_ST",new Vector4(1,1,0,Mathf.Repeat(at[i],1)));strips[i].SetPropertyBlock(block);}}
 public Vector3 Knob=>lever.TransformPoint(new Vector3(.03f,.42f,-.045f));
 public void Spin(int[] goal,Action end,bool player=true){if(age>=0)return;mine=player;done=end;age=0;for(int i=0;i<3;i++){symbol[i]=goal[i];from[i]=Mathf.Repeat(at[i],1);}}
 public void Win(){flashing=2.4f;}
 /// <summary>Qualcuno al posto ha tirato la leva.</summary>
 public void Idle(){if(age<0)idle=0;}
 void Update(){
  if(!lever||Camera.main&&(Camera.main.transform.position-transform.position).sqrMagnitude>196)return;float dt=Time.deltaTime;
  if(age<0){if((idle-=dt)<0){idle=UnityEngine.Random.Range(14f,48f);Spin(Games.Spin(new System.Random(UnityEngine.Random.Range(0,99999))),null,false);}}
  else{
   age+=dt;float pull=Mathf.Clamp01(age/.28f)*(1-Mathf.SmoothStep(0,1,(age-.4f)/.5f));lever.localRotation=Quaternion.Euler(-72*pull,0,0);bool rolling=false;
   for(int i=0;i<3;i++){
    float length=1.5f+i*.55f,u=Mathf.Clamp01((age-.2f)/length),k=1-Mathf.Pow(1-u,2.2f),travel=5+i*2+Mathf.Repeat(Row(symbol[i])-from[i],1);bool was=at[i]<from[i]+travel-.0001f;
    // ogni rullo si ferma con un piccolo contraccolpo
    at[i]=from[i]+travel*k+(u>=1?.012f*Mathf.Exp(-(age-.2f-length)*9)*Mathf.Sin((age-.2f-length)*38):0);if(u<1)rolling=true;else if(was&&mine)Sound.Play("bicchiere",.7f);
   }
   Paint();if(!rolling&&age>.2f+2.6f+.35f){age=-1;lever.localRotation=Quaternion.identity;var f=done;done=null;f?.Invoke();}
  }
  if(flashing>0){
   flashing-=dt;if(!glow){glow=new GameObject("Vincita").AddComponent<Light>();glow.transform.SetParent(transform,false);glow.transform.localPosition=new Vector3(0,1.9f,-.7f);glow.type=LightType.Point;glow.range=4.5f;}
   glow.color=Color.HSVToRGB(Mathf.Repeat(Time.time*1.7f,1),.8f,1);glow.intensity=flashing>0?14*(.5f+.5f*Mathf.Sin(Time.time*26)):0;
  }
 }
}
}
