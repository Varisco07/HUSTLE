using UnityEngine;
using UnityEngine.InputSystem;
using System.Collections;
namespace Hustle {
public class Street:MonoBehaviour {
 public Walker player;
 public Transform[] cups;
 public Transform die,milo;
 public Observer npc=new Observer();
 public int capital=100,guest=80;
 public float window=.75f;
 public Round game{get;private set;}
 Camera cam;
 int[] slots={0,1,2};
 int drag=-1;
 float age,start,armed=-1,focus,flash;
 bool busy,near;
 Vector3 home;
 Quaternion look;
 AudioSource audioOut;
 AudioClip[] clips=new AudioClip[5];
 void Start(){
  cam=player.eye;game=new Round(new Ledger(capital,guest),npc){window=window};
  audioOut=gameObject.AddComponent<AudioSource>();player.sound=Play;
  for(int j=0;j<5;j++){
   var data=new float[j==4?88200:4800];float noise=0;
   for(int i=0;i<data.Length;i++){
    float t=i/22050f;noise=.97f*noise+Random.Range(-.025f,.025f);
    data[i]=j==4?noise*.28f+.012f*Mathf.Sin(314.159f*t):Mathf.Exp(-t*23)*(j==0?noise:.22f*Mathf.Sin(j*j*930*t)+noise*.3f);
   }
   clips[j]=AudioClip.Create("Street"+j,data.Length,1,22050,false);clips[j].SetData(data,0);
  }
  audioOut.clip=clips[4];audioOut.loop=true;audioOut.Play();
 }
 void Play(int i)=>audioOut.PlayOneShot(clips[i]);
 Vector3 Seat(int i)=>new Vector3((slots[i]-1)*.28f,.781f,0);
 void Exit(){
  StopAllCoroutines();game.Exit();age=0;drag=-1;armed=-1;busy=false;
  for(int i=0;i<3;i++){slots[i]=i;cups[i].position=Seat(i);}
  die.gameObject.SetActive(false);cam.transform.SetPositionAndRotation(home,look);player.seated=false;
 }
 void Update(){
  var input=player.Read();
  if(input.escape){
   if(player.seated){Exit();return;}
   player.paused=!player.paused;Time.timeScale=player.paused?0:1;
  }
  if(player.paused)return;
  float dt=Time.deltaTime;age+=dt;flash-=dt;
  Phase p=game.State;
  Vector3 goal=player.seated?new Vector3(0,0,.98f):new Vector3(2,0,2);
  milo.position=Vector3.MoveTowards(milo.position,goal,dt*2);
  float lean=p==Phase.ReactToResult?(game.Caught?19:game.Pick==game.Die?-9:9):0;
  milo.rotation=Quaternion.Euler(lean,180+(drag>=0?cups[drag].position.x*50:0),milo.position!=goal?4*Mathf.Sin(Time.time*11):0);
  if(!player.seated){
   if(p==Phase.Leave&&age>1.3f)game.Next();
   near=p==Phase.Idle&&player.transform.position.magnitude<2&&player.transform.position.z<-.4f;
   if(near&&input.use&&player.GetComponent<CharacterController>().isGrounded){
    home=cam.transform.position;look=cam.transform.rotation;age=0;player.seated=true;game.Enter();Play(2);
   }
   return;
  }
  if(p==Phase.ApproachTable){
   float t=Mathf.SmoothStep(0,1,age*2);
   cam.transform.SetPositionAndRotation(Vector3.Lerp(home,new Vector3(0,1.52f,-.68f),t),Quaternion.Slerp(look,Quaternion.Euler(43,0,0),t));
   if(age>1.2f)game.Next();
  }
  if(p==Phase.Observe&&age>1.65f)game.Next();
  if(p==Phase.PlaceBet&&input.use&&game.Accept()){
   age=0;die.gameObject.SetActive(true);Play(2);
  }
  if(p==Phase.ChooseCup&&age>.85f){game.Next();age=0;Play(3);}
  if(p==Phase.ReactToResult){
   for(int i=0;i<3;i++)cups[i].position=Vector3.MoveTowards(cups[i].position,Seat(i)+Vector3.up*.21f,dt*.7f);
   if(age>.6f&&input.use)Exit();
  }
  if(p!=Phase.FollowCups)return;
  if(age<1.1f){
   cups[game.Die].position=Seat(game.Die)+Vector3.up*.18f*Mathf.Clamp01((1.1f-age)*4);return;
  }
  focus=Mathf.Clamp01(npc.attention*.65f+.39f*Mathf.Sin(age*3)+npc.suspicion*.25f);
  npc.suspicion=Mathf.Max(0,npc.suspicion-dt*.017f);
  if(busy)return;
  if(drag<0){
   if(armed<0&&game.Moves>0&&!game.Used&&input.pulse){armed=Time.time;Play(2);}
   if(armed>=0){
    if(Time.time-armed>window||input.fire){
     game.Pulse(Time.time-armed,focus);flash=.4f;armed=-1;Play(2);
     if(game.Caught)age=0;
    }
    return;
   }
   if(input.jump&&game.Moves>0){game.Finish();age=0;return;}
  }
  Ray ray=cam.ScreenPointToRay(input.pointer);
  if(drag<0&&input.press&&Physics.Raycast(ray,out RaycastHit hit,3,~0,QueryTriggerInteraction.Collide)){
   drag=System.Array.IndexOf(cups,hit.transform);start=Time.time;
  }
  if(drag>=0&&new Plane(Vector3.up,-.781f).Raycast(ray,out float d)){
   Vector3 q=ray.GetPoint(d);Vector3 v=Seat(drag);
   v+=new Vector3(Mathf.Clamp(q.x-v.x,-.074f,.074f),input.lift?.16f:0,Mathf.Clamp(q.z,-.12f,.12f));
   cups[drag].position=Vector3.MoveTowards(cups[drag].position,v,dt*2);
   if(!input.held){
    StartCoroutine(Swap(drag,System.Array.IndexOf(slots,Mathf.Clamp(Mathf.RoundToInt(q.x/.28f)+1,0,2))));drag=-1;
   }
  }
 }
 void LateUpdate(){
  if(game!=null&&game.State==Phase.FollowCups){
   var pos=cups[game.Die].position;pos.y=.781f;die.position=pos;
  }
 }
 IEnumerator Swap(int a,int b){
  busy=true;float speed=.28f/Mathf.Max(.17f,Time.time-start);
  Vector3 x=Seat(a),y=Seat(b);
  while(cups[a].position!=x){cups[a].position=Vector3.MoveTowards(cups[a].position,x,Time.deltaTime*2);yield return null;}
  if(a!=b){
   for(float t=0;t<1;t+=Time.deltaTime*Mathf.Clamp(speed*3,2,5)){
    Vector3 arc=Vector3.forward*(.205f*Mathf.Sin(t*Mathf.PI));
    cups[a].position=Vector3.Lerp(x,y,t)+arc;cups[b].position=Vector3.Lerp(y,x,t)-arc;
    yield return null;
   }
   cups[a].position=y;cups[b].position=x;
   int old=slots[a];slots[a]=slots[b];slots[b]=old;game.Swap(a,b,speed);
  }
  Play(1);busy=false;
 }
 void OnGUI(){
  if(game==null)return;
  GUI.matrix=Matrix4x4.Scale(Vector3.one*(Screen.height/900f));float w=Screen.width*900f/Screen.height;
  var style=new GUIStyle(GUI.skin.box){fontSize=21,fontStyle=FontStyle.Bold,alignment=TextAnchor.MiddleCenter};
  style.normal.textColor=new Color(.49f,1,.71f);
  GUI.Box(new Rect(24,22,260,50),"HUSTLE    $ "+game.funds.Bank,style);
  if(player.paused){
   GUI.Box(new Rect(w/2-160,320,320,86),"PAUSA   /   ESC riprendi",style);
   player.sensitivity=GUI.HorizontalSlider(new Rect(w/2-120,425,240,30),player.sensitivity,.03f,.3f);
   if(GUI.Button(new Rect(w/2-100,480,200,40),"Esci"))Application.Quit();return;
  }
  string msg=near?"E   /   Sfida Milo":"";
  if(player.seated){
   GUI.Box(new Rect(w-370,22,346,50),"MILO   $"+game.funds.Pot/2+"   Sospetto "+npc.suspicion.ToString("P0"),style);
   msg=game.State switch {
    Phase.PlaceBet=>game.Bet>0?"E   /   Accetta $"+game.Bet:"Fondi esauriti   /   Esc",
    Phase.FollowCups=>armed>=0?"F   /   Impulso [30â€“100%]    Attenzione "+focus.ToString("P0"):flash>0?"IMPULSO":"Trascina e rilascia   /   Destro solleva   /   Q + F impulso   /   Spazio chiudi",
    Phase.ChooseCup=>game.Caught?"Milo ha visto l'impulso!":"Milo sceglie il "+(slots[npc.Choose()]+1),
    Phase.ReactToResult=>(game.Caught?"Scoperto! Hai perso":game.Die==game.Pick?"Milo vince":"Hai vinto")+"   /   E torna al vicolo",
    _=>"Milo si avvicina..."
   };
   if(armed>=0||flash>0){
    GUI.color=focus>.35f+npc.risk*.35f?Color.red:Color.green;
    GUI.DrawTexture(new Rect(w/2-150,775,300*(armed>=0?(Time.time-armed)/window:flash/.4f),7),Texture2D.whiteTexture);
   }
  }else GUI.Label(new Rect(w/2-3,438,20,24),"+");
  GUI.color=Color.white;
  if(msg!="")GUI.Box(new Rect(w/2-455,805,910,60),msg,style);
 }
}
}
