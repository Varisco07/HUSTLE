using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>La pista del Luna Rossa: lastre, barre della parete, fari, palla a specchi e luce di sala seguono il tempo della musica. Da chiusa o da lontano sta ferma.</summary>
public class Discoteca:MonoBehaviour {
 public const float Bpm=118;const int Front=10,Side=5,Bars=Front+2*Side;const float Near=34;
 /// <summary>Lo accende chi anima i locali, quando il club è aperto.</summary>
 public bool Live;
 /// <summary>Quarti trascorsi: li segue anche chi balla.</summary>
 public static float Beat{get;private set;}
 static readonly Color[] tones={new Color(1,.34f,.58f),new Color(.3f,.88f,.9f),new Color(1,.8f,.42f),new Color(.66f,.42f,1),new Color(1,.34f,.58f),new Color(.36f,.6f,1)};
 const float Stage=26;static readonly int glow=Shader.PropertyToID("_EmissionColor"),paint=Shader.PropertyToID("_BaseColor");
 readonly List<(Renderer r,int slot,int group)> tiles=new List<(Renderer,int,int)>();readonly List<Transform> bars=new List<Transform>();readonly List<(Transform head,List<(Renderer r,int slot,bool ray)> skin)> beams=new List<(Transform,List<(Renderer,int,bool)>)>();
 MaterialPropertyBlock block;City city;Transform ball;Light lamp,show;Color lampWas;float lampPower,level;bool shown=true,still;
 public void Begin(City c){
  city=c;block=new MaterialPropertyBlock();
  foreach(var r in GetComponentsInChildren<Renderer>()){var m=r.sharedMaterials;for(int i=0;i<m.Length;i++){int g=System.Array.IndexOf(groups,m[i].name);if(g>=0)tiles.Add((r,i,g));}}
  for(int i=0;i<Bars;i++){bool front=i<Front;int k=i-Front;bars.Add(Add("DiscoBarra",front?new Vector3((i-(Front-1)*.5f)*.2f,.235f,3.098f):new Vector3((k<Side?-2.66f:1.86f)+k%Side*.2f,2.31f,4.565f)));}
  for(int i=0;i<6;i++){var h=Add("DiscoFaro",new Vector3(-2.6f+i%3*2.6f,3.72f,i<3?-1.2f:1.9f));var skin=new List<(Renderer,int,bool)>();foreach(var r in h.GetComponentsInChildren<Renderer>()){var m=r.sharedMaterials;for(int k=0;k<m.Length;k++)if(m[k].name is "Beam" or "NeonCyan")skin.Add((r,k,m[k].name=="Beam"));}beams.Add((h,skin));}
  {var g=new GameObject("Faretto VIP");g.transform.SetParent(transform,false);g.transform.localPosition=new Vector3(11.6f,3.7f,1.5f);g.transform.localRotation=Quaternion.LookRotation(new Vector3(0,-2.1f,-3.1f));show=g.AddComponent<Light>();show.type=LightType.Spot;show.color=new Color(1,.86f,.74f);show.range=8;show.spotAngle=62;show.innerSpotAngle=34;show.intensity=0;show.shadows=LightShadows.None;}
  ball=Add("DiscoPalla",new Vector3(0,3f,.16f));Sparkle();
 }
 static readonly string[] groups={"NeonPink","NeonCyan","NeonGold","NeonRed"};
 Transform Add(string model,Vector3 at){var t=city.Spawn(model,transform,at,0).transform;foreach(var q in t.GetComponentsInChildren<Transform>())q.gameObject.layer=City.Indoor;foreach(var r in t.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;return t;}
 /// <summary>Un colpo su ogni quarto, che si spegne prima del successivo.</summary>
 public static float Pulse(float beat)=>Mathf.Exp(-3.2f*Mathf.Repeat(beat,1));
 /// <summary>Altezza di una barra: bassi a sinistra che seguono la cassa, acuti a destra più nervosi.</summary>
 public static float Height(int bar,float beat){float k=bar/(Front-1f),wave=.5f+.5f*Mathf.Sin(beat*Mathf.PI*(1+k*2)+bar*1.9f);return Mathf.Clamp(.18f+(1-k*.55f)*.62f*Pulse(beat+(bar%3)*.04f)*(.6f+.4f*wave)+.34f*wave*(.35f+k*.65f),.08f,1);}
 void Update(){
  float song=Sound.At("disco");Beat=(song>=0?song:Time.time)*Bpm/60;
  var cam=Camera.main;if(!cam)return;bool near=(cam.transform.position-transform.position).sqrMagnitude<Near*Near;if(!near){if(shown)Show(false);return;}
  if(!lamp){lamp=city.RoomLamp(transform.position);if(lamp){city.Plain=lamp;lampWas=lamp.color;lampPower=lamp.intensity;}}
  level=Mathf.MoveTowards(level,Live?1:0,Time.deltaTime*.8f);if(shown!=level>0)Show(level>0);if(level<=0){if(!still)Rest();return;}still=false;
  float hit=Pulse(Beat);int step=Mathf.FloorToInt(Beat),bar=step/4;
  foreach(var (r,slot,g) in tiles){bool on=(step+g)%4==0||(bar%4==3&&(step+g)%2==0);var c=tones[(g+bar)%tones.Length];Tint(r,slot,c,(on?.5f+.75f*hit:.3f)*level);}
  for(int i=0;i<bars.Count;i++)bars[i].localScale=Size(i,Mathf.Lerp(.06f,Height(i%Front,Beat+(i<Front?0:.5f)),level));
  for(int i=0;i<beams.Count;i++){var (h,skin)=beams[i];float a=Beat*.39f+i*1.05f;h.localRotation=Quaternion.Euler(26*Mathf.Sin(a)+(i<3?10:-16),0,30*Mathf.Sin(a*.73f+i));var c=tones[(i+bar)%tones.Length];foreach(var (r,k,ray) in skin)Tint(r,k,c,(ray?.5f+.5f*hit:2.2f)*level,ray);}
  ball.Rotate(0,Time.deltaTime*24,0);Scatter();show.enabled=true;show.intensity=Stage*level;if(lamp){lamp.color=Color.Lerp(lampWas,Color.Lerp(tones[bar%tones.Length],tones[(bar+1)%tones.Length],Mathf.SmoothStep(0,1,Mathf.Repeat(Beat/4,1)))+Color.white*.18f,level*.85f);lamp.intensity=lampPower*Mathf.Lerp(1,.85f+.45f*hit,level);}
 }
 static Vector3 Size(int bar,float h)=>new Vector3(bar<Front?.58f:.62f,(bar<Front?.78f:1.02f)*h,1);
 // ---------------------------------------------------------------- i riflessi della palla: macchioline che girano su muri, pavimento e soffitto
 const int Dots=64;Mesh dots;MeshRenderer sparks;readonly Vector3[] rays=new Vector3[Dots],spots=new Vector3[Dots*4];static readonly Vector3 low=new Vector3(-5.05f,.07f,-3),high=new Vector3(14.4f,4.57f,4.54f);
 void Sparkle(){
  var r=new System.Random(4);var tri=new int[Dots*6];var g=new GameObject("Riflessi");g.transform.SetParent(transform,false);g.layer=City.Indoor;
  for(int i=0;i<Dots;i++){float y=1-2*(i+.5f)/Dots,a=i*2.39996f+(float)r.NextDouble()*.5f,q=Mathf.Sqrt(1-y*y);rays[i]=new Vector3(q*Mathf.Cos(a),y*.72f,q*Mathf.Sin(a)).normalized;int v=i*4,k=i*6;tri[k]=v;tri[k+1]=v+1;tri[k+2]=v+2;tri[k+3]=v;tri[k+4]=v+2;tri[k+5]=v+3;}
  dots=new Mesh{name="Riflessi"};dots.MarkDynamic();dots.vertices=spots;dots.triangles=tri;dots.bounds=new Bounds((low+high)*.5f,high-low);g.AddComponent<MeshFilter>().sharedMesh=dots;sparks=g.AddComponent<MeshRenderer>();
  var m=new Material(city.Mat("Beam")){name="Riflessi"};m.SetColor(paint,new Color(1,.78f,.88f,.22f));m.SetColor(glow,new Color(1,.6f,.78f)*.5f);m.SetFloat("_Cull",0);sparks.sharedMaterial=m;sparks.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;sparks.receiveShadows=false;sparks.enabled=false;
 }
 /// <summary>Dove un raggio dal centro della palla tocca la stanza, e quale parete è (0 x, 1 y, 2 z).</summary>
 public static Vector3 Strike(Vector3 from,Vector3 ray,Vector3 min,Vector3 max,out int wall){
  float best=1e9f;wall=1;for(int i=0;i<3;i++){if(Mathf.Abs(ray[i])<1e-5f)continue;float t=((ray[i]>0?max[i]:min[i])-from[i])/ray[i];if(t<best){best=t;wall=i;}}return from+ray*best;
 }
 void Scatter(){
  sparks.enabled=level>.1f;var c=ball.localPosition;var spin=Quaternion.Euler(0,ball.localEulerAngles.y,0);
  for(int i=0;i<Dots;i++){
   var d=spin*rays[i];var p=Strike(c,d,low,high,out int wall);float s=(.022f+.006f*(i%4))*level;var a=wall==0?Vector3.forward:Vector3.right;var b=wall==1?Vector3.forward:Vector3.up;float far=1+(p-c).magnitude*.07f;a*=s*far*1.5f;b*=s*far;p-=d*.02f;
   spots[i*4]=p-a;spots[i*4+1]=p+b;spots[i*4+2]=p+a;spots[i*4+3]=p-b;}
  dots.vertices=spots;
 }
 void Tint(Renderer r,int slot,Color c,float power,bool ray=false){r.GetPropertyBlock(block,slot);block.SetColor(glow,c.linear*power);if(ray)block.SetColor(paint,new Color(c.r,c.g,c.b,.045f));r.SetPropertyBlock(block,slot);}
 /// <summary>Spenta: lastre appena visibili, barre basse, luce di prima.</summary>
 void Rest(){still=true;foreach(var (r,slot,g) in tiles)Tint(r,slot,tones[g],.05f);for(int i=0;i<bars.Count;i++)bars[i].localScale=Size(i,.06f);if(sparks)sparks.enabled=false;if(show)show.enabled=false;if(lamp){lamp.color=lampWas;lamp.intensity=lampPower;}}
 void Show(bool on){shown=on;foreach(var (h,_) in beams)h.gameObject.SetActive(on);}
}
}
