using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Mappa illustrata: minimappa orientata col giocatore e carta grande con zoom, trascinamento e destinazione.</summary>
public sealed class Chart {
 public struct Pin {public Vector3 at;public Color color;public string label,icon;public int rank;public bool big;}
 /// <summary>Limiti in metri dell'immagine disegnata da atlas.py.</summary>
 const float X0=-84,Z0=-70,X1=360,Z1=334;const int N=184;public const float Wide=X1-X0,High=Z1-Z0;
 readonly Texture2D full,round;readonly Color32[] ink,small;readonly int w,h;
 float zoom=1,drawn=-9;Vector2 mid;bool drag,moved;Vector2 grab;float opened=-9;
 static readonly Color32 Rim=new Color32(34,44,46,255);
 public Chart(){
  full=Resources.Load<Texture2D>("City/Map");w=full.width;h=full.height;ink=full.GetPixels32();
  round=new Texture2D(N,N,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};small=new Color32[N*N];
 }
 /// <summary>Ricampiona la mappa ruotata, dodici volte al secondo.</summary>
 void Sample(Vector3 at,float yaw,float reach){
  if(Time.unscaledTime-drawn<.08f&&Time.unscaledTime>=drawn)return;drawn=Time.unscaledTime;float q=yaw*Mathf.Deg2Rad,c=Mathf.Cos(q),s=Mathf.Sin(q),k=w/Wide;
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){
   float u=(i+.5f)/N*2-1,v=(j+.5f)/N*2-1,r=u*u+v*v;if(r>1){small[j*N+i]=new Color32(0,0,0,0);continue;}
   float x=at.x+(u*c+v*s)*reach,z=at.z+(-u*s+v*c)*reach;int a=(int)((x-X0)*k),b=(int)((z-Z0)*k);var p=a>=0&&b>=0&&a<w&&b<h?ink[b*w+a]:Rim;float d=1-.3f*Mathf.Clamp01((r-.62f)*2.6f);
   small[j*N+i]=new Color32((byte)(p.r*d),(byte)(p.g*d),(byte)(p.b*d),(byte)(255*Mathf.Clamp01((1-r)*46)));
  }
  round.SetPixels32(small);round.Apply();
 }
 /// <summary>Spilla con icona: usata uguale sulla minimappa e sulla carta.</summary>
 static void Badge(float x,float y,Pin p,float d){
  if(p.icon==null&&!p.big){Ui.Panel(x-d*.3f,y-d*.3f,d*.6f,d*.6f,Ui.Night,d*.3f);Ui.Panel(x-d*.22f,y-d*.22f,d*.44f,d*.44f,p.color,d*.22f);return;}
  if(p.big){float b=d*.5f*(1+.08f*Mathf.Sin(Time.unscaledTime*5));Ui.Diamond(x,y,b+2.5f,Ui.Night);Ui.Diamond(x,y,b,p.color);Ui.Text(x-d/2,y-d*.42f-3,"!",(int)(d*.62f),Ui.Night,true,TextAnchor.MiddleCenter,d,false);return;}
  Ui.Panel(x-d/2,y-d/2+1.5f,d,d,new Color(0,0,0,.35f),d/2);Ui.Panel(x-d/2,y-d/2,d,d,p.color,d/2);Ui.Panel(x-d*.42f,y-d*.42f,d*.84f,d*.84f,Ui.Night,d*.42f);Ui.Picture(x-d*.36f,y-d*.36f,d*.72f,d*.72f,p.icon);
 }
 public void Mini(float x,float y,float d,Vector3 at,float yaw,List<Pin> pins,string place,float reach=46){
  Sample(at,yaw,reach);Ui.Panel(x-7,y-4,d+14,d+14,new Color(0,0,0,.3f),d);Ui.Panel(x-5,y-5,d+10,d+10,Ui.Night,d);GUI.DrawTexture(new Rect(x,y,d,d),round);Ui.Frame(x-5,y-5,d+10,d+10,Ui.Ivory,(d+10)/2,2.5f);
  float q=yaw*Mathf.Deg2Rad,c=Mathf.Cos(q),s=Mathf.Sin(q),r=d/2;
  void Each(bool big){foreach(var p in pins)if(p.big==big){
   var o=p.at-at;float u=(o.x*c-o.z*s)/reach,v=(o.x*s+o.z*c)/reach,m=Mathf.Sqrt(u*u+v*v);if(m>.9f){if(!big&&p.rank<2)continue;u*=.93f/m;v*=.93f/m;}else if(!big&&p.rank==0)continue;Badge(x+r+u*r,y+r-v*r,p,big?20:p.icon!=null?22:14);}}
  Each(false);Each(true);
  float nx=x+r-s*(r+3),ny=y+r-c*(r+3);Ui.Panel(nx-10,ny-10,20,20,Ui.Loss,10);Ui.Text(nx-10,ny-13,"N",12,Ui.Ivory,true,TextAnchor.MiddleCenter,20,false);Arrow(x+r,y+r,0,1);
  if(!string.IsNullOrEmpty(place)){float tw=Ui.Measure(place,14,true)+24;Ui.Panel(x+r-tw/2,y+d-8,tw,26,Ui.Night,13);Ui.Text(x+r-tw/2,y+d-9,place,14,Ui.Ivory,true,TextAnchor.MiddleCenter,tw,false);}
 }
 static void Arrow(float x,float y,float angle,float k){
  var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,angle),Vector3.one*k);
  Ui.Panel(-10,-10,20,20,new Color(0,0,0,.35f),10);Ui.Diamond(0,-8,6,Ui.Ivory);Ui.Panel(-8,-8,16,16,Ui.Ivory,8);Ui.Diamond(0,-6,3.6f,Ui.Loss);Ui.Panel(-5,-5,10,10,Ui.Loss,5);GUI.matrix=old;
 }
 static readonly (string name,float x,float z,Color32 c)[] towns={("BORGO GROTTA",0,113,new Color32(82,140,86,255)),("PORTO RUGGINE",276,-48,new Color32(60,110,178,255)),("COLLEFIORE",0,316,new Color32(196,76,66,255)),("RIVA D'ORO",276,316,new Color32(130,84,176,255))};
 /// <summary>Carta a tutto schermo. Restituisce vero se è stata scelta una destinazione.</summary>
 public bool Full(Vector3 at,float yaw,List<Pin> pins,string task,int visited,Vector3? way,out Vector3 chosen){
  chosen=default;bool picked=false;var ev=Event.current;if(Time.unscaledTime-opened>.5f){zoom=1;mid=new Vector2((X0+X1)/2,(Z0+Z1)/2);}opened=Time.unscaledTime;
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.06f,.08f,.94f),0);const float side=330;float vx=26,vy=26,vw=Ui.W-side-52,vh=Ui.H-52,fit=Mathf.Min(vw/Wide,vh/High),k=fit*zoom;
  float hw=vw/2/k,hh=vh/2/k;mid.x=hw*2>=Wide?(X0+X1)/2:Mathf.Clamp(mid.x,X0+hw,X1-hw);mid.y=hh*2>=High?(Z0+Z1)/2:Mathf.Clamp(mid.y,Z0+hh,Z1-hh);
  float X(float v)=>vw/2+(v-mid.x)*k;float Y(float v)=>vh/2-(v-mid.y)*k;
  Ui.Panel(vx-6,vy-6,vw+12,vh+12,new Color32(60,48,40,255),14);Ui.Panel(vx-2,vy-2,vw+4,vh+4,new Color32(79,107,83,255),8);
  GUI.BeginGroup(new Rect(vx,vy,vw,vh));GUI.DrawTexture(new Rect(X(X0),Y(Z1),Wide*k,High*k),full);
  Lake(X(196),Y(100),k);
  for(int i=0;i<4;i++){var t=towns[i];bool seen=(visited&1<<i)!=0;string s=seen?t.name:"? ? ?";int size=(int)Mathf.Clamp(8.5f*k,17,44);float tw=Ui.Measure(s,size,true)+36,th=size*1.55f;float tx=X(t.x)-tw/2,ty=Y(t.z)-th/2;Ui.Panel(tx,ty+3,tw,th,new Color(0,0,0,.3f),th/2);Ui.Panel(tx,ty,tw,th,seen?(Color)t.c:new Color32(90,92,96,255),th/2);Ui.Panel(tx+3,ty+3,tw-6,th*.4f,new Color(1,1,1,.12f),th*.2f);Ui.Text(tx,ty+(th-size-10)/2,s,size,Ui.Ivory,true,TextAnchor.MiddleCenter,tw,false);}
  if(way.HasValue){Badge(X(way.Value.x),Y(way.Value.z),new Pin{color=new Color32(96,214,232,255),big=true},26);}
  Pin? tip=null;foreach(var p in pins)if(!p.big)Dot(p);foreach(var p in pins)if(p.big)Dot(p);
  void Dot(Pin p){float px=X(p.at.x),py=Y(p.at.z);if(px<-20||py<-20||px>vw+20||py>vh+20)return;if(!p.big&&p.rank==0&&zoom<1.7f)return;float d=p.big?28:p.icon!=null?Mathf.Clamp(26+zoom*5,28,46):14;Badge(px,py,p,d);bool over=Ui.Hover(px-d/2,py-d/2,d,d);if(over)tip=p;else if(zoom>2.1f&&!string.IsNullOrEmpty(p.label))Label(px,py+d/2+2,p.label);}
  Arrow(X(at.x),Y(at.z),yaw,1.35f);if(tip.HasValue)Label(X(tip.Value.at.x),Y(tip.Value.at.z)+22,tip.Value.label);
  // scala e rosa dei venti
  Ui.Panel(20,vh-32,100*k+4,6,Ui.Night,3);Ui.Panel(22,vh-31,50*k,4,Ui.Ivory,2);Ui.Text(20,vh-62,"100 m",13,Ui.Ivory,true);Ui.Panel(vw-66,20,46,46,Ui.Night,23);Ui.Diamond(vw-43,34,7,Ui.Loss);Ui.Diamond(vw-43,52,7,Ui.Ivory);Ui.Text(vw-66,68,"N",14,Ui.Ivory,true,TextAnchor.MiddleCenter,46);
  var mouse=ev.mousePosition;bool inside=mouse.x>=0&&mouse.y>=0&&mouse.x<vw&&mouse.y<vh;
  if(inside&&ev.type==EventType.ScrollWheel){float old=k;zoom=Mathf.Clamp(zoom*(ev.delta.y<0?1.2f:1/1.2f),1,5);float nk=fit*zoom;mid.x+=(mouse.x-vw/2)*(1/old-1/nk);mid.y-=(mouse.y-vh/2)*(1/old-1/nk);ev.Use();}
  else if(inside&&ev.type==EventType.MouseDown){drag=true;moved=false;grab=mouse;ev.Use();}
  else if(drag&&ev.type==EventType.MouseDrag){var d=mouse-grab;if(moved||d.sqrMagnitude>25){moved=true;mid.x-=d.x/k;mid.y+=d.y/k;grab=mouse;}ev.Use();}
  else if(drag&&ev.type==EventType.MouseUp){drag=false;if(!moved&&inside){chosen=new Vector3(mid.x+(mouse.x-vw/2)/k,0,mid.y-(mouse.y-vh/2)/k);if(tip.HasValue)chosen=tip.Value.at;picked=true;}ev.Use();}
  GUI.EndGroup();
  float lx=Ui.W-side+4,ly=30;Ui.Text(lx,ly,"Il lago e le",18,Ui.Soft,true);Ui.Text(lx,ly+20,"quattro città",32,Ui.Ivory,true);Ui.Panel(lx,ly+78,side-36,2,Ui.Line,0);Ui.Text(lx,ly+92,"Adesso",14,Ui.Gold,true);Ui.Block(lx,ly+116,task,16,Ui.Ivory,side-40);ly+=196;
  Ui.Over(lx,ly,"Legenda");ly+=26;foreach(var (c,s) in new[]{(Ui.Mint,"Vostro"),(Ui.Gold,"In vendita"),((Color)new Color32(224,122,95,255),"Negozi"),(Ui.Loss,"Rivale o problema"),((Color)new Color32(110,180,240,255),"Veicolo"),((Color)new Color32(96,214,232,255),"Destinazione")}){Ui.Panel(lx+2,ly+6,14,14,c,7);Ui.Text(lx+30,ly,s,16,Ui.Ivory);ly+=28;}
  ly+=12;Ui.Over(lx,ly,"Vicino a te");ly+=24;var near=new List<Pin>(pins);near.RemoveAll(p=>string.IsNullOrEmpty(p.label)||p.big);near.Sort((a,b)=>(a.at-at).sqrMagnitude.CompareTo((b.at-at).sqrMagnitude));
  for(int i=0;i<near.Count&&i<8&&ly<Ui.H-150;i++){var p=near[i];bool over=Ui.Hover(lx-6,ly-2,side-34,30);if(over)Ui.Panel(lx-6,ly-2,side-34,30,new Color(1,1,1,.07f),10);Badge(lx+10,ly+13,p,p.icon!=null?24:13);Ui.Text(lx+32,ly,p.label,15,Ui.Ivory,true);Ui.Text(lx,ly,Mathf.RoundToInt((p.at-at).magnitude)+" m",14,Ui.Soft,false,TextAnchor.MiddleRight,side-46);if(Ui.Tap(lx-6,ly-2,side-34,30)){chosen=p.at;picked=true;}ly+=32;}
  Ui.Text(lx,Ui.H-104,"Rotella per ingrandire, trascina per spostarti",13,Ui.Soft);Ui.Text(lx,Ui.H-84,"Clic su un punto: destinazione",13,Ui.Soft);Ui.Key(lx,Ui.H-54,"M","Chiudi");return picked;
 }
 static void Lake(float x,float y,float k){int s=(int)Mathf.Clamp(7*k,15,36);Ui.Text(x-200,y,"Lago Specchio",s,new Color(1,1,1,.62f),true,TextAnchor.MiddleCenter,400,false);}
 static void Label(float x,float y,string s){float w=Ui.Measure(s,14,true)+18;Ui.Panel(x-w/2,y,w,24,Ui.Night,9);Ui.Text(x-w/2,y-1,s,14,Ui.Ivory,true,TextAnchor.MiddleCenter,w,false);}
}
}
