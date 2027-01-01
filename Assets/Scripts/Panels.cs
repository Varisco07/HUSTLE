using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>HUD, lobby, negozi, gestione e giochi del casinò rivale.</summary>
public partial class Town {
 string panel;float shown,moved,panelAge;int lastCash=-1;float cashAge=9;int cashDelta;
 int stage;
 string address="127.0.0.1",roomCode="";int lobbyPage;
 public void Show(string id){panel=id;panelAge=0;stage=0;player.busy=true;}
 void Close(){
  panel=null;player.busy=false;if(bought!=null){string b=bought;bought=null;Present(b);}
 }
 void PanelTick(float dt){
  panelAge+=dt;
  if(panel.StartsWith("rob:")){
   if(stage==1&&panelAge>4.2f){string shop=panel.Substring(4);panel=null;player.busy=false;if(!Send("rob "+shop))Tell("Non c'è più niente da prendere.");}
   return;
  }
 }

 // ---------------------------------------------------------------- HUD
 void OnGUI(){
  if(street.hideHud||player.paused&&!Lobbying)return;Ui.Begin(Lobbying);
  if(Lobbying){LobbyPage();Invited();return;}if(soaked>0){soaked-=Time.unscaledDeltaTime*.5f;Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.3f,.42f,Mathf.Clamp01(soaked)),0);}
  if(coop.steam!=null&&coop.steam.Invites.Count>0&&panel==null&&!phone.Open)Invited();
  if(lastCash<0){lastCash=sim.Cash;shown=sim.Cash;}
  if(sim.Cash!=lastCash){int d=sim.Cash-lastCash;cashDelta=cashAge<1.2f&&Mathf.Sign(d)==Mathf.Sign(cashDelta)?cashDelta+d:d;lastCash=sim.Cash;cashAge=0;}
  if(Event.current.type==EventType.Repaint){cashAge+=Time.unscaledDeltaTime;shown=Mathf.MoveTowards(shown,sim.Cash,Mathf.Max(40,Mathf.Abs(sim.Cash-shown)*4)*Time.unscaledDeltaTime);}
  if(map){int seen=0;for(int i=0;i<townIds.Length;i++)if(sim.Done("t_"+townIds[i])>0)seen|=1<<i;if(chart.Full(Here,driving?ride.root.eulerAngles.y:player.transform.eulerAngles.y,pins,quests,seen,way,out var pick1)){way=way.HasValue&&(way.Value-pick1).sqrMagnitude<150?(Vector3?)null:pick1;pinIn=0;Sound.Play("tocco",.6f);}return;}
  if(chat1!=null){TalkHud();return;}Screens.Purse(shown,cashDelta,cashAge,sim.Heat,sim.Loot);bool table=player.seated||game!=null||fair!=null;
  if(!table&&!phone.Open)Screens.Clock(sim.Day,sim.Minute,weather.sky.ToString(),sim.Night,coop.Online?coop.Label:"");
  if(!table&&panel==null){
   if(!phone.Open)Screens.Task(sim.Current,sim.Current!=null?sim.Current.Progress(sim):0);if(job!=Job.None)Screens.Errand(JobLine(),loaded?left/total:1);BedHud();BagHud();GoalHud();LessonHud();SavingHud();float yaw=driving?ride.root.eulerAngles.y:player.eye.transform.eulerAngles.y;
   chart.Mini(26,Ui.H-190,160,Here,yaw,pins,TownAt(Here)>=0?TownNames[TownAt(Here)]:"Campagna",driving&&ride.model!="Skateboard"?64:46);
   if(driving){Ui.Text(Ui.W/2-140,Ui.H-112,Mathf.RoundToInt(Mathf.Abs(rideSpeed)*3.6f).ToString(),64,Ui.Ivory,true,TextAnchor.MiddleCenter,280);Ui.Text(Ui.W/2-140,Ui.H-42,"km/h",16,Ui.Soft,true,TextAnchor.MiddleCenter,280);if(Worn>0){Ui.Bar(Ui.W/2-60,Ui.H-14,120,5,1-Worn/100f,Worn>60?Ui.Loss:Worn>30?Ui.Amber:Ui.Mint);Ui.Text(Ui.W/2+72,Ui.H-26,Worn>=100?"rottame":Worn>60?"da riparare":"ammaccata",13,Ui.Soft,true);}if(sim.Day<3)Ui.Key(Ui.W-150,Ui.H-60,"E","Scendi");}
   else if(!phone.Open){
    LifeHud();if(!ponging&&!arcade)Screens.Belt(sim,belt,beltAge,true);
    // i tasti si leggono i primi due giorni, poi si sanno
    if(sim.Day<3){if(sim.HasPhone)Ui.Key(Ui.W-150,Ui.H-92,"T","Telefono");Ui.Key(Ui.W-150,Ui.H-54,"M","Mappa");}
    string prompt=street.NearTable||ponging||arcade?null:Prompt();if(prompt!=null)Screens.Prompt("E",prompt);var door=ponging||arcade?null:ClosedDoor();if(door!=null)Door(door,prompt==null);
   }
  }
  Voices();if(sim.Raid!=null&&!phone.Open&&panel==null)RaidCard();
  if(game!=null&&!phone.Open&&!map)GameHud();if(ponging)PongHud();if(arcade)ArcadeHud();if(scope)Ui.Vignette();if(!table&&panel==null&&!phone.Open){floor.Bids(player.eye);floor.Drawers(player.eye);}if(fair!=null&&!phone.Open&&!map)FairHud();
  if(player.Down)Screens.Curtain2(downText,downTip);
  // i camerini e il barbiere tengono il loro aspetto da locandina, con l'omino in vista e le miniature
  if(panel!=null&&Fitting){Ui.Begin(true);Page();Ui.Begin();if(panel!=null)AlertHud();return;}
  // banconi e finestre: cornice, strisce e titolo da locandina come i camerini; la grandezza scelta resta valida
  if(panel!=null){var flat=GUI.matrix;Ui.Loud=true;Ui.Sharp=11;Page();Ui.Loud=false;Ui.Sharp=Ui.Square;GUI.matrix=flat;}
  phone.Draw(sim,Send);
  if(!table)HeistHud();
  if(finaleAge>0&&finaleAge<22){Screens.Finale(sim,finaleAge);return;}
  if(!table&&reel.Count>0)Cards.Draw(reel.Peek(),reelAge);if(introAge>=0){Cards.Titles(introAge);return;}Lids();AlertHud();
 }
 /// <summary>Fumetti sopra la testa di chi parla.</summary>
 void Voices(){
  var cam=player.eye;foreach(var l in crowd.lines){
   if(!l.who)continue;var head=l.who.position+Vector3.up*2.12f;var q=cam.WorldToScreenPoint(head);if(q.z<.6f||q.z>17)continue;
   float a=Mathf.Clamp01(l.age*6)*Mathf.Clamp01((l.life-l.age)*4)*Mathf.Clamp01((17-q.z)*.4f),k=Mathf.Clamp(1.25f-q.z*.045f,.62f,1);int size=(int)(17*k);float w=Ui.Measure(l.text,size,true)+26*k,x=q.x/Ui.Scale-w/2,y=Ui.H-q.y/Ui.Scale-34*k;
   Ui.Diamond(x+w/2,y+31*k,6*k,Ui.A(Ui.Ivory,a));Ui.Panel(x,y,w,32*k,Ui.A(Ui.Ivory,a),13*k);Ui.Text(x,y+(32*k-size-10)/2,l.text,size,Ui.A(Ui.Night,a),true,TextAnchor.MiddleCenter,w,false);
  }
 }
 /// <summary>La porta chiusa davanti a cui si è, vista da fuori.</summary>
 Layout.Place ClosedDoor(){if(player.busy||player.Down||sim.Breach!="")return null;var me=player.transform.position;foreach(var p in city.plan.places)if(p.w>0&&(me-new Vector3(p.x,me.y,p.z)).sqrMagnitude<12&&Mathf.Abs(me.y-p.y)<2.4f&&!sim.ShopOpen(p.id)&&!City.Indoors(p,me))return p;return null;}
 bool Offers(Layout.Place p){var v=Venues.Find(p.id);return v!=null?!sim.Has(p.id)&&(v.Palace||!sim.ShopOpen(p.id)):sim.Robbable(p.id);}
 void Door(Layout.Place p,bool free){
  var v=Venues.Find(p.id);bool sale=v!=null&&!sim.Has(p.id),force=v==null&&sim.Robbable(p.id);int until=v!=null?sim.Reopens(v):0;if(sale&&!v.Palace&&sim.ShopOpen(p.id))return;
  string s=sale?v.Name+"  ·  in vendita":until>0?v.Name+"  ·  sigilli fino al giorno "+until:p.title+"  ·  chiuso";float w=Ui.Measure(s,24,true)+40;Ui.Veil(Ui.W/2-380,Ui.H*.52f-90,760,240,.7f);Ui.Text(Ui.W/2-w/2,Ui.H*.52f,s,24,Ui.Gold,true,TextAnchor.MiddleCenter,w);
  if(sale)Ui.Text(Ui.W/2-300,Ui.H*.52f+36,v.Cover,15,Ui.Soft,false,TextAnchor.MiddleCenter,600);
  if(!sale&&!force)return;if(!free)return;Screens.Prompt("E",sale?"Guarda l'offerta":"Forza la serratura");
  if(Event.current.type==EventType.Repaint&&player.Read().use){if(!sale&&sim.CanRob(p.id)&&!sim.ShopOpen(p.id))StartLock(p.id);else Show(sale?"venue:"+p.id:"rob:"+p.id);}
 }

 // ---------------------------------------------------------------- lobby
 int tab;List<World> worlds;string insider;ulong insideRoom;bool looking;float lookedAt;World wanted;
 void LobbyPage(){
  worlds??=Worlds.All();
  if(lobbyPage==0){
   int go=Screens.Wardrobe(ref look,ref nick,ref tab,Field,out bool changed);if(go==2){look=Look.Mine(luck);changed=true;}
   if(changed&&model)model.Build(look);if(go==1){if(string.IsNullOrWhiteSpace(nick))nick="Socio";lobbyPage=1;}return;
  }
  bool steam=coop.steam!=null&&coop.steam.On;
  // chi vuole aprire una partita online controlla prima se un amico c'è già dentro
  if(looking&&Time.unscaledTime-lookedAt>4){looking=false;var w=wanted;wanted=null;Play(w,true);return;}
  string r=Screens.Doorway(nick,worlds,coop.Guest,coop.Ready,ref address,ref roomCode,coop.Error,insider,looking,Field,steam);if(r==""||leaving1)return;
  int cut=r.IndexOf(':');string act=cut<0?r:r.Substring(0,cut),arg=cut<0?"":r.Substring(cut+1);World Find(string id)=>worlds.Find(z=>z.Id==id);
  switch(act){
   case "play":{var w=Find(arg);if(w==null)break;if(!w.Online||!steam){Play(w,true);break;}wanted=w;looking=true;lookedAt=Time.unscaledTime;coop.steam.Seen=(room,boss)=>{if(!looking)return;looking=false;if(room==0){var q=wanted;wanted=null;Play(q,true);}else{insider=string.IsNullOrEmpty(boss)?"Un amico":boss;insideRoom=room;}};coop.steam.Watch(w.Id);break;}
   case "inside":insider=null;coop.steam.Join(insideRoom);break;case "force":insider=null;Play(Find(arg),true);break;case "forget":insider=null;break;
   case "new":Fresh(arg.Substring(2),arg[0]=='1');break;case "code":coop.Join(arg);break;case "addr":coop.Join(arg);break;case "steam":Application.OpenURL("steam://open/main");break;
   case "leave":coop.Stop();break;case "look":lobbyPage=0;break;case "quit":Application.Quit();break;case "delete":{var w=Find(arg);if(w!=null)Worlds.Delete(w);worlds=null;break;}case "rename":{int c=arg.IndexOf(':');var w=Find(arg.Substring(0,c));if(w!=null)Worlds.Rename(w,arg.Substring(c+1));worlds=null;break;}
  }
 }
 /// <summary>Collegati a un amico e stato ricevuto: si entra subito.</summary>
 public void Welcome(){LoadHealth(false);Launch();Save();}
