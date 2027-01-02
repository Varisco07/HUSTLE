using UnityEngine;
using UnityEngine.InputSystem;
namespace Hustle {
[RequireComponent(typeof(CharacterController))]
public class Walker : MonoBehaviour {
 public Camera eye;
 public float sensitivity=.11f;
 public bool seated,paused,driving;
 /// <summary>Fermi ma liberi di guardarsi attorno: seduti, in cabina, a letto.</summary>
 public bool gazing;
 /// <summary>Mappa o telefono aperti: serve il cursore anche al volante.</summary>
 public bool pointing;
 bool held;
 /// <summary>Fotogramma in cui un pannello ha restituito il controllo: lo stesso Esc non apre la pausa.</summary>
 public int Released{get;private set;}=-1;
 public bool busy{get=>held;set{if(held&&!value)Released=Time.frameCount;held=value;}}
 CharacterController body;
 Vector3 velocity;
 float pitch;
 public System.Action<int> sound;
 float step,returnAge=-1,fromFov,toFov;
 Vector3 from,to;
 Quaternion fromLook,toLook;
 public void ReturnView(Vector3 home,Quaternion look,float fov){
  from=eye.transform.position;fromLook=eye.transform.rotation;fromFov=eye.fieldOfView;
  to=home;toLook=look;toFov=fov;returnAge=0;
 }
 public void Teleport(Vector3 position,float yaw){
  if(!body)body=GetComponent<CharacterController>();
  body.enabled=false;transform.SetPositionAndRotation(position,Quaternion.Euler(0,yaw,0));body.enabled=true;flying=false;velocity=Vector3.zero;pitch=0;
 }
 /// <summary>Ampiezza del movimento di testa, dalle impostazioni; 0 lo spegne.</summary>
 public static float Bob=1;public System.Action<float> landed;public float view=60;float stride,side=1,dip,dipSpeed,lean,fallen,moving,kick;bool wasGround=true;
 /// <summary>Contraccolpo: botte, porte, vincite grosse.</summary>
 public void Jolt(float force){dipSpeed-=force;kick=Mathf.Max(kick,force);}
 /// <summary>Volo libero, attraverso tutto: solo in modalità sviluppatore.</summary>
 public bool flying{get;private set;}float flySpeed=14;
 public void Fly(bool on){if(!body)body=GetComponent<CharacterController>();flying=on;body.enabled=!on;velocity=Vector3.zero;if(!on){var p=transform.position;float g=City.Ground(p.x,p.z);if(p.y<g+.05f){p.y=g+.1f;transform.position=p;}}}
 void Soar(Controls input,float dt){
  flySpeed=Mathf.Clamp(flySpeed*(1+input.wheel*.25f),4,70);var wish=eye.transform.rotation*new Vector3(input.move.x,0,input.move.y)+Vector3.up*((input.up?1:0)-(input.low?1:0));
  velocity=Vector3.Lerp(velocity,Vector3.ClampMagnitude(wish,1)*flySpeed*(input.sprint?3:1),1-Mathf.Exp(-9*dt));var p=transform.position+velocity*dt;p.y=Mathf.Max(p.y,.1f);transform.position=p;Grounded=false;eye.transform.localPosition=Vector3.up*rise;
 }
 float down=-1;Vector3 shove;
 public bool Down=>down>=0;
 /// <summary>Le spalle che accompagnano un pugno.</summary>
 public void Sway(float v){lean+=v;}
 public void Revive(){down=-1;if(!body)body=GetComponent<CharacterController>();body.height=1.8f;body.center=Vector3.up*.9f;}
 /// <summary>Spintone: si perde un passo, non l'equilibrio.</summary>
 public void Shove(Vector3 v){velocity+=v*2.2f;}
 /// <summary>Urto: il giocatore viene spinto via, cade e si rialza.</summary>
 public void Knock(Vector3 push){if(flying||down>=0||busy||seated)return;down=0;shove=push;velocity=Vector3.zero;sound?.Invoke(10);}
 bool Tumble(float dt){
  if(down<0)return false;down+=dt;shove=Vector3.Lerp(shove,Vector3.zero,1-Mathf.Exp(-3.2f*dt));body.height=1.16f;body.center=Vector3.up*.58f;
  body.Move((shove+Vector3.down*4)*dt);float fall=Mathf.SmoothStep(0,1,down*3.4f)*(1-Mathf.SmoothStep(0,1,(down-1.25f)*1.7f));
  eye.transform.localPosition=Vector3.up*Mathf.Lerp(1.65f,.42f,fall);eye.transform.localRotation=Quaternion.Euler(pitch*(1-fall)-18*fall,0,62*fall);
  if(down>1.95f){down=-1;body.height=1.8f;body.center=Vector3.up*.9f;}return true;
 }
 /// <summary>Accovacciati, e altezza attuale degli occhi.</summary>
 public bool Low{get;private set;}public float Height=>rise;
 float rise=1.65f;public float pace=1;public bool Grounded{get;private set;}=true;public float Pitch=>pitch;
 public float Speed=>new Vector2(velocity.x,velocity.z).magnitude;
 /// <summary>Testa che sale e scende col passo, atterraggi che piegano le ginocchia, inclinazione di lato, campo che si allarga in corsa.</summary>
 void Alive(Controls input,float dt){
  float v=Speed,run=Mathf.InverseLerp(3.7f,6,v);if(!body.isGrounded)fallen=Mathf.Min(fallen,velocity.y);if(body.isGrounded&&!wasGround){dipSpeed-=Mathf.Clamp(-fallen*.16f,0,1.7f);if(fallen<-4.5f){sound?.Invoke(0);landed?.Invoke(-fallen);}fallen=0;}wasGround=body.isGrounded;
  dipSpeed+=(-dip*150-dipSpeed*15)*dt;dip+=dipSpeed*dt;kick=Mathf.MoveTowards(kick,0,dt*3);moving=Mathf.MoveTowards(moving,body.isGrounded?Mathf.Clamp01(v/3.4f):0,dt*5);stride=Mathf.Clamp01(1-step/1.65f);
  float arc=Mathf.Sin(stride*Mathf.PI),k=moving*Bob,breath=Mathf.Sin(Time.time*1.5f)*.0045f*(1-moving)*Bob;lean=Mathf.Lerp(lean,-input.move.x*(1.1f+.8f*run),1-Mathf.Exp(-7*dt));
  eye.transform.localPosition=new Vector3(side*arc*(.016f+.012f*run)*k,rise+(arc-.5f)*(.034f+.026f*run)*k+Mathf.Clamp(dip,-.32f,.1f)*Mathf.Lerp(.4f,1,Bob)+breath,0);
  float shake=kick*Bob*.9f;eye.transform.localRotation=Quaternion.Euler(pitch-dip*16*Bob+Mathf.Sin(Time.time*47)*shake,Mathf.Sin(Time.time*39)*shake,(side*arc*(.32f+.3f*run)*moving+lean)*Bob);
  eye.fieldOfView=Mathf.Lerp(eye.fieldOfView,view+(5.5f*run+(body.isGrounded?0:1.5f))*Bob,1-Mathf.Exp(-6*dt));
 }
 void Start(){body=GetComponent<CharacterController>();body.minMoveDistance=0;}
 public System.Func<Controls> Read=Controls.Read;
 void Update(){
  var input=Read();
  bool free=paused||seated||pointing||busy&&!driving&&!gazing;
  Cursor.lockState=free?CursorLockMode.None:CursorLockMode.Locked;
  Cursor.visible=free&&!Pad.Active;Pad.Free=free;Pad.Wheels=driving;
  if(paused||seated||busy)return;
  if(Tumble(Time.deltaTime))return;
  if(transform.position.y<-4)Teleport(new Vector3(0,.2f,-20),0);
  if(returnAge>=0){
   returnAge+=Time.deltaTime;
   float t=Mathf.SmoothStep(0,1,returnAge/.33f);
   eye.transform.SetPositionAndRotation(Vector3.Lerp(from,to,t),Quaternion.Slerp(fromLook,toLook,t));
   eye.fieldOfView=Mathf.Lerp(fromFov,toFov,t);if(t>=1)returnAge=-1;return;
  }
  Vector2 look=input.look*sensitivity;
  transform.Rotate(0,look.x,0);
  pitch=Mathf.Clamp(pitch-look.y,-85,85);
  eye.transform.localRotation=Quaternion.Euler(pitch,0,0);
  if(flying){Soar(input,Time.deltaTime);return;}
  bool low=input.low||Physics.CheckSphere(transform.position+Vector3.up*1.52f,.26f,1);
  Low=low;float height=low?1.16f:1.8f;
  if(body.height!=height){
  body.height=height;
  body.center=Vector3.up*body.height/2;
  }
  float dt=Time.deltaTime;
  rise=Mathf.MoveTowards(rise,body.height-.15f,dt*4);Alive(input,dt);
  Grounded=body.isGrounded;
  Vector3 wish=transform.TransformDirection(new Vector3(input.move.x,0,input.move.y)).normalized*(low?2:input.sprint?6:3.6f)*pace;
  float vy=body.isGrounded?(input.jump&&!low?5:-3):velocity.y;
  velocity.y=0; velocity=Vector3.MoveTowards(velocity,wish,23*dt);
  if(body.isGrounded&&(step-=velocity.magnitude*dt)<0){sound?.Invoke(0);step=1.65f;side=-side;}
  velocity.y=vy-16*dt;
  if((body.Move(velocity*dt)&CollisionFlags.Above)!=0)velocity.y=0;
 }
}
}
