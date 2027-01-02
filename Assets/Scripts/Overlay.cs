using UnityEngine;
namespace Hustle {
public partial class Street {
 public int menuPage;
 float fade,fx=1,field=60;
 int resolution;
 bool full;
 string feedback;
 readonly Vector2Int[] sizes={Vector2Int.zero,new(1280,720),new(1600,900),new(1920,1080)};
 void Preferences(){
    player.sensitivity=PlayerPrefs.GetFloat("aim",.11f);player.view=field=PlayerPrefs.GetFloat("fov",60);Walker.Bob=PlayerPrefs.GetFloat("bob",1);
  AudioListener.volume=Application.isBatchMode||System.Array.Exists(System.Environment.GetCommandLineArgs(),q=>q=="-hustleQA"||q=="-hustleAvvio")?.04f:PlayerPrefs.GetFloat("master",.85f);fx=PlayerPrefs.GetFloat("fx",.88f);
  full=PlayerPrefs.GetInt("full8",1)==1;resolution=Mathf.Clamp(PlayerPrefs.GetInt("size8",0),0,sizes.Length-1);
  if(PlayerPrefs.HasKey("quality"))QualitySettings.SetQualityLevel(PlayerPrefs.GetInt("quality"));
  if(!Application.isEditor&&!Capture.Enabled)ApplySize();
 }
 void ApplySize(){
  var size=sizes[resolution];if(size.x==0){size=new Vector2Int(Display.main.systemWidth,Display.main.systemHeight);if(!full)size=new Vector2Int(size.x*4/5,size.y*4/5);}Screen.SetResolution(size.x,size.y,full?FullScreenMode.FullScreenWindow:FullScreenMode.Windowed);
  PlayerPrefs.SetInt("size8",resolution);PlayerPrefs.SetInt("full8",full?1:0);PlayerPrefs.Save();
 }
 public void Pause(bool value){
  Screens.Away=false;player.paused=value;menuPage=0;bool alone=!town||!town.coop||!town.coop.Online;Time.timeScale=value&&alone?0:1;AudioListener.pause=value&&alone;
  Cursor.lockState=value||player.seated?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=value||player.seated;
  if(!value)PlayerPrefs.Save();
 }
 void Menu(float w,float h){
  int pick=Screens.PauseMenu(menuPage,fade,town?town.sim:null,town&&town.coop?town.coop.Ticket:"",town&&town.world!=null?town.world.Name:"");
  if(player.paused&&pick>=0){if(pick==0)Pause(false);else if(pick==3&&town){Pause(false);town.ToMenu(true);}else if(pick==4){PlayerPrefs.Save();if(town)town.Save();Application.Quit();}else menuPage=menuPage==pick?0:pick;}
  if(menuPage==0)return;var before=GUI.color;GUI.color=new Color(1,1,1,fade);
  float pw=menuPage==5?900:720,ph=menuPage==1?736:menuPage==5?716:640,px=w-pw-84,py=(h-ph)/2;Ui.Sheet(px,py,pw,ph,28);float x=px+40,y=py+32,k=pw-80;
  Ui.Text(x,y,menuPage==1?"Impostazioni":menuPage==5?"Come si gioca":"Comandi",30,Ui.Ivory,true);y+=66;if(menuPage==5){Guida.Draw(x,y,k,py+ph-y-30);GUI.color=before;return;}
  if(menuPage==2){Screens.Controls(x,y);int n=Diario.Count;if(n>0){Ui.Text(x,py+ph-58,n==1?"Un errore annotato in questa partita":n+" errori annotati in questa partita",16,Ui.Amber,true);if(Ui.Button(x+k-250,py+ph-66,250,42,copied>Time.unscaledTime?"Copiato":"Copia il diario",true,Ui.Gold)){GUIUtility.systemCopyBuffer=Diario.Text;copied=Time.unscaledTime+2;}}}
  else{
   float half=(k-40)/2;
   void Range(string key,string title,int i,ref float val,float min,float max,string show){
    float u=Screens.Slider(x+i%2*(half+40),y+i/2*78,half,title,show,Mathf.InverseLerp(min,max,val)),v=Mathf.Lerp(min,max,u);if(Mathf.Abs(v-val)>.0001f&&player.paused){val=v;PlayerPrefs.SetFloat(key,val);}
   }
   Range("aim","Sensibilità del mouse",0,ref player.sensitivity,.03f,.3f,Mathf.RoundToInt(player.sensitivity*1000)/10f+"");Range("fov","Campo visivo",1,ref field,52,90,Mathf.RoundToInt(field)+"°");
   float vol=AudioListener.volume;Range("master","Volume generale",2,ref vol,0,1,Mathf.RoundToInt(vol*100)+"%");AudioListener.volume=vol;Range("fx","Effetti",3,ref fx,0,1,Mathf.RoundToInt(fx*100)+"%");Sound.Effects=fx;Range("music","Musica",4,ref Sound.Music,0,1,Mathf.RoundToInt(Sound.Music*100)+"%");
   Range("bob","Movimento di testa",5,ref Walker.Bob,0,1,Mathf.RoundToInt(Walker.Bob*100)+"%");player.view=field;if(!player.seated&&!player.busy)cam.fieldOfView=field;y+=250;
   if(Ui.Chip(x+k-380,y-4,200,36,Voce.Labels[Voce.Mode],Voce.Mode>0))Voce.Mode=(Voce.Mode+1)%3;if(Ui.Chip(x+k-170,y-4,170,36,Town.Tutorial?"Tutorial: sì":"Tutorial: no",Town.Tutorial))Town.Tutorial=!Town.Tutorial;Ui.Text(x,y,"Risoluzione",18,Ui.Ivory,true);y+=36;for(int i=0;i<sizes.Length;i++)if(Ui.Chip(x+i*(k/4),y,k/4-10,42,i==0?"Del monitor":sizes[i].x+" × "+sizes[i].y,resolution==i)){resolution=i;ApplySize();}y+=64;
   {string[] big={"Piccolo","Normale","Grande","Molto grande"};Ui.Text(x,y+8,"Testo e finestre",18,Ui.Ivory,true);for(int i=0;i<4;i++)if(Ui.Chip(x+170+i*((k-170)/4),y,(k-170)/4-8,42,big[i],Ui.Size==i))Ui.Size=i;y+=62;}
   Ui.Text(x,y+8,"Lingua",18,Ui.Ivory,true);for(int i=0;i<Lingua.All.Length;i++)if(Ui.Chip(x+170+i*((k-170)/Lingua.All.Length),y,(k-170)/Lingua.All.Length-8,42,Lingua.All[i].name,Lingua.All[i].id==Lingua.Id))Lingua.Set(Lingua.All[i].id);y+=62;
   Ui.Text(x,y,"Schermo",18,Ui.Ivory,true);Ui.Text(x+half+40,y,"Qualità",18,Ui.Ivory,true);y+=36;
   if(Ui.Chip(x,y,half/2-6,42,"Finestra",!full)){full=false;ApplySize();}if(Ui.Chip(x+half/2+4,y,half/2-6,42,"Intero",full)){full=true;ApplySize();}
   int level=QualitySettings.GetQualityLevel();float qx=x+half+40;if(Ui.Chip(qx,y,half/2-6,42,"Leggera",level==0))SetQuality(0);if(Ui.Chip(qx+half/2+4,y,half/2-6,42,"Alta",level!=0))SetQuality(1);
  }
  GUI.color=before;
 }
 float copied;
 static void SetQuality(int q){QualitySettings.SetQualityLevel(q);PlayerPrefs.SetInt("quality",q);}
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
  float angle=Mathf.Lerp(-24,24,t)*Mathf.Deg2Rad;float x=c+575*Mathf.Sin(angle),y=bottom-73+575*(1-Mathf.Cos(angle));var before=GUI.matrix;
  GUI.matrix=before*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.Euler(0,0,angle*Mathf.Rad2Deg),Vector3.one);Ui.Panel(-5,-22,10,44,Color.black,4);Ui.Panel(-3,-20,6,40,Ui.Ivory,3);GUI.matrix=before;
  string s=!safe?"Aspetta il verde":t<.22f?"Preparati":"Adesso!";float k=Ui.Measure(s,19,true)+250;Ui.Panel(c-k/2,bottom-12,k,50,Ui.Ink,25);Ui.Key(c-k/2+18,bottom,"F",s);Ui.Key(c+k/2-122,bottom,"Q","Annulla");
 }
}
}
