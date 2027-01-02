using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Il palco del piano VIP al Fortuna Palace: teste mobili, palle a specchi, passerella e riflettore seguono il tempo. Senza pubblico resta spento.</summary>
public class Varieta:MonoBehaviour {
 /// <summary>Lo accende chi anima i locali, quando il Palace è aperto e voi siete a quel piano.</summary>
 public bool Live;
 /// <summary>Quota del palco sul pavimento, tacco compreso.</summary>
 public const float Top=.5f,Heel=.05f;
 static readonly Color[] tones={new Color(1,.34f,.58f),new Color(1,.8f,.42f),new Color(.3f,.88f,.9f),new Color(.66f,.42f,1)};
 static readonly string[] groups={"NeonPink","NeonCyan","NeonGold"};static readonly int glow=Shader.PropertyToID("_EmissionColor"),paint=Shader.PropertyToID("_BaseColor");
 readonly List<(Renderer r,int slot,int group)> neon=new List<(Renderer,int,int)>();readonly List<(Transform head,List<(Renderer r,int slot,bool ray)> skin)> beams=new List<(Transform,List<(Renderer,int,bool)>)>();readonly List<Transform> balls=new List<Transform>();
 MaterialPropertyBlock block;City city;Light spot,wash;readonly List<(Light l,float power)> hall=new List<(Light,float)>();float level;bool shown=true,still;
 public void Begin(City c){
  city=c;block=new MaterialPropertyBlock();
  foreach(var r in GetComponentsInChildren<Renderer>()){var m=r.sharedMaterials;for(int i=0;i<m.Length;i++){int g=System.Array.IndexOf(groups,m[i].name);if(g>=0)neon.Add((r,i,g));}}
  for(int i=0;i<6;i++){var h=Add("DiscoFaro",new Vector3(-3.6f+i*1.44f,3.9f,-1.07f));var skin=new List<(Renderer,int,bool)>();foreach(var r in h.GetComponentsInChildren<Renderer>()){var m=r.sharedMaterials;for(int k=0;k<m.Length;k++)if(m[k].name is "Beam" or "NeonCyan")skin.Add((r,k,m[k].name=="Beam"));}beams.Add((h,skin));}
  foreach(float x in new[]{-4.2f,4.2f})balls.Add(Add("DiscoPalla",new Vector3(x,2.9f,-7.6f)));
  spot=Lamp("Riflettore",LightType.Spot,new Vector3(0,3.9f,-4.6f),new Color(1,.9f,.8f),11);spot.transform.localRotation=Quaternion.LookRotation(new Vector3(0,-2.5f,4.6f));spot.spotAngle=84;spot.innerSpotAngle=50;spot.shadows=LightShadows.Soft;spot.shadowStrength=.7f;spot.shadowBias=.04f;spot.shadowNormalBias=.3f;
  wash=Lamp("Luce passerella",LightType.Point,new Vector3(0,2.5f,-6.4f),tones[0],8);
 }
 Light Lamp(string label,LightType kind,Vector3 at,Color c,float range){var g=new GameObject(label);g.transform.SetParent(transform,false);g.transform.localPosition=at;var l=g.AddComponent<Light>();l.type=kind;l.color=c;l.range=range;l.intensity=0;l.shadows=LightShadows.None;l.enabled=false;return l;}
 Transform Add(string model,Vector3 at){var t=city.Spawn(model,transform,at,0).transform;foreach(var r in t.GetComponentsInChildren<Renderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;return t;}
 void Update(){
  if(hall.Count==0)foreach(var l in city.RoomsNear(transform.position,20))hall.Add((l,l.intensity));
  float was=level;level=Mathf.MoveTowards(level,Live?1:0,Time.deltaTime*.8f);if(was!=level)foreach(var (l,power) in hall)l.intensity=power*Mathf.Lerp(1,.6f,level);if(shown!=level>0)Show(level>0);if(level<=0){if(!still)Rest();return;}still=false;
  float beat=Discoteca.Beat,hit=Discoteca.Pulse(beat);int step=Mathf.FloorToInt(beat),bar=step/4;
  foreach(var (r,slot,g) in neon)Tint(r,slot,g==2?tones[1]:tones[(g*2+bar)%tones.Length],((step+g)%2==0?.75f+.75f*hit:.7f)*level);
  for(int i=0;i<beams.Count;i++){var (h,skin)=beams[i];float a=beat*.3f+i*1.05f;h.localRotation=Quaternion.Euler(16*Mathf.Sin(a)-6,0,26*Mathf.Sin(a*.7f+i));var c=tones[(i+bar)%tones.Length];foreach(var (r,k,ray) in skin)Tint(r,k,c,(ray?.45f+.45f*hit:2.2f)*level,ray);}
  foreach(var b in balls)b.Rotate(0,Time.deltaTime*24,0);
  spot.intensity=46*level;wash.intensity=(5+2.5f*hit)*level;wash.color=Color.Lerp(Color.Lerp(tones[bar%tones.Length],tones[(bar+1)%tones.Length],Mathf.SmoothStep(0,1,Mathf.Repeat(beat/4,1))),Color.white,.35f);
 }
 void Tint(Renderer r,int slot,Color c,float power,bool ray=false){r.GetPropertyBlock(block,slot);block.SetColor(glow,c.linear*power);if(ray)block.SetColor(paint,new Color(c.r,c.g,c.b,.045f));r.SetPropertyBlock(block,slot);}
 void Rest(){still=true;foreach(var (r,slot,g) in neon)Tint(r,slot,tones[g==2?1:g*2],.25f);}
 void Show(bool on){shown=on;spot.enabled=wash.enabled=on;foreach(var (h,_) in beams)h.gameObject.SetActive(on);}
 // ---------------------------------------------------------------- la compagnia
 /// <summary>Chi si esibisce: posto sul palco (metri dal centro, verso la sala è -z) oppure podio, verso della coreografia, frase di partenza e costume.</summary>
 public readonly struct Artist {public readonly Vector2 At;public readonly int Podium,Phrase;public readonly float Side;public readonly string Head;public readonly bool Fringe,Fans,Cuffs;public Artist(float x,float z,int podium,float side,int phrase,string head,bool fringe,bool fans,bool cuffs){At=new Vector2(x,z);Podium=podium;Side=side;Phrase=phrase;Head=head;Fringe=fringe;Fans=fans;Cuffs=cuffs;}}
 public static readonly Artist[] Troupe={
  new Artist(0,0,-1,1,0,"ShowPiume",true,false,true),new Artist(-3.3f,.3f,-1,1,8,"ShowPiumeOro",true,false,true),new Artist(3.3f,.3f,-1,-1,8,"ShowCorona",false,false,true),
  new Artist(0,0,0,1,0,"",false,true,false),new Artist(-1.7f,.9f,-1,1,16,"",false,false,false),new Artist(0,0,1,-1,0,"",true,false,true),new Artist(1.7f,.9f,-1,-1,16,"",false,false,true)};
 /// <summary>Sette look, uno diverso dall'altro: sei artiste e un ballerino.</summary>
 public static Look Costume(int i)=>i switch{
  0=>new Look{sex=1,skin=0,hair=19,shade=1,top=2,style=Look.Dress,cloth=Outfit.Sequins,neck=1,tone=13,shoe=5,lid=2,walk=7,nose=3,extra=9,size=5,girth=2},
  1=>new Look{sex=1,skin=5,hair=20,shade=0,top=11,style=Look.Dress,cloth=Outfit.Sequins,neck=1,tone=11,shoe=5,lid=3,walk=7,nose=5,extra=9,size=6,girth=3},
  2=>new Look{sex=1,skin=4,hair=18,shade=6,top=10,style=Look.Dress,cloth=Outfit.Sequins,neck=1,tone=18,shoe=5,lid=1,walk=7,nose=1,extra=8,size=0,girth=1},
  3=>new Look{sex=1,skin=3,hair=21,shade=0,top=4,style=Look.Dress,cloth=Outfit.Sequins,neck=1,tone=13,shoe=5,lid=2,walk=7,nose=4,extra=12,size=4,girth=4},
  4=>new Look{sex=1,skin=2,hair=10,shade=4,top=0,pants=0,style=2,cloth=Outfit.Sequins,neck=5,tone=18,shoe=2,lid=3,walk=7,nose=2,extra=9,size=5,girth=2,glove=18},
  5=>new Look{sex=1,skin=1,hair=5,shade=5,top=17,style=Look.Dress,cloth=Outfit.Sequins,neck=1,tone=3,shoe=5,lid=2,walk=7,nose=3,extra=8,size=5,girth=3},
  _=>new Look{sex=0,skin=7,hair=7,shade=0,top=10,pants=0,style=2,cloth=Outfit.Sequins,neck=2,tone=1,shoe=2,lid=2,walk=7,nose=3,size=7,girth=2,face=4}};
}
}
