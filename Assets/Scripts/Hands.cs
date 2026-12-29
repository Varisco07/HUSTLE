using UnityEngine;
namespace Hustle {
/// <summary>Coppia di mani del banco con pose miscelate. Condivisa dai due tavolini.</summary>
public class HandPair {
 public enum Grip{Rest,Cup,Point,Pinch}
 public readonly Transform[] hands=new Transform[2];
 readonly Transform[] sleeves=new Transform[2];
 readonly SkinnedMeshRenderer[] skins=new SkinnedMeshRenderer[2];
 readonly float[,] weights=new float[2,4];
 static readonly string[] keys={"Rest","Grip","Point","Pinch"};
 readonly int[] index=new int[4];
 // punto fra pollice e indice, nello spazio della mano, che deve coincidere con la presa
 static readonly Vector3[] hold={Vector3.zero,new Vector3(0,-.047f,.079f),new Vector3(-.034f,-.004f,.172f),new Vector3(-.036f,-.046f,.108f)};
 public HandPair(Transform parent,City city){
  for(int i=0;i<2;i++){
   hands[i]=new GameObject(i==0?"Mano sinistra":"Mano destra").transform;hands[i].SetParent(parent,false);
   var mesh=city.Spawn("Hand",hands[i],Vector3.zero,0).transform;mesh.localScale=new Vector3(i==0?-1.12f:1.12f,1.12f,1.12f);
   skins[i]=mesh.GetComponentInChildren<SkinnedMeshRenderer>();
   if(skins[i])for(int k=0;k<4;k++)for(int b=0;b<skins[i].sharedMesh.blendShapeCount;b++)if(skins[i].sharedMesh.GetBlendShapeName(b).EndsWith(keys[k]))index[k]=b;
   sleeves[i]=city.Spawn("Forearm",hands[i],Vector3.zero,0).transform;sleeves[i].localScale=Vector3.one*1.12f;
   weights[i,0]=1;hands[i].gameObject.SetActive(false);
  }
 }
 public void Show(bool on){foreach(var h in hands)if(h.gameObject.activeSelf!=on)h.gameObject.SetActive(on);}
 /// <summary>Porta la presa sul punto, con l'avambraccio diretto verso la spalla fuori campo.</summary>
 public void Drive(int i,Vector3 target,Grip grip,Vector3 shoulder,float dt,float follow=18){
  int side=i*2-1;var h=hands[i];
  for(int k=0;k<4;k++){
   weights[i,k]=Mathf.MoveTowards(weights[i,k],k==(int)grip?1:0,dt*7);
   if(skins[i])skins[i].SetBlendShapeWeight(index[k],Mathf.SmoothStep(0,1,weights[i,k])*100);
  }
  var forward=target-shoulder;
  float pitch=grip==Grip.Cup?21:grip==Grip.Pinch?24:grip==Grip.Point?20:8;
  float yaw=Mathf.Atan2(forward.x,forward.z)*Mathf.Rad2Deg*.55f;
  var look=Quaternion.Euler(pitch,yaw,side*(grip==Grip.Rest?-9:-4));
  var grab=hold[(int)grip]*1.12f;grab.x*=side;
  var wrist=target-look*grab;
  float t=1-Mathf.Exp(-follow*dt);
  h.position=Vector3.Lerp(h.position,wrist,t);h.rotation=Quaternion.Slerp(h.rotation,look,t);
  // la manica va dal polso alla spalla: il polso si piega, l'avambraccio resta basso e fuori campo
  var arm=h.position-shoulder;
  if(arm.sqrMagnitude>.01f){sleeves[i].rotation=Quaternion.LookRotation(arm,Vector3.up);sleeves[i].localScale=new Vector3(1.12f,1.12f,Mathf.Max(1.12f,arm.magnitude/.5f));}
 }
}
public partial class Street {
 readonly Transform[] notes=new Transform[10];
 HandPair pair;
 int heldCup=-1,gripSide;
 float scrape;
 Vector3 lastCup;
 void SetTable(){
  if(town)pair=new HandPair(transform,town.city);
  stake.position=new Vector3(-.535f,.782f,.116f);notes[0]=stake;
  for(int j=1;j<notes.Length;j++){
   var note=Instantiate(stake,stake.position+new Vector3(.003f*Mathf.Sin(j),.0082f*j,0),Quaternion.Euler(0,-19+j%3*3,0));
   note.SetParent(stake,true);notes[j]=note;
  }
 }
 void FollowHands(){
  for(int j=1;j<notes.Length;j++)notes[j].gameObject.SetActive(j*5<game.Stake);
  if(pair==null)return;
  bool show=player.seated&&!hideHud&&game.State>=Phase.PlaceBet&&game.State<=Phase.ReactToResult;
  pair.Show(show);if(!show)return;
  int a=drag>=0?drag:busy?heldCup:-1;
  bool reveal=game.State==Phase.ReactToResult||game.State==Phase.FollowCups&&age<1.1f;
  if(reveal)a=game.Die;
  for(int i=0;i<2;i++){
   int side=i*2-1,primary=reveal?(a>=0&&cups[a].position.x<-.09f?0:1):gripSide;
   var shoulder=new Vector3(.46f*side,.9f,-1.08f);
   var target=new Vector3(.27f*side,.822f+.003f*Mathf.Sin(Time.time*2+i),-.30f);var grip=HandPair.Grip.Rest;
   if(i==primary&&a>=0){target=cups[a].position+Vector3.up*.118f;grip=HandPair.Grip.Cup;}
   else if(other>=0&&a>=0&&other!=a){target=cups[other].position+Vector3.up*.118f;grip=HandPair.Grip.Cup;}
   else if(reveal&&game.State==Phase.FollowCups&&age<.8f){target=die.position+new Vector3(side*.02f,.045f,-.03f);grip=HandPair.Grip.Point;}
   else if(armed>=0){target=new Vector3(.17f*side,.835f,-.2f);grip=HandPair.Grip.Pinch;}
   pair.Drive(i,target,grip,shoulder,Time.deltaTime,grip==HandPair.Grip.Cup?34:13);
  }
  if(drag>=0&&!lifted&&Time.time>scrape&&Vector3.Distance(lastCup,cups[drag].position)>.038f){
   audioOut.PlayOneShot(clips[0],.21f*fx);scrape=Time.time+.076f;lastCup=cups[drag].position;
  }
 }
}
}