/// <summary>Invito ricevuto: si accetta da qualunque schermata.</summary>
 void Invited(){
  if(coop.steam==null||!coop.steam.On||coop.steam.Invites.Count==0)return;var q=coop.steam.Invites[coop.steam.Invites.Count-1];const float w=430;float x=Ui.W/2-w/2,y=24;Ui.Sheet(x,y,w,112,22);Ui.Panel(x+18,y+20,52,52,new Color32(170,92,230,255),18);Ui.Picture(x+27,y+29,34,34,"m_socio");Ui.Text(x+86,y+14,q.from+" ti invita",22,Ui.Ivory,true);Ui.Text(x+86,y+44,Lobbying?"Entra nella sua partita":"Lascia questa città ed entra nella sua. F9 accetta",14,Ui.Soft,true);
  if(Lobbying||Cursor.visible){if(Ui.Button(x+86,y+70,120,32,"Entra",true,Ui.Mint,15))coop.steam.Join(q.lobby);if(Ui.Button(x+216,y+70,120,32,"Più tardi",true,null,15))coop.steam.Invites.Clear();}
  if(Event.current.type==EventType.KeyDown&&Event.current.keyCode==KeyCode.F9){coop.steam.Join(q.lobby);Event.current.Use();}
 }
 readonly HashSet<ulong> invited=new HashSet<ulong>();int friendPage;
 /// <summary>Amici Steam in linea, con invito diretto.</summary>
 void Invites(float x,float y,float w,float h){
  Ui.Sheet(x,y,w,h,26);Ui.Text(x+28,y+22,"Invita su Steam",24,Ui.Ivory,true);if(coop.steam==null||!coop.steam.On){Ui.Block(x+28,y+72,(coop.steam?.Problem??"Steam non attivo")+". Senza Steam si può entrare con l'indirizzo, sulla stessa rete.",16,Ui.Soft,w-56);return;}
  var l=coop.steam.Friends();int per=(int)((h-130)/50),pages=Mathf.Max(1,(l.Count+per-1)/per);friendPage=Mathf.Clamp(friendPage,0,pages-1);if(l.Count==0)Ui.Block(x+28,y+72,"Nessun amico in linea in questo momento.",16,Ui.Soft,w-56);
  for(int i=0;i<per&&friendPage*per+i<l.Count;i++){var f=l[friendPage*per+i];float q=y+68+i*50;Ui.Panel(x+20,q,w-40,44,new Color(1,1,1,.05f),13);Ui.Panel(x+34,q+17,10,10,f.Playing?Ui.Mint:Ui.Soft,5);string n=f.Name.Length>20?f.Name.Substring(0,19)+"…":f.Name;Ui.Text(x+56,q+8,n,16,Ui.Ivory,true);bool sent=invited.Contains(f.Id);if(f.Lobby!=0&&!coop.Hosting){if(Ui.Button(x+w-122,q+5,94,34,"Entra",true,Ui.Mint,14))coop.steam.Join(f.Lobby);}else if(Ui.Button(x+w-122,q+5,94,34,sent?"Inviato":"Invita",!sent,Ui.Gold,14)&&coop.steam.Invite(f.Id))invited.Add(f.Id);}
  if(pages>1){if(Ui.Button(x+20,y+h-52,54,36,"‹",friendPage>0))friendPage--;if(Ui.Button(x+w-74,y+h-52,54,36,"›",friendPage<pages-1))friendPage++;}
 }
 GUIStyle fieldStyle;
 string Field(Rect r,string value,int max){
  fieldStyle??=new GUIStyle(GUI.skin.label){font=Resources.Load<Font>("VoceForte"),fontSize=18,alignment=TextAnchor.MiddleLeft};fieldStyle.normal.textColor=fieldStyle.focused.textColor=fieldStyle.hover.textColor=Ui.Ivory;
  // ; e | separano i campi nei messaggi di rete
  return GUI.TextField(r,value??"",max,fieldStyle).Replace(";","").Replace("|","").Replace("\n","");
 }

 // ---------------------------------------------------------------- pannelli
 float px,py,pw;
 void Window(string title,string sub,float w,float h){
  // con il testo grande la finestra può non starci: si rimpicciolisce attorno al centro
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.035f,.04f,.5f),0);float fit=Mathf.Min(1,Mathf.Min((Ui.H-28)/h,(Ui.W-28)/w));if(fit<1)GUI.matrix=GUI.matrix*Matrix4x4.TRS(new Vector3(Ui.W/2*(1-fit),Ui.H/2*(1-fit),0),Quaternion.identity,new Vector3(fit,fit,1));pw=w;px=(Ui.W-w)/2;py=(Ui.H-h)/2;
  // la finestra arriva con un piccolo slancio invece di comparire di colpo
  float pop=1-Mathf.Pow(1-Mathf.Clamp01(panelAge*5.5f),3);if(pop<1){float z=Mathf.Lerp(.94f,1,pop);GUI.matrix=GUI.matrix*Matrix4x4.TRS(new Vector3(Ui.W/2*(1-z),Ui.H/2*(1-z)+26*(1-pop),0),Quaternion.identity,new Vector3(z,z,1));}
  Ui.Sheet(px,py,w,h,28);Ui.Text(px+34,py+22,title,28,Ui.Ivory,true,TextAnchor.MiddleLeft,w);Ui.Text(px+34,py+60,sub,16,Ui.Soft,false,TextAnchor.MiddleLeft,w);
  if(Ui.Button(px+w-104,py+26,72,36,"Esc",true,null,14))Close();py+=112;
 }
 bool Offer(string title,string detail,int price,bool done,bool can=true,string icon=null,bool common=false){
  bool over=Ui.Hover(px+30,py,pw-60,72);Ui.Panel(px+30,py,pw-60,72,new Color(1,.93f,.8f,over?.13f:.06f),14);if(over)Ui.Panel(px+30,py+14,4,44,Ui.Gold,2);float x=px+50;if(icon!=null){Ui.Picture(px+40,py+6,70,60,icon);x=px+124;}
  Ui.Text(x,py+9,title,19,Ui.Ivory,true,TextAnchor.MiddleLeft,pw);Ui.Text(x,py+39,detail,15,Ui.Soft,false,TextAnchor.MiddleLeft,pw);
  bool hit=false;if(done)Ui.Text(px+pw-190,py+20,"Vostro",18,Ui.Mint,true,TextAnchor.MiddleCenter,140);else hit=Ui.Button(px+pw-186,py+15,136,42,price>0?Ui.Money(price):"Scegli",can&&(common?sim.Bank:sim.Cash)>=price,Ui.Gold);py+=82;return hit;
 }
 void Page(){
  if(panel.StartsWith("rob:")){Robbery(panel.Substring(4));return;}
  if(panel.StartsWith("shop:")){string s=panel.Substring(5);if(Shelves.Shops.ContainsKey(s)){ShopPage(s);return;}Window("Gioielli","Aperto fino alle 20",700,300);
   Offer("Collana di diamanti","Vetro spesso, allarme nuovo. Non è per voi. Non ancora.",25000,false,false,"Showcase");if(Offer("Mani svelte","Con il commesso davanti il sospetto sale molto",0,false,sim.CanRob(s)))Show("rob:"+s);return;}
  if(Fitting){FitPage(panel=="barber");return;}
  if(panel.StartsWith("venue:")){VenuePage(panel.Substring(6));return;}if(panel.StartsWith("dock:")){DockPage(panel.Substring(5));return;}if(panel.StartsWith("bus:")){BusPage(panel.Substring(4));return;}
  if(panel=="bivio"){Fork();return;}if(panel=="atm"){Counter();return;}
  switch(panel){
   case "desk":CavePage();break;case "pawn":PawnPage();break;case "cars":CarsPage();break;case "barone":BaronPage();break;case "sgherro":ThugPage();break;case "tombola":TombolaPage();break;
  }
 }
 void Robbery(string shop){
  bool shut=!sim.ShopOpen(shop);var needs=sim.Needs(shop);Window(shut?"La serratura":"Mani svelte",shut?"Di notte si nota meno":"Il commesso è lì davanti",620,250+needs.Count*34);
  if(!sim.Restocked(shop)){Ui.Text(px+36,py,"Scaffali vuoti: riprova fra un giorno o due",18,Ui.Amber,true);return;}
  foreach(var (text,met) in needs){Ui.Panel(px+38,py+10,12,12,met?Ui.Mint:Ui.Loss,6);Ui.Text(px+64,py+1,text,18,met?Ui.Ivory:Ui.Soft,true);py+=34;}
  if(!sim.CanRob(shop)){Ui.Text(px+36,py+14,"Non sei ancora pronto per questo",18,Ui.Amber,true);return;}
  if(stage==0){Ui.Text(px+36,py+6,shut?"Il sospetto salirà di circa il 20%":"Il sospetto salirà di circa il 36%",17,Ui.Soft);if(Ui.Primary(px+36,py+46,240,50,"Procedi")){stage=1;panelAge=0;Sound.Play("grimaldello",.8f);}}
  else{Ui.Picture(px+36,py-4,90,74,"loot");Ui.Text(px+144,py+2,"Riempi la borsa…",19,Ui.Ivory,true);Ui.Bar(px+144,py+42,pw-184,10,panelAge/4.2f,Ui.Gold);}
 }
}
}
