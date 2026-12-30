using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Lavoretti: consegne a piedi o in auto e corse in taxi, con tempo e mancia.</summary>
public partial class Town {
 public enum Job{None,Parcel,Taxi}
 public Job job{get;private set;}
 bool loaded;float left,total,distance;Vector3 pick,drop;Transform box;Puppet fare;string fareLine="";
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
  if(kind==Job.Parcel)box=city.Spawn("Parcel2",transform,pick,dice.Next(360)).transform;
  else{fare=new GameObject("Passeggero").AddComponent<Puppet>();fare.transform.position=pick;fare.Build(Look.Any(dice));fare.pose=Puppet.Pose.Wave;}
  Tell(kind==Job.Parcel?"Ritira il pacco: segui la freccia":"Un cliente ti aspetta: segui la freccia");Sound.Play("telefono",.6f);return true;
 }
 void Quit(string why){job=Job.None;if(box)Destroy(box.gameObject);if(fare)Destroy(fare.gameObject);box=null;fare=null;if(why!=null)Tell(why);}
 void Errand(float dt){
  if(job==Job.None)return;var me=driving?ride.root.position:player.transform.position;var goal=loaded?drop:pick;goal.y=me.y;float gap=(goal-me).magnitude;
  bool there=job==Job.Taxi?driving&&gap<5.5f&&Mathf.Abs(rideSpeed)<1.2f:gap<(driving?4.5f:1.5f)&&(!driving||Mathf.Abs(rideSpeed)<2);
  if(fare&&!loaded){var look=me-fare.transform.position;look.y=0;if(look.sqrMagnitude>.1f)fare.transform.rotation=Quaternion.Slerp(fare.transform.rotation,Quaternion.LookRotation(look),dt*4);}
  if(loaded&&(left-=dt)<=0){Sound.Play("sconfitta",.5f);Quit(job==Job.Parcel?"Troppo tardi: il pacco torna indietro":"Il cliente è sceso, senza salutare");return;}
  if(!there)return;
  if(!loaded){
   loaded=true;total=left=job==Job.Parcel?16+distance/(ride!=null?4.2f:2.9f):16+distance/5.2f;Sound.Play("striscio",.8f);
   if(box)box.gameObject.SetActive(false);if(fare){fare.gameObject.SetActive(false);fareLine=talk[dice.Next(talk.Length)];Tell("«"+fareLine+"»");}else Tell("Preso! Hai "+Mathf.CeilToInt(left)+" secondi");return;
  }
  float quick=Mathf.Clamp01(left/total);int pay=(int)(job==Job.Parcel?22+distance*.42f+quick*30:34+distance*.62f+quick*46);
  Send((job==Job.Parcel?"job ":"taxi ")+pay);Sound.Play("cassa",.8f);life.Burst(me+Vector3.up*1.2f,10,3);Quit(null);
 }
 public string JobLine()=>job==Job.None?null:!loaded?(job==Job.Parcel?"Ritira il pacco":"Raggiungi il cliente e fermati"):(job==Job.Parcel?"Consegna entro ":"Arriva entro ")+Mathf.CeilToInt(left)+" s";
}
}
