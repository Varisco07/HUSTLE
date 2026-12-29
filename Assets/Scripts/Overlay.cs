using UnityEngine;
namespace Hustle {
public partial class Street {
 public int menuPage;
 float fade,displayBank,fx=1,field=60;
 int resolution;
 bool full;
 string feedback;
 readonly Vector2Int[] sizes={new(1280,720),new(1600,900),new(1920,1080),new(2560,1440)};
 void Preferences(){
  displayBank=wallet.Bank;
  player.sensitivity=PlayerPrefs.GetFloat("aim",.11f);field=PlayerPrefs.GetFloat("fov",60);
  AudioListener.volume=PlayerPrefs.GetFloat("master",.85f);fx=PlayerPrefs.GetFloat("fx",.88f);
  full=PlayerPrefs.GetInt("full",Screen.fullScreen?1:0)==1;
  resolution=PlayerPrefs.GetInt("size",Screen.width<1500?0:Screen.width<1800?1:2);
  if(PlayerPrefs.HasKey("quality"))QualitySettings.SetQualityLevel(PlayerPrefs.GetInt("quality"));
  if(PlayerPrefs.HasKey("size")&&!Application.isEditor&&!Capture.Enabled)ApplySize();
 }
 void ApplySize(){
  var size=sizes[resolution];Screen.SetResolution(size.x,size.y,full?FullScreenMode.FullScreenWindow:FullScreenMode.Windowed);
  PlayerPrefs.SetInt("size",resolution);PlayerPrefs.SetInt("full",full?1:0);PlayerPrefs.Save();
 }
 void Pause(bool value){
  player.paused=value;menuPage=0;Time.timeScale=value?0:1;AudioListener.pause=value;
  Cursor.lockState=value||player.seated?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=value||player.seated;
  if(!value)PlayerPrefs.Save();
 }
 void Menu(float w,float h){
  float x=w*.105f-50*(1-fade),y=h*.335f;
  GUI.color=new Color(1,1,1,fade);
  Panel(0,0,w,h,new Color(.024f,.033f,.042f,.63f),0);
  Panel(0,0,w*.46f,h,new Color(.027f,.036f,.045f,.46f),0);
  TextAt(x,h*.095f,"HUSTLE",90,ivory,true);
  TextAt(x+4,h*.095f+103,"START WITH NOTHING.   OWN EVERYTHING.",15,mint,true);
  bool Row(string title,int i,string value=""){
   float top=y+i*57;
   Rect box=new Rect(x,top,490,49);
   bool over=box.Contains(Event.current.mousePosition);
   if(over){Panel(x-15,top+6,4,36,mint);Panel(x-6,top,495,49,new Color(1,1,1,.065f));}
   TextAt(x+6,top+5,title,menuPage==0?28:21,over?mint:ivory,true);
   TextAt(x+224,top+6,value,20,mint,true,TextAnchor.MiddleRight,250);
   return player.paused&&GUI.Button(box,GUIContent.none,GUIStyle.none);
  }
  void Range(string key,string title,int i,ref float val,float min,float max){
   float top=y+i*57;TextAt(x+6,top+5,title,21,ivory,true);
   float u=Mathf.InverseLerp(min,max,val);
   Panel(x+234,top+22,158,5,new Color(1,1,1,.25f));Panel(x+234,top+22,158*u,5,mint);
   Panel(x+227+158*u,top+17,14,15,ivory);
   TextAt(x+396,top+6,key=="aim"?val.ToString("F2"):key=="fov"?Mathf.RoundToInt(val)+"°":Mathf.RoundToInt(val*100)+"%",19,mint,true,TextAnchor.MiddleRight,78);
   var ev=Event.current;
   if(player.paused&&new Rect(x+222,top,183,48).Contains(ev.mousePosition)&&(ev.type==EventType.MouseDown||ev.type==EventType.MouseDrag)){
    val=Mathf.Lerp(min,max,(ev.mousePosition.x-x-234)/158);PlayerPrefs.SetFloat(key,val);ev.Use();
   }
  }
  if(menuPage==0){
   if(Row("Riprendi partita",0))Pause(false);
   if(Row("Impostazioni",1))menuPage=1;
   if(Row("Comandi",2))menuPage=2;
   if(Row("Esci dal gioco",3)){PlayerPrefs.Save();Application.Quit();}
  }else if(menuPage==1){
   Range("aim","Sensibilità mouse",0,ref player.sensitivity,.03f,.3f);
   float vol=AudioListener.volume;Range("master","Volume generale",1,ref vol,0,1);AudioListener.volume=vol;
   Range("fx","Effetti",2,ref fx,0,1);
   Range("fov","Campo visivo",3,ref field,52,90);
   if(!player.seated)cam.fieldOfView=field;
   if(Row("Risoluzione",4,sizes[resolution].x+" × "+sizes[resolution].y+"   ›")){resolution=(resolution+1)%sizes.Length;ApplySize();}
   if(Row("Schermo",5,full?"Intero   ›":"Finestra   ›")){full=!full;ApplySize();}
   if(Row("Qualità",6,QualitySettings.GetQualityLevel()==0?"Economica   ›":"Alta   ›")){
    int q=1-QualitySettings.GetQualityLevel();QualitySettings.SetQualityLevel(q);PlayerPrefs.SetInt("quality",q);
   }
   if(Row("Indietro",7))menuPage=0;
  }else{
   string[] keys={"WASD","Shift","Ctrl","E","SX","DX","Q / F","Spazio","T"};
   string[] labels={"Muoviti","Corri","Abbassati","Interagisci o conferma","Trascina un bicchiere","Solleva durante la presa","Prepara / attiva impulso","Salta o termina il giro","Allenamento"};
   for(int i=0;i<keys.Length;i++)Key(x,y+42*i,keys[i],labels[i]);
   if(Row("Indietro",7))menuPage=0;
  }
  TextAt(x,h-72,menuPage==0?"ESC    Riprendi":"ESC    Indietro",16,ivory,true);
  GUI.color=Color.white;
 }
 Texture2D safeArc,waitArc;
 Texture2D Arc(bool safe){
  const int width=1000,height=150;
  var texture=new Texture2D(width,height,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};
  var pixels=new Color32[width*height];
  for(int j=0;j<height;j++)for(int i=0;i<width;i++){
   float x=(i+.5f)*.5f-250,y=593-(height-j-.5f)*.5f;
   float u=(Mathf.Atan2(x,y)*Mathf.Rad2Deg+24)/48;
   float d=Mathf.Abs(Mathf.Sqrt(x*x+y*y)-575);
   if(u<0||u>1||d>14)continue;
   pixels[j*width+i]=d>12||u<.004f||u>.996f?new Color32(239,227,208,240):
    u<.22f?new Color32(31,26,25,228):safe?new Color32(86,186,98,245):new Color32(203,134,54,245);
  }
  texture.SetPixels32(pixels);texture.Apply(false,true);return texture;
 }
 void Gauge(float c,float bottom){
  float t=Mathf.Clamp01((Time.time-armed)/game.window);
  bool safe=focus<=npc.Limit;
  if(!safeArc){safeArc=Arc(true);waitArc=Arc(false);}
  GUI.DrawTexture(new Rect(c-250,bottom-91,500,75),safe?safeArc:waitArc);
  float angle=Mathf.Lerp(-24,24,t)*Mathf.Deg2Rad;
  float x=c+575*Mathf.Sin(angle),y=bottom-73+575*(1-Mathf.Cos(angle));
  var before=GUI.matrix;
  GUI.matrix=before*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,angle*Mathf.Rad2Deg),Vector3.one);
  Panel(-5,-22,10,44,Color.black,4);Panel(-3,-20,6,40,ivory,3);
  GUI.matrix=before;
  Panel(c-133,bottom-7,266,47,ink);
  Panel(c-117,bottom+3,22,22,ivory,4);
  for(int j=0;j<3;j++)Panel(c-114+j*6,bottom+6+j*6,4,4,Color.black);
  Key(c-80,bottom,"F",!safe?"Attendi il verde":t<.22f?"Preparati":"Attiva impulso");
 }
}
}
