using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Mappa illustrata: minimappa orientata col giocatore e carta grande con zoom, trascinamento e destinazione.</summary>
public sealed class Chart {
 /// <summary>Una missione nella legenda: colore, titolo, che cosa fare, a che punto si è, premio.</summary>
 public struct Quest {public Color color;public string title,text,state,prize,letter;public Vector3? at;}
 public struct Pin {public Vector3 at;public Color color;public string label,icon,letter;public int rank;public bool big;}
 /// <summary>Limiti in metri dell'immagine disegnata da atlas.py.</summary>
 const float X0=-84,Z0=-70,X1=366,Z1=122;const int N=184;public const float Wide=X1-X0,High=Z1-Z0;
 readonly Texture2D full,round;readonly Color32[] ink,small;readonly int w,h;
 float zoom=1,drawn=-9;Vector2 mid;bool drag,moved;Vector2 grab;float opened=-9;
 static readonly Color32 Rim=new Color32(34,44,46,255);
 /// <summary>Il prato si riconosce dal verde della carta: serve ai passi.</summary>
 public static bool Green(Vector3 p){var t=Resources.Load<Texture2D>("City/Map");if(!t)return false;var c=t.GetPixel((int)((p.x-X0)/Wide*t.width),(int)((p.z-Z0)/High*t.height));return c.g>c.r+.05f&&c.g>c.b+.06f;}
 /// <summary>Ritaglio tondo sulla scheda video; se manca si ricampiona a mano.</summary>
 public Material Lens;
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
  if(p.letter!=null&&!p.big){ // qualcuno ti aspetta lì: la sua iniziale in un tondo del suo colore
   Ui.Panel(x-d/2-2,y-d/2-.5f,d+4,d+4,new Color(0,0,0,.4f),d/2+2);Ui.Panel(x-d/2-1.5f,y-d/2-1.5f,d+3,d+3,Ui.Ivory,d/2+1.5f);Ui.Panel(x-d/2,y-d/2,d,d,p.color,d/2);Ui.Text(x-d/2,y-d*.56f,p.letter,Mathf.RoundToInt(d*.62f),Color.white,true,TextAnchor.MiddleCenter,d,false);return;}
  if(p.icon==null&&!p.big){Ui.Panel(x-d*.3f,y-d*.3f,d*.6f,d*.6f,Ui.Night,d*.3f);Ui.Panel(x-d*.22f,y-d*.22f,d*.44f,d*.44f,p.color,d*.22f);return;}
  if(p.big){float b=d*.62f*(1+.09f*Mathf.Sin(Time.unscaledTime*5));Ui.Panel(x-b-2.5f,y-b-2.5f,b*2+5,b*2+5,Ui.Ivory,b+2.5f);Ui.Panel(x-b,y-b,b*2,b*2,p.color,b);if(p.icon=="")Ui.Panel(x-b*.4f,y-b*.4f,b*.8f,b*.8f,Ui.Ivory,b*.4f);else Ui.Picture(x-b*.66f,y-b*.66f,b*1.32f,b*1.32f,p.icon??"m_esclama");return;}
  Ui.Panel(x-d/2-2,y-d/2-.5f,d+4,d+4,new Color(0,0,0,.4f),d*.36f);Ui.Panel(x-d/2-1.5f,y-d/2-1.5f,d+3,d+3,Ui.Ivory,d*.35f);Ui.Panel(x-d/2,y-d/2,d,d,p.color,d*.32f);Ui.Picture(x-d*.36f,y-d*.36f,d*.72f,d*.72f,p.icon);
 }
 public void Mini(float x,float y,float d,Vector3 at,float yaw,List<Pin> pins,string place,float reach=46,Navigatore nav=null){
  if(Lens==null)Sample(at,yaw,reach);Ui.Panel(x-7,y-4,d+14,d+14,new Color(0,0,0,.3f),d);Ui.Panel(x-5,y-5,d+10,d+10,Ui.Night,d);Disc(x,y,d,at,yaw,reach);Ui.Frame(x-5,y-5,d+10,d+10,Ui.Ivory,(d+10)/2,3);Ui.Frame(x-9,y-9,d+18,d+18,Ui.Night,(d+18)/2,4);
  float q=yaw*Mathf.Deg2Rad,c=Mathf.Cos(q),s=Mathf.Sin(q),r=d/2;
  // col navigatore acceso i negozi si fanno piccoli e la strada passa sopra
  bool led=nav!=null&&nav.Path.Count>1;void Each(bool big,int layer){foreach(var p in pins)if(p.big==big&&(big||layer<0||(p.rank>=2?1:0)==layer)){
   var o=p.at-at;float u=(o.x*c-o.z*s)/reach,v=(o.x*s+o.z*c)/reach,m=Mathf.Sqrt(u*u+v*v);if(m>.9f){if(!big&&(p.rank<2||p.letter==null&&p.icon=="m_banca"))continue;u*=.93f/m;v*=.93f/m;}else if(!big&&p.rank==0)continue;Badge(x+r+u*r,y+r-v*r,p,big?22:p.icon!=null||p.letter!=null?led?p.rank>=2?20:15:25:14);}}
  if(!led)Each(false,-1);else{Each(false,0);Road();Each(false,1);}Each(true,-1);
  void Road(){Vector2 On(Vector3 w){var o=w-at;return new Vector2((o.x*c-o.z*s)/reach,(o.x*s+o.z*c)/reach);}
   for(int pass=0;pass<2;pass++){var a=On(at);for(int i=1;i<nav.Path.Count;i++){var b=On(nav.Path[i]);if(Clip(a,b,out var e,out var f))Line(x+r+e.x*r,y+r-e.y*r,x+r+f.x*r,y+r-f.y*r,pass==0?10:6,pass==0?(Color)Ui.Night:(Color)new Color32(70,206,232,255));else if(a.magnitude>1.2f&&b.magnitude>1.2f&&i>24)break;a=b;}}}
  float nx=x+r-s*(r+3),ny=y+r-c*(r+3);Ui.Panel(nx-10,ny-10,20,20,Ui.Loss,10);Ui.Text(nx-10,ny-13,"N",12,Ui.Ivory,true,TextAnchor.MiddleCenter,20,false);Arrow(x+r,y+r,0,1);
  if(nav!=null&&nav.Path.Count>1)place=Far(nav.Length);if(!string.IsNullOrEmpty(place)){float tw=Ui.Measure(place,14,true)+24;Ui.Panel(x+r-tw/2,y+d-8,tw,26,Ui.Night,13);Ui.Text(x+r-tw/2,y+d-9,place,14,Ui.Ivory,true,TextAnchor.MiddleCenter,tw,false);}
 }
 static string Far(float m)=>m>950?(m/1000).ToString("0.0").Replace('.',',')+" km":Mathf.RoundToInt(m/10)*10+" m";
 /// <summary>Un tratto dritto, con le punte tonde.</summary>
 static void Line(float x0,float y0,float x1,float y1,float w,Color c){float dx=x1-x0,dy=y1-y0,l=Mathf.Sqrt(dx*dx+dy*dy);var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x0,y0,0),Quaternion.Euler(0,0,Mathf.Atan2(dy,dx)*Mathf.Rad2Deg),Vector3.one);Ui.Panel(-w/2,-w/2,l+w,w,c,w/2);GUI.matrix=old;}
 /// <summary>La parte di un tratto che sta dentro il tondo della minimappa.</summary>
 static bool Clip(Vector2 a,Vector2 b,out Vector2 p,out Vector2 q){p=a;q=b;const float R=.93f;var d=b-a;float A=d.sqrMagnitude,B=2*(a.x*d.x+a.y*d.y),C=a.sqrMagnitude-R*R,k=B*B-4*A*C;if(A<1e-7f)return C<0;if(k<=0)return false;k=Mathf.Sqrt(k);float t0=Mathf.Clamp01((-B-k)/(2*A)),t1=Mathf.Clamp01((-B+k)/(2*A));if(t1-t0<1e-4f)return false;p=a+d*t0;q=a+d*t1;return true;}
 void Disc(float x,float y,float d,Vector3 at,float yaw,float reach){
  if(Lens==null){GUI.DrawTexture(new Rect(x,y,d,d),round);return;}if(Event.current.type!=EventType.Repaint)return;
  float a=yaw*Mathf.Deg2Rad;Lens.SetVector("_At",new Vector4((at.x-X0)/Wide,(at.z-Z0)/High,0,0));Lens.SetVector("_Span",new Vector4(reach/Wide,reach/High,0,0));Lens.SetVector("_Turn",new Vector4(Mathf.Sin(a),Mathf.Cos(a),0,0));
  var old=GUI.matrix;GUI.matrix=Matrix4x4.identity;float k=Ui.Scale;Graphics.DrawTexture(new Rect(x*k,y*k,d*k,d*k),full,Lens);GUI.matrix=old;
 }
 /// <summary>Il giocatore: freccia grande su disco, sempre in primo piano.</summary>
 static void Arrow(float x,float y,float angle,float k){
  var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,angle),Vector3.one*k);
  Ui.Panel(-17,-17,34,34,new Color(1,.78f,.24f,.28f),17);Ui.Panel(-13,-13,26,26,Ui.Ivory,13);Ui.Panel(-11,-11,22,22,new Color32(232,60,66,255),11);Ui.Picture(-8,-9,16,16,"m_freccia");GUI.matrix=old;
 }
 static readonly (string name,float x,float z,Color32 c)[] towns={("BORGO GROTTA",0,116,new Color32(82,140,86,255)),("RIVA D'ORO",212,116,new Color32(130,84,176,255))};
 /// <summary>Carta a tutto schermo. Restituisce vero se è stata scelta una destinazione.</summary>
 public bool Full(Vector3 at,float yaw,List<Pin> pins,List<Quest> quests,int visited,Vector3? way,out Vector3 chosen,Navigatore nav=null){
  chosen=default;bool picked=false;var ev=Event.current;if(Time.unscaledTime-opened>.5f){zoom=1;mid=new Vector2((X0+X1)/2,(Z0+Z1)/2);}opened=Time.unscaledTime;
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.12f,.08f,.09f,.97f),0);const float side=330;float vx=26,vy=26,vw=Ui.W-side-52,vh=Ui.H-52,fit=Mathf.Min(vw/Wide,vh/High),k=fit*zoom;
  float hw=vw/2/k,hh=vh/2/k;mid.x=hw*2>=Wide?(X0+X1)/2:Mathf.Clamp(mid.x,X0+hw,X1-hw);mid.y=hh*2>=High?(Z0+Z1)/2:Mathf.Clamp(mid.y,Z0+hh,Z1-hh);
  float X(float v)=>vw/2+(v-mid.x)*k;float Y(float v)=>vh/2-(v-mid.y)*k;
  Ui.Wash(0,0,Ui.W,Ui.H,.06f);Ui.Panel(vx-8,vy-8,vw+16,vh+16,Ui.Night,18);Ui.Panel(vx-6,vy-6,vw+12,vh+12,new Color32(214,190,146,255),16);Ui.Panel(vx-2,vy-2,vw+4,vh+4,new Color32(79,107,83,255),8);
  GUI.BeginGroup(new Rect(vx,vy,vw,vh));GUI.DrawTexture(new Rect(X(X0),Y(Z1),Wide*k,High*k),full);
  Lake(X(101),Y(4),k);
  if(nav!=null&&nav.Path.Count>1)for(int pass=0;pass<2;pass++){ // dentro un gruppo la rotazione esce storta: la strada è una fila fitta di tondini
   var a=new Vector2(X(at.x),Y(at.z));float w=pass==0?10:6;var c=pass==0?(Color)Ui.Night:(Color)new Color32(70,206,232,255);
   foreach(var q in nav.Path){var b=new Vector2(X(q.x),Y(q.z));int n=Mathf.Max(1,Mathf.CeilToInt((b-a).magnitude/2.6f));for(int i=1;i<=n;i++){var o=Vector2.Lerp(a,b,i/(float)n);if(o.x>-9&&o.y>-9&&o.x<vw+9&&o.y<vh+9)Ui.Panel(o.x-w/2,o.y-w/2,w,w,c,w/2);}a=b;}}
  for(int i=0;i<towns.Length;i++){var t=towns[i];bool seen=(visited&1<<i)!=0;string s=seen?t.name:"? ? ?";int size=(int)Mathf.Clamp(8.5f*k,17,44);float tw=Ui.Measure(s,size,true)+36,th=size*1.55f;float tx=X(t.x)-tw/2,ty=Y(t.z)-th/2;Ui.Panel(tx,ty+3,tw,th,new Color(0,0,0,.3f),th/2);Ui.Panel(tx,ty,tw,th,seen?(Color)t.c:new Color32(90,92,96,255),th/2);Ui.Panel(tx+3,ty+3,tw-6,th*.4f,new Color(1,1,1,.12f),th*.2f);Ui.Text(tx,ty+(th-size-10)/2,s,size,Ui.Ivory,true,TextAnchor.MiddleCenter,tw,false);}
  if(way.HasValue){Badge(X(way.Value.x),Y(way.Value.z),new Pin{color=new Color32(96,214,232,255),icon="",big=true},26);}
  Pin? tip=null;foreach(var p in pins)if(!p.big)Dot(p);foreach(var p in pins)if(p.big)Dot(p);
  void Dot(Pin p){float px=X(p.at.x),py=Y(p.at.z);if(px<-20||py<-20||px>vw+20||py>vh+20)return;if(!p.big&&p.rank==0&&zoom<1.7f)return;float d=p.big?28:p.icon!=null||p.letter!=null?Mathf.Clamp(26+zoom*5,28,46):14;Badge(px,py,p,d);bool over=Ui.Hover(px-d/2,py-d/2,d,d);if(over)tip=p;else if(zoom>2.1f&&!string.IsNullOrEmpty(p.label))Label(px,py+d/2+2,p.label);}
  if(tip.HasValue)Label(X(tip.Value.at.x),Y(tip.Value.at.z)+22,tip.Value.label);
  // scala e rosa dei venti
  Ui.Panel(20,vh-32,100*k+4,6,Ui.Night,3);Ui.Panel(22,vh-31,50*k,4,Ui.Ivory,2);Ui.Text(20,vh-62,"100 m",13,Ui.Ivory,true);Ui.Panel(vw-66,20,46,46,Ui.Night,23);Ui.Text(vw-66,68,"N",14,Ui.Ivory,true,TextAnchor.MiddleCenter,46);
  var mouse=ev.mousePosition;bool inside=mouse.x>=0&&mouse.y>=0&&mouse.x<vw&&mouse.y<vh;
  if(inside&&ev.type==EventType.ScrollWheel){float old=k;zoom=Mathf.Clamp(zoom*(ev.delta.y<0?1.2f:1/1.2f),1,5);float nk=fit*zoom;mid.x+=(mouse.x-vw/2)*(1/old-1/nk);mid.y-=(mouse.y-vh/2)*(1/old-1/nk);ev.Use();}
  else if(inside&&ev.type==EventType.MouseDown){drag=true;moved=false;grab=mouse;ev.Use();}
  else if(drag&&ev.type==EventType.MouseDrag){var d=mouse-grab;if(moved||d.sqrMagnitude>25){moved=true;mid.x-=d.x/k;mid.y+=d.y/k;grab=mouse;}ev.Use();}
  else if(drag&&ev.type==EventType.MouseUp){drag=false;if(!moved&&inside){chosen=new Vector3(mid.x+(mouse.x-vw/2)/k,0,mid.y-(mouse.y-vh/2)/k);if(tip.HasValue)chosen=tip.Value.at;picked=true;}ev.Use();}
  GUI.EndGroup();
  // ciò che ruota si disegna fuori dal gruppo, o Unity lo sposta
  Ui.Diamond(vx+vw-43,vy+34,7,Ui.Loss);Ui.Diamond(vx+vw-43,vy+52,7,Ui.Ivory);{float ax=X(at.x),ay=Y(at.z);if(ax>8&&ay>8&&ax<vw-8&&ay<vh-8)Arrow(vx+ax,vy+ay,yaw,1.35f);}
  float lx=Ui.W-side+4,ly=30;Ui.Loud=true;Ui.Text(lx,ly,"Le due rive",34,Ui.Ivory,true);Ui.Loud=false;Ui.Text(lx,ly+44,"Un ponte, una galleria, una baia in mezzo",15,Ui.Soft);Ui.Stripes(lx,ly+70,side-60,3);ly+=88;Ui.Over(lx,ly,"Missioni");ly+=26;
  foreach(var q in quests){float qh=Ui.Block(-9999,-9999,q.text,14,Color.clear,side-74);bool over=q.at.HasValue&&Ui.Hover(lx-6,ly-3,side-34,qh+34);if(over)Ui.Panel(lx-6,ly-3,side-34,qh+34,new Color(1,1,1,.07f),10);Badge(lx+10,ly+12,new Pin{color=q.color,letter=q.letter,icon=q.letter==null?"m_esclama":null},20);Ui.Text(lx+30,ly-1,q.title,16,q.color,true);Ui.Text(lx,ly,q.prize,13,Ui.Mint,true,TextAnchor.MiddleRight,side-46);Ui.Block(lx+30,ly+23,q.text+(q.state!=""?"  "+q.state:""),14,Ui.Ivory,side-74);if(q.at.HasValue&&Ui.Tap(lx-6,ly-3,side-34,qh+34)){chosen=q.at.Value;picked=true;}ly+=qh+38;}
  ly+=6;
  Ui.Over(lx,ly,"Legenda");ly+=26;foreach(var (c,s) in new[]{((Color)new Color32(38,166,98,255),"Vostro"),((Color)new Color32(232,158,30,255),"Attività in vendita"),((Color)new Color32(66,122,214,255),"Negozio aperto"),(new Color(.45f,.45f,.52f),"Negozio chiuso"),((Color)new Color32(214,62,62,255),"Il rivale"),((Color)new Color32(24,132,96,255),"Sportello del conto comune"),((Color)new Color32(170,92,230,255),"Amici")}){Ui.Panel(lx+2,ly+6,14,14,c,7);Ui.Text(lx+30,ly,s,16,Ui.Ivory);ly+=24;}
  ly+=8;Ui.Over(lx,ly,"Vicino a te");ly+=24;var near=new List<Pin>(pins);near.RemoveAll(p=>string.IsNullOrEmpty(p.label)||p.big);near.Sort((a,b)=>(a.at-at).sqrMagnitude.CompareTo((b.at-at).sqrMagnitude));
  for(int i=0;i<near.Count&&i<8&&ly<Ui.H-150;i++){var p=near[i];bool over=Ui.Hover(lx-6,ly-2,side-34,30);if(over)Ui.Panel(lx-6,ly-2,side-34,30,new Color(1,1,1,.07f),10);Badge(lx+10,ly+13,p,p.icon!=null||p.letter!=null?26:13);Ui.Text(lx+32,ly,p.label,15,Ui.Ivory,true);Ui.Text(lx,ly,Mathf.RoundToInt((p.at-at).magnitude)+" m",14,Ui.Soft,false,TextAnchor.MiddleRight,side-46);if(Ui.Tap(lx-6,ly-2,side-34,30)){chosen=p.at;picked=true;}ly+=32;}
  Ui.Text(lx,Ui.H-104,"Rotella per ingrandire, trascina per spostarti",13,Ui.Soft);Ui.Text(lx,Ui.H-84,"Clic su un punto: il navigatore ti porta lì",13,Ui.Soft);Ui.Key(lx,Ui.H-54,"M","Chiudi");return picked;
 }
 static void Lake(float x,float y,float k){int s=(int)Mathf.Clamp(7*k,15,36);Ui.Text(x-200,y,"Baia",s,new Color(1,1,1,.62f),true,TextAnchor.MiddleCenter,400,false);}
 static void Label(float x,float y,string s){float w=Ui.Measure(s,14,true)+18;Ui.Panel(x-w/2,y,w,24,Ui.Night,9);Ui.Text(x-w/2,y-1,s,14,Ui.Ivory,true,TextAnchor.MiddleCenter,w,false);}
}
}
