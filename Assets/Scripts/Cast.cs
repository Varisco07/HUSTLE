using UnityEngine;
using System.Collections.Generic;
namespace Hustle {
public partial class Street {
 public enum Outfit { Milo, Nora, Elia, Teo }
 public Outfit outfit;
 public string GuestName=>outfit.ToString();
 Transform spine03,body03,eyes03,lips03,source03;
 readonly Transform[] elbows=new Transform[2],brows=new Transform[2];
 readonly Dictionary<string,Material> fabrics=new();
 static Transform Joint(Transform parent,string label,Vector3 position){
  var joint=new GameObject(label).transform;joint.SetParent(parent,false);joint.localPosition=position;return joint;
 }
 Material Tint(string hex,float gloss=.19f){
  if(fabrics.TryGetValue(hex,out var m))return m;
  ColorUtility.TryParseHtmlString("#"+hex,out var c);
  m=new Material(cups[0].GetComponent<Renderer>().sharedMaterial.shader){color=c,name=hex,enableInstancing=true};
  m.SetFloat("_Smoothness",gloss);fabrics.Add(hex,m);return m;
 }
 void OnDestroy(){if(!Application.isPlaying)return;Destroy(safeArc);Destroy(waitArc);foreach(var m in fabrics.Values)Destroy(m);}
 Transform Part03(string key,Transform parent,Vector3 offset){
  var original=Puppet.Source(key);
  var part=Instantiate(original,parent,false);part.name=key;part.localPosition+=offset;
  var r=part.GetComponent<Renderer>();var list=r.sharedMaterials;
  for(int j=0;j<list.Length;j++){
   var id=list[j].name.Split('.')[0];
   list[j]=Tint(id switch{
    "Skin"=>new[]{"BD805F","89563E","D69D74","AA6E51"}[(int)outfit],
    "Cloth"=>new[]{"394249","784339","435E54","A68B60"}[(int)outfit],
    "Nail"=>"D9A78C","Iris"=>new[]{"5E7F8C","4A3524","5B7A45","8A6A3A"}[(int)outfit],"Shine"=>"FFFFFF","Trim"=>"24262B","Ink"=>"231B1C","Eye"=>"F6EFE2","Pants"=>outfit==Outfit.Teo?"393439":"394352",
    "Sole"=>"BDB5A1","Hair"=>"322323","Lip"=>"562F27",_=>"292729"});
  }
  r.sharedMaterials=list;return part;
 }
 public void Dress(Outfit variant){
  outfit=variant;
  if(body03){body03.gameObject.SetActive(false);Destroy(body03.gameObject);}
  source03=Resources.Load<GameObject>("Cast03").transform;
  foreach(Transform old in milo)old.gameObject.SetActive(false);
  body03=Joint(milo,"Cast",Vector3.zero);
  spine03=Joint(body03,"Spine",Vector3.up*.83f);
  Part03("Torso",spine03,Vector3.down*.83f);
  if((int)variant<2)Part03("Hood",spine03,Vector3.down*.83f);
  Vector3 pivot=Vector3.up*1.455f;
  head=Joint(spine03,"Neck",pivot-Vector3.up*.83f);
  Part03("Face",head,-pivot);
  Part03(variant==Outfit.Milo?"Beanie":variant==Outfit.Elia?"Cap":"Crop",head,-pivot);
  Transform Feature(string label,Vector3 pos){
   var bone=Joint(head,label+" pivot",pos-pivot);Part03(label,bone,-pos);return bone;
  }
  eyes03=Feature("Pupils",new Vector3(0,1.626f,.175f));
  lips03=Feature("Mouth",new Vector3(0,1.492f,.17f));
  for(int i=0;i<2;i++){
   int side=2*i-1;
   brows[i]=Feature("Brow"+side,new Vector3(-side*.073f,1.673f,.171f));
   legs[i]=Joint(body03,"Hip"+i,new Vector3(side*.106f,.84f,0));
   Part03("Leg",legs[i],Vector3.down*.84f);
   arms[i]=Joint(spine03,"Shoulder"+i,new Vector3(.241f*side,.465f,0));
   Part03("Upper",arms[i],Vector3.down*1.295f);
   elbows[i]=Joint(arms[i],"Elbow",Vector3.down*.264f);
   var fore=Joint(elbows[i],"Avambraccio",Vector3.down*1.031f);fore.localScale=new Vector3(-side,1,1);Part03("Fore",fore,Vector3.zero);
  }
 }
 void Expression(float t,float beat,float gaze,float walk,bool won){
  float breath=Mathf.Sin(t*2.35f);
  body03.localPosition=Vector3.up*(.004f*breath+.014f*Mathf.Abs(walk));
  float lean=player.seated&&walk==0?1:0;
  spine03.localRotation=Quaternion.Slerp(spine03.localRotation,Quaternion.Euler(lean*(12+breath-beat*12),0,lean*2),Time.deltaTime*6);
  spine03.localPosition=Vector3.Lerp(spine03.localPosition,Vector3.up*(.83f-.048f*lean),Time.deltaTime*6);
  float doubt=Mathf.Clamp01(npc.suspicion*2);
  bool angry=game.Caught;
  float surprise=beat*(age<.34f?1:0);
  float laugh=won&&!angry?beat*(.5f+.5f*Mathf.Sin(age*23)):0;
  float k=1-Mathf.Exp(-13*Time.deltaTime);
  eyes03.localPosition=Vector3.Lerp(eyes03.localPosition,new Vector3(-gaze*.03f,.171f-(player.seated?.009f:0),.175f),k);
  lips03.localScale=Vector3.Lerp(lips03.localScale,new Vector3(1-.48f*surprise+beat*.12f,1+surprise*2+3*laugh,1),k);
  lips03.localRotation=Quaternion.Euler(0,0,beat*(angry?-9:won?8:-5));
  for(int i=0;i<2;i++){
   float side=i*2-1;
   var pos=brows[i].localPosition;pos.y=.218f+surprise*.018f+(i==0?.015f:0)*doubt-(angry?beat*.01f:0);
   brows[i].localPosition=Vector3.Lerp(brows[i].localPosition,pos,k);
   brows[i].localRotation=Quaternion.Euler(0,0,side*(doubt*7+beat*(angry?12:won?-7:5)));
   elbows[i].localRotation=Quaternion.Slerp(elbows[i].localRotation,Quaternion.Euler(-14-5*breath-(player.seated?39:0)-beat*33+reach*24,0,0),k);
  }
 }
}
}
