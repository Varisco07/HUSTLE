using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Elementi grafici comuni: superfici, titoli da locandina neri e corsivi, tagli obliqui, tasti, pulsanti, icone, carte e ruota.</summary>
public static class Ui {
 // Tavolozza unica: notte, avorio, oro. Il verde è solo per il denaro, il corallo solo per il pericolo.
 public static readonly Color Ivory=new Color32(247,240,226,255),Soft=new Color32(214,208,232,220),Mint=new Color32(88,224,150,255),Amber=new Color32(255,176,64,255),Loss=new Color32(255,98,92,255),
  Ink=new Color32(27,24,44,236),Deep=new Color32(34,30,54,252),Lift=new Color32(255,255,255,22),Line=new Color32(255,255,255,40),Gold=new Color32(244,184,62,255),Blood=new Color32(168,28,38,255),Night=new Color32(20,17,34,255);
 static Font regular,bold,title;static GUIStyle type;static Texture2D[] suits;static Texture2D wheel,fade,side,disc,glow;
 static readonly Dictionary<string,Texture2D> icons=new Dictionary<string,Texture2D>();
 public static float W,H,Scale=1;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){regular=bold=title=null;type=null;suits=null;wheel=fade=side=disc=glow=null;icons.Clear();}
 public static float Begin(){
  if(type==null){regular=Resources.Load<Font>("Voce");bold=Resources.Load<Font>("VoceForte");title=Resources.Load<Font>("Locandina");type=new GUIStyle(GUI.skin.label){padding=new RectOffset(),wordWrap=false,clipping=TextClipping.Overflow};}
  Scale=Mathf.Min(Screen.height/900f,Screen.width/1360f);GUI.matrix=Matrix4x4.Scale(Vector3.one*Scale);W=Screen.width/Scale;H=Screen.height/Scale;return Scale;
 }
 /// <summary>Da 24 punti in su i testi forti usano il carattere da titolo.</summary>
 static Font Pick(int size,bool strong)=>!strong?regular:size>=24?title:bold;
 /// <summary>I caratteri nuovi sono più stretti: si alzano un poco per la stessa leggibilità.</summary>
 static int Fit(int size,bool strong)=>Mathf.RoundToInt(size*(strong&&size>=24?1.2f:1.08f));
 public static Color A(Color c,float a)=>new Color(c.r,c.g,c.b,c.a*a);
 public static bool Hover(float x,float y,float w,float h)=>new Rect(x,y,w,h).Contains(Event.current.mousePosition);
 public static void Panel(float x,float y,float width,float height,Color color,float radius=8){
  if(width<=0||height<=0)return;float round=Mathf.Min(width,height)/2;GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,0,radius>=round-1?round:Mathf.Min(radius,Sharp));
 }
 public static void Frame(float x,float y,float width,float height,Color color,float radius=12,float line=1.5f)=>
  GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,line,radius>=Mathf.Min(width,height)/2-1?radius:Mathf.Min(radius,Sharp));
 /// <summary>Angoli quasi vivi: tondi solo i cerchi.</summary>
 public const float Square=3;public static float Sharp=Square;
 /// <summary>Inclina ciò che si disegna attorno a una quota, come il corsivo dei titoli.</summary>
 public static Matrix4x4 Lean(float middle,float k=-.2f){var old=GUI.matrix;var m=Matrix4x4.identity;m.m01=k;m.m03=-k*middle;GUI.matrix=old*m;return old;}
 /// <summary>Striscia obliqua piena.</summary>
 public static void Slab(float x,float y,float w,float h,Color c,float k=-.2f){var old=Lean(y+h/2,k);Panel(x,y,w,h,c,0);GUI.matrix=old;}
 /// <summary>Solo il contorno, inclinato: evidenzia senza riempire.</summary>
 public static void Rim(float x,float y,float w,float h,Color c,float line=2,float k=-.2f){var old=Lean(y+h/2,k);Panel(x,y,w,line,c,0);Panel(x,y+h-line,w,line,c,0);Panel(x,y,line,h,c,0);Panel(x+w-line,y,line,h,c,0);GUI.matrix=old;}
 /// <summary>Superficie principale: vetro scuro, la città resta visibile dietro.</summary>
 public static void Sheet(float x,float y,float w,float h,float radius=22){
  Veil(x-w*.22f,y-h*.22f,w*1.44f,h*1.44f,.5f);Panel(x,y,w,h,new Color(.04f,.03f,.045f,.78f),2);Panel(x,y,w,2,A(Ivory,.16f),0);Slab(x+14,y-3,Mathf.Min(120,w*.3f),6,Gold);Slab(x+Mathf.Min(120,w*.3f)+20,y-3,16,6,Blood);
 }
 public static void Text(float x,float y,string value,int size,Color color,bool strong=false,TextAnchor anchor=TextAnchor.MiddleLeft,float width=420,bool shade=true){
  bool poster=strong&&size>=24;if(poster)value=value.ToUpperInvariant();float drop=poster&&size>=34?size*.055f:1.5f;type.wordWrap=false;type.fontSize=Fit(size,strong);type.font=Pick(size,strong);type.alignment=anchor;var rect=new Rect(x+(poster&&size>=34?drop*.8f:0),y+drop,width,size+10);
  if(shade){type.normal.textColor=new Color(.02f,.01f,.02f,(poster?.85f:.55f)*color.a);GUI.Label(rect,value,type);}
  // in spazio lineare il colore del testo viene decodificato due volte: gamma lo riporta al valore scelto
  rect.x=x;rect.y=y;type.normal.textColor=color.gamma;GUI.Label(rect,value,type);
 }
 /// <summary>Paragrafo a capo automatico. Restituisce l'altezza occupata.</summary>
 public static float Block(float x,float y,string value,int size,Color color,float width,bool strong=false){
  type.wordWrap=true;type.fontSize=Fit(size,strong);type.font=Pick(size,strong);type.alignment=TextAnchor.UpperLeft;type.normal.textColor=color.gamma;
  float h=type.CalcHeight(new GUIContent(value),width);GUI.Label(new Rect(x,y,width,h+4),value,type);type.wordWrap=false;return h;
 }
 public static float Measure(string value,int size,bool strong=false){if(strong&&size>=24)value=value.ToUpperInvariant();type.wordWrap=false;type.fontSize=Fit(size,strong);type.font=Pick(size,strong);return type.CalcSize(new GUIContent(value)).x;}
 public static void Over(float x,float y,string label,Color? c=null)=>Text(x,y,label.ToUpperInvariant(),12,c??Soft,true,TextAnchor.MiddleLeft,400,false);
 public static void Cap(float x,float y,string key,float size=26){
  float k=Mathf.Max(size,14+key.Length*9);Panel(x+2,y+3,k,size,new Color(0,0,0,.6f),2);Panel(x,y,k,size,Ivory,2);Text(x,y+(size-24)/2,key,14,Night,true,TextAnchor.MiddleCenter,k,false);
 }
 public static void Key(float x,float y,string key,string text){
  if(key=="SX"||key=="DX"){
   Panel(x,y-2,23,32,Ivory,11);Panel(x+2,y,19,28,Ink,10);Panel(x+(key=="SX"?2:12),y,9,13,Ivory,4);Text(x+34,y-2,text,17,Ivory,true);return;
  }
  Cap(x,y,key);Text(x+Mathf.Max(26,14+key.Length*9)+11,y-1,text,17,Ivory,true);
 }
 static bool Click(float x,float y,float w,float h)=>GUI.Button(new Rect(x,y,w,h),GUIContent.none,GUIStyle.none);
 /// <summary>Azione principale: oro pieno, senza rilievi.</summary>
 public static bool Primary(float x,float y,float w,float h,string label,bool enabled=true,int size=19){
  bool over=enabled&&Hover(x,y,w,h);if(enabled){Slab(x+5,y+5,w,h,new Color(0,0,0,.55f),-.12f);if(over)Rim(x-4,y-4,w+8,h+8,Ivory,2,-.12f);}Slab(x,y,w,h,!enabled?new Color(1,1,1,.06f):over?(Color)new Color32(255,214,112,255):Gold,-.12f);
  Text(x,y+(h-size-10)/2,label,size,enabled?new Color32(40,28,10,255):A(Ivory,.35f),true,TextAnchor.MiddleCenter,w,false);return enabled&&Click(x,y,w,h);
 }
 /// <summary>Azione secondaria: trasparente, il tono colora solo scritta e filo.</summary>
 public static bool Button(float x,float y,float w,float h,string label,bool enabled=true,Color? tone=null,int size=16){
  bool over=enabled&&Hover(x,y,w,h);var c=tone??Ivory;Slab(x,y,w,h,!enabled?new Color(1,1,1,.035f):over?A(c,.92f):new Color(1,1,1,.085f),-.12f);if(enabled)Slab(x-h*.06f,y+h-2,w,2,A(c,over?1:.7f),0);if(over)c=Night;
  Text(x,y+(h-size-10)/2,label,size,!enabled?A(Ivory,.34f):c,true,TextAnchor.MiddleCenter,w,false);return enabled&&Click(x,y,w,h);
 }
 public static bool Chip(float x,float y,float w,float h,string label,bool on){
  bool over=Hover(x,y,w,h);Slab(x,y,w,h,on?Gold:over?A(Ivory,.2f):new Color(1,1,1,.06f),-.12f);Text(x,y+(h-24)/2,label,14,on?Night:Ivory,true,TextAnchor.MiddleCenter,w,false);return !on&&Click(x,y,w,h);
 }
 /// <summary>Voce di menu: solo testo, con un rombo d'oro su quella scelta.</summary>
 public static bool Entry(float x,float y,float w,string label,bool on,int size=34){
  bool over=Hover(x-30,y,w+30,size+22);float k=on||over?1:0;if(k>0){Slab(x-34,y+4,Measure(label,size,true)+74,size+8,new Color(.04f,.03f,.045f,.6f));Rim(x-34,y+4,Measure(label,size,true)+74,size+8,Gold);Slab(x-52,y+4,10,size+8,Gold);}Text(x+k*8,y,label,size,on||over?Ivory:A(Ivory,.86f),true,TextAnchor.MiddleLeft,w);return Click(x-30,y,w+30,size+22);
 }
 public static bool Swatch(float x,float y,float d,Color c,bool on){
  bool over=Hover(x,y,d,d);if(on)Frame(x-5,y-5,d+10,d+10,Gold,(d+10)/2,3);else if(over)Frame(x-4,y-4,d+8,d+8,Soft,(d+8)/2,1.5f);Panel(x,y,d,d,c,d/2);Panel(x+d*.2f,y+d*.12f,d*.45f,d*.22f,new Color(1,1,1,.16f),d*.1f);return !on&&Click(x,y,d,d);
 }
 public static bool Tap(float x,float y,float w,float h)=>Click(x,y,w,h);
 public static void Bar(float x,float y,float w,float h,float value,Color c){Slab(x,y,w,h,A(Ivory,.16f),-.5f);if(value>.001f)Slab(x,y,Mathf.Max(h,w*Mathf.Clamp01(value)),h,c,-.5f);}
 public static void Diamond(float x,float y,float r,Color c){var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,45),Vector3.one);Panel(-r,-r,r*2,r*2,c,1);GUI.matrix=old;}
 public static Texture2D Icon(string name){if(!icons.TryGetValue(name,out var t)){t=Resources.Load<Texture2D>("City/Icons/"+name);icons[name]=t;}return t;}
 public static void Picture(float x,float y,float w,float h,string name,float alpha=1){var t=Icon(name);if(!t)return;var old=GUI.color;GUI.color=new Color(1,1,1,alpha);GUI.DrawTexture(new Rect(x,y,w,h),t,ScaleMode.ScaleToFit,true);GUI.color=old;}
 static void Tinted(Rect r,Texture2D t,Color c){var old=GUI.color;GUI.color=c;GUI.DrawTexture(r,t);GUI.color=old;}
 static Texture2D Make(int w,int h,System.Func<float,float,float> alpha){
  var t=new Texture2D(w,h,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};var p=new Color32[w*h];
  for(int j=0;j<h;j++)for(int i=0;i<w;i++)p[j*w+i]=new Color32(255,255,255,(byte)(Mathf.Clamp01(alpha((i+.5f)/w,(j+.5f)/h))*255));t.SetPixels32(p);t.Apply();return t;
 }
 /// <summary>Velo che sfuma dall'angolo: rende leggibile il testo senza riquadri.</summary>
 public static void Veil(float x,float y,float w,float h,float strength=.62f){if(!glow)glow=Make(64,64,(u,v)=>{float d=1-Mathf.Sqrt((u-.5f)*(u-.5f)+(v-.5f)*(v-.5f))*2;return d<=0?0:d*d*(3-2*d);});Tinted(new Rect(x,y,w,h),glow,new Color(.02f,.025f,.05f,strength));}
 public static void SideShade(float x,float y,float w,float h,float strength,bool right){if(!side)side=Make(128,1,(u,v)=>Mathf.SmoothStep(0,1,u));if(right)Tinted(new Rect(x,y,w,h),side,new Color(.03f,.035f,.06f,strength));else{var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x+w,y,0),Quaternion.identity,new Vector3(-1,1,1));Tinted(new Rect(0,0,w,h),side,new Color(.03f,.035f,.06f,strength));GUI.matrix=old;}}
 public static void FootShade(float h,float strength){if(!fade)fade=Make(1,128,(u,v)=>Mathf.SmoothStep(0,1,1-v));Tinted(new Rect(0,H-h,W,h),fade,new Color(.03f,.035f,.06f,strength));}
 /// <summary>Anello con progresso, disegnato a tacche.</summary>
 public static void Ring(float cx,float cy,float r,float value,Color c,int steps=48,float thick=4){
  var old=GUI.matrix;for(int i=0;i<steps;i++){GUI.matrix=old*Matrix4x4.TRS(new Vector3(cx,cy,0),Quaternion.Euler(0,0,(i+.5f)*360f/steps),Vector3.one);Panel(-r*Mathf.PI/steps*.72f,-r,r*Mathf.PI/steps*1.44f,thick,i<value*steps?c:A(Ivory,.14f),thick/2);}GUI.matrix=old;
 }
 // semi generati da funzioni implicite, senza dipendere dai glifi del font
 static float Suit(int s,float x,float y){
  float Disc(float a,float b,float r)=>r-Mathf.Sqrt((x-a)*(x-a)+(y-b)*(y-b));
  float stem=y<-.25f?.05f+(-.25f-y)*.32f-Mathf.Abs(x):-1;if(y<-.88f)stem=-1;
  switch(s){
   case 0:return Mathf.Max(Mathf.Max(Disc(-.4f,.36f,.45f),Disc(.4f,.36f,.45f)),y<.3f&&y>-.85f?(.85f+y)*.72f-Mathf.Abs(x):-1);
   case 1:return .9f-Mathf.Abs(y)-Mathf.Abs(x)*1.35f;
   case 2:return Mathf.Max(Mathf.Max(Disc(0,.45f,.38f),Mathf.Max(Disc(-.42f,-.12f,.38f),Disc(.42f,-.12f,.38f))),stem);
   default:return Mathf.Max(Mathf.Max(Disc(-.38f,-.18f,.4f),Disc(.38f,-.18f,.4f)),Mathf.Max(y>-.15f&&y<.92f?(.92f-y)*.72f-Mathf.Abs(x):-1,stem));
  }
 }
 static readonly Color RedInk=new Color32(206,48,46,255),BlackInk=new Color32(30,32,38,255);
 public static void SuitAt(float x,float y,float size,int suit,Color? tone=null){
  if(suits==null){suits=new Texture2D[4];for(int k=0;k<4;k++){int q=k;suits[k]=Make(64,64,(u,v)=>Suit(q,u*2-1,v*2-1)*22+.5f);}}
  Tinted(new Rect(x,y,size,size),suits[suit],tone??(suit<2?RedInk:BlackInk));
 }
 public static void Card(float x,float y,int card,bool hidden=false,float s=1){
  Panel(x+3*s,y+4*s,84*s,120*s,new Color(0,0,0,.35f),9*s);Panel(x,y,84*s,120*s,hidden?new Color32(142,36,48,255):new Color32(250,247,238,255),9*s);
  if(hidden){Frame(x+7*s,y+7*s,70*s,106*s,Gold,6*s,2);SuitAt(x+27*s,y+45*s,30*s,3,Gold);return;}
  int r=card%13+1;string label=r==1?"A":r==11?"J":r==12?"Q":r==13?"K":r.ToString();var c=card/13<2?RedInk:BlackInk;
  Text(x+7*s,y+1*s,label,(int)(25*s),c,true,TextAnchor.MiddleLeft,40*s,false);SuitAt(x+8*s,y+35*s,17*s,card/13);SuitAt(x+27*s,y+56*s,44*s,card/13);
 }
 public static void Wheel(float x,float y,float size,float angle,float ball){
  if(!wheel){
   const int n=360;wheel=new Texture2D(n,n,TextureFormat.RGBA32,false);var p=new Color32[n*n];
   for(int j=0;j<n;j++)for(int i=0;i<n;i++){
    float a=i-n/2f+.5f,b=j-n/2f+.5f,r=Mathf.Sqrt(a*a+b*b)/(n/2f);
    float turn=Mathf.Repeat(Mathf.Atan2(a,b)/(2*Mathf.PI)*37+.5f,37);int k=Mathf.Min(36,(int)turn);float edge=Mathf.Min(turn-k,1-turn+k);
    p[j*n+i]=r>1?new Color32(0,0,0,0):r>.92f?new Color32(98,56,32,255):r>.9f?new Color32(226,178,84,255):r>.56f?(edge<.035f?new Color32(226,178,84,255):k==0?new Color32(36,122,76,255):Games.Red(Games.Wheel[k])?new Color32(176,38,38,255):new Color32(26,26,30,255)):r>.54f?new Color32(226,178,84,255):r>.14f?new Color32((byte)(112-r*60),(byte)(66-r*34),(byte)(40-r*20),255):new Color32(236,190,96,255);
   }
   wheel.SetPixels32(p);wheel.Apply();
  }
  var old=GUI.matrix;var pivot=new Vector3(x+size/2,y+size/2,0);
  GUI.matrix=old*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,angle),Vector3.one)*Matrix4x4.Translate(-pivot);GUI.DrawTexture(new Rect(x,y,size,size),wheel);
  for(int k=0;k<37;k++){
   GUI.matrix=old*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,angle+k*360f/37),Vector3.one);Text(-14,-size*.445f,Games.Wheel[k].ToString(),(int)(size*.036f),Color.white,true,TextAnchor.MiddleCenter,28,false);
  }
  GUI.matrix=old*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,ball),Vector3.one);Panel(-6,-size*.32f,12,12,Color.white,6);GUI.matrix=old;
 }
 public static string Money(int v)=>"$"+v.ToString("N0",System.Globalization.CultureInfo.InvariantCulture).Replace(',','.');
}
}
