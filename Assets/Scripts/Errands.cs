using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Lavoretti: corse in taxi, con tempo e mancia.</summary>
public partial class Town {
 public enum Job{None,Taxi}
 public Job job{get;private set;}
 bool loaded;float left,total,distance;Vector3 pick,drop;Puppet fare;string fareLine="";
 readonly System.Random dice=new System.Random();
 static readonly string[] talk={"Al solito posto, e in fretta!","Mi scusi, sa guidare davvero?","Metta su qualcosa di allegro","Piano sulle buche, ho una torta","Se vede mia moglie, tiri dritto","Le do la mancia se arriviamo interi","Segua quell'auto! No, scherzo. Forse."};
 /// <summary>Angolo di marciapiede vicino a una strada, anche in un'altra cittadina.</summary>
 Vector3 Corner(Vector3 from,float min,float max){
  Vector3 best=from;float score=1e9f;for(int i=0;i<120;i++){var l=city.plan.loops[dice.Next(city.plan.loops.Length)].p;int k=dice.Next(l.Length);Vector3 a=l[k].Pos,w=(l[(k+1)%l.Length].Pos-a).normalized,p=a+Vector3.Cross(Vector3.up,w)*3.4f;if(!City.Walk(p.x,p.z)||p.x>City.East)continue;p.y=City.Ground(p.x,p.z);
   float d=(p-from).magnitude,q=d<min?min-d:d>max?d-max:0;if(q<score){score=q;best=p;if(q==0)break;}}return best;
 }
 public bool StartJob(Job kind){
  if(job!=Job.None){Quit("Lavoretto annullato");return false;}if(kind==Job.Taxi&&(ride==null||ride.radius<=0)){Tell("Ti serve un'auto: ordinala dal Garage");return false;}
  job=kind;loaded=false;pick=Corner(player.transform.position,18,55);bool far=ride!=null&&dice.Next(3)>0;drop=far?Corner(pick,150,360):Corner(pick,45,95);distance=(drop-pick).magnitude;left=total=0;
  {fare=new GameObject("Passeggero").AddComponent<Puppet>();fare.transform.position=pick;fare.Build(Look.Any(dice));fare.pose=Motion.Pose.Wave;}
  Tell("Un cliente ti aspetta: segui la freccia");Sound.Play("telefono",.6f);return true;
 }
 void Quit(string why){job=Job.None;if(fare)Destroy(fare.gameObject);fare=null;if(why!=null)Tell(why);}
 void Errand(float dt){
  if(job==Job.None)return;var me=driving?ride.root.position:player.transform.position;var goal=loaded?drop:pick;goal.y=me.y;float gap=(goal-me).magnitude;
  bool there=driving&&gap<5.5f&&Mathf.Abs(rideSpeed)<1.2f;
  if(fare&&!loaded){var look=me-fare.transform.position;look.y=0;if(look.sqrMagnitude>.1f)fare.transform.rotation=Quaternion.Slerp(fare.transform.rotation,Quaternion.LookRotation(look),dt*4);}
  if(loaded&&(left-=dt)<=0){Sound.Play("sconfitta",.5f);Quit("Il cliente è sceso, senza salutare");return;}
  if(!there)return;
  if(!loaded){
   loaded=true;total=left=16+distance/5.2f;Sound.Play("striscio",.8f);
   if(fare){fare.gameObject.SetActive(false);fareLine=talk[dice.Next(talk.Length)];Tell("«"+fareLine+"»");}return;
  }
  float quick=Mathf.Clamp01(left/total);int pay=(int)(12+distance*.15f+quick*12);
  Send("taxi "+pay);Sound.Play("cassa",.8f);life.Burst(me+Vector3.up*1.2f,10,3);Quit(null);
 }
 public string JobLine()=>job==Job.None?null:!loaded?"Raggiungi il cliente e fermati":"Arriva entro "+Mathf.CeilToInt(left)+" s";
}
}
