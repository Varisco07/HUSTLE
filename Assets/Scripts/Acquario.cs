using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Pesci che nuotano in una vasca: ognuno gira sul suo ovale, sale, scende e scodinzola. Da lontano spariscono.</summary>
public class Acquario : MonoBehaviour {
 class Fish {public Transform body;public float wide,deep,low,high,turn,pace,beat;}
 readonly List<Fish> shoal=new List<Fish>();bool awake=true,round1;
 /// <summary>Posizione e direzione sull'ovale, a passo quasi costante.</summary>
 public static Vector3 Lap(float a,float wide,float deep,out Vector3 ahead){ahead=new Vector3(wide*Mathf.Cos(a),0,-deep*Mathf.Sin(a));return new Vector3(wide*Mathf.Sin(a),0,deep*Mathf.Cos(a));}
 public void Fill(City city,bool round){
  round1=round;var r=new System.Random(round?5:9);int n=round?8:6;
  for(int i=0;i<n;i++){
   float R(float a,float b)=>a+(b-a)*(float)r.NextDouble();
   var f=new Fish{wide=round?R(.2f,.4f):R(.55f,.78f),low=round?.95f+i*.27f:1.06f+i%3*.16f,turn=R(0,6.28f),pace=R(.16f,.3f)*(i%2==0?1:-1),beat=R(8,12)};
   f.deep=round?f.wide:R(.06f,.1f);f.high=f.low+(round?.3f:.1f);f.body=city.Spawn("Pesce"+i%3,transform,Vector3.zero,0,round?R(1.15f,1.5f):R(.85f,1.1f)).transform;shoal.Add(f);
  }
 }
 void Update(){
  var cam=Camera.main;if(!cam)return;bool on=(cam.transform.position-transform.position).sqrMagnitude<20*20;
  if(on!=awake){awake=on;foreach(var f in shoal)f.body.gameObject.SetActive(on);}if(!on)return;float dt=Time.deltaTime,t=Time.time;
  foreach(var f in shoal){
   var here=Lap(f.turn,f.wide,f.deep,out var way);f.turn+=f.pace*dt/Mathf.Max(.12f,way.magnitude);if(!round1)here.z-=.06f;here.y=Mathf.Lerp(f.low,f.high,.5f+.5f*Mathf.Sin(t*.35f+f.beat*3));
   f.body.localPosition=here;f.body.localRotation=Quaternion.LookRotation(way*Mathf.Sign(f.pace))*Quaternion.Euler(0,Mathf.Sin(t*f.beat)*11,0);
  }
 }
}
}
