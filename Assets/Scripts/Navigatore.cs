using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Il navigatore: la strada vera fino al punto segnato, per chi cammina e per chi guida. La città è divisa in quadretti di due metri.</summary>
public sealed class Navigatore {
 const float Cell=2,X0=-82,Z0=-68;const int W=222,D=94;
 static readonly int[] Dx={1,-1,0,0,1,-1,1,-1},Dz={0,0,1,-1,1,-1,-1,1}; // a coppie opposte
 readonly byte[] shut=new byte[W*D],kind=new byte[W*D]; // 0 chiuso, 1 marciapiede o prato, 2 strada, 3 strada bianca
 readonly float[] high=new float[W*D],cost=new float[W*D];readonly int[] from=new int[W*D];readonly int[] heap=new int[W*D*4];readonly float[] key=new float[W*D*4];int size;
 public readonly List<Vector3> Path=new List<Vector3>();public float Length{get;private set;}Vector3 goal;bool wheels;float again;
 static int At(float x,float z)=>Mathf.Clamp((int)((z-Z0)/Cell),0,D-1)*W+Mathf.Clamp((int)((x-X0)/Cell),0,W-1);
 static Vector3 Mid(int i)=>new Vector3(X0+(i%W+.5f)*Cell,0,Z0+(i/W+.5f)*Cell);
 public Navigatore(Layout plan){
  for(int i=0;i<kind.Length;i++){var p=Mid(i);kind[i]=(byte)(Wet(plan.water,p.x,p.z)&&!Bridge(p)?0:p.x>City.East?City.Paved(p)?3:1:City.Walk(p.x,p.z)?1:2);high[i]=City.Ground(p.x,p.z);}
  // muri, rocce e arredi alti: il quadretto è chiuso se il suo centro ci finisce dentro
  foreach(var s in plan.solids){
   float half=Mathf.Sqrt(s.sx*s.sx+s.sz*s.sz)/2+.5f,a=s.r*Mathf.Deg2Rad,c=Mathf.Cos(a),k=Mathf.Sin(a);if(s.sy<.7f||s.sx<.35f&&s.sz<.35f)continue;
   bool In(float px,float pz,float m){float dx=px-s.x,dz=pz-s.z;return Mathf.Abs(dx*c-dz*k)<=s.sx/2+m&&Mathf.Abs(dx*k+dz*c)<=s.sz/2+m;}
   // un muretto sottile passa fra un centro e l'altro: il quadretto resta aperto, ma lì non si attraversa
   if(Mathf.Min(s.sx,s.sz)<1.4f&&Mathf.Max(s.sx,s.sz)>1.2f)for(float x=s.x-half-2;x<=s.x+half+2;x+=Cell)for(float z=s.z-half-2;z<=s.z+half+2;z+=Cell){int i=At(x,z),cx=i%W,cz=i/W;float g=high[i];if(s.y+s.sy/2<g+.6f||s.y-s.sy/2>g+1.6f)continue;
    for(int q=0;q<8;q++){int u=cx+Dx[q],v=cz+Dz[q];if(u<0||v<0||u>=W||v>=D||(shut[i]>>q&1)>0)continue;var p=Mid(i);for(float w=.1f;w<1;w+=.1f)if(In(p.x+Dx[q]*Cell*w,p.z+Dz[q]*Cell*w,.2f)){shut[i]|=(byte)(1<<q);shut[v*W+u]|=(byte)(1<<(q^1));break;}}}
   for(float x=s.x-half;x<=s.x+half;x+=.5f)for(float z=s.z-half;z<=s.z+half;z+=.5f){int i=At(x,z);if(kind[i]==0)continue;var p=Mid(i);if(!In(p.x,p.z,.35f))continue;float g=high[i];if(s.y+s.sy/2>g+.6f&&s.y-s.sy/2<g+1.6f)kind[i]=0;}
  }
 }
 static bool Bridge(Vector3 p)=>p.x>69&&p.x<141&&Mathf.Abs(p.z-22)<6.2f;
 static bool Wet(float[] w,float x,float z){bool inside=false;if(w!=null)for(int a=0,b=w.Length-2;a<w.Length;b=a,a+=2)if(w[a+1]>z!=w[b+1]>z&&x<(w[b]-w[a])*(z-w[a+1])/(w[b+1]-w[a+1])+w[a])inside=!inside;return inside;}
 int Free(Vector3 p){int at=At(p.x,p.z);if(kind[at]>0)return at;int best=-1;float d=1e9f;int cx=at%W,cz=at/W;for(int r=1;r<9&&best<0;r++)for(int i=-r;i<=r;i++)for(int j=-r;j<=r;j++){int x=cx+i,z=cz+j;if(x<0||z<0||x>=W||z>=D||kind[z*W+x]==0)continue;float q=i*i+j*j;if(q<d){d=q;best=z*W+x;}}return best;}
 void Push(int i,float k){if(size>=heap.Length)return;int c=size++;while(c>0){int p=(c-1)/2;if(key[p]<=k)break;heap[c]=heap[p];key[c]=key[p];c=p;}heap[c]=i;key[c]=k;}
 int Pop(){int top=heap[0];int last=heap[--size];float k=key[size];int c=0;while(true){int n=c*2+1;if(n>=size)break;if(n+1<size&&key[n+1]<key[n])n++;if(key[n]>=k)break;heap[c]=heap[n];key[c]=key[n];c=n;}heap[c]=last;key[c]=k;return top;}
 float Toll(int i)=>kind[i]==0?-1:wheels?kind[i]==1?7:1:kind[i]==2?1.7f:1;
 /// <summary>Ricalcola solo se serve: punto nuovo, mezzo cambiato o strada sbagliata.</summary>
 public void Follow(Vector3 me,Vector3 to,bool driving,float now){
  if(now>=again||goal!=to||wheels!=driving){
   bool lost=goal!=to||wheels!=driving||Path.Count==0;if(!lost){float d=1e9f;for(int i=0;i+1<Path.Count;i++)d=Mathf.Min(d,Off(me,Path[i],Path[i+1]));lost=d>(driving?13:8);}
   again=now+.7f;if(lost){goal=to;wheels=driving;Solve(me,to);}}
  // la parte già fatta sparisce
  int near=0;float best=1e9f;for(int i=0;i+1<Path.Count&&i<14;i++){float d=Off(me,Path[i],Path[i+1]);if(d<best-.3f){best=d;near=i;}}if(near>0)Path.RemoveRange(0,near);
  Length=0;for(int i=0;i+1<Path.Count;i++)Length+=(Path[i+1]-Path[i]).magnitude;
 }
 static float Off(Vector3 p,Vector3 a,Vector3 b){p.y=0;var d=b-a;float k=Mathf.Clamp01(Vector3.Dot(p-a,d)/Mathf.Max(.001f,d.sqrMagnitude));return (p-a-d*k).magnitude;}
 public void Clear(){Path.Clear();goal=new Vector3(0,-99,0);Length=0;}
 void Solve(Vector3 me,Vector3 to){
  Path.Clear();int a=Free(me),b=Free(to);if(a<0||b<0)return;for(int i=0;i<cost.Length;i++){cost[i]=1e9f;from[i]=-1;}size=0;cost[a]=0;Push(a,0);var end=Mid(b);
  while(size>0){int n=Pop();if(n==b)break;int x=n%W,z=n/W;
   for(int e=0;e<8;e++){if((shut[n]>>e&1)>0)continue;int i=Dx[e],j=Dz[e],u=x+i,v=z+j;if(u<0||v<0||u>=W||v>=D)continue;int m=v*W+u;float t=Toll(m);if(t<0||i!=0&&j!=0&&(kind[z*W+u]==0||kind[v*W+x]==0))continue;
    // ponte e passeggiata stanno uno sopra l'altra: non si salta giù
    if(Mathf.Abs(high[m]-high[n])>1.5f)continue;
    float c=cost[n]+t*(i!=0&&j!=0?1.414f:1);if(c<cost[m]-.001f){cost[m]=c;from[m]=n;Push(m,c+(Mid(m)-end).magnitude/Cell);}}}
  // irraggiungibile: ci si avvicina quanto si può
  bool reached=from[b]>=0||a==b;if(!reached){float d=1e9f;for(int i=0;i<cost.Length;i++)if(cost[i]<1e8f){float q=(Mid(i)-end).sqrMagnitude;if(q<d){d=q;b=i;}}}var raw=new List<Vector3>();for(int n=b;n>=0;n=from[n])raw.Add(Mid(n));raw.Reverse();if(reached)raw[raw.Count-1]=new Vector3(to.x,0,to.z);
  // gli scalini dei quadretti diventano una linea morbida
  for(int pass=0;pass<3;pass++)for(int i=1;i+1<raw.Count;i++)raw[i]=(raw[i-1]+raw[i]*2+raw[i+1])*.25f;for(int i=0;i<raw.Count;i++)if(i%2==0||i==raw.Count-1)Path.Add(raw[i]);
 }
}
}
