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
 float blink;readonly Transform[] feet=new Transform[2];
 /// <summary>Tutto il movimento sta qui; l'omino applica solo le rotazioni.</summary>
 public readonly Motion move=new Motion();
 public Motion.Pose pose{get=>move.pose;set=>move.pose=value;}
 public float speed{get=>move.speed;set=>move.speed=value;}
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
  float girth=(l.sex==1?.9f:.95f)+(l.top*7+l.skin*3+l.shade)%5*.028f,tall=(l.sex==1?.93f:.97f)+(l.skin*5+l.hair*3+l.pants)%6*.018f;body.localScale=new Vector3(girth,tall,girth);head.localScale=new Vector3(1/girth,1/tall,1/girth);move.seed=UnityEngine.Random.value*90;move.Reset(transform.eulerAngles.y,UnityEngine.Random.value);
  // gonne, vestiti e grembiuli: passo più corto, così le gambe non bucano la stoffa
  move.shorten=l.style==3||l.style==4||l.style==5||l.style==Look.Dress?.62f:1;
 }
 GameObject held;
 /// <summary>Oggetto nella mano destra; null lo toglie.</summary>
 public void Hold(GameObject o){if(held)Destroy(held);held=o;if(!o||!elbows[1])return;o.transform.SetParent(elbows[1],false);o.transform.localPosition=new Vector3(-.035f,-.335f,.035f);o.transform.localRotation=Quaternion.Euler(90,0,0);foreach(var t in o.GetComponentsInChildren<Transform>())t.gameObject.layer=1;}
 /// <summary>Senza testa quando si guarda dai suoi occhi.</summary>
 public void Headless(bool on){if(head)head.gameObject.SetActive(!on);}
 /// <summary>Nasconde l'omino senza fermarlo, quando la camera gli finisce addosso.</summary>
 public void Reveal(bool on){if(body&&body.gameObject.activeSelf!=on)body.gameObject.SetActive(on);}
 void Update(){
  if(!body)return;
  if(!mine){bool close=(transform.position+Vector3.up*(pose==Motion.Pose.Stool?1.55f:1.45f)-Lens).sqrMagnitude<Bubble;if(close!=shy){shy=close;Reveal(!close);}if(shy)return;}
  float dt=Time.deltaTime;if(dt<=0)return;move.Step(dt,transform.eulerAngles.y,Time.time);
  body.localPosition=move.at;body.localRotation=move.body;spine.localRotation=move.spine;head.localRotation=move.head;
  for(int i=0;i<2;i++){arms[i].localRotation=move.arm[i];elbows[i].localRotation=move.elbow[i];hips[i].localRotation=move.hip[i];knees[i].localRotation=move.knee[i];if(feet[i])feet[i].localRotation=move.foot[i];}
  // ciò che si beve resta dritto, si inclina solo alla bocca
  if(held&&!phoning)held.transform.rotation=Quaternion.Slerp(Quaternion.Euler(0,transform.eulerAngles.y,0),transform.rotation*Quaternion.Euler(-38,0,0),eating);
  blink-=dt;if(blink<-.11f)blink=UnityEngine.Random.Range(1.6f,5);
  if(lids&&lids.gameObject.activeSelf!=(blink<0||pose==Motion.Pose.Lie))lids.gameObject.SetActive(blink<0||pose==Motion.Pose.Lie);
  mouth.localScale=pose==Motion.Pose.Cheer?new Vector3(1.2f,3.2f,1):Vector3.one;
 }
}
}
