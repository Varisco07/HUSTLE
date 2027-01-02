using System;
using System.Collections.Generic;
namespace Hustle {
/// <summary>Le corsie del magazzino: come si cammina fra le macchine, ovunque le abbiate messe.</summary>
public sealed partial class Lab {
 const float cell=.25f,body=.27f;const int wide=53,deep=37;
 static (float x,float z) Mid(int i)=>(-6.5f+i%wide*cell,.5f+i/wide*cell);
 /// <summary>Quanto è largo, girato, quello che sta in quel punto: serve a chi deve girarci attorno.</summary>
 IEnumerable<(float x,float z,float w,float d)> Boxes(){
  foreach(var t in taken)yield return t;foreach(var q in Bays){var h=q.Half("printer");yield return (q.X,q.Z,h.x,h.z);}
  foreach(var q in Shelves){var h=q.Half("shelf");yield return (q.X,q.Z,h.x,h.z);}foreach(var q in Pots){var h=q.At.Half("colour");yield return (q.At.X,q.At.Z,h.x,h.z);}if(Bench is Bay b){var h=b.Half("bench");yield return (b.X,b.Z,h.x,h.z);}
 }
 /// <summary>Dove ci si mette per lavorarci: davanti, a un passo.</summary>
 public static (float x,float z) Before(string kind,Bay b){double a=b.Turn*Math.PI/180;float far=Size(kind).d+.42f;return (b.X-(float)Math.Sin(a)*far,b.Z-(float)Math.Cos(a)*far);}
 /// <summary>La strada da un punto all'altro senza passare attraverso niente. Vuota se non si passa.</summary>
 public List<(float x,float z)> Route((float x,float z) from,(float x,float z) to){
  var shut=new bool[wide*deep];foreach(var b in Boxes())for(int i=0;i<shut.Length;i++){var (x,z)=Mid(i);if(Math.Abs(x-b.x)<b.w+body&&Math.Abs(z-b.z)<b.d+body)shut[i]=true;}
  int Near((float x,float z) p){int best=-1;float least=1e9f;for(int i=0;i<shut.Length;i++){if(shut[i])continue;var (x,z)=Mid(i);float d=(x-p.x)*(x-p.x)+(z-p.z)*(z-p.z);if(d<least){least=d;best=i;}}return best;}
  var way=new List<(float x,float z)>();int a=Near(from),c=Near(to);if(a<0||c<0)return way;var back=new int[shut.Length];for(int i=0;i<back.Length;i++)back[i]=-1;back[c]=c;var line=new Queue<int>();line.Enqueue(c);
  while(line.Count>0&&back[a]<0){int q=line.Dequeue(),x=q%wide,z=q/wide;
   foreach(var (dx,dz) in steps){int u=x+dx,v=z+dz;if(u<0||v<0||u>=wide||v>=deep)continue;int n=v*wide+u;if(shut[n]||back[n]>=0||dx!=0&&dz!=0&&(shut[z*wide+u]||shut[v*wide+x]))continue;back[n]=q;line.Enqueue(n);}}
  if(back[a]<0)return way;var raw=new List<int>{a};while(raw[raw.Count-1]!=c)raw.Add(back[raw[raw.Count-1]]);
  // si tolgono le tappe inutili: dove si vede dritto si va dritti
  bool Clear(int p,int q){var (x0,z0)=Mid(p);var (x1,z1)=Mid(q);int n=1+(int)(Math.Max(Math.Abs(x1-x0),Math.Abs(z1-z0))/(cell*.4f));for(int i=0;i<=n;i++){float k=i/(float)n;int u=(int)Math.Round((x0+(x1-x0)*k+6.5f)/cell),v=(int)Math.Round((z0+(z1-z0)*k-.5f)/cell);if(shut[v*wide+u])return false;}return true;}
  int at=0;way.Add(Mid(a));while(at<raw.Count-1){int next=raw.Count-1;while(next>at+1&&!Clear(raw[at],raw[next]))next--;way.Add(Mid(raw[next]));at=next;}return way;
 }
 static readonly (int,int)[] steps={(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)};
}
}
