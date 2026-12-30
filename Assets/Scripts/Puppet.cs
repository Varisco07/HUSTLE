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
 float phase,blink,sit,seed,pace;readonly Transform[] feet=new Transform[2];
 public enum Pose{Stand,Sit,Use,Bar,Cheer,Wave,Cross,Deal,Drive}
 public Pose pose;
 public float speed;
 /// <summary>Quote dei perni, uguali a quelle di people.py.</summary>
 public const float Hip=.66f,Neck=1.24f;
 public static readonly Vector3 Eyes=new Vector3(0,1.5f,.23f),Lip=new Vector3(0,1.362f,.23f),Shoulder=new Vector3(.235f,1.12f,0);public const float Elbow=.885f,Knee=.37f,Ankle=.095f,Leg=.112f,Brow=1.572f;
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
 public sealed class Rig {public Transform body,spine,head,mouth,lids,eyes;public readonly Transform[] arms=new Transform[2],elbows=new Transform[2],hips=new Transform[2],knees=new Transform[2],feet=new Transform[2],brows=new Transform[2];}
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
   g.hips[i]=Joint(g.body,"Anca",new Vector3(side*Leg,Hip,0));Put("Thigh",g.hips[i],low,side);g.knees[i]=Joint(g.hips[i],"Ginocchio",Vector3.up*(Knee-Hip));Put("Shin",g.knees[i],Vector3.down*Knee,side);g.feet[i]=Joint(g.knees[i],"Caviglia",Vector3.up*(Ankle-Knee));Put("Foot",g.feet[i],Vector3.down*Ankle,side);
   g.arms[i]=Joint(g.spine,"Spalla",new Vector3(Shoulder.x*side,Shoulder.y-Hip,0));Put(sleeve[l.style],g.arms[i],Vector3.down*Shoulder.y,side);
   g.elbows[i]=Joint(g.arms[i],"Gomito",Vector3.up*(Elbow-Shoulder.y));Put(wrist[l.style],g.elbows[i],Vector3.down*Elbow,-side);
   if(l.style==8){Put("ArmStripe",g.arms[i],Vector3.down*Shoulder.y,side);Put("ForeStripe",g.elbows[i],Vector3.down*Elbow,-side);Put("ThighStripe",g.hips[i],low,side);Put("ShinStripe",g.knees[i],Vector3.down*Knee,side);}
   if(l.style==10&&l.sex==0&&l.top%2==1)Put("Tattoo",g.arms[i],Vector3.down*Shoulder.y,side);if(l.style>=Look.Police)Put("Patch",g.arms[i],Vector3.down*Shoulder.y,side);
  }
  return g;
 }
 public void Build(Look l,string livery=""){
  look=l;uniform=livery;if(body)Destroy(body.gameObject);var g=Assemble(transform,l);
  body=g.body;spine=g.spine;head=g.head;mouth=g.mouth;lids=g.lids;for(int i=0;i<2;i++){arms[i]=g.arms[i];elbows[i]=g.elbows[i];hips[i]=g.hips[i];knees[i]=g.knees[i];feet[i]=g.feet[i];brows[i]=g.brows[i];}
  // corporature diverse dalla stessa base
  float girth=(l.sex==1?.9f:.95f)+(l.top*7+l.skin*3+l.shade)%5*.028f,tall=(l.sex==1?.93f:.97f)+(l.skin*5+l.hair*3+l.pants)%6*.018f;body.localScale=new Vector3(girth,tall,girth);head.localScale=new Vector3(1/girth,1/tall,1/girth);seed=UnityEngine.Random.value*90;phase=UnityEngine.Random.value;heading=transform.eulerAngles.y;walk=0;
 }
 float walk,heading,bank,fall;
 /// <summary>0-1 quanto la mano è alla bocca; telefono in mano.</summary>
 public float eating;public bool phoning;GameObject held;
 /// <summary>Oggetto nella mano destra; null lo toglie.</summary>
 public void Hold(GameObject o){if(held)Destroy(held);held=o;if(!o||!elbows[1])return;o.transform.SetParent(elbows[1],false);o.transform.localPosition=new Vector3(.02f,-.33f,.07f);o.transform.localRotation=Quaternion.Euler(70,0,0);}
 /// <summary>In salto o in caduta: ginocchia raccolte, braccia larghe.</summary>
 public bool air;
 /// <summary>Nasconde l'omino senza fermarlo, quando la camera gli finisce addosso.</summary>
 public void Reveal(bool on){if(body&&body.gameObject.activeSelf!=on)body.gameObject.SetActive(on);}
 void Update(){
  if(!body)return;
  float dt=Time.deltaTime,t=Time.time+seed,k=1-Mathf.Exp(-11*dt);if(dt<=0)return;
  // gonne, vestiti e grembiuli: passo piu' corto, cosi' le gambe non bucano la stoffa
  float shorten=look.style==3||look.style==4||look.style==5||look.style==Look.Dress?.62f:1;
  bool going=speed>.08f&&pose!=Pose.Drive&&pose!=Pose.Sit;pace=Mathf.Lerp(pace,going?speed:0,1-Mathf.Exp(-9*dt));
  walk=Mathf.MoveTowards(walk,going?1:0,dt*(going?6:4.5f));fall=Mathf.MoveTowards(fall,air?1:0,dt*6);
  float v=Mathf.Max(.3f,pace),run=Gait.Run(v)*walk;phase+=v/(Gait.Stride(v)*shorten)*dt*(walk>.02f?1:0);phase-=Mathf.Floor(phase);
  float yaw=transform.eulerAngles.y,turn1=Mathf.DeltaAngle(heading,yaw)/dt;heading=yaw;bank=Mathf.Lerp(bank,Mathf.Clamp(-turn1*.035f*Mathf.Clamp01(pace/3),-9,9),1-Mathf.Exp(-6*dt));
  sit=Mathf.MoveTowards(sit,pose==Pose.Sit||pose==Pose.Drive?1:0,dt*2.5f);
  float swing=Mathf.Cos(2*Mathf.PI*(phase-.02f)),drop=Gait.Bob(phase,v,walk)-.02f*fall,ease=Mathf.Sin(t*.62f),breath=Mathf.Sin(t*1.9f),still=1-walk;
  // bacino: oscilla verso la gamba d'appoggio, si piega in curva e in corsa si inclina
  float sway=-Mathf.Sin(2*Mathf.PI*(phase-.05f))*.016f*walk*(1-run*.6f)+ease*.008f*still*(1-sit);
  body.localPosition=new Vector3(sway,Mathf.Lerp(drop,-.2f,sit)-.004f*still*(1-sit)*(1+breath*.4f),.05f*sit);
  body.localRotation=Quaternion.Euler(0,0,bank);
  float lean=Mathf.Lerp(2.5f*walk,13,run)+(pose==Pose.Use&&!going?9:0)-4*sit+4*fall;
  spine.localRotation=Quaternion.Slerp(spine.localRotation,Quaternion.Euler(lean+breath*.7f*still,-swing*Mathf.Lerp(5,9,run)*walk+ease*1.6f*still,-sway*150+Mathf.Sin(4*Mathf.PI*phase)*.8f*walk),k*1.4f);
  // la testa resta stabile: compensa il busto e si guarda attorno da fermo
  head.localRotation=Quaternion.Slerp(head.localRotation,Quaternion.Euler((phoning?20:0)-lean*.72f+(pose==Pose.Use&&!going?18:0)+Mathf.Sin(t*.7f)*2.4f*(.35f+.65f*still),swing*Mathf.Lerp(3.5f,6,run)*walk+Mathf.Sin(t*.43f)*Mathf.Lerp(20,5,walk),sway*90),k*.7f);
  for(int i=0;i<2;i++){
   float side=i*2-1,p=phase+i*.5f,cross=i==0?swing:-swing;
   var leg=Gait.Leg(p,v,walk,Gait.Bob(phase,v,walk)-.006f*still,shorten);
   if(fall>0){var tuck=i==0?new Vector3(-52,74,-6):new Vector3(-14,48,20);leg=Vector3.Lerp(leg,tuck,fall*.85f);}
   if(sit>0)leg=Vector3.Lerp(leg,new Vector3(-86,84,2),sit);
   hips[i].localRotation=Quaternion.Euler(leg.x,0,side*(1.2f*still+7*sit)-bank*.6f);knees[i].localRotation=Quaternion.Euler(leg.y,0,0);if(feet[i])feet[i].localRotation=Quaternion.Euler(leg.z,side*(6*still*(1-sit)),0);
   // braccia opposte alle gambe: sciolte nel passo, raccolte nella corsa
   float forward=Mathf.Max(0,-cross),up=cross*Mathf.Lerp(19,38,run)*walk+6*run+breath*1.2f*still,bend=Mathf.Lerp(-12-10*forward*walk,-84-16*forward,run)-3*still,outward=side*(Mathf.Lerp(5,9,run)+1.2f*still*ease),turn=0,twist=-side*Mathf.Lerp(4,20,run)*walk;
   if(fall>0){up=Mathf.Lerp(up,-34,fall);outward=Mathf.Lerp(outward,side*46,fall);bend=Mathf.Lerp(bend,-36,fall);}
   if(!going)switch(pose){
    case Pose.Use:up=-48-10*Mathf.Sin(t*2.6f+i*1.7f);bend=-46-12*Mathf.Sin(t*3.1f+i);break;
    case Pose.Bar:up=i==1?-35-24*Mathf.Max(0,Mathf.Sin(t*.8f)):-26;bend=i==1?-64-42*Mathf.Max(0,Mathf.Sin(t*.8f)):-52;break;
    case Pose.Sit:up=-34;bend=-38;break;
    case Pose.Drive:up=-52;bend=-34;break;
    case Pose.Cross:up=i==0?-34:-26;bend=i==0?-88:-80;twist=-side*(66+2*Mathf.Sin(t));outward=side*9;break;
    case Pose.Deal:up=-40-8*Mathf.Sin(t*3+i*2);bend=-52-14*Mathf.Max(0,Mathf.Sin(t*2.2f+i*2.4f));turn=-side*10*Mathf.Sin(t*2.2f);break;
    case Pose.Cheer:up=-150-14*Mathf.Sin(t*9);bend=-22;break;
    case Pose.Wave:if(i==1){up=-150;bend=-30-25*Mathf.Sin(t*8);}break;
   }
   if(i==1&&eating>0){up=Mathf.Lerp(-34,-62,eating);bend=Mathf.Lerp(-70,-122,eating);twist=-22*eating;outward=4;}
   if(i==1&&phoning){up=-44+1.5f*Mathf.Sin(t*2);bend=-92;twist=-16;outward=2;}
   float q=1-Mathf.Exp(-Mathf.Lerp(9,20,run)*dt);arms[i].localRotation=Quaternion.Slerp(arms[i].localRotation,Quaternion.Euler(up,turn,outward),q);
   elbows[i].localRotation=Quaternion.Slerp(elbows[i].localRotation,Quaternion.Euler(bend,twist,0),q);
  }
  blink-=dt;if(blink<-.11f)blink=UnityEngine.Random.Range(1.6f,5);
  if(lids&&lids.gameObject.activeSelf!=blink<0)lids.gameObject.SetActive(blink<0);
  mouth.localScale=pose==Pose.Cheer?new Vector3(1.2f,3.2f,1):Vector3.one;
 }
}
}
