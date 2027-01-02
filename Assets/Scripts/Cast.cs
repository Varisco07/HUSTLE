using UnityEngine;
using System.Collections.Generic;
namespace Hustle {
public partial class Street {
 public enum Outfit { Milo, Nora, Elia, Teo }
 public Outfit outfit;
 public string GuestName=>Gig>0?(GigTurn%Mathf.Max(1,gigLooks.Count)==0?gigName:"Amico di "+gigName):outfit.ToString();
 Look worn;Transform spine03,body03,eyes03,lips03;int served;
 readonly Transform[] elbows=new Transform[2],brows=new Transform[2];
 void OnDestroy(){if(!Application.isPlaying)return;Destroy(safeArc);Destroy(waitArc);}
 /// <summary>Un cliente nuovo a ogni giro. Il nome resta quello del turno.</summary>
 public void Dress(Outfit variant){
  outfit=variant;if(body03){body03.gameObject.SetActive(false);Destroy(body03.gameObject);}foreach(Transform old in milo)old.gameObject.SetActive(false);
  var dice=new System.Random(++served*7919+(int)variant);var look=Look.Any(dice,variant==Outfit.Nora?1:variant==Outfit.Elia||variant==Outfit.Milo?0:dice.Next(2));if(guise.HasValue)look=guise.Value;else if(client==Client.Riccone&&Gig==0){look.style=look.sex==0?2:7;look.top=look.sex==0?6:4;look.cloth=look.sex==0?2:0;look.neck=look.sex==0?0:7;look.tone=7;look.pants=0;look.extra=look.sex==0?5:8;look.shoe=1;look.girth=6;if(look.sex==0)look.hair=26;}
  look.tool=0; // al tavolo le mani servono libere: niente valigette né bastoni
  worn=look;var g=rig03=Puppet.Assemble(milo,look);body03=g.body;spine03=g.spine;head=g.head;headAdd=spineAdd=Quaternion.identity;eyes03=g.eyes;lips03=g.mouth;for(int i=0;i<2;i++){brows[i]=g.brows[i];legs[i]=g.hips[i];arms[i]=g.arms[i];elbows[i]=g.elbows[i];}
 }
 Puppet.Rig rig03;
 void Expression(float t,float beat,float gaze,float walk,bool won){
  float breath=Mathf.Sin(t*2.35f);
  body03.localPosition=Vector3.up*(.004f*breath+.014f*Mathf.Abs(walk));
  float lean=player.seated&&walk==0?1:0;
  spine03.localRotation=Quaternion.Slerp(spine03.localRotation,Quaternion.Euler(lean*(12+breath-beat*12),0,lean*2),Time.deltaTime*6);
  spine03.localPosition=Vector3.Lerp(spine03.localPosition,Vector3.up*(Puppet.Hip-.03f*lean),Time.deltaTime*6);
  float doubt=Mathf.Clamp01(npc.suspicion*2);
  bool angry=game.Caught;
  float surprise=beat*(age<.34f?1:0);
  float laugh=won&&!angry?beat*(.5f+.5f*Mathf.Sin(age*23)):0;
  float k=1-Mathf.Exp(-13*Time.deltaTime);
  eyes03.localPosition=Vector3.Lerp(eyes03.localPosition,new Vector3(-gaze*.02f,Puppet.Eyes.y-Puppet.Neck-(player.seated?.01f:0),Puppet.Eyes.z-.004f*Mathf.Abs(gaze)),k);
  lips03.localScale=Vector3.Lerp(lips03.localScale,new Vector3(1-.48f*surprise+beat*.12f,1+surprise*2+3*laugh,1),k);
  lips03.localRotation=Quaternion.Euler(0,0,beat*(angry?-9:won?8:-5));
  for(int i=0;i<2;i++){
   float side=i*2-1;
   var pos=brows[i].localPosition;pos.y=Puppet.Brow-Puppet.Neck+surprise*.018f+(i==0?.015f:0)*doubt-(angry?beat*.01f:0);
   brows[i].localPosition=Vector3.Lerp(brows[i].localPosition,pos,k);
   brows[i].localRotation=Quaternion.Euler(0,0,side*(doubt*7+beat*(angry?12:won?-7:5)));
   elbows[i].localRotation=Quaternion.Slerp(elbows[i].localRotation,Quaternion.Euler(-14-5*breath-(player.seated?39:0)-beat*33+reach*24,0,0),k);
  }
  rig03?.Settle(angry||surprise>.3f?Puppet.Opened:won&&beat>.2f?Puppet.Fisted:reach>.3f?Puppet.Pointing:Puppet.Cupped,angry||beat>.2f||reach>.3f?1:.3f+.25f*Mathf.Sin(t*1.9f));
 }
}
}
