using System;
using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Personaggio articolato, stessa costruzione del cliente ai tre bicchieri.</summary>
public partial class Puppet:MonoBehaviour {
 static Transform extras;
 static Shader lit;
 static readonly Dictionary<string,Material> paints=new Dictionary<string,Material>();
 public Look look;
 /// <summary>Tutti quelli accesi adesso: servono a non passarsi attraverso.</summary>
 public static readonly HashSet<Puppet> All=new HashSet<Puppet>();void OnEnable()=>All.Add(this);void OnDisable()=>All.Remove(this);
 public string uniform="";
 /// <summary>Quanto è aperta la bocca mentre un amico parla davvero.</summary>
 public float talk;public Transform Face=>head;
 /// <summary>Una giuntura a cui appendere ciò che il guardaroba non ha; i modelli hanno l'origine a terra, come i pezzi.</summary>
 public Transform Hang(string joint){
  int k=joint[joint.Length-1]=='1'?1:0;var (at,y)=joint switch{"spine"=>(spine,Hip),"head"=>(head,Neck),"arm0" or "arm1"=>(arms[k],Shoulder.y),"elbow0" or "elbow1"=>(elbows[k],Elbow),"knee0" or "knee1"=>(knees[k],Knee),"foot0" or "foot1"=>(feet[k],Ankle),_=>(body,0f)};return Joint(at,"Insegne",Vector3.down*y);
 }
 Transform body,spine,head,mouth,lids;
 readonly Transform[] arms=new Transform[2],elbows=new Transform[2],hips=new Transform[2],knees=new Transform[2],brows=new Transform[2];
 float blink;readonly Transform[] feet=new Transform[2];
 /// <summary>Tutto il movimento sta qui; l'omino applica solo le rotazioni.</summary>
 public readonly Motion move=new Motion();
 public Motion.Pose pose{get=>move.pose;set=>move.pose=value;}
 public float speed;
 public float eating{get=>move.eating;set=>move.eating=value;}
 public bool phoning{get=>move.phoning;set=>move.phoning=value;}
 /// <summary>In salto o in caduta: ginocchia raccolte, braccia larghe.</summary>
 public bool air{get=>move.air;set=>move.air=value;}
 public bool low{get=>move.low;set=>move.low=value;}
 /// <summary>Quote dei perni, uguali a quelle di people.py.</summary>
 /// <summary>Dove guarda la camera: chi le finisce addosso diventa invisibile invece di mostrarsi da dentro.</summary>
 public static Vector3 Lens=Vector3.down*999;public static float Bubble=.14f;
 public bool mine;bool shy;
 public const float Hip=.66f,Neck=1.24f;
 public static readonly Vector3 Eyes=new Vector3(0,1.496f,.15f),Lip=new Vector3(0,1.4f,.16f),Shoulder=new Vector3(.2f,1.12f,0);public const float Elbow=.885f,Knee=.37f,Ankle=.095f,Leg=.112f,Brow=1.572f;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){extras=null;lit=null;paints.Clear();hers.Clear();skins1.Clear();handMesh[0]=handMesh[1]=null;}
 /// <summary>Pennellata leggera su pelle e stoffa: toglie l'effetto plastica.</summary>
 static Texture2D brush;static readonly Dictionary<string,Texture2D> prints=new Dictionary<string,Texture2D>();
 static float Wash(float x,float y){float a=Mathf.PerlinNoise(x*4,y*4),b=Mathf.PerlinNoise(9+x*11,5+y*11);return .86f+.2f*Mathf.Lerp(a,b,.35f);}
 static Texture2D Brush(){
  if(brush)return brush;const int n=128;brush=new Texture2D(n,n,TextureFormat.RGB24,true){name="Pennellata",wrapMode=TextureWrapMode.Mirror,filterMode=FilterMode.Bilinear};var px=new Color[n*n];
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){float v=Wash(x/(float)n,y/(float)n);px[y*n+x]=new Color(v,v,Mathf.Min(1,v*1.01f));}brush.SetPixels(px);brush.Apply(true,true);return brush;
 }
 static Texture2D Print(string a,string b,int kind){
  string key=a+b+kind;if(prints.TryGetValue(key,out var t)&&t)return t;const int n=64;t=new Texture2D(n,n,TextureFormat.RGB24,true){name="Stoffa "+key,wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Bilinear,anisoLevel=2};
  Color ca=Look.Tone(a),cb=Look.Tone(b);var px=new Color[n*n];
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){float u=x/(float)n,v=y/(float)n,k=0;
   if(kind==1)k=Mathf.Repeat(u*2,1)<.1f?1:0;else if(kind==2)k=(u<.42f?.45f:0)+(v<.42f?.45f:0);else if(kind==4)k=v<.3f?1:0;else if(kind==Outfit.Sequins){int sx=x/8,sy=y/8;float du=x%8-3.5f,dv=y%8-3.5f,rim=du*du+dv*dv,h=Mathf.Repeat(Mathf.Sin(sx*12.99f+sy*78.23f)*43758.5f,1);k=rim>15?-1:h>.84f?1:h*.55f;}
   else{float du=Mathf.Repeat(u*2+(v<.5f?0:.5f),1)-.5f,dv=Mathf.Repeat(v*2,1)-.5f;k=du*du+dv*dv<.055f?1:0;}
   px[y*n+x]=k<0?ca*.5f:Color.Lerp(ca,cb,k);}
  t.SetPixels(px);t.Apply(true,true);prints[key]=t;return t;
 }
 static Material Paint(string hex,bool soft=false,int print=0,string second=null){
  string key=hex+(soft?"~":"")+(print>0?second+print:"");if(paints.TryGetValue(key,out var m)&&m)return m;
  if(!lit)lit=Resources.Load<Material>("City/Mats/Cream").shader;
  ColorUtility.TryParseHtmlString("#"+hex,out var c);m=new Material(lit){name=key,color=c,enableInstancing=true};m.SetFloat("_Smoothness",hex=="101216"?.85f:hex=="F3EDE0"||hex=="17120F"?.7f:soft?.12f:.3f);
  if(print>0){m.color=Color.white;m.mainTexture=Print(hex,second,print);m.mainTextureScale=Vector2.one*(print==1?5.5f:print==4?12f:6f);if(print==Outfit.Sequins){m.SetFloat("_Metallic",.55f);m.SetFloat("_Smoothness",.72f);}}else if(soft){m.mainTexture=Brush();m.mainTextureScale=Vector2.one*1.6f;}
  paints[key]=m;return m;
 }
 public static Transform Source(string key){if(!extras)extras=Resources.Load<GameObject>("City/Models/Extras").transform;return extras.Find(key);}
 static Transform Joint(Transform parent,string label,Vector3 p){var t=new GameObject(label).transform;t.SetParent(parent,false);t.localPosition=p;return t;}
 static readonly Dictionary<string,Mesh> hers=new Dictionary<string,Mesh>();
 static float Along(float v,float[] at,float[] to){if(v<=at[0])return to[0];for(int i=1;i<at.Length;i++)if(v<=at[i])return Mathf.Lerp(to[i-1],to[i],(v-at[i-1])/(at[i]-at[i-1]));return to[to.Length-1];}
 static readonly float[] level={.1f,.5f,.64f,.74f,.86f,.97f,1.07f,1.14f,1.22f},broad={1.06f,1.06f,1.06f,.94f,.72f,.77f,.81f,.82f,.76f},deep={1,1,1.02f,.92f,.74f,.82f,.84f,.84f,.8f};
 /// <summary>Busto femminile: spalle più strette, vita, fianchi, un petto appena accennato. Si piega ogni vestito insieme, così niente resta staccato.</summary>
 public static Vector3 Her(Vector3 p){
  float x=p.x*Along(p.y,level,broad),z=p.z*Along(p.y,level,deep);
  if(p.z>.03f){float a=(p.y-.985f)/.075f,b=(Mathf.Abs(p.x)-.07f)/.07f;z+=.06f*Mathf.Exp(-a*a-b*b);}return new Vector3(x,p.y,z);
 }
 /// <summary>Figura da palcoscenico: vita segnata, fianchi e busto disegnati, gonna corta e svasata.</summary>
 public static Vector3 Star(Vector3 p,bool skirt){
  if(skirt){float drop=Mathf.Clamp01((.66f-p.y)/.36f),slim=Mathf.Lerp(.98f,.9f,drop);return new Vector3(p.x*1.13f*slim,.66f-(.66f-p.y)*.62f,p.z*1.05f*slim);}
  float w=(p.y-.87f)/.11f,waist=1-.17f*Mathf.Exp(-w*w),h=(p.y-.68f)/.09f,hips=Mathf.Exp(-h*h);var q=Her(p);q.x*=waist*(1+.1f*hips);q.z*=waist*(1+.06f*hips);
  if(p.z>.02f){float a=(p.y-.99f)/.07f,b=(Mathf.Abs(p.x)-.085f)/.06f;q.z+=.03f*Mathf.Exp(-a*a-b*b);}return q;
 }
 /// <summary>Bordo del corpetto: a cuore davanti, diritto dietro.</summary>
 static float Neckline(Vector3 p){float b=(Mathf.Abs(p.x)-.085f)/.05f;return 1.07f+(p.z>0?.024f*Mathf.Exp(-b*b):0);}
 /// <summary>Taglia di netto il busto lungo il bordo: sotto resta la stoffa, sopra un secondo pezzo di pelle.</summary>
 static void Strapless(Mesh mesh,Matrix4x4 to){
  var v=new List<Vector3>(mesh.vertices);var n=new List<Vector3>(mesh.normals);var uv=new List<Vector2>(mesh.uv);bool mapped=uv.Count==v.Count;var tri=mesh.triangles;var cloth=new List<int>();var skin=new List<int>();
  var over=new List<float>();foreach(var q in v){var p=to.MultiplyPoint3x4(q);over.Add(p.y-Neckline(p));}var seam=new Dictionary<(int,int),int>();
  int Mid(int a,int b){var k=a<b?(a,b):(b,a);if(seam.TryGetValue(k,out int i))return i;float t=over[a]/(over[a]-over[b]);v.Add(Vector3.Lerp(v[a],v[b],t));n.Add(Vector3.Lerp(n[a],n[b],t).normalized);if(mapped)uv.Add(Vector2.Lerp(uv[a],uv[b],t));over.Add(0);return seam[k]=v.Count-1;}
  for(int i=0;i<tri.Length;i+=3){
   int c=0;for(int k=0;k<3;k++)if(over[tri[i+k]]>0)c++;if(c==0||c==3){(c==0?cloth:skin).AddRange(new[]{tri[i],tri[i+1],tri[i+2]});continue;}
   int lone=0;while((over[tri[i+lone]]>0)!=(c==1))lone++;int a=tri[i+lone],b=tri[i+(lone+1)%3],d=tri[i+(lone+2)%3],ab=Mid(a,b),ad=Mid(a,d);(c==1?skin:cloth).AddRange(new[]{a,ab,ad});(c==1?cloth:skin).AddRange(new[]{ab,b,d,ab,d,ad});}
  mesh.SetVertices(v);mesh.SetNormals(n);if(mapped)mesh.SetUVs(0,uv);mesh.subMeshCount=2;mesh.SetTriangles(cloth,0);mesh.SetTriangles(skin,1);
 }
 static void Shape(string key,Transform holder,Transform t,bool star){
  string name=key;if(star)key+="*";
  var f=t.GetComponent<MeshFilter>();if(!f)return;if(!hers.TryGetValue(key,out var mesh)||!mesh){mesh=Instantiate(f.sharedMesh);mesh.name=key+" lei";var to=holder.worldToLocalMatrix*t.localToWorldMatrix;if(star&&name=="Torso")Strapless(mesh,to);var v=mesh.vertices;var back=to.inverse;for(int i=0;i<v.Length;i++)v[i]=back.MultiplyPoint3x4(star?Star(to.MultiplyPoint3x4(v[i]),name=="DressSkirt"):Her(to.MultiplyPoint3x4(v[i])));mesh.vertices=v;mesh.RecalculateNormals();mesh.RecalculateBounds();hers[key]=mesh;}
  f.sharedMesh=mesh;
 }
 public static Transform Piece(string key,Transform parent,Vector3 offset,Look l,float mirror=1,bool trunk=false){
  var source=Source(key);if(!source){Debug.LogError("Pezzo mancante: "+key);return null;}
  var holder=Joint(parent,key,offset);holder.localScale=new Vector3(mirror,1,1);
  var t=Instantiate(source,holder,false);if(trunk&&l.sex==1){holder.localScale=Vector3.one;Shape(key,holder,t,Outfit.Star(l));holder.localScale=new Vector3(mirror,1,1);}t.gameObject.layer=1;var r=t.GetComponent<Renderer>();var list=r.sharedMaterials;if(trunk&&key=="Torso"&&Outfit.Star(l))list=new[]{list[0],Source("Throat").GetComponent<Renderer>().sharedMaterials[0]};
  for(int i=0;i<list.Length;i++){string id=list[i].name.Split('.')[0];list[i]=Paint(Outfit.Dye(id,l),id is "Skin" or "Cloth" or "Collar" or "Pants" or "Skirt" or "Hat" or "Hair" or "Palm" or "Apron",Outfit.Print(id,l),Outfit.Second(l));}r.sharedMaterials=list;return holder;
 }
 /// <summary>Ossatura completa: la usano i passanti e il cliente seduto al banco.</summary>
 public sealed class Rig {public Transform body,spine,head,mouth,lids,eyes;public readonly Transform[] arms=new Transform[2],elbows=new Transform[2],hips=new Transform[2],knees=new Transform[2],feet=new Transform[2],brows=new Transform[2];public readonly List<Renderer> fine=new List<Renderer>();public readonly List<GameObject> upright=new List<GameObject>(),laps=new List<GameObject>();public readonly Chain[] sleeves=new Chain[2],legs=new Chain[2];public readonly SkinnedMeshRenderer[] palms=new SkinnedMeshRenderer[2];
  /// <summary>Per chi muove le ossa da solo, come il cliente al banco: pieghe e dita.</summary>
  public void Settle(int shape,float much){for(int i=0;i<2;i++){Bow(sleeves[i]);Bow(legs[i]);if(palms[i])for(int s=1;s<9;s++)palms[i].SetBlendShapeWeight(s-1,Mathf.Lerp(palms[i].GetBlendShapeWeight(s-1),s==shape?much*100:0,.16f));}}}
 /// <summary>Particolari che oltre i trenta metri nessuno vede.</summary>
 static bool Fine(string k)=>k.StartsWith("Lid")||k is "Cheeks" or "Lashes" or "Earrings" or "NameTag" or "Buttons" or "Zip" or "ChestPockets" or "Pockets" or "Stripe" or "ForeStripe" or "Flower" or "Cross" or "Tape" or "Stetho" or "Chain" or "Pearls" or "Patch" or "Monocle" or "Cigar" or "Throat" or "Braces" or "BowTie" or "CoatFront" or "LongFront";
 public static Rig Assemble(Transform root,Look l){
  var g=new Rig();g.body=Joint(root,"Corpo",Vector3.zero);g.spine=Joint(g.body,"Busto",Vector3.up*Hip);var pivot=Vector3.up*Neck;g.head=Joint(g.spine,"Collo",pivot-Vector3.up*Hip);
  for(int i=0;i<2;i++){int side=i*2-1;
   g.hips[i]=Joint(g.body,"Anca",new Vector3(side*Leg,Hip,0));g.knees[i]=Joint(g.hips[i],"Ginocchio",Vector3.up*(Knee-Hip));g.feet[i]=Joint(g.knees[i],"Caviglia",Vector3.up*(Ankle-Knee));
   g.arms[i]=Joint(g.spine,"Spalla",new Vector3(Shoulder.x*side,Shoulder.y-Hip,0));g.elbows[i]=Joint(g.arms[i],"Gomito",Vector3.up*(Elbow-Shoulder.y));}
  for(int i=0;i<2;i++){g.sleeves[i]=Link(g.spine,g.arms[i],g.elbows[i]);g.legs[i]=Link(g.body,g.hips[i],g.knees[i]);g.palms[i]=Palm(g,l,i);}
  foreach(var b in Outfit.Kit(l)){
   Transform at;Vector3 off;int k=b.joint[b.joint.Length-1]=='1'?1:0;
   switch(b.joint){case "body":at=g.body;off=Vector3.zero;break;case "spine":at=g.spine;off=Vector3.down*Hip;break;case "head":at=g.head;off=-pivot;break;
    case "arm0":case "arm1":at=g.arms[k];off=Vector3.down*Shoulder.y;break;case "elbow0":case "elbow1":at=g.elbows[k];off=Vector3.down*Elbow;break;case "hip0":case "hip1":at=g.hips[k];off=Vector3.down*Hip;break;case "knee0":case "knee1":at=g.knees[k];off=Vector3.down*Knee;break;default:at=g.feet[k];off=Vector3.down*Ankle;break;}
   var piece=Piece(b.key,at,off,l,b.mirror,b.joint is "spine" or "body");if(!piece)continue;if(b.wide!=1)piece.localScale=new Vector3(b.mirror*b.wide,1,b.wide);
   string bone=b.joint.TrimEnd('0','1');bool arm=bone is "arm" or "elbow";if(b.when==0&&(arm||bone is "hip" or "knee")&&!System.Array.Exists(Outfit.Tools,t=>t==b.key)){var made=new List<Renderer>();if(Soften(g,piece,b.key,k==1?1:-1,arm?g.sleeves[k]:g.legs[k],arm,made)){if(Fine(b.key))g.fine.AddRange(made);continue;}}
   if(Fine(b.key))g.fine.AddRange(piece.GetComponentsInChildren<Renderer>());if(b.when==0)continue;if(b.when==1)g.upright.Add(piece.gameObject);else{g.laps.Add(piece.gameObject);piece.gameObject.SetActive(false);}
  }
  Transform Feature(string label,string key,Vector3 p,float mirror=1){var t=Joint(g.head,label,p-pivot);if(key!=null)Piece(key,t,new Vector3(-p.x*0,-p.y,-p.z),l,mirror);return t;}
  g.eyes=Feature("Pupille","Pupils",Eyes);g.lids=Piece("Blink",g.head,-pivot,l);g.lids.gameObject.SetActive(false);g.mouth=Feature("Bocca",null,Lip);
  bool show=Outfit.Brows(l);for(int i=0;i<2;i++){int side=i*2-1;var p=new Vector3(-side*.057f,Brow,.13f);g.brows[i]=Joint(g.head,"Sopracciglio",p-pivot);var q=Piece("Brow",g.brows[i],new Vector3(side*.057f,-Brow,-.13f),l,-side);if(q){if(l.sex==1)q.localScale=new Vector3(-side,.985f,1);q.gameObject.SetActive(show);}}
  Proportion(g,l);return g;
 }
 /// <summary>Statura e stazza: la testa segue solo in parte, così ognuno resta caricatura.</summary>
 static Vector2 Proportion(Rig g,Look l){
  float tall=Look.Heights[l.size],wide=Look.Widths[l.girth]*(l.sex==1?.96f:1);g.body.localScale=new Vector3(wide,tall,Mathf.Lerp(wide,1,.25f));
  var h=Outfit.Head(Outfit.Skull(l));float near=Mathf.Lerp(wide,1,.45f);g.head.localScale=new Vector3(h.x*near/wide,h.y/Mathf.Lerp(tall,1,.4f)*1f,h.z*near/Mathf.Lerp(wide,1,.25f));return new Vector2(wide,tall);
 }
 GameObject[] upright={},laps={};Renderer[] fine={},every={};int tier=-1,shift;float glanceIn,owed;bool sat;float tall=1;
 public void Build(Look l,string livery=""){
  look=l;uniform=livery;if(body)Destroy(body.gameObject);System.Array.Clear(bend,0,bend.Length);var g=Assemble(transform,l);
  body=g.body;spine=g.spine;head=g.head;mouth=g.mouth;lids=g.lids;for(int i=0;i<2;i++){arms[i]=g.arms[i];elbows[i]=g.elbows[i];hips[i]=g.hips[i];knees[i]=g.knees[i];feet[i]=g.feet[i];brows[i]=g.brows[i];chainArm[i]=g.sleeves[i];chainLeg[i]=g.legs[i];palms[i]=g.palms[i];}
  upright=g.upright.ToArray();laps=g.laps.ToArray();fine=g.fine.ToArray();every=body.GetComponentsInChildren<Renderer>(true);tier=-1;shift=UnityEngine.Random.Range(0,3);sat=false;tall=Look.Heights[l.size];full=body.localScale;
  move.walkStyle=Mathf.Clamp(l.walk,0,Motion.Walks-1);move.tall=full.z;move.seed=UnityEngine.Random.value*90;move.Reset(transform.eulerAngles.y,UnityEngine.Random.value);
  // cappotti, gonne e grembiuli: passo più corto, così le gambe non bucano la stoffa
  move.shorten=l.style is 7 or Look.Long or Look.Dress?.66f:l.style is 3 or 4 or 5?.74f:1;
 }
 Vector3 full=Vector3.one;
 /// <summary>Seduti o accovacciati la falda si apre e segue le cosce; le misure tornano medie perché mani e sedili combacino.</summary>
 void Drape(){
  bool seat=pose is Motion.Pose.Sit or Motion.Pose.Stool or Motion.Pose.Lie or Motion.Pose.Lounge or Motion.Pose.Skate or Motion.Pose.Ride or Motion.Pose.Wheel or Motion.Pose.Drive,open=seat||low;
  if(open!=sat){sat=open;foreach(var o in upright)if(o)o.SetActive(!open);foreach(var o in laps)if(o)o.SetActive(open);}
  body.localScale=seat?Vector3.Lerp(full,Vector3.one,.7f):full;
 }
 GameObject held;
 /// <summary>Oggetto nella mano destra; null lo toglie.</summary>
 public void Hold(GameObject o){if(held)Destroy(held);held=o;if(!o||!elbows[1])return;o.transform.SetParent(elbows[1],false);o.transform.localPosition=new Vector3(-.072f,-.33f,.004f);o.transform.localRotation=Quaternion.Euler(90,0,0);foreach(var t in o.GetComponentsInChildren<Transform>())t.gameObject.layer=1;}
 /// <summary>Senza testa quando si guarda dai suoi occhi.</summary>
 public void Headless(bool on){if(head)head.gameObject.SetActive(!on);}
 /// <summary>Nasconde l'omino senza fermarlo, quando la camera gli finisce addosso.</summary>
 public void Reveal(bool on){if(body&&body.gameObject.activeSelf!=on)body.gameObject.SetActive(on);}
 Vector3 show,drift;float showYaw,spin,climb;bool shown;
 /// <summary>
 /// Il corpo insegue la posizione vera con un attimo di inerzia: partenze, arresti, curve e gradini diventano morbidi per chiunque.
 /// Il passo si regola sulla velocità che si vede, così i piedi restano fermi a terra. Chi è seduto o guida resta incollato al posto.
 /// </summary>
 void Follow(float dt){
  var goal=transform.position;float yaw=transform.eulerAngles.y;
  bool fixed1=mine||pose is Motion.Pose.Sit or Motion.Pose.Stool or Motion.Pose.Lie or Motion.Pose.Lounge or Motion.Pose.Skate or Motion.Pose.Ride or Motion.Pose.Wheel or Motion.Pose.Drive;
  if(!shown||(goal-show).sqrMagnitude>1.7f){shown=true;show=goal;showYaw=yaw;drift=Vector3.zero;spin=climb=0;move.speed=speed;return;}
  if(fixed1){if(mine||pose!=Motion.Pose.Sit&&pose!=Motion.Pose.Stool){show=goal;showYaw=yaw;}else{show=Vector3.Lerp(show,goal,1-Mathf.Exp(-12*dt));showYaw=Mathf.LerpAngle(showYaw,yaw,1-Mathf.Exp(-12*dt));}drift=Vector3.zero;spin=0;move.speed=speed;return;}
  float high=Mathf.SmoothDamp(show.y,goal.y,ref climb,.05f,20,dt);show=Vector3.SmoothDamp(show,goal,ref drift,.13f,20,dt);show.y=high;showYaw=Mathf.SmoothDampAngle(showYaw,yaw,ref spin,.1f,720,dt);
  float v=new Vector2(drift.x,drift.z).magnitude;move.speed=v<.1f?0:v;
 }
 void Update(){
  if(!body)return;
  if(!mine){bool close=(transform.position+Vector3.up*(pose==Motion.Pose.Stool?1.55f:1.45f)-Lens).sqrMagnitude<Bubble;if(close!=shy){shy=close;Reveal(!close);}if(shy)return;}
  float dt=Time.deltaTime;if(dt<=0)return;
  // lontano: niente bottoni e ciglia, poi niente ombra, poi si muove a scatti che nessuno nota
  if(!mine&&(glanceIn-=dt)<0){glanceIn=.4f;float d=Lens.y<-900?0:(transform.position-Lens).sqrMagnitude;int now=d<900?0:d<4900?1:2;if(now!=tier){tier=now;foreach(var r in fine)if(r)r.enabled=now==0;foreach(var r in every)if(r)r.shadowCastingMode=now<2?UnityEngine.Rendering.ShadowCastingMode.On:UnityEngine.Rendering.ShadowCastingMode.Off;}}
  if(tier==2){owed+=dt;if((Time.frameCount+shift)%2!=0)return;dt=owed;owed=0;}
  Follow(dt);move.rise1=body.localScale.y;move.deep1=body.localScale.z;move.Step(dt,showYaw,Time.time);
  var turned=Quaternion.Euler(0,Mathf.DeltaAngle(transform.eulerAngles.y,showYaw),0);
  if(tier<2)Fingers(dt);Drape();body.localPosition=Quaternion.Inverse(transform.rotation)*(show-transform.position)+turned*move.at;body.localRotation=turned*move.body;spine.localRotation=move.spine;head.localRotation=move.head;
  for(int i=0;i<2;i++){arms[i].localRotation=move.arm[i];elbows[i].localRotation=move.elbow[i];hips[i].localRotation=move.hip[i];knees[i].localRotation=move.knee[i];if(feet[i])feet[i].localRotation=move.foot[i];}Halves();
  // ciò che si beve resta dritto, si inclina solo alla bocca
  if(held&&!phoning)held.transform.rotation=Quaternion.Slerp(Quaternion.Euler(0,transform.eulerAngles.y,0),transform.rotation*Quaternion.Euler(-38,0,0),eating);
  blink-=dt;if(blink<-.11f)blink=UnityEngine.Random.Range(1.6f,5);
  if(lids&&lids.gameObject.activeSelf!=(blink<0||pose==Motion.Pose.Lie))lids.gameObject.SetActive(blink<0||pose==Motion.Pose.Lie);
  mouth.localScale=pose==Motion.Pose.Cheer?new Vector3(1.2f,3.2f,1):talk>.02f?new Vector3(1+.1f*talk,1+2.6f*talk*(.55f+.45f*Mathf.Sin(Time.time*23)),1):Vector3.one;
 }
}
}
