using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Elementi grafici comuni: superfici, titoli da locandina neri e corsivi, tagli obliqui, tasti, pulsanti, icone, carte e ruota.</summary>
public static class Ui {
 // Tavolozza da locandina anni Settanta: inchiostro caldo, panna, ocra, arancio, vino. Verde solo per il denaro, corallo solo per il pericolo.
 public static readonly Color Ivory=new Color32(246,235,211,255),Soft=new Color32(224,210,184,222),Mint=new Color32(126,214,140,255),Amber=new Color32(242,164,62,255),Loss=new Color32(240,104,82,255),
  Ink=new Color32(30,20,23,240),Deep=new Color32(38,27,30,252),Lift=new Color32(246,235,211,20),Line=new Color32(246,235,211,44),Gold=new Color32(236,176,58,255),Orange=new Color32(214,104,42,255),Blood=new Color32(150,40,38,255),Teal=new Color32(47,122,116,255),Night=new Color32(27,18,21,255);
 static Font regular,bold,title;static GUIStyle type;static Texture2D[] suits;static Texture2D wheel,fade,side,disc,glow,wash,bow;static readonly Texture2D[] lids=new Texture2D[21];static readonly Dictionary<int,Texture2D> plates=new Dictionary<int,Texture2D>();
 static readonly Dictionary<string,Texture2D> icons=new Dictionary<string,Texture2D>();
 public static float W,H,Scale=1;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){regular=bold=title=null;type=null;suits=null;wheel=fade=side=disc=glow=wash=bow=null;plates.Clear();icons.Clear();}
 /// <summary>Caratteri da locandina, strisce e archi: solo nel menu e nella storia. In gioco si resta sobri.</summary>
 public static bool Loud;
 /// <summary>Grandezza dell'interfaccia scelta nelle impostazioni.</summary>
 public static readonly float[] Sizes={.9f,1,1.12f,1.25f};public static int Size{get=>Mathf.Clamp(PlayerPrefs.GetInt("testo",1),0,3);set=>PlayerPrefs.SetInt("testo",value);}
 public static float Begin(bool plain=false){Loud=plain;Sharp=plain?11:Square;
  if(type==null){regular=Resources.Load<Font>("Voce");bold=Resources.Load<Font>("VoceForte");title=Resources.Load<Font>("Locandina");type=new GUIStyle(GUI.skin.label){padding=new RectOffset(),wordWrap=false,clipping=TextClipping.Overflow};}
  Scale=Mathf.Min(Screen.height/900f,Screen.width/1360f)*(plain?1:Sizes[Size]);GUI.matrix=Matrix4x4.Scale(Vector3.one*Scale);W=Screen.width/Scale;H=Screen.height/Scale;return Scale;
 }
 /// <summary>Da 24 punti in su i testi forti usano il carattere da titolo.</summary>
 static Font Pick(int size,bool strong)=>!strong?regular:size>=24&&Loud?title:bold;
 /// <summary>I caratteri nuovi sono più stretti: si alzano un poco per la stessa leggibilità.</summary>
 static int Fit(int size,bool strong)=>Mathf.RoundToInt(size*(strong&&size>=24&&Loud?1.2f:1.08f));
 public static Color A(Color c,float a)=>new Color(c.r,c.g,c.b,c.a*a);
 public static bool Hover(float x,float y,float w,float h)=>new Rect(x,y,w,h).Contains(Pad.Active?Pad.Point:Event.current.mousePosition);
 public static void Panel(float x,float y,float width,float height,Color color,float radius=8){
  if(width<=0||height<=0)return;float round=Mathf.Min(width,height)/2;GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,0,radius>=round-1?round:Mathf.Min(radius,Sharp));
 }
 public static void Frame(float x,float y,float width,float height,Color color,float radius=12,float line=1.5f)=>
  GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,line,radius>=Mathf.Min(width,height)/2-1?radius:Mathf.Min(radius,Sharp));
 /// <summary>Angoli quasi vivi: tondi solo i cerchi.</summary>
 public const float Square=16;public static float Sharp=Square;
 /// <summary>Inclina ciò che si disegna attorno a una quota, come il corsivo dei titoli.</summary>
 public static Matrix4x4 Lean(float middle,float k=-.2f){var old=GUI.matrix;var m=Matrix4x4.identity;m.m01=k;m.m03=-k*middle;GUI.matrix=old*m;return old;}
 /// <summary>Striscia obliqua piena.</summary>
 public static void Slab(float x,float y,float w,float h,Color c,float k=-.2f){var old=Lean(y+h/2,k);Panel(x,y,w,h,c,0);GUI.matrix=old;}
 /// <summary>Solo il contorno, inclinato: evidenzia senza riempire.</summary>
 public static void Rim(float x,float y,float w,float h,Color c,float line=2,float k=-.2f){var old=Lean(y+h/2,k);Panel(x,y,w,line,c,0);Panel(x,y+h-line,w,line,c,0);Panel(x,y,line,h,c,0);Panel(x+w-line,y,line,h,c,0);GUI.matrix=old;}
 /// <summary>Sagoma da biglietto del cinema: angoli morsi verso l'interno. line: solo il filetto interno.</summary>
 static Texture2D Plate(float w,float h,bool line,float bite=17){
  int a=Mathf.Clamp(Mathf.RoundToInt(w/2),8,520),b=Mathf.Clamp(Mathf.RoundToInt(h/2),8,520),key=(a*1031+b)*2+(line?1:0)+(int)bite*4000037;if(plates.TryGetValue(key,out var t)&&t)return t;if(plates.Count>60){foreach(var o in plates.Values)Object.Destroy(o);plates.Clear();System.Array.Clear(lids,0,21);}
  t=Make(a,b,(u,v)=>{float x=Mathf.Min(u,1-u)*w,y=Mathf.Min(v,1-v)*h,d=Mathf.Min(Mathf.Min(x,y),Mathf.Sqrt(x*x+y*y)-bite);return line?1.25f-Mathf.Abs(d-8.5f):d*.6f+.2f;});plates[key]=t;return t;
 }
 static float Hash(int x,int y){uint n=(uint)(x*374761393+y*668265263);n=(n^(n>>13))*1274126177;return ((n^(n>>16))&0xffff)/65535f;}
 static float Blot(float x,float y){int i=Mathf.FloorToInt(x),j=Mathf.FloorToInt(y);float u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return Mathf.Lerp(Mathf.Lerp(Hash(i,j),Hash(i+1,j),u),Mathf.Lerp(Hash(i,j+1),Hash(i+1,j+1),u),v);}
 /// <summary>Macchie di colore e grana, come una stampa vecchia.</summary>
 public static void Wash(float x,float y,float w,float h,float strength=.09f){if(!wash)wash=Make(160,160,(u,v)=>{float a=Blot(u*5,v*5)*.6f+Blot(u*13+7,v*13)*.4f;return Mathf.Clamp01((a-.42f)*1.7f)*.8f+Hash((int)(u*160),(int)(v*160))*.2f;});Tinted(new Rect(x,y,w,h),wash,new Color(1,.88f,.7f,strength));}
 /// <summary>La firma: tre strisce ocra, arancio e vino.</summary>
 public static void Stripes(float x,float y,float w,float t=5,float a=1){Panel(x,y,w,t,A(Gold,a),t/2);Panel(x,y+t*1.55f,w*.86f,t,A(Orange,a),t/2);Panel(x,y+t*3.1f,w*.7f,t,A(Blood,a),t/2);}
 /// <summary>Le stesse strisce che girano ad arco in un angolo.</summary>
 public static void Bow(float x,float y,float size,float alpha=1,float turn=0){
  if(!bow){const int n=256;bow=new Texture2D(n,n,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};var px=new Color32[n*n];Color[] tone={Blood,Orange,Gold};
   for(int j=0;j<n;j++)for(int i=0;i<n;i++){float d=Mathf.Sqrt(i*i+j*j)/n;float best=0;int k=0;for(int q=0;q<3;q++){float e=.052f-Mathf.Abs(d-(.6f+q*.155f));if(e>best-.0001f&&e>0){best=e;k=q;}}Color c=tone[k];c.a=Mathf.Clamp01(best*n*.7f);px[j*n+i]=c;}
   bow.SetPixels32(px);bow.Apply();}
  var old=GUI.matrix;var col=GUI.color;GUI.color=new Color(1,1,1,alpha*col.a);GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,turn),Vector3.one);GUI.DrawTexture(new Rect(0,-size,size,size),bow);GUI.matrix=old;GUI.color=col;
 }
 /// <summary>Superficie principale: carta scura a biglietto, filetto panna e strisce in testa.</summary>
 public static void Sheet(float x,float y,float w,float h,float radius=22){
  if(!Loud){Panel(x-1,y+7,w+2,h+2,new Color(0,0,0,.28f),16);Panel(x,y,w,h,new Color(.106f,.082f,.09f,.965f),16);Frame(x,y,w,h,A(Ivory,.1f),16,1);return;}
  Veil(x-w*.2f,y-h*.18f,w*1.4f,h*1.4f,.5f);var p=Plate(w,h,false);Tinted(new Rect(x+7,y+9,w,h),p,new Color(.04f,.02f,.03f,.55f));Tinted(new Rect(x,y,w,h),p,new Color(.125f,.083f,.094f,.955f));Wash(x+12,y+12,w-24,h-24,.075f);Tinted(new Rect(x,y,w,h),Plate(w,h,true),A(Ivory,.42f));
  float k=Mathf.Min(150,w*.3f);Stripes(x+w-k-34,y-7,k,5);
 }
 /// <summary>Etichetta: riempimento, bordo d'inchiostro spesso e ombra piena sotto, come un adesivo.</summary>
 public static void Label(float x,float y,float w,float h,Color fill,float lift=4,float radius=12,float edge=2.5f){float a=fill.a;Panel(x-edge,y-edge+lift,w+edge*2,h+edge*2,A(Night,a),radius+edge);Panel(x-edge,y-edge,w+edge*2,h+edge*2,A(Night,a),radius+edge);Panel(x,y,w,h,fill,radius);Panel(x+radius*.6f,y+2.5f,w-radius*1.2f,2.5f,new Color(1,1,1,.22f*a),1.2f);}
 /// <summary>L'occhio della città: più ti notano, più si apre.</summary>
 public static void Eye(float x,float y,float d,float open,float gaze,Color lid,Color iris){
  float h=d*.82f;Panel(x-3,y-3,d+6,h+6,Night,h/2+3);Panel(x,y,d,h,Ivory,h/2);float p=h*Mathf.Lerp(.5f,.4f,open);Panel(x+d/2-p/2+gaze*d*.2f,y+h/2-p/2+h*.04f,p,p,iris,p/2);Panel(x+d/2-p*.24f+gaze*d*.2f,y+h/2-p*.24f+h*.04f,p*.48f,p*.48f,Night,p*.24f);Panel(x+d/2+p*.06f+gaze*d*.2f,y+h/2-p*.26f,p*.2f,p*.2f,Color.white,p*.1f);
  int step=Mathf.RoundToInt(Mathf.Clamp01(open)*20);float cut=Mathf.Lerp(.78f,.05f,step/20f);if(lids[step]==null)lids[step]=Make(112,92,(u,v)=>{float a=Mathf.Max(0,Mathf.Abs(u-.5f)*112-10),b=(v-.5f)*92,r=46-Mathf.Sqrt(a*a+b*b);float bend=cut+.05f*Mathf.Sin(u*Mathf.PI)-.02f;return Mathf.Min(r,(v-(1-bend))*92);});
  Tinted(new Rect(x-.5f,y-.5f,d+1,h+1),lids[step],lid);if(open>.03f){float e=h*cut,half=Mathf.Sqrt(Mathf.Max(0,e*(h-e)))+(d-h)/2;Panel(x+d/2-half,y+e+h*.01f,half*2,2.6f,Night,1.3f);}
 }
 /// <summary>Bordo destro del foglio su cui si scrive: le righe tradotte non lo superano.</summary>
 public static float Limit=9999;static readonly System.Collections.Generic.Dictionary<(string,int,int),int> squeezed=new System.Collections.Generic.Dictionary<(string,int,int),int>();
 /// <summary>Una traduzione più lunga dell'originale si stringe quanto basta, mai sotto i due terzi.</summary>
 static int Squeeze(string value,float room){
  int z=type.fontSize;var key=(value,z,(int)room*2+(type.font==Pick(13,true)?1:0));if(squeezed.TryGetValue(key,out int got))return got;if(squeezed.Count>2000)squeezed.Clear();
  float w=type.CalcSize(new GUIContent(value)).x;got=w<=room?z:Mathf.Max(Mathf.CeilToInt(z*.66f),Mathf.FloorToInt(z*room/w));squeezed[key]=got;return got;
 }
 public static void Text(float x,float y,string value,int size,Color color,bool strong=false,TextAnchor anchor=TextAnchor.MiddleLeft,float width=420,bool shade=true){
  value=Lingua.T(value);bool poster=strong&&size>=24&&Loud;if(poster)value=value.ToUpperInvariant();float drop=poster?Mathf.Max(2,size*.06f):1.5f;type.wordWrap=false;type.fontSize=Fit(size,strong);type.font=Pick(size,strong);type.alignment=anchor;
  if(Lingua.Id!="it"){bool left=anchor==TextAnchor.MiddleLeft;float room=left?Mathf.Min(width==420?9999:width,Limit-x):width-6;if(room>20&&room<2000)type.fontSize=Squeeze(value,room);}
  var rect=new Rect(x+(poster?drop*.7f:0),y+drop,width,size+10);
  if(shade){type.normal.textColor=new Color(.07f,.035f,.045f,(poster?.95f:.82f)*color.a);GUI.Label(rect,value,type);}
  // in spazio lineare il colore del testo viene decodificato due volte: gamma lo riporta al valore scelto
  rect.x=x;rect.y=y;type.normal.textColor=color.gamma;GUI.Label(rect,value,type);
 }
 /// <summary>Paragrafo a capo automatico. Restituisce l'altezza occupata.</summary>
 public static float Block(float x,float y,string value,int size,Color color,float width,bool strong=false,bool center=false){
  value=Lingua.T(value);type.wordWrap=true;type.fontSize=Fit(size,strong);type.font=Pick(size,strong);type.alignment=center?TextAnchor.UpperCenter:TextAnchor.UpperLeft;type.normal.textColor=color.gamma;
  float h=type.CalcHeight(new GUIContent(value),width);GUI.Label(new Rect(x,y,width,h+4),value,type);type.wordWrap=false;return h;
 }
 /// <summary>Testo già tradotto che si scrive una lettera alla volta.</summary>
 public static void Typed(float x,float y,string ready,int size,Color color,float width){type.wordWrap=true;type.fontSize=Fit(size,false);type.font=Pick(size,false);type.alignment=TextAnchor.UpperLeft;type.normal.textColor=color.gamma;float h=type.CalcHeight(new GUIContent(ready),width);GUI.Label(new Rect(x,y,width,h+4),ready,type);type.wordWrap=false;}
 public static float Measure(string value,int size,bool strong=false){value=Lingua.T(value);if(strong&&size>=24&&Loud)value=value.ToUpperInvariant();type.wordWrap=false;type.fontSize=Fit(size,strong);type.font=Pick(size,strong);return type.CalcSize(new GUIContent(value)).x;}
 public static void Over(float x,float y,string label,Color? c=null)=>Text(x,y,Lingua.T(label).ToUpperInvariant(),12,c??Soft,true,TextAnchor.MiddleLeft,400,false);
 /// <summary>Titolo con contorno d'inchiostro: si legge sopra qualunque cosa.</summary>
 public static void Stamp(float x,float y,string value,int size,Color color,TextAnchor anchor=TextAnchor.MiddleLeft,float width=420){
  if(!Loud){Text(x,y,value,size,color,true,anchor,width);return;}
  float d=Mathf.Max(1.6f,size*.045f);var ink=A(Night,color.a*color.a);for(int i=0;i<8;i++){float a=i*Mathf.PI/4;Text(x+Mathf.Cos(a)*d,y+Mathf.Sin(a)*d,value,size,ink,true,anchor,width,false);}Text(x+d*.6f,y+d*2.1f,value,size,ink,true,anchor,width,false);Text(x,y,value,size,color,true,anchor,width,false);
 }
 /// <summary>Tasto della tastiera: cicciotto, con lo spessore sotto.</summary>
 public static void Cap(float x,float y,string key,float size=26){
  key=Tasti.Name(key);
  float k=Mathf.Max(size,16+key.Length*9);Panel(x-2,y-2,k+4,size+7,Night,8);Panel(x,y,k,size+3,new Color32(196,176,138,255),6);Panel(x,y,k,size-1,Ivory,6);Text(x,y+(size-26)/2,key,14,Night,true,TextAnchor.MiddleCenter,k,false);
 }
 public static void Key(float x,float y,string key,string text){
  if((key=="SX"||key=="DX")&&!Pad.Active){
   Panel(x-2,y-4,27,37,Night,13);Panel(x,y-2,23,32,Ivory,11.5f);Panel(x+(key=="SX"?2:12),y,9,13,Orange,4);Panel(x+11,y,1.5f,13,Night,0);Text(x+34,y-2,text,17,Ivory,true);return;
  }
  Cap(x,y,key);key=Tasti.Name(key);Text(x+Mathf.Max(26,14+key.Length*9)+11,y-1,text,17,Ivory,true);
 }
 static bool Click(float x,float y,float w,float h)=>GUI.Button(new Rect(x,y,w,h),GUIContent.none,GUIStyle.none)||Pad.Active&&Pad.Take(new Rect(x,y,w,h));
 static readonly Dictionary<int,float> warm=new Dictionary<int,float>();
 /// <summary>Quanto il cursore è "sopra" un tasto, ammorbidito nel tempo: i tasti si alzano, non scattano.</summary>
 public static System.Action tick;
 static float Heat(float x,float y,bool over){int k=((int)x*7919)^((int)y*104729);warm.TryGetValue(k,out float v);if(over&&v<=0&&Event.current.type==EventType.Repaint)tick?.Invoke();if(Event.current.type==EventType.Repaint){v=Mathf.MoveTowards(v,over?1:0,Time.unscaledDeltaTime*9);if(warm.Count>400)warm.Clear();warm[k]=v;}return v*v*(3-2*v);}
 /// <summary>Azione principale: adesivo ocra che si alza sotto il cursore.</summary>
 public static bool Primary(float x,float y,float w,float h,string label,bool enabled=true,int size=19){
  bool over=enabled&&Hover(x,y,w,h);float k=enabled?Heat(x,y,over):0,u=y-3*k;if(enabled){Label(x,u,w,h,Color.Lerp(Gold,new Color32(255,208,104,255),k),5+3*k,Mathf.Min(16,h*.32f),3);if(Loud&&size>=19&&h>=46)Bow(x+4,u+h-4,h*.62f,.5f);}else Panel(x,y,w,h,new Color(1,.93f,.8f,.07f),14);
  int z=size>=19&&Loud?Mathf.Max(24,size+4):size;Text(x,u+(h-z-10)/2,label,z,enabled?(Color)new Color32(44,24,18,255):A(Ivory,.35f),true,TextAnchor.MiddleCenter,w,false);return enabled&&Click(x,y-3,w,h+6);
 }
 /// <summary>Azione secondaria: bordo sottile; sotto il cursore si riempie del suo colore.</summary>
 public static bool Button(float x,float y,float w,float h,string label,bool enabled=true,Color? tone=null,int size=16){
  bool over=enabled&&Hover(x,y,w,h);float k=enabled?Heat(x,y,over):0,rad=Mathf.Min(11,h*.32f),u=y-2*k;var c=tone??Ivory;if(enabled){Panel(x-1,u+3+2*k,w+2,h,A(Night,.75f),rad);Panel(x,u,w,h,Color.Lerp(new Color(.2f,.14f,.15f,.96f),c,k),rad);Frame(x,u,w,h,A(c,.75f),rad,2);}else Panel(x,y,w,h,new Color(1,.93f,.8f,.05f),rad);
  Text(x,u+(h-size-10)/2,label,size,!enabled?A(Ivory,.34f):Color.Lerp(c,Night,k),true,TextAnchor.MiddleCenter,w,false);return enabled&&Click(x,y,w,h);
 }
 /// <summary>Nome accorciato con i puntini.</summary>
 public static string Limit1(string s,int n)=>s.Length<=n?s:s.Substring(0,n-1)+"…";
 public static bool Chip(float x,float y,float w,float h,string label,bool on){
  bool over=Hover(x,y,w,h);float k=on?0:Heat(x,y,over),rad=Mathf.Min(10,h*.3f);if(on)Label(x,y,w,h,Gold,3,rad,2);else{Panel(x,y,w,h,new Color(1,.93f,.8f,.07f+.15f*k),rad);if(k>0)Frame(x,y,w,h,A(Gold,k),rad,2);}Text(x,y+(h-24)/2,label,14,on?Night:Ivory,true,TextAnchor.MiddleCenter,w,false);return !on&&Click(x,y,w,h);
 }
 /// <summary>Voce di menu: solo testo, con un rombo d'oro su quella scelta.</summary>
 public static bool Entry(float x,float y,float w,string label,bool on,int size=34){
  bool over=Hover(x-30,y,w+30,size+22);float k=Mathf.Max(on?1:0,Heat(x,y,over));if(k>0){float m=Measure(label,size,true)+64;Label(x-24,y+3,m*k,size+12,A(Gold,k),4,14,2.5f);}Text(x+k*8,y,label,size,Color.Lerp(Ivory,new Color32(44,24,18,255),k),true,TextAnchor.MiddleLeft,w,k<.5f);return Click(x-30,y,w+30,size+22);
 }
 public static bool Swatch(float x,float y,float d,Color c,bool on){
  bool over=Hover(x,y,d,d);if(on)Frame(x-5,y-5,d+10,d+10,Gold,(d+10)/2,3);else if(over)Frame(x-4,y-4,d+8,d+8,Soft,(d+8)/2,1.5f);Panel(x-1.5f,y,d+3,d+3,A(Night,.8f),(d+3)/2);Panel(x,y,d,d,c,d/2);Panel(x+d*.22f,y+d*.12f,d*.4f,d*.18f,new Color(1,1,1,.2f),d*.09f);return !on&&Click(x,y,d,d);
 }
 public static bool Tap(float x,float y,float w,float h)=>Click(x,y,w,h);
 public static void Bar(float x,float y,float w,float h,float value,Color c){if(h>=5)Panel(x-2,y-2,w+4,h+4,A(Night,.7f),h/2+2);Panel(x,y,w,h,A(Ivory,.2f),h/2);if(value>.001f){Panel(x,y,Mathf.Max(h,w*Mathf.Clamp01(value)),h,c,h/2);if(h>=6)Panel(x+h*.4f,y+h*.18f,Mathf.Max(1,w*Mathf.Clamp01(value)-h*.8f),h*.24f,new Color(1,1,1,.3f*c.a),h*.12f);}}
 public static void Diamond(float x,float y,float r,Color c){var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,45),Vector3.one);Panel(-r,-r,r*2,r*2,c,1);GUI.matrix=old;}
 public static Texture2D Icon(string name){if(!icons.TryGetValue(name,out var t)){t=Resources.Load<Texture2D>("City/Icons/"+name);icons[name]=t;}return t;}
 public static void Picture(float x,float y,float w,float h,string name,float alpha=1){var t=Icon(name);if(!t)return;var old=GUI.color;GUI.color=new Color(1,1,1,alpha*old.a);GUI.DrawTexture(new Rect(x,y,w,h),t,ScaleMode.ScaleToFit,true);GUI.color=old;}
 /// <summary>Immagine a tutto schermo, ritagliata, con una deriva lentissima.</summary>
 public static bool Cover(string name,float alpha=1,float drift=0){var t=Icon(name);if(!t)return false;var old=GUI.color;GUI.color=new Color(1,1,1,alpha*old.a);float g=drift*(1+Mathf.Sin(Time.unscaledTime*.09f))*.5f;GUI.DrawTexture(new Rect(-W*g*.5f-W*g*.2f*Mathf.Sin(Time.unscaledTime*.07f),-H*g*.5f,W*(1+g),H*(1+g)),t,ScaleMode.ScaleAndCrop,true);GUI.color=old;return true;}
 static void Tinted(Rect r,Texture2D t,Color c){var old=GUI.color;c.a*=old.a;GUI.color=c;GUI.DrawTexture(r,t);GUI.color=old;}
 static Texture2D Make(int w,int h,System.Func<float,float,float> alpha){
  var t=new Texture2D(w,h,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};var p=new Color32[w*h];
  for(int j=0;j<h;j++)for(int i=0;i<w;i++)p[j*w+i]=new Color32(255,255,255,(byte)(Mathf.Clamp01(alpha((i+.5f)/w,(j+.5f)/h))*255));t.SetPixels32(p);t.Apply();return t;
 }
 /// <summary>Velo che sfuma dall'angolo: rende leggibile il testo senza riquadri.</summary>
 static Texture2D tunnel;
 /// <summary>Visione a cannocchiale: tondo al centro, buio intorno.</summary>
 public static void Vignette(){if(!tunnel)tunnel=Make(256,256,(u,v)=>{float d=Mathf.Sqrt((u-.5f)*(u-.5f)+(v-.5f)*(v-.5f))*2;return Mathf.Clamp01((d-.86f)*14);});float d=H*.98f,x=(W-d)/2,y=(H-d)/2;var tone=GUI.color;GUI.color=Color.black;GUI.DrawTexture(new Rect(x,y,d,d),tunnel);GUI.color=tone;Panel(0,0,x+1,H,Color.black,0);Panel(x+d-1,0,x+2,H,Color.black,0);Panel(0,0,W,y+1,Color.black,0);Panel(0,y+d-1,W,y+2,Color.black,0);}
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
 public static string Money(int v)=>"$"+Lingua.Thousands(v);
}
}
