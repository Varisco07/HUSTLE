using UnityEngine;
namespace Hustle {
/// <summary>Il campetto dietro casa: un pallone vero da calciare correndoci addosso, una porta che conta i gol.</summary>
public partial class Town {
 Layout.Item yard;Rigidbody football;int goals;float goalAge=99,strayIn;bool inNet;PhysicsMaterial bouncy;
 Vector3 OnYard(Vector3 p)=>new Vector3(yard.x,yard.y,yard.z)+Quaternion.Euler(0,yard.r,0)*p;
 void Kickabout(float dt){
  if(yard==null){yard=System.Array.Find(city.plan.items,i=>i.m=="Campetto");if(yard==null)return;}goalAge+=dt;var me=player.transform.position;bool near=(OnYard(Vector3.zero)-me).sqrMagnitude<38*38;
  if(!near){if(football){Destroy(football.gameObject);football=null;goals=0;}return;}
  if(!football){var o=city.Spawn("Pallone",transform,OnYard(new Vector3(.6f,.2f,-.4f)),0);foreach(var t in o.GetComponentsInChildren<Transform>())t.gameObject.layer=1;var c=o.AddComponent<SphereCollider>();c.radius=.125f;bouncy=new PhysicsMaterial("Cuoio"){bounciness=.55f,dynamicFriction=.5f,staticFriction=.5f};c.material=bouncy;football=o.AddComponent<Rigidbody>();football.mass=.43f;football.linearDamping=.35f;football.angularDamping=.7f;football.collisionDetectionMode=CollisionDetectionMode.ContinuousDynamic;Physics.IgnoreCollision(c,player.GetComponent<CharacterController>());}
  var b=football.position;var d=b-me;d.y=0;float far=d.magnitude;
  // chi ci corre contro calcia: forte se corre, un tocco se cammina
  if(far<.62f&&b.y-me.y<.9f&&!player.busy&&!driving&&player.Speed>.4f){var way=player.transform.forward;if(Vector3.Dot(d,way)>-.05f){float v=Mathf.Lerp(3,11,Mathf.InverseLerp(1,6,player.Speed));var dir=(way*2+d.normalized).normalized;football.linearVelocity=dir*v+Vector3.up*(v>6?v*.24f:.5f);football.angularVelocity=Vector3.Cross(Vector3.up,dir)*v*4;Sound.Play("urto",Mathf.Clamp01(v*.06f),.2f);}}
  var l=Quaternion.Inverse(Quaternion.Euler(0,yard.r,0))*(b-OnYard(Vector3.zero));bool net=Mathf.Abs(l.x)<1.45f&&l.y<1.95f&&l.z>2.72f&&l.z<3.15f;if(net&&!inNet&&football.linearVelocity.magnitude>.5f){goals++;goalAge=0;Sound.Play("esulta",.6f);football.linearVelocity*=.2f;}inNet=net;
  bool stray=l.sqrMagnitude>16*16||b.y<yard.y-1||net;strayIn=stray?strayIn+dt:0;if(strayIn>1.8f){strayIn=0;football.linearVelocity=football.angularVelocity=Vector3.zero;football.position=OnYard(new Vector3(.6f,.2f,-.4f));}
 }
 int goalsTold;void GoalHud(){if(goals!=goalsTold){goalsTold=goals;if(goals>0)News("Campetto",goals==1?"Gol!":"Gol! Sono "+goals,"",Ui.Mint,null,2.4f);}}
}
}
