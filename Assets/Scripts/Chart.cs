using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Mappa disegnata dalla planimetria: minimappa rotonda orientata col giocatore e carta grande.</summary>
public sealed class Chart {
 public struct Pin {public Vector3 at;public Color color;public string label;public int suit;public bool big;}
 const float X0=-66,Z0=-56,Step=.25f;public const float WideM=132,HighM=162;
 readonly int w=(int)(WideM/Step),h=(int)(HighM/Step);readonly Color32[] ink;readonly Texture2D full,round;readonly Color32[] small;const int N=168;
 static readonly Color32 Hill=new Color32(38,58,52,255),Road=new Color32(74,78,98,255),Walk=new Color32(132,128,140,255),Park=new Color32(74,112,78,255),House=new Color32(56,48,66,255),Shop=new Color32(196,148,76,255),Water=new Color32(74,140,166,255),Rim=new Color32(24,36,40,255);
 public Chart(Layout plan){
  ink=new Color32[w*h];for(int i=0;i<ink.Length;i++)ink[i]=Hill;
  Fill(-48.5f,-34.5f,48.5f,70.5f,Road);Fill(-64,-46,64,-34.5f,Walk);Fill(-64,70.5f,64,96,Walk);Fill(-64,-40,-48.5f,92,Walk);Fill(48.5f,-40,64,92,Walk);
  Fill(-39.5f,-25.5f,-5,17.5f,Walk);Fill(5,-25.5f,39.5f,17.5f,Walk);Fill(-39.5f,26.5f,-4.5f,61.5f,Walk);Fill(4.5f,26.5f,39.5f,61.5f,Walk);Fill(-3.4f,-25.5f,3.4f,17.5f,Road);
  Fill(-35.5f,44.5f,-8.5f,57.5f,Park);Fill(-25.5f,-11,-14,3.2f,Park);Fill(14,-11,25.5f,3.2f,Park);Disc(-22,51,2.7f,Water);
  foreach(var i in plan.items){
   bool shop=System.Array.IndexOf(shops,i.m)>=0;float bw=0,bd=0;
   if(shop){int k=System.Array.IndexOf(shops,i.m);bw=size[k*2];bd=size[k*2+1];}else if(i.m.StartsWith("House")||i.m=="Police"||i.m=="Infill"){bw=i.m=="Infill"?16:i.m=="House3"||i.m=="House5"?12:i.m=="Police"?13:i.m=="House12"||i.m=="House13"||i.m=="House14"||i.m=="House15"||i.m=="House10"?8:9.6f;bd=bw==8?8:10;}
   if(bw>0)Slab(i,bw,bd,shop?Shop:House);else if(i.m.StartsWith("Tree"))Disc(i.x,i.z,1.5f*i.s,new Color32(58,96,66,255));
  }
  for(int z=-56;z<104;z++)for(int s=-1;s<=1;s+=2)for(float x=64;x<66;x+=Step)Dot(s*x,z,Rim);
  full=new Texture2D(w,h,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};full.SetPixels32(ink);full.Apply();
  round=new Texture2D(N,N,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};small=new Color32[N*N];
 }
 static readonly string[] shops={"Laundry","Fortuna","Market","Cafe","Pawn","Fashion","Jewel","Cars","CasinoRoyal","Cave"};
 static readonly float[] size={12,13,20,17,10,10,10.5f,10,10.5f,10,10,10,8,10,17,12,34,20,8,13};
 void Dot(float x,float z,Color32 c){int i=(int)((x-X0)/Step),j=(int)((z-Z0)/Step);if(i>=0&&j>=0&&i<w&&j<h)ink[j*w+i]=c;}
 void Fill(float x0,float z0,float x1,float z1,Color32 c){for(float z=z0;z<z1;z+=Step)for(float x=x0;x<x1;x+=Step)Dot(x,z,c);}
 void Disc(float x,float z,float r,Color32 c){for(float a=-r;a<=r;a+=Step)for(float b=-r;b<=r;b+=Step)if(a*a+b*b<r*r)Dot(x+a,z+b,c);}
 void Slab(Layout.Item i,float bw,float bd,Color32 c){
  float q=i.r*Mathf.Deg2Rad,k=Mathf.Cos(q),s=Mathf.Sin(q);var edge=new Color32((byte)(c.r*.62f),(byte)(c.g*.62f),(byte)(c.b*.62f),255);
  for(float a=-bw/2;a<bw/2;a+=Step*.7f)for(float b=0;b<bd;b+=Step*.7f)Dot(i.x+a*k+b*s,i.z-a*s+b*k,a<-bw/2+.6f||a>bw/2-.6f||b<.6f||b>bd-.6f?edge:c);
 }
 float drawn=-9;
 /// <summary>Ricampiona la mappa ruotata, dieci volte al secondo.</summary>
 void Sample(Vector3 at,float yaw,float reach){
  if(Time.unscaledTime-drawn<.1f&&Time.unscaledTime>=drawn)return;drawn=Time.unscaledTime;
  float q=yaw*Mathf.Deg2Rad,c=Mathf.Cos(q),s=Mathf.Sin(q);
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){
   float u=(i+.5f)/N*2-1,v=(j+.5f)/N*2-1,r=u*u+v*v;if(r>1){small[j*N+i]=new Color32(0,0,0,0);continue;}
   float x=at.x+(u*c+v*s)*reach,z=at.z+(-u*s+v*c)*reach;int a=(int)((x-X0)/Step),b=(int)((z-Z0)/Step);
   var k=a>=0&&b>=0&&a<w&&b<h?ink[b*w+a]:Rim;float d=1-.35f*Mathf.Clamp01((r-.6f)*2.5f);small[j*N+i]=new Color32((byte)(k.r*d),(byte)(k.g*d),(byte)(k.b*d),(byte)(255*Mathf.Clamp01((1-r)*40)));
  }
  round.SetPixels32(small);round.Apply();
 }
 public void Mini(float x,float y,float d,Vector3 at,float yaw,List<Pin> pins){
  const float reach=34;Sample(at,yaw,reach);Ui.Panel(x-6,y-3,d+12,d+12,new Color(0,0,0,.3f),d);Ui.Panel(x-4,y-4,d+8,d+8,Ui.Night,d);
  GUI.DrawTexture(new Rect(x,y,d,d),round);Ui.Frame(x-4,y-4,d+8,d+8,Ui.Gold,(d+8)/2,2);
  float q=yaw*Mathf.Deg2Rad,c=Mathf.Cos(q),s=Mathf.Sin(q),r=d/2;
  foreach(var p in pins){
   var o=p.at-at;float u=(o.x*c-o.z*s)/reach,v=(o.x*s+o.z*c)/reach,m=Mathf.Sqrt(u*u+v*v);if(m>.86f){if(!p.big)continue;u*=.9f/m;v*=.9f/m;}
   float px=x+r+u*r,py=y+r-v*r;
   if(p.big){Ui.Diamond(px,py,8,Ui.Night);Ui.Diamond(px,py,6,p.color);}else{Ui.Panel(px-5,py-5,10,10,Ui.Night,5);Ui.Panel(px-3.5f,py-3.5f,7,7,p.color,3.5f);}
  }
  float nx=x+r-s*(r+1),ny=y+r-c*(r+1);Ui.Panel(nx-10,ny-10,20,20,Ui.Night,10);Ui.Text(nx-10,ny-12,"N",12,Ui.Gold,true,TextAnchor.MiddleCenter,20,false);
  Arrow(x+r,y+r,0,1);
 }
 static void Arrow(float x,float y,float angle,float k){
  var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,angle),Vector3.one*k);
  Ui.Panel(-9,-9,18,18,new Color(0,0,0,.35f),9);Ui.Panel(-7,-7,14,14,Ui.Ivory,7);Ui.Diamond(0,-8,4.6f,Ui.Ivory);Ui.Panel(-4,-4,8,8,Ui.Loss,4);GUI.matrix=old;
 }
 public void Full(Vector3 at,float yaw,List<Pin> pins,string task){
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.035f,.06f,.72f),0);float mh=Ui.H-120,mw=mh*WideM/HighM,x=Ui.W/2-mw/2-150,y=60;
  Ui.Sheet(x-14,y-14,mw+28,mh+28,20);GUI.DrawTexture(new Rect(x,y,mw,mh),full);Ui.Frame(x,y,mw,mh,Ui.Line,4,1.5f);
  float X(float v)=>x+(v-X0)/WideM*mw;float Y(float v)=>y+mh-(v-Z0)/HighM*mh;
  void Street(string s,float a,float b){float w=Ui.Measure(s,12,true)+16;Ui.Panel(X(a)-w/2,Y(b)-10,w,20,new Color(.29f,.31f,.38f,.92f),10);Ui.Text(X(a)-w/2,Y(b)-12,s,12,Ui.Soft,true,TextAnchor.MiddleCenter,w,false);}
  Street("CORSO",24,22);Street("VIALE DEL ROYAL",-22,66);Street("VIA SUD",-24,-30);Street("IL VICOLO",0,-14);Street("PARCO",-22,46);
  foreach(var p in pins)if(!p.big)Mark(X(p.at.x),Y(p.at.z),p);foreach(var p in pins)if(p.big)Mark(X(p.at.x),Y(p.at.z),p);
  Arrow(X(at.x),Y(at.z),yaw,1.25f);
  float lx=x+mw+44,ly=y;Ui.Text(lx,ly,"La città",34,Ui.Ivory,true);Ui.Block(lx,ly+54,task,16,Ui.Soft,270);ly+=130;Ui.Over(lx,ly,"Luoghi");ly+=30;
  foreach(var p in pins){if(string.IsNullOrEmpty(p.label)||ly>y+mh-70)continue;if(p.big)Ui.Diamond(lx+9,ly+13,6,p.color);else Ui.Panel(lx+3,ly+7,12,12,p.color,6);Ui.Text(lx+28,ly,p.label,16,Ui.Ivory);ly+=31;}
  Ui.Key(lx,y+mh-26,"M","Chiudi");
 }
 static void Mark(float x,float y,Pin p){
  if(p.big){Ui.Diamond(x,y,13,Ui.Night);Ui.Diamond(x,y,10,p.color);Ui.Text(x-8,y-13,"!",15,Ui.Night,true,TextAnchor.MiddleCenter,16,false);return;}
  Ui.Panel(x-9,y-9,18,18,Ui.Night,9);Ui.Panel(x-6.5f,y-6.5f,13,13,p.color,6.5f);
  if(!string.IsNullOrEmpty(p.label)){float w=Ui.Measure(p.label,13,true)+14;Ui.Panel(x-w/2,y+11,w,20,Ui.Ink,7);Ui.Text(x-w/2,y+9,p.label,13,Ui.Ivory,true,TextAnchor.MiddleCenter,w,false);}
 }
}
}
