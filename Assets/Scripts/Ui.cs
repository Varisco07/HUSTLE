using UnityEngine;
namespace Hustle {
/// <summary>Elementi grafici comuni: pannelli, testo Lato, tasti, pulsanti, carte e semi.</summary>
public static class Ui {
 public static readonly Color Ivory=new Color32(255,247,226,255),Mint=new Color32(150,224,178,255),Amber=new Color32(255,192,103,255),Loss=new Color32(255,142,119,255),
  Ink=new Color32(17,23,27,226),Deep=new Color32(24,32,36,245),Line=new Color(1,1,1,.09f),Gold=new Color32(236,190,96,255);
 static Font regular,bold;static GUIStyle type;static Texture2D[] suits;static Texture2D wheel;
 public static float W,H,Scale=1;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear(){regular=bold=null;type=null;suits=null;wheel=null;}
 public static float Begin(){
  if(type==null){regular=Resources.Load<Font>("Lato-Regular");bold=Resources.Load<Font>("Lato-Bold");type=new GUIStyle(GUI.skin.label){padding=new RectOffset(),wordWrap=false};}
  Scale=Mathf.Min(Screen.height/900f,Screen.width/1200f);GUI.matrix=Matrix4x4.Scale(Vector3.one*Scale);W=Screen.width/Scale;H=Screen.height/Scale;return Scale;
 }
 public static void Panel(float x,float y,float width,float height,Color color,float radius=8){
  if(width<=0)return;GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,0,Mathf.Min(radius,Mathf.Min(width,height)/2));
 }
 public static void Frame(float x,float y,float width,float height,Color color,float radius=12,float line=1.5f)=>
  GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,line,radius);
 public static void Text(float x,float y,string value,int size,Color color,bool strong=false,TextAnchor anchor=TextAnchor.MiddleLeft,float width=420,bool shade=true){
  type.fontSize=size;type.font=strong?bold:regular;type.alignment=anchor;var rect=new Rect(x,y+1,width,size+10);
  if(shade){type.normal.textColor=new Color(0,0,0,.54f*color.a);GUI.Label(rect,value,type);}
  rect.y-=1;type.normal.textColor=color;GUI.Label(rect,value,type);
 }
 public static float Measure(string value,int size,bool strong=false){type.fontSize=size;type.font=strong?bold:regular;return type.CalcSize(new GUIContent(value)).x;}
 public static void Key(float x,float y,string key,string text){
  float k=Mathf.Max(29,14+key.Length*9);
  if(key=="SX"||key=="DX"){
   Panel(x,y-2,23,32,Ivory,11);Panel(x+2,y,19,28,Ink,10);Panel(x+(key=="SX"?2:12),y,9,13,Ivory,4);Text(x+34,y-2,text,17,Ivory,true);return;
  }
  Panel(x,y,k,27,Ivory,5);Text(x,y,key,15,Color.black,true,TextAnchor.MiddleCenter,k,false);Text(x+k+10,y-2,text,17,Ivory,true);
 }
 public static bool Button(float x,float y,float width,float height,string label,bool enabled=true,Color? tone=null,int size=17){
  var r=new Rect(x,y,width,height);bool over=enabled&&r.Contains(Event.current.mousePosition);var c=tone??Mint;
  Panel(x,y,width,height,!enabled?new Color(1,1,1,.05f):over?c:new Color(c.r,c.g,c.b,.17f),9);
  if(enabled&&!over)Frame(x,y,width,height,new Color(c.r,c.g,c.b,.55f),9);
  Text(x,y+(height-size-10)/2,label,size,!enabled?new Color(1,1,1,.32f):over?new Color(.06f,.09f,.09f):Ivory,true,TextAnchor.MiddleCenter,width,!over);
  return enabled&&GUI.Button(r,GUIContent.none,GUIStyle.none);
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
 static Texture2D SuitTexture(int s){
  if(suits==null){
   suits=new Texture2D[4];const int n=64;
   for(int k=0;k<4;k++){
    var t=new Texture2D(n,n,TextureFormat.RGBA32,true);var p=new Color32[n*n];
    for(int j=0;j<n;j++)for(int i=0;i<n;i++)p[j*n+i]=new Color32(255,255,255,(byte)(Mathf.Clamp01(Suit(k,(i+.5f)/32-1,(j+.5f)/32-1)*22+.5f)*255));
    t.SetPixels32(p);t.Apply();suits[k]=t;
   }
  }
  return suits[s];
 }
 static readonly Color RedInk=new Color32(196,46,44,255),BlackInk=new Color32(30,32,38,255);
 public static void SuitAt(float x,float y,float size,int suit,Color? tone=null){var old=GUI.color;GUI.color=tone??(suit<2?RedInk:BlackInk);GUI.DrawTexture(new Rect(x,y,size,size),SuitTexture(suit));GUI.color=old;}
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
    float turn=Mathf.Repeat(Mathf.Atan2(a,b)/(2*Mathf.PI)*37+.5f,37);int k=(int)turn;float edge=Mathf.Min(turn-k,1-turn+k);
    Color32 c=r>1?new Color32(0,0,0,0):r>.92f?new Color32(98,56,32,255):r>.9f?new Color32(226,178,84,255):r>.56f?(edge<.035f?new Color32(226,178,84,255):k==0?new Color32(36,122,76,255):Games.Red(Games.Wheel[k])?new Color32(176,38,38,255):new Color32(26,26,30,255)):r>.54f?new Color32(226,178,84,255):r>.14f?new Color32((byte)(112-r*60),(byte)(66-r*34),(byte)(40-r*20),255):new Color32(236,190,96,255);
    p[j*n+i]=c;
   }
   wheel.SetPixels32(p);wheel.Apply();
  }
  var old=GUI.matrix;var pivot=new Vector3(x+size/2,y+size/2,0);
  GUI.matrix=old*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,angle),Vector3.one)*Matrix4x4.Translate(-pivot);GUI.DrawTexture(new Rect(x,y,size,size),wheel);
  for(int k=0;k<37;k++){
   GUI.matrix=old*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,angle+k*360f/37),Vector3.one);
   Text(-14,-size*.445f,Games.Wheel[k].ToString(),(int)(size*.036f),Color.white,true,TextAnchor.MiddleCenter,28,false);
  }
  GUI.matrix=old*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,ball),Vector3.one);Panel(-6,-size*.32f,12,12,Color.white,6);
  GUI.matrix=old;
 }
}
}
