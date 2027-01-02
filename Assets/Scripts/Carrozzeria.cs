using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>I mezzi si ammaccano: lamiera piegata dove si è battuto, fumo dal cofano, e poi dal meccanico.</summary>
public partial class Town {
 int Worn=>ride==null||!Sim.Cars.Contains(ride.model)?0:sim.Wear(ride.model);
 /// <summary>Fino a quaranta punti di danno si guida come prima, poi si perde velocità. A cento ci si trascina.</summary>
 public static float Slack(int wear)=>wear>=100?.28f:wear<=40?1:Mathf.Lerp(1,.6f,(wear-40)/60f);
 float Limp=>Slack(Worn);
 /// <summary>Danno di un urto: sotto i venti all'ora non succede niente.</summary>
 public static int Bang(float speed)=>speed<5.5f?0:Mathf.Clamp(Mathf.RoundToInt((speed-4.5f)*1.5f),2,40);
 BoxCollider probe;static readonly Collider[] touch=new Collider[12];float crashIn,smokeIn;bool wreckTold;readonly List<Mesh> bent=new List<Mesh>();
 /// <summary>Sagoma del mezzo guidato, usata per non finire mai dentro muri e auto.</summary>
 void Probe(){var o=new GameObject("Sagoma");o.layer=2;o.transform.SetParent(ride.root,false);probe=o.AddComponent<BoxCollider>();probe.isTrigger=true;bool light=ride.model=="Skateboard"||ride.model=="Scooter";probe.center=Vector3.up*.95f;probe.size=new Vector3(light?.5f:Traffic.Width(ride.model)*.92f,.8f,Mathf.Max(.62f,light?ride.length*.9f:ride.length*.97f));}
 /// <summary>Se la sagoma è entrata in qualcosa di solido viene spinta fuori: vale anche appena saliti.</summary>
 bool Unstick(){
  if(!probe)return false;bool hit=false;Physics.SyncTransforms();
  for(int pass=0;pass<3;pass++){
   var t=probe.transform;int n=Physics.OverlapBoxNonAlloc(t.TransformPoint(probe.center),probe.size*.5f,touch,t.rotation,1,QueryTriggerInteraction.Ignore);bool moved=false;
   for(int i=0;i<n;i++){var c=touch[i];if(c is CharacterController||c is CapsuleCollider||c.transform.IsChildOf(ride.root)||c is MeshCollider m&&!m.convex)continue;if(!Physics.ComputePenetration(probe,t.position,t.rotation,c,c.transform.position,c.transform.rotation,out var dir,out float deep))continue;dir.y=0;if(dir.sqrMagnitude<.05f)continue;ride.root.position+=dir.normalized*(deep+.01f);moved=hit=true;}
   if(!moved)break;Physics.SyncTransforms();
  }
  return hit;
 }
 void Crash(Vector3 at,Vector3 normal,float speed){
  if(speed>5)Sound.Play("urto",Mathf.Clamp(.4f+speed*.03f,.5f,1));int v=Bang(speed);if(v==0||crashIn>Time.time||!Sim.Cars.Contains(ride.model))return;crashIn=Time.time+.6f;player.Jolt(Mathf.Min(2.5f,speed*.12f));life.Puff(at,8,.2f,2);
  Send("dent "+ride.model+" "+v);Bend(ride.shell.InverseTransformPoint(at),ride.shell.InverseTransformDirection(normal),v);int now=Mathf.Min(100,Worn);
  if(speed>12)health=Mathf.Max(8,health-Mathf.RoundToInt((speed-11)*1.1f));if(now>=100)Tell("È da buttare: va a passo d'uomo. L'Officina di Riva d'Oro la rimette a nuovo");else if(now>60&&!wreckTold){wreckTold=true;Tell("Il motore fuma: portala all'Officina di Riva d'Oro prima che ti lasci a piedi");}
 }
 /// <summary>Piega la lamiera attorno al punto colpito. Ogni mezzo ha la sua copia della carrozzeria.</summary>
 void Bend(Vector3 at,Vector3 push,int strength){
  float r=.55f+strength*.018f,deep=.05f+strength*.006f;push.y*=.3f;if(push.sqrMagnitude<.01f)return;push.Normalize();
  foreach(var f in ride.shell.GetComponentsInChildren<MeshFilter>()){
   if(!f.sharedMesh||!f.sharedMesh.isReadable)continue;var mesh=f.mesh;if(!bent.Contains(mesh))bent.Add(mesh);var to=f.transform;var c=to.InverseTransformPoint(ride.shell.TransformPoint(at));var d=to.InverseTransformDirection(ride.shell.TransformDirection(push));float k=1/Mathf.Max(.01f,to.lossyScale.x);
   var v=mesh.vertices;bool any=false;for(int i=0;i<v.Length;i++){float m=(v[i]-c).magnitude/k;if(m>r)continue;float q=1-m/r;q*=q*(3-2*q);float crumple=.65f+.35f*Mathf.Sin(v[i].x*23+v[i].y*31+v[i].z*19);v[i]+=d*(deep*q*crumple*k);any=true;}
   if(any){mesh.vertices=v;mesh.RecalculateNormals();mesh.RecalculateBounds();}
  }
 }
 /// <summary>Il mezzo consegnato porta addosso i danni che ha: sempre negli stessi punti.</summary>
 void Batter(){
  foreach(var m in bent)if(m)Destroy(m);bent.Clear();wreckTold=false;int w=Worn;if(w<8)return;var r=new System.Random(ride.model.Length*31+7);float half=Traffic.Width(ride.model)*.5f,along=ride.length*.5f;
  for(int left=w;left>0;left-=18){bool nose=r.Next(3)>0;float s=r.Next(2)*2-1;var at=nose?new Vector3(((float)r.NextDouble()-.5f)*half*1.6f,.6f,s*along):new Vector3(s*half,.6f,((float)r.NextDouble()-.5f)*along);Bend(at,nose?new Vector3(0,0,-s):new Vector3(-s,0,0),Mathf.Min(18,left)+6);}
 }
 void Smoke(float dt){if(ride==null||Worn<60)return;if((smokeIn-=dt)>0)return;smokeIn=Worn>=100?.12f:.3f;life.Puff(ride.root.position+ride.root.forward*ride.length*.36f+Vector3.up*1.05f,2,.2f,.7f);}
 // ---------------------------------------------------------------- dal meccanico
 string FixText(){
  if(!sim.ShopOpen("garage"))return null;if(ride==null||!Sim.Cars.Contains(ride.model))return "Meccanico  ·  porta qui il tuo mezzo";if((ride.root.position-Here).sqrMagnitude>22*22)return "Meccanico  ·  parcheggia il mezzo qui davanti";
  return Worn<1?"Meccanico  ·  il mezzo è a posto":"Fai riparare  ·  danni "+Worn+"%  ·  "+Ui.Money(sim.FixCost(ride.model));
 }
 void Mend(){
  if(!sim.ShopOpen("garage")||ride==null||Worn<1||(ride.root.position-Here).sqrMagnitude>22*22){Tell("Porta il mezzo ammaccato davanti all'officina, poi parla al banco degli attrezzi");return;}
  if(sim.Cash<sim.FixCost(ride.model)){Tell("Servono "+Ui.Money(sim.FixCost(ride.model))+" in tasca");return;}if(!Send("fix "+ride.model))return;var p=ride.root.position;float yaw=ride.root.eulerAngles.y;string id=ride.model;int paint=Paint1;foreach(var m in bent)if(m)Destroy(m);bent.Clear();Deliver(id,p,yaw,paint);Straight();Sound.Play("cassa",.8f);Sound.Play("grimaldello",.7f);Tell("Come nuova. O quasi: come usata bene");
 }
 /// <summary>In casa d'altri il danno arriva azzerato dopo un attimo: la carrozzeria si raddrizza subito comunque.</summary>
 void Straight(){if(bent.Count==0)return;var p=ride.root.position;var q=ride.root.rotation;var shell=ride.shell;Destroy(shell.gameObject);ride.shell=city.Spawn(ride.model,ride.root,Vector3.zero,0,1,Phone.Paint(Paint1)).transform;ride.root.SetPositionAndRotation(p,q);foreach(var m in bent)if(m)Destroy(m);bent.Clear();}
}
}
