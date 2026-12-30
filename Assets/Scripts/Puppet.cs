using System;
using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Personaggio articolato, stessa costruzione del cliente ai tre bicchieri.</summary>
public class Puppet:MonoBehaviour {
 static Transform extras;
 static Shader lit;
 static readonly Dictionary<string,Material> paints=new Dictionary<string,Material>();
 public Look look;
 public string uniform="";
 Transform body,spine,head,mouth,lids;
 readonly Transform[] arms=new Transform[2],elbows=new Transform[2],hips=new Transform[2],knees=new Transform[2],brows=new Transform[2];
 float phase,blink,sit;
 public enum Pose{Stand,Sit,Use,Bar,Cheer,Wave,Cross,Deal,Drive}
 public Pose pose;
 public float speed;
 /// <summary>Quote dei perni, uguali a quelle di people.py.</summary>
 public const float Hip=.66f,Neck=1.24f;
 public static readonly Vector3 Eyes=new Vector3(0,1.5f,.23f),Lip=new Vector3(0,1.362f,.23f),Shoulder=new Vector3(.235f,1.12f,0);public const float Elbow=.885f,Knee=.37f,Leg=.112f,Brow=1.572f;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){extras=null;lit=null;paints.Clear();}
 static Material Paint(string hex){
  if(paints.TryGetValue(hex,out var m)&&m)return m;
  if(!lit)lit=Resources.Load<Material>("City/Mats/Cream").shader;
  ColorUtility.TryParseHtmlString("#"+hex,out var c);m=new Material(lit){name=hex,color=c,enableInstancing=true};m.SetFloat("_Smoothness",hex=="15161C"?.8f:.24f);paints[hex]=m;return m;
 }
 public static Transform Source(string key){if(!extras)extras=Resources.Load<GameObject>("City/Models/Extras").transform;return extras.Find(key);}
 static Transform Joint(Transform parent,string label,Vector3 p){var t=new GameObject(label).transform;t.SetParent(parent,false);t.localPosition=p;return t;}
 static bool Pale(string hex){var c=Look.Tone(hex);return c.r+c.g+c.b>1.6f;}
 /// <summary>Colore di un materiale del guardaroba per un dato aspetto.</summary>
 static string Dye(string id,Look l){
  string top=Look.Tops[l.top],pants=Look.Bottoms[l.pants];
  switch(id){
   case "Skin":return Look.Skins[l.skin];case "Lip":return Look.Lips[l.skin];case "Hair":return Look.Shades[l.shade];case "Cloth":case "Lapel":return l.style>=Look.Police?"27325C":top;
   case "Pants":return l.style>=Look.Police?"27325C":pants;case "Skirt":return pants;case "Shoe":return Look.Shoes[l.shoe];
   case "Under":return l.style==10?top:l.style==7?"C8B08C":l.style==2&&Pale(top)?"26252B":"EFE8DE";
   case "Hat":return Pale(top)?"EFE6D8":"3A3A40";case "Trim":return l.style==7?"6A4A34":l.hair==11&&Pale(top)?"6A5A4A":"26252B";case "Stripe":return Pale(top)?"26252B":"EFE8DE";case "Hi":return l.style==Look.Traffic?"C6F01E":"FF7A1C";
   case "Eye":case "Shine":return "FFFFFF";case "Ink":return "1B191D";case "Sole":return "EFE8DE";case "Leather":return "7A4B2C";case "GoldTrim":return "E8AE36";case "Ember":return "FF6A2A";case "Steel1":return "9AA0A8";case "Navy":return "27325C";
   case "Lens":return "15161C";case "Fur":return "E8D9B8";case "Hard":return "FFC21E";case "Reflex":return "E8ECE4";case "Stain":return "C9775A";case "Tatt":return "6A4A40";case "Vest":return "2A292E";case "Leaf1":return "B98545";case "Seam":return "C9C0B4";case "Rouge":return "C4434A";
  }
  return "292729";
 }
 public static Transform Piece(string key,Transform parent,Vector3 offset,Look l,float mirror=1){
  var source=Source(key);if(!source){Debug.LogError("Pezzo mancante: "+key);return null;}
  var holder=Joint(parent,key,offset);holder.localScale=new Vector3(mirror,1,1);
  var t=Instantiate(source,holder,false);t.gameObject.layer=1;var r=t.GetComponent<Renderer>();var list=r.sharedMaterials;
  for(int i=0;i<list.Length;i++)list[i]=Paint(Dye(list[i].name.Split('.')[0],l));r.sharedMaterials=list;return holder;
 }
 static readonly string[] caps={"Beanie","Cap","Crop","LongHair","Bun","Curly","Balding","Fedora","Mohawk","Ponytail","TopHat","FlatCap","HardHat","Headphones","Bucket","HoodUp","CookCap","Thinning","Bob","Waves","Afro","Braid","PoliceCap"};
 static readonly string[][] wear={new[]{"Torso","Hood"},new[]{"Torso"},new[]{"Base","Suit","Tie"},new[]{"Base","Apron"},new[]{"Torso","Skirt"},new[]{"Torso","Hood","Skirt"},new[]{"Torso","Shirt"},new[]{"Base","Jacket"},new[]{"Torso","Track"},new[]{"TorsoSlim","Hood","Puffer"},new[]{"BaseSkin"},new[]{"TorsoSlim","HiVis"},new[]{"Base","Waistcoat"},new[]{"Base","OpenShirt"},new[]{"SkinTorso","Dress"},new[]{"Torso","Uniform"},new[]{"TorsoSlim","HiVis"},new[]{"TorsoSlim","Uniform","Tactical"}};
 static readonly string[] sleeve={"Upper","Upper","Upper","UpperShort","Upper","Upper","Upper","Upper","Upper","Upper","UpperSkin","UpperShort","UpperWhite","UpperShort","UpperSkin","UpperShort","UpperShort","UpperShort"},
  wrist={"Fore","Fore","ForeSuit","ForeBare","Fore","Fore","Fore","Fore","Fore","Fore","ForeBare","ForeGlove","ForeWhite","ForeBare","ForeBare","ForeBare","ForeBare","ForeBare"};
 /// <summary>Ossatura completa: la usano i passanti e il cliente seduto al banco.</summary>
 public sealed class Rig {public Transform body,spine,head,mouth,lids,eyes;public readonly Transform[] arms=new Transform[2],elbows=new Transform[2],hips=new Transform[2],knees=new Transform[2],brows=new Transform[2];}
 public static Rig Assemble(Transform root,Look l){
  var g=new Rig();g.body=Joint(root,"Corpo",Vector3.zero);g.spine=Joint(g.body,"Busto",Vector3.up*Hip);var low=Vector3.down*Hip;
  void Put(string key,Transform parent,Vector3 offset,float mirror=1)=>Piece(key,parent,offset,l,mirror);
  foreach(var k in wear[l.style])Put(k,g.spine,low);
  if(l.extra==4&&l.style!=9)Put("Chain",g.spine,low);if(l.extra==3)Put(l.style==2||l.style==7||l.style==9||l.style==11||l.style==13?"BagOut":"Bag",g.spine,low);if((l.top+l.pants+l.skin)%6==0&&l.sex==0&&l.style==1)Put("Belly",g.spine,low);
  var pivot=Vector3.up*Neck;g.head=Joint(g.spine,"Collo",pivot-Vector3.up*Hip);bool girl=l.sex==1;
  Put("Face",g.head,-pivot);Put(caps[l.hair],g.head,-pivot);
  if(l.extra==1)Put("Glasses",g.head,-pivot);if(l.extra==2)Put("Shades",g.head,-pivot);if(l.extra==5)Put("Cigar",g.head,-pivot);
  if(!girl&&l.face==1)Put("Moustache",g.head,-pivot);if(!girl&&l.face==2)Put("Beard",g.head,-pivot);
  if(girl){Put("Lashes",g.head,-pivot);if((l.skin+l.shade+l.top)%2==0&&l.hair!=Look.Badge)Put("Hoops",g.head,-pivot);}
  Transform Feature(string key,Vector3 p){var t=Joint(g.head,key+" perno",p-pivot);Put(key,t,-p);return t;}
  g.eyes=Feature("Pupils",Eyes);g.lids=Piece("Blink",g.head,-pivot,l);g.lids.gameObject.SetActive(false);
  g.mouth=girl?Feature("LipsF",Lip):l.face==2?Joint(g.head,"Bocca",Lip-pivot):Feature("Mouth",Lip);
  for(int i=0;i<2;i++){
   int side=i*2-1;g.brows[i]=Feature("Brow"+side,new Vector3(-side*.089f,Brow,.21f));if(girl){g.brows[i].localScale=new Vector3(.92f,.6f,1);g.brows[i].localPosition+=Vector3.up*.012f;}
   g.hips[i]=Joint(g.body,"Anca",new Vector3(side*Leg,Hip,0));Put("Thigh",g.hips[i],low,side);g.knees[i]=Joint(g.hips[i],"Ginocchio",Vector3.up*(Knee-Hip));Put("Shin",g.knees[i],Vector3.down*Knee,side);
   g.arms[i]=Joint(g.spine,"Spalla",new Vector3(Shoulder.x*side,Shoulder.y-Hip,0));Put(sleeve[l.style],g.arms[i],Vector3.down*Shoulder.y,side);
   g.elbows[i]=Joint(g.arms[i],"Gomito",Vector3.up*(Elbow-Shoulder.y));Put(wrist[l.style],g.elbows[i],Vector3.down*Elbow,-side);
   if(l.style==8){Put("ArmStripe",g.arms[i],Vector3.down*Shoulder.y,side);Put("ForeStripe",g.elbows[i],Vector3.down*Elbow,-side);Put("ThighStripe",g.hips[i],low,side);Put("ShinStripe",g.knees[i],Vector3.down*Knee,side);}
   if(l.style==10&&l.sex==0&&l.top%2==1)Put("Tattoo",g.arms[i],Vector3.down*Shoulder.y,side);if(l.style>=Look.Police)Put("Patch",g.arms[i],Vector3.down*Shoulder.y,side);
  }
  return g;
 }
 public void Build(Look l,string livery=""){
  look=l;uniform=livery;if(body)Destroy(body.gameObject);var g=Assemble(transform,l);
  body=g.body;spine=g.spine;head=g.head;mouth=g.mouth;lids=g.lids;for(int i=0;i<2;i++){arms[i]=g.arms[i];elbows[i]=g.elbows[i];hips[i]=g.hips[i];knees[i]=g.knees[i];brows[i]=g.brows[i];}
  // corporature diverse dalla stessa base
  float girth=(l.sex==1?.9f:.95f)+(l.top*7+l.skin*3+l.shade)%5*.028f,tall=(l.sex==1?.93f:.97f)+(l.skin*5+l.hair*3+l.pants)%6*.018f;body.localScale=new Vector3(girth,tall,girth);head.localScale=new Vector3(1/girth,1/tall,1/girth);phase=UnityEngine.Random.value*9;
 }
 void Update(){
  if(!body)return;
  float dt=Time.deltaTime,t=Time.time+phase;
  phase+=speed*dt*4.7f;
  // gonne, vestiti e grembiuli: passo piu' corto, cosi' le gambe non bucano la stoffa
  float stride=look.style==3||look.style==4||look.style==5||look.style==Look.Dress?.5f:1;
  float move=Mathf.Clamp01(speed/1.2f),swing=Mathf.Sin(phase),k=1-Mathf.Exp(-9*dt);
  if(speed<.05f)move=0;
  sit=Mathf.MoveTowards(sit,pose==Pose.Sit||pose==Pose.Drive?1:0,dt*2.5f);
  body.localPosition=new Vector3(0,-.2f*sit+.02f*Mathf.Abs(Mathf.Cos(phase))*move+.003f*Mathf.Sin(t*2.2f),.05f*sit);
  spine.localRotation=Quaternion.Slerp(spine.localRotation,Quaternion.Euler(3*move+(pose==Pose.Use?9:0)-4*sit,-swing*5*move,swing*1.6f*move),k);
  head.localRotation=Quaternion.Slerp(head.localRotation,Quaternion.Euler((pose==Pose.Use?14:0)+Mathf.Sin(t*.7f)*3,Mathf.Sin(t*.43f)*(speed<.05f?22:7)+swing*3*move,0),k*.5f);
  for(int i=0;i<2;i++){
   float side=i*2-1,s=swing*side;
   hips[i].localRotation=Quaternion.Slerp(hips[i].localRotation,Quaternion.Euler(Mathf.Lerp(-s*29*move*stride,-86,sit),0,side*(1.5f+7*sit)),k*1.5f);
   knees[i].localRotation=Quaternion.Slerp(knees[i].localRotation,Quaternion.Euler(Mathf.Lerp(Mathf.Max(0,Mathf.Cos(phase+(side>0?Mathf.PI:0)))*48*move+3,84,sit),0,0),k*1.5f);
   float up=s*24*move,bend=-14-10*move,outward=side*(6+3*Mathf.Abs(swing)*move),turn=0,twist=0;
   if(speed<.05f||pose==Pose.Drive)switch(pose){
    case Pose.Use:up=-48-10*Mathf.Sin(t*2.6f+i*1.7f);bend=-46-12*Mathf.Sin(t*3.1f+i);break;
    case Pose.Bar:up=i==1?-35-24*Mathf.Max(0,Mathf.Sin(t*.8f)):-26;bend=i==1?-64-42*Mathf.Max(0,Mathf.Sin(t*.8f)):-52;break;
    case Pose.Sit:up=-34;bend=-38;break;
    case Pose.Drive:up=-52;bend=-34;break;
    case Pose.Cross:up=i==0?-34:-26;bend=i==0?-88:-80;twist=-side*(66+2*Mathf.Sin(t));outward=side*9;break;
    case Pose.Deal:up=-40-8*Mathf.Sin(t*3+i*2);bend=-52-14*Mathf.Max(0,Mathf.Sin(t*2.2f+i*2.4f));turn=-side*10*Mathf.Sin(t*2.2f);break;
    case Pose.Cheer:up=-150-14*Mathf.Sin(t*9);bend=-22;break;
    case Pose.Wave:if(i==1){up=-150;bend=-30-25*Mathf.Sin(t*8);}break;
   }
   arms[i].localRotation=Quaternion.Slerp(arms[i].localRotation,Quaternion.Euler(up,turn,outward),k);
   elbows[i].localRotation=Quaternion.Slerp(elbows[i].localRotation,Quaternion.Euler(bend,twist,0),k);
  }
  blink-=dt;if(blink<-.11f)blink=UnityEngine.Random.Range(1.6f,5);
  if(lids&&lids.gameObject.activeSelf!=blink<0)lids.gameObject.SetActive(blink<0);
  mouth.localScale=pose==Pose.Cheer?new Vector3(1.2f,3.2f,1):Vector3.one;
 }
}
}
