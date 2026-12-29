using System;
using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Aspetto personale: indici compatti, trasmissibili come testo.</summary>
[Serializable] public struct Look {
 public int skin,hair,shade,top,pants,style,extra,face;
 public static readonly string[] Skins={"BD805F","89563E","D69D74","AA6E51","E8B892","5F3B2B"};
 public static readonly string[] Shades={"322323","5A3826","A5703A","C9B8A4","1D1B1E","8E3B2A"};
 public static readonly string[] Tops={"394249","784339","435E54","A68B60","5B4A7A","B0572F","2E5E86","C9BBA0","7A2F3B","2A2A30"};
 public static readonly string[] Bottoms={"394352","393439","5C4B3C","26282E","6B6A5E","4A5A44"};
 public static readonly string[] HairNames={"Berretto","Cappellino","Corti","Lunghi","Chignon","Ricci","Stempiato","Fedora"};
 public static readonly string[] Styles={"Felpa","Maglia","Completo","Grembiule","Gonna","Gonna e felpa"};
 public static readonly string[] Extras={"Niente","Occhiali","Occhiali scuri","Borsa"};
 public static readonly string[] Faces={"Rasato","Baffi","Barba"};
 public string Pack()=>skin+"."+hair+"."+shade+"."+top+"."+pants+"."+style+"."+extra+"."+face;
 public static Look Unpack(string s){
  var l=new Look();var a=(s??"").Split('.');int At(int i,int n)=>a.Length>i&&int.TryParse(a[i],out int v)?Mathf.Clamp(v,0,n-1):0;
  l.skin=At(0,Skins.Length);l.hair=At(1,HairNames.Length);l.shade=At(2,Shades.Length);l.top=At(3,Tops.Length);l.pants=At(4,Bottoms.Length);
  l.style=At(5,Styles.Length);l.extra=At(6,Extras.Length);l.face=At(7,Faces.Length);return l;
 }
 public static Look Any(System.Random r){
  bool skirt=r.Next(4)==0;
  return new Look{skin=r.Next(Skins.Length),hair=skirt?3+r.Next(3):r.Next(HairNames.Length),shade=r.Next(Shades.Length),top=r.Next(Tops.Length),pants=r.Next(Bottoms.Length),
   style=skirt?4+r.Next(2):r.Next(7) switch{0=>2,1=>2,2=>1,3=>1,4=>1,_=>0},extra=r.Next(8) switch{0=>1,1=>2,2=>3,3=>3,_=>0},face=skirt?0:r.Next(5) switch{0=>1,1=>2,_=>0}};
 }
}
/// <summary>Personaggio articolato, stessa costruzione del cliente ai tre bicchieri.</summary>
public class Puppet:MonoBehaviour {
 static Transform cast,extras;
 static Shader lit;
 static readonly Dictionary<string,Material> paints=new Dictionary<string,Material>();
 public Look look;
 public string uniform="";
 Transform body,spine,head,eyes,mouth;
 readonly Transform[] arms=new Transform[2],elbows=new Transform[2],hips=new Transform[2],knees=new Transform[2],brows=new Transform[2];
 float phase,blink,sit,girth=1;
 public enum Pose{Stand,Sit,Use,Bar,Cheer,Wave}
 public Pose pose;
 public float speed;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){cast=extras=null;lit=null;paints.Clear();}
 static Material Paint(string hex){
  if(paints.TryGetValue(hex,out var m)&&m)return m;
  if(!lit)lit=Resources.Load<Material>("City/Mats/Cream").shader;
  ColorUtility.TryParseHtmlString("#"+hex,out var c);m=new Material(lit){name=hex,color=c,enableInstancing=true};m.SetFloat("_Smoothness",.2f);paints[hex]=m;return m;
 }
 public static Transform Source(string key){
  if(!cast){cast=Resources.Load<GameObject>("Cast03").transform;extras=Resources.Load<GameObject>("City/Models/Extras").transform;}
  var t=extras.Find(key);return t?t:cast.Find(key);
 }
 static Transform Joint(Transform parent,string label,Vector3 p){var t=new GameObject(label).transform;t.SetParent(parent,false);t.localPosition=p;return t;}
 Transform Part(string key,Transform parent,Vector3 offset,float mirror=1){
  var source=Source(key);if(!source)return null;
  var holder=Joint(parent,key,offset);holder.localScale=new Vector3(mirror,1,1);
  var t=Instantiate(source,holder,false);t.gameObject.layer=1;
  var r=t.GetComponent<Renderer>();var list=r.sharedMaterials;
  for(int i=0;i<list.Length;i++){
   string id=list[i].name.Split('.')[0];
   list[i]=Paint(id switch{
    "Skin"=>Look.Skins[look.skin],"Nail"=>"D9A78C","Cloth"=>uniform!=""?uniform:Look.Tops[look.top],"Pants"=>uniform!=""?"26282E":Look.Bottoms[look.pants],
    "Hair"=>Look.Shades[look.shade],"Trim"=>key=="Skirt"?Look.Bottoms[look.pants]:"24262B","Ink"=>"231B1C","Eye"=>"F1E3D0","Sole"=>"C9C0AC","Lip"=>key=="Suit"?"9A2F2F":"6B3A30","Leather"=>"6A3328",_=>"292729"});
  }
  r.sharedMaterials=list;return holder;
 }
 public void Build(Look l,string livery=""){
  look=l;uniform=livery;
  if(body)Destroy(body.gameObject);
  body=Joint(transform,"Corpo",Vector3.zero);spine=Joint(body,"Busto",Vector3.up*.83f);
  var low=Vector3.down*.83f;
  Part("Torso",spine,low);
  if(l.style==0||l.style==5)Part("Hood",spine,low);
  if(l.style==2)Part("Suit",spine,low);
  if(l.style==3)Part("Apron",spine,low);
  if(l.style>=4)Part("Skirt",spine,low);
  if(l.extra==3)Part("Bag",spine,low);
  // corporature diverse dalla stessa base
  girth=.94f+(l.top*7+l.skin*3+l.shade)%5*.045f;
  if((l.top+l.pants)%5==0&&l.style!=2&&l.style<4)Part("Belly",spine,low);
  var pivot=Vector3.up*1.455f;head=Joint(spine,"Collo",pivot-Vector3.up*.83f);
  Part("Face",head,-pivot);
  Part(uniform=="2C3E63"?"PoliceCap":new[]{"Beanie","Cap","Crop","LongHair","Bun","Curly","Balding","Fedora"}[l.hair],head,-pivot);
  if(l.extra==1)Part("Glasses",head,-pivot);
  if(l.extra==2)Part("Shades",head,-pivot);
  if(l.face==1)Part("Moustache",head,-pivot);
  if(l.face==2)Part("Beard",head,-pivot);
  Transform Feature(string key,Vector3 p){var t=Joint(head,key+" perno",p-pivot);Part(key,t,-p);return t;}
  eyes=Feature("Pupils",new Vector3(0,1.626f,.175f));mouth=Feature("Mouth",new Vector3(0,1.492f,.17f));
  for(int i=0;i<2;i++){
   int side=i*2-1;
   brows[i]=Feature("Brow"+side,new Vector3(-side*.073f,1.673f,.171f));
   hips[i]=Joint(body,"Anca",new Vector3(side*.106f,.84f,0));Part("Thigh",hips[i],Vector3.down*.84f);
   knees[i]=Joint(hips[i],"Ginocchio",Vector3.down*.36f);Part("Shin",knees[i],Vector3.down*.48f);
   arms[i]=Joint(spine,"Spalla",new Vector3(.241f*side,.465f,0));Part("Upper",arms[i],Vector3.down*1.295f);
   elbows[i]=Joint(arms[i],"Gomito",Vector3.down*.264f);Part("Fore",elbows[i],Vector3.down*1.031f,-side);
  }
  float tall=.93f+(l.skin*5+l.hair*3+l.pants)%6*.024f;body.localScale=new Vector3(girth,tall,girth);
  phase=UnityEngine.Random.value*9;
 }
 void Update(){
  if(!body)return;
  float dt=Time.deltaTime,t=Time.time+phase;
  phase+=speed*dt*4.7f;
  float move=Mathf.Clamp01(speed/1.2f),swing=Mathf.Sin(phase),k=1-Mathf.Exp(-9*dt);
  if(speed<.05f)move=0;
  sit=Mathf.MoveTowards(sit,pose==Pose.Sit?1:0,dt*2.5f);
  body.localPosition=new Vector3(0,-.36f*sit+.02f*Mathf.Abs(Mathf.Cos(phase))*move+.003f*Mathf.Sin(t*2.2f),.05f*sit);
  spine.localRotation=Quaternion.Slerp(spine.localRotation,Quaternion.Euler(3*move+(pose==Pose.Use?9:0)-4*sit,-swing*5*move,swing*1.6f*move),k);
  head.localRotation=Quaternion.Slerp(head.localRotation,Quaternion.Euler((pose==Pose.Use?14:0)+Mathf.Sin(t*.7f)*3,Mathf.Sin(t*.43f)*(speed<.05f?22:7)+swing*3*move,0),k*.5f);
  for(int i=0;i<2;i++){
   float side=i*2-1,s=swing*side;
   hips[i].localRotation=Quaternion.Slerp(hips[i].localRotation,Quaternion.Euler(Mathf.Lerp(-s*29*move,-86,sit),0,side*1.5f),k*1.5f);
   knees[i].localRotation=Quaternion.Slerp(knees[i].localRotation,Quaternion.Euler(Mathf.Lerp(Mathf.Max(0,Mathf.Cos(phase+(side>0?Mathf.PI:0)))*48*move+3,84,sit),0,0),k*1.5f);
   float up=s*24*move,bend=-14-10*move,outward=side*4;
   if(speed<.05f)switch(pose){
    case Pose.Use:up=-48-10*Mathf.Sin(t*2.6f+i*1.7f);bend=-46-12*Mathf.Sin(t*3.1f+i);break;
    case Pose.Bar:up=i==1?-35-24*Mathf.Max(0,Mathf.Sin(t*.8f)):-26;bend=i==1?-64-42*Mathf.Max(0,Mathf.Sin(t*.8f)):-52;break;
    case Pose.Sit:up=-34;bend=-38;break;
    case Pose.Cheer:up=-150-14*Mathf.Sin(t*9);bend=-22;break;
    case Pose.Wave:if(i==1){up=-150;bend=-30-25*Mathf.Sin(t*8);}break;
   }
   arms[i].localRotation=Quaternion.Slerp(arms[i].localRotation,Quaternion.Euler(up,0,outward),k);
   elbows[i].localRotation=Quaternion.Slerp(elbows[i].localRotation,Quaternion.Euler(bend,0,0),k);
  }
  blink-=dt;if(blink<-.11f)blink=UnityEngine.Random.Range(1.6f,5);
  eyes.localScale=new Vector3(1,blink<0?.12f:1,1);
  mouth.localScale=pose==Pose.Cheer?new Vector3(1.1f,4,1):Vector3.one;
 }
}
}
