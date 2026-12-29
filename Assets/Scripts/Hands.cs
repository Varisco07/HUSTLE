using UnityEngine;
namespace Hustle {
public partial class Street {
 readonly Transform[] hands=new Transform[2],cuffs=new Transform[2];
 readonly Transform[] notes=new Transform[10];
 int heldCup=-1,gripSide;
 float scrape;
 void SetTable(){
  for(int i=0;i<2;i++){
   hands[i]=Joint(transform,"Mano "+i,Vector3.zero);
   var hand=Part03("Grip",hands[i],Vector3.zero);
   hand.localRotation=Quaternion.Euler(0,180,0);
   hand.localScale=new Vector3(i==0?-1:1,1,1);
   var sleeve=GameObject.CreatePrimitive(PrimitiveType.Capsule);
   Destroy(sleeve.GetComponent<Collider>());sleeve.GetComponent<Renderer>().sharedMaterial=Tint("34393F");
   cuffs[i]=sleeve.transform;cuffs[i].SetParent(hands[i],false);
   hands[i].gameObject.SetActive(false);
  }
  stake.position=new Vector3(-.535f,.782f,.116f);notes[0]=stake;
  for(int j=1;j<notes.Length;j++){
   var note=Instantiate(stake,stake.position+new Vector3(.003f*Mathf.Sin(j),.0082f*j,0),Quaternion.Euler(0,-19+j%3*3,0));
   note.SetParent(stake,true);notes[j]=note;
  }
 }
 void FollowHands(){
  bool show=player.seated&&!hideHud&&game.State>=Phase.PlaceBet&&game.State<=Phase.ReactToResult;
  for(int j=1;j<notes.Length;j++)notes[j].gameObject.SetActive(j*5<game.Stake);
  int a=drag>=0?drag:busy?heldCup:-1;
  bool reveal=game.State==Phase.ReactToResult||game.State==Phase.FollowCups&&age<1.1f;
  if(reveal)a=game.Die;
  for(int i=0;i<2;i++){
   Transform h=hands[i];int side=i*2-1;
   bool first=!h.gameObject.activeSelf;
   h.gameObject.SetActive(show);if(!show)continue;
   int primary=a>=0&&cups[a].position.x<-.09f?0:1;
   if(!reveal)primary=gripSide;
   bool grasp=i==primary&&a>=0;
   Vector3 rest=new Vector3(.394f*side,.865f+.004f*Mathf.Sin(Time.time*2+i),-.36f);
   var target=grasp?cups[a].position+new Vector3(.004f,.161f,0):rest;
   if(i!=primary&&other>=0&&a>=0&&other!=a){target=cups[other].position+Vector3.up*.161f;grasp=true;}
   if(i!=primary&&reveal&&game.State==Phase.FollowCups&&age<.67f){
    float tap=Mathf.Sin(Mathf.PI*Mathf.Clamp01(age/.67f));
    target=Vector3.Lerp(rest,die.position+new Vector3(side*.032f,.084f,-.062f),tap);
   }
   h.position=first||grasp?target:Vector3.MoveTowards(h.position,target,Time.deltaTime*2.7f);
   Vector3 wrist=h.position+new Vector3(.043f*side,-.013f,-.074f);
   Vector3 end=new Vector3(.51f*side,.796f,-.78f);
   var axis=end-wrist;var sleeve=cuffs[i];sleeve.position=(wrist+end)*.5f;
   sleeve.rotation=Quaternion.FromToRotation(Vector3.up,axis);
   sleeve.localScale=new Vector3(.119f,axis.magnitude*.5f+.026f,.119f);
  }
  if(drag>=0&&!lifted&&Time.time>scrape&&Vector3.Distance(lastCup,cups[drag].position)>.038f){
   audioOut.PlayOneShot(clips[0],.21f*fx);scrape=Time.time+.076f;lastCup=cups[drag].position;
  }
 }
 Vector3 lastCup;
}
}
