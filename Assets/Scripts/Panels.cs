using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>HUD, lobby, negozi, gestione e giochi del casinò rivale.</summary>
public partial class Town {
 string panel;float shown,moved,panelAge;int lastCash=-1;float cashAge=9;int cashDelta;
 int bet=10,stage;string choice="rosso",outcome;int[] reels={0,0,0};float spin=-1,wheelAt,ballAt,ballGoal;int landed;
 Blackjack hand;Baccarat deal;int side;Shoe shoe;readonly System.Random luck=new System.Random();
 string address="127.0.0.1",roomCode="";int lobbyPage;
 public void Show(string id){panel=id;panelAge=0;stage=0;outcome=null;hand=null;deal=null;spin=-1;player.busy=true;}
 void Close(){
  if(panel!=null&&panel!="fortuna"&&(spin>=0||panel=="blackjack"&&hand!=null&&!hand.Done))return; // la giocata aperta va conclusa
  panel=null;player.busy=false;
 }
 void PanelTick(float dt){
  panelAge+=dt;
  if(panel.StartsWith("rob:")){
   if(stage==1&&panelAge>4.2f){string shop=panel.Substring(4);panel=null;player.busy=false;if(!Send("rob "+shop))Tell("Non c'è più niente da prendere.");}
   return;
  }
  if(panel=="deal"){DealTick(dt);return;}
  if(spin<0)return;spin+=dt;
  if(panel=="slot"&&spin>2.1f){spin=-1;int k=Games.Slot(reels);Payout(bet*k,k>0?"Tre rulli  ·  "+(k==1?"puntata resa":"vinci $"+bet*k):"Niente da fare");}
  if(panel=="roulette"){
   float t=Mathf.Clamp01(spin/4.6f),k=1-Mathf.Pow(1-t,3);wheelAt=Mathf.Repeat(wheelAt-dt*70*(1-t),360);
   ballAt=Mathf.Lerp(0,1440,k)+wheelAt+ballGoal;
   if(t>=1){spin=-1;int m=Games.Roulette(choice,landed);Payout(bet*m,landed+(landed==0?" verde":Games.Red(landed)?" rosso":" nero")+(m>0?"  ·  vinci $"+bet*m:"  ·  perdi $"+bet));}
  }
 }
 void Payout(int value,string text){outcome=text;bool good=text.IndexOf("vinci",System.StringComparison.OrdinalIgnoreCase)>=0;Sound.Play(good?"vittoria":"tocco",.8f);if(good)Sound.Play("cassa",.6f);if(value>0)Send("win "+value);}
 bool Stake(){bet=Mathf.Min(bet,sim.Cash);if(bet<=0||!Send("bet "+bet)){outcome="Contanti insufficienti";return false;}outcome=null;return true;}

 // ---------------------------------------------------------------- HUD
 void OnGUI(){
  if(street.hideHud||player.paused&&!Lobbying)return;Ui.Begin();
  if(Lobbying){LobbyPage();Invited();return;}if(soaked>0){soaked-=Time.unscaledDeltaTime*.5f;Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.3f,.42f,Mathf.Clamp01(soaked)),0);}
  if(coop.steam!=null&&coop.steam.Invites.Count>0&&panel==null&&!phone.Open)Invited();
  if(lastCash<0){lastCash=sim.Cash;shown=sim.Cash;}
  if(sim.Cash!=lastCash){int d=sim.Cash-lastCash;cashDelta=cashAge<1.2f&&Mathf.Sign(d)==Mathf.Sign(cashDelta)?cashDelta+d:d;lastCash=sim.Cash;cashAge=0;}
  if(Event.current.type==EventType.Repaint){cashAge+=Time.unscaledDeltaTime;shown=Mathf.MoveTowards(shown,sim.Cash,Mathf.Max(40,Mathf.Abs(sim.Cash-shown)*4)*Time.unscaledDeltaTime);}
  if(map){int seen=0;for(int i=0;i<townIds.Length;i++)if(sim.Done("t_"+townIds[i])>0)seen|=1<<i;if(chart.Full(Here,driving?ride.root.eulerAngles.y:player.transform.eulerAngles.y,pins,sim.Goal(),seen,way,out var pick1)){way=way.HasValue&&(way.Value-pick1).sqrMagnitude<150?(Vector3?)null:pick1;pinIn=0;Sound.Play("tocco",.6f);}return;}
  Screens.Purse(shown,cashDelta,cashAge,sim.Heat,sim.Loot);bool table=player.seated;
  if(!table&&!phone.Open)Screens.Clock(sim.Day,sim.Minute,weather.sky.ToString(),sim.Night,coop.Online?coop.Label:"");
  if(!table&&panel==null){
   if(!phone.Open)Screens.Task(sim.Current,sim.Current!=null?sim.Current.Progress(sim):0,sim.Raid!=null?null:sim.Extra(),sim);if(job!=Job.None)Screens.Errand(JobLine(),loaded?left/total:1);float yaw=driving?ride.root.eulerAngles.y:player.eye.transform.eulerAngles.y;
   chart.Mini(30,Ui.H-222,184,Here,yaw,pins,TownAt(Here)>=0?TownNames[TownAt(Here)]:"Campagna",driving&&ride.model!="Skateboard"?64:46);
   if(driving){Ui.Text(Ui.W/2-140,Ui.H-112,Mathf.RoundToInt(Mathf.Abs(rideSpeed)*3.6f).ToString(),64,Ui.Ivory,true,TextAnchor.MiddleCenter,280);Ui.Text(Ui.W/2-140,Ui.H-42,"km/h",16,Ui.Soft,true,TextAnchor.MiddleCenter,280);Ui.Key(Ui.W-150,Ui.H-60,"E","Scendi");}
   else if(!phone.Open){
    Screens.Belt(sim,belt,beltAge);Screens.Growth(sim,levelAge);if(sim.HasPhone)Ui.Key(Ui.W-160,Ui.H-96,"T","Telefono");Ui.Key(Ui.W-160,Ui.H-58,"M","Mappa");Ui.Key(Ui.W-160,Ui.H-134,"V","Vista");
    string prompt=street.NearTable?null:Prompt();if(prompt!=null)Screens.Prompt("E",prompt);
    if(!player.busy&&!player.Down)foreach(var p in city.plan.places)if((player.transform.position-new Vector3(p.x,player.transform.position.y,p.z)).sqrMagnitude<12&&!sim.ShopOpen(p.id)&&p.w>0)Door(p);
   }
  }
  Voices();if(!phone.Open&&panel==null&&!table)Banner();if(sim.Raid!=null&&!phone.Open&&(panel==null||panel=="deal"))RaidCard();
  if(player.Down)Screens.Curtain2("Ti hanno investito",Mathf.Clamp01(cashAge));
  if(panel!=null)Page();if(panel!=null&&Fitting){if(note!=null&&noteAge<4.8f)Screens.Toast(note,noteAge);return;}
  phone.Draw(sim,Send);
  if(!table&&!phone.Open&&panel==null&&letter!=null&&letterAge>0&&letterAge<8)Screens.Incoming(letter.Who,letter.Text,letterAge,sim.HasPhone);
  if(!table&&!phone.Open&&panel==null&&sim.Pending!=null&&troubleAge<9)Screens.Incoming(sim.Pending.Who,sim.Pending.Title+". "+sim.Pending.Text,troubleAge);
  if(finaleAge>0&&finaleAge<22){Screens.Finale(sim,finaleAge);return;}
  if(curtainAge<4.2f&&!table)Screens.Curtain(curtain,prize,curtainAge);
  Lids();if(note!=null&&noteAge<4.8f&&nap<0)Screens.Toast(note,noteAge);
 }
 /// <summary>Fumetti sopra la testa di chi parla.</summary>
 void Voices(){
  var cam=player.eye;foreach(var l in crowd.lines){
   if(!l.who)continue;var head=l.who.position+Vector3.up*2.12f;var q=cam.WorldToScreenPoint(head);if(q.z<.6f||q.z>17)continue;
   float a=Mathf.Clamp01(l.age*6)*Mathf.Clamp01((l.life-l.age)*4)*Mathf.Clamp01((17-q.z)*.4f),k=Mathf.Clamp(1.25f-q.z*.045f,.62f,1);int size=(int)(17*k);float w=Ui.Measure(l.text,size,true)+26*k,x=q.x/Ui.Scale-w/2,y=Ui.H-q.y/Ui.Scale-34*k;
   Ui.Diamond(x+w/2,y+31*k,6*k,Ui.A(Ui.Ivory,a));Ui.Panel(x,y,w,32*k,Ui.A(Ui.Ivory,a),13*k);Ui.Text(x,y+(32*k-size-10)/2,l.text,size,Ui.A(Ui.Night,a),true,TextAnchor.MiddleCenter,w,false);
  }
 }
 void Door(Layout.Place p){
  var v=Venues.Find(p.id);bool sale=v!=null&&!sim.Has(p.id),force=v==null&&sim.Robbable(p.id);int until=v!=null?sim.Reopens(v):0;if(sale&&!v.Palace&&sim.ShopOpen(p.id))return;
  string s=sale?v.Name+"  ·  in vendita":until>0?v.Name+"  ·  sigilli fino al giorno "+until:p.title+"  ·  chiuso";float w=Ui.Measure(s,24,true)+40;Ui.Veil(Ui.W/2-380,Ui.H*.52f-90,760,240,.7f);Ui.Text(Ui.W/2-w/2,Ui.H*.52f,s,24,Ui.Gold,true,TextAnchor.MiddleCenter,w);
  if(sale)Ui.Text(Ui.W/2-300,Ui.H*.52f+36,v.Cover,15,Ui.Soft,false,TextAnchor.MiddleCenter,600);
  if(!sale&&!force)return;if(near==null&&hot==null)Screens.Prompt("E",sale?"Guarda l'offerta":"Forza la serratura");
  if(Event.current.type==EventType.Repaint&&player.Read().use&&near==null&&hot==null)Show(sale?"venue:"+p.id:"rob:"+p.id);
 }

 // ---------------------------------------------------------------- lobby
 int tab;string summary;bool looked;
 void LobbyPage(){
  if(!looked){looked=true;var s=new Sim(0);bool ok=false;try{ok=System.IO.File.Exists(File_)&&s.Load(System.IO.File.ReadAllText(File_));}catch(System.IO.IOException){}summary=ok?Screens.Week[(s.Day-1)%7]+", giorno "+s.Day+". In cassa "+Ui.Money(s.Cash)+(s.Current!=null?". Prossima tappa: "+s.Current.Title+".":"."):null;}
  if(lobbyPage==0){
   int go=Screens.Wardrobe(ref look,ref nick,ref tab,Field,out bool changed);if(go==2){look=Look.Any(luck);if(look.style==2)look.style=6;changed=true;}
   if(changed&&model)model.Build(look);if(go==1){if(string.IsNullOrWhiteSpace(nick))nick="Socio";lobbyPage=1;}return;
  }
  int door=Screens.Doorway(nick,summary,coop.Online,coop.Guest,coop.Ready,coop.Label,coop.Online&&!coop.Guest?coop.LocalAddress:"",new List<string>(coop.Names()),ref address,ref roomCode,coop.Error,Field,coop.steam!=null?coop.steam.Code:null,coop.steam!=null&&coop.steam.On);if(coop.Online&&!coop.Guest)Invites(Ui.W-466,Mathf.Max(230,Ui.H*.3f),400,430);else if(!coop.Online&&coop.steam!=null&&coop.steam.On)Ui.Text(66,Ui.H-112,coop.steam.On?"Steam collegato: "+coop.steam.Persona+". Ospita e invita, oppure accetta un invito dalla chat":coop.steam.Problem,15,coop.steam.On?Ui.Mint:Ui.Amber,true,TextAnchor.MiddleLeft,900);
  switch(door){
   case 1:if(Resume())Launch();break;case 2:Launch();break;case 3:if(summary!=null)Resume();coop.Host();break;case 4:coop.Join(roomCode);break;case 9:Application.OpenURL("steam://open/main");break;case 10:coop.Join(address);break;case 5:Launch();break;case 6:coop.Stop();break;case 7:lobbyPage=0;break;case 8:Application.Quit();break;
  }
 }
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
  fieldStyle??=new GUIStyle(GUI.skin.label){font=Resources.Load<Font>("TestoForte"),fontSize=18,alignment=TextAnchor.MiddleLeft};fieldStyle.normal.textColor=fieldStyle.focused.textColor=fieldStyle.hover.textColor=Ui.Ivory;
  // ; e | separano i campi nei messaggi di rete
  return GUI.TextField(r,value??"",max,fieldStyle).Replace(";","").Replace("|","").Replace("\n","");
 }

 // ---------------------------------------------------------------- pannelli
 float px,py,pw;
 void Window(string title,string sub,float w,float h){
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.03f,.035f,.06f,.5f),0);pw=w;px=(Ui.W-w)/2;py=Mathf.Max(20,(Ui.H-h)/2);
  Ui.Sheet(px,py,w,h,28);Ui.Text(px+34,py+22,title,32,Ui.Ivory,true,TextAnchor.MiddleLeft,w);Ui.Text(px+35,py+66,sub,16,Ui.Soft,false,TextAnchor.MiddleLeft,w);
  if(Ui.Button(px+w-104,py+26,72,36,"Esc",true,null,14))Close();py+=112;
 }
 bool Offer(string title,string detail,int price,bool done,bool can=true,string icon=null){
  Ui.Panel(px+30,py,pw-60,72,new Color(1,1,1,.05f),20);float x=px+50;if(icon!=null){Ui.Picture(px+40,py+6,70,60,icon);x=px+124;}
  Ui.Text(x,py+9,title,19,Ui.Ivory,true,TextAnchor.MiddleLeft,pw);Ui.Text(x,py+39,detail,15,Ui.Soft,false,TextAnchor.MiddleLeft,pw);
  bool hit=false;if(done)Ui.Text(px+pw-190,py+20,"Vostro",18,Ui.Mint,true,TextAnchor.MiddleCenter,140);else hit=Ui.Button(px+pw-186,py+15,136,42,price>0?Ui.Money(price):"Scegli",can&&sim.Cash>=price,Ui.Gold);py+=82;return hit;
 }
 void Page(){
  if(panel.StartsWith("rob:")){Robbery(panel.Substring(4));return;}
  if(panel.StartsWith("shop:")){string s=panel.Substring(5);if(Shelves.Shops.ContainsKey(s)){ShopPage(s);return;}Window("Gioielli","Aperto fino alle 20",700,300);
   Offer("Collana di diamanti","Vetro spesso, allarme nuovo. Non è per voi. Non ancora.",25000,false,false,"Showcase");if(Offer("Mani svelte","Con il commesso davanti il sospetto sale molto",0,false,sim.CanRob(s)))Show("rob:"+s);return;}
  if(Fitting){FitPage(panel=="barber");return;}
  if(panel.StartsWith("venue:")){VenuePage(panel.Substring(6));return;}if(panel.StartsWith("dock:")){DockPage(panel.Substring(5));return;}if(panel.StartsWith("bus:")){BusPage(panel.Substring(4));return;}if(panel=="deal"){DealPage();return;}
  switch(panel){
   case "desk":Window("La caverna","Umida, sporca, vostra",700,466);
    if(Offer("Letto vero","Il sonno abbassa il sospetto il doppio",Sim.Price["bed1"],sim.Has("bed1"),true,"Bed"))Send("buy bed1");if(Offer("Stufa e luce","Calda contro il gocciolio",Sim.Price["light1"],sim.Has("light1"),true,"Stove"))Send("buy light1");
    if(Offer("Cassaforte","Dimezza multe e sequestri",Sim.Price["safe1"],sim.Has("safe1"),true,"Safe"))Send("buy safe1");if(Offer("Compare per oggi","Un finto cliente: puntate più alte del 50%",Sim.Price["compare"],sim.Has("compare"),true,"cups"))Send("buy compare");break;
   case "pawn":Window("Banco dei pegni","Sopra il bancone nessuna domanda, sotto nessuna risposta",760,690);
    if(!sim.HasPhone&&Offer("Il telefono di tuo zio","Rubrica piena, credito finito, batteria eterna",Sim.Price["phone"],false,true,"telefono")&&Send("buy phone")){Sound.Play("telefono",.9f);Tell("Premi T per aprire il telefono");}
    if(Offer("Skateboard usato","Si sale dalla barra in basso. Più veloce che a piedi",Sim.Price["skate"],sim.Has("skate"),true,"Skateboard"))Send("buy skate");
    if(Offer("Vendi la merce",sim.Loot>0?"Vale "+Ui.Money(sim.Loot)+", ne paga il "+Mathf.RoundToInt(sim.FenceShare*100)+"%":"Non avete merce",0,false,sim.Loot>0,"loot"))Send("fence");
    if(Offer("Piede di porco","Apre i negozi dopo la chiusura",Sim.Price["crowbar"],sim.Held("crowbar")>0,true,"crowbar"))Send("buy crowbar");
    if(Offer("Tagliavetro",sim.Mine.Any()?"Per vetrine che non si rompono":"Solo ai clienti con un'attività vera",Sim.Price["cutter"],sim.Held("cutter")>0,sim.Mine.Any(),"cutter"))Send("buy cutter");
    if(Offer("Una buona parola","Il sospetto scende del 30%",sim.BribeCost,false,sim.Heat>.05f,"cash"))Send("bribe");break;
   case "cars":Window("Auto Sprint","Consegna e colore si scelgono dal Garage sul telefono",740,566);
    foreach(var (id,n,d) in Phone.Rides)if(Offer(n,d,Sim.Price[id],sim.Has(id),true,id)&&Send("buy "+id))Tell("È vostro. Apri il telefono, app Garage");break;
   case "slot":SlotPage();break;case "roulette":RoulettePage();break;case "blackjack":BlackjackPage();break;case "baccarat":BaccaratPage();break;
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
 // ---------------------------------------------------------------- casinò rivale
 void Bets(float y,bool locked){
  Ui.Text(px+36,y+9,"Puntata",17,Ui.Soft,true);int[] v={5,10,25,50,100,250};
  for(int i=0;i<v.Length;i++){float x=px+124+i*62;bool on=bet==v[i];float up=on?5:0;var c=(Color)new Color32[]{new(196,60,52,255),new(52,104,176,255),new(48,134,86,255),new(38,38,44,255),new(110,74,154,255),new(210,140,50,255)}[i];
   Ui.Panel(x,y+4,50,50,new Color(0,0,0,.35f),25);Ui.Panel(x,y-up,50,50,c,25);var old=GUI.matrix;for(int k=0;k<8;k++){GUI.matrix=old*Matrix4x4.TRS(new Vector3(x+25,y-up+25,0),Quaternion.Euler(0,0,k*45),Vector3.one);Ui.Panel(-4,-25,8,6,Ui.Ivory,1);}GUI.matrix=old;
   Ui.Panel(x+8,y-up+8,34,34,Color.Lerp(c,Color.black,.22f),17);if(on)Ui.Frame(x-4,y-up-4,58,58,Ui.Gold,29,2.5f);Ui.Text(x,y-up+11,v[i].ToString(),16,Color.white,true,TextAnchor.MiddleCenter,50,false);if(!locked&&Ui.Tap(x,y-6,50,60))bet=v[i];}
 }
 void Outcome(float y){if(outcome!=null)Ui.Text(px,y,outcome,26,outcome.IndexOf("vinci",System.StringComparison.OrdinalIgnoreCase)>=0?Ui.Mint:Ui.Amber,true,TextAnchor.MiddleCenter,pw);}
 void SlotPage(){
  Window("Slot","Tre uguali pagano, due 7 pagano 6 volte",600,486);
  for(int i=0;i<3;i++){
   float x=px+72+i*158;Ui.Panel(x,py,140,150,Ui.Gold,16);Ui.Panel(x+6,py+6,128,138,new Color32(248,244,232,255),12);
   int s=spin>=0&&spin<.8f+i*.55f?(int)(Time.unscaledTime*19+i*2)%6:reels[i];
   if(s==0)Ui.Text(x,py+24,"7",86,new Color32(208,42,40,255),true,TextAnchor.MiddleCenter,140);else if(s==1){Ui.Panel(x+18,py+53,104,44,new Color32(30,32,38,255),8);Ui.Text(x,py+55,"BAR",30,Ui.Gold,true,TextAnchor.MiddleCenter,140);}
   else if(s==2)Ui.Text(x,py+24,"$",82,new Color32(44,132,82,255),true,TextAnchor.MiddleCenter,140);else Ui.SuitAt(x+32,py+37,76,s==3?0:s==4?2:3);
  }
  Outcome(py+166);Bets(py+216,spin>=0);if(Ui.Primary(px+36,py+286,pw-72,52,"Tira la leva",spin<0&&sim.Cash>0,21)&&Stake()){reels=Games.Spin(luck);spin=0;Sound.Play("slot",.8f);}
 }
 void RoulettePage(){
  Window("Roulette","Numero singolo 36 a 1, dozzine 3, semplici 2",1080,602);bool on=spin>=0;Ui.Wheel(px+36,py+6,330,wheelAt,ballAt);
  float gx=px+400,gy=py;
  bool Cell(float x,float y,float w,float h,string label,string id,Color c){Ui.Panel(x,y,w,h,c,6);if(choice==id)Ui.Frame(x,y,w,h,Ui.Gold,6,4);Ui.Text(x,y+(h-26)/2,label,16,Color.white,true,TextAnchor.MiddleCenter,w);return !on&&GUI.Button(new Rect(x,y,w,h),GUIContent.none,GUIStyle.none);}
  var red=(Color)new Color32(172,42,42,255);var black=(Color)new Color32(34,35,41,255);var green=(Color)new Color32(34,112,74,255);
  if(Cell(gx,gy,44,152,"0","n0",green))choice="n0";
  for(int n=1;n<=36;n++){int c=(n-1)/3,r=2-(n-1)%3;if(Cell(gx+50+c*48,gy+r*52,44,48,n.ToString(),"n"+n,Games.Red(n)?red:black))choice="n"+n;}
  for(int i=0;i<3;i++)if(Cell(gx+50+i*192,gy+160,188,42,new[]{"1ª dozzina","2ª dozzina","3ª dozzina"}[i],"d"+(i+1),green))choice="d"+(i+1);
  string[] ids={"rosso","nero","pari","dispari"};for(int i=0;i<4;i++)if(Cell(gx+50+i*144,gy+208,140,42,new[]{"Rosso","Nero","Pari","Dispari"}[i],ids[i],i==0?red:i==1?black:green))choice=ids[i];
  Outcome(py+356);px+=364;Bets(py+280,on);px-=364;
  if(Ui.Primary(px+36,py+410,pw-72,52,"Lancia la pallina",!on&&sim.Cash>0,21)&&Stake()){landed=luck.Next(37);ballGoal=System.Array.IndexOf(Games.Wheel,landed)*360f/37;spin=0;Sound.Play("roulette",.8f);}
 }
 void Row(List<int> h,float x,float y,bool hide){for(int i=0;i<h.Count;i++)Ui.Card(x+i*(h.Count>5?52:92),y,h[i],hide&&i==1);}
 void BlackjackPage(){
  Window("Blackjack","Il banco sta su 17. Blackjack paga 3 a 2",760,606);Ui.Panel(px+28,py,pw-56,300,new Color32(26,92,62,255),18);Ui.Frame(px+34,py+6,pw-68,288,Ui.Gold,14,2);
  if(hand!=null){
   Row(hand.Dealer,px+170,py+16,!hand.Done);Row(hand.Player,px+170,py+162,false);
   Ui.Text(px+52,py+56,"Banco "+(hand.Done?Blackjack.Total(hand.Dealer).ToString():""),19,Ui.Ivory,true);Ui.Text(px+52,py+204,"Voi "+Blackjack.Total(hand.Player),19,Ui.Ivory,true);
  }
  if(hand!=null&&hand.Done&&stage==1){stage=2;int back=bet*hand.HalfReturn()/2,put=bet*(hand.Doubled?2:1);Payout(back,back>put?"Vinci $"+(back-put):back==put?"Pari, puntata resa":"Vince il banco");}
  Outcome(py+308);
  if(hand==null||hand.Done){Bets(py+350,false);if(Ui.Primary(px+36,py+414,pw-72,52,"Dai le carte",sim.Cash>0,21)&&Stake()){shoe??=new Shoe(luck);hand=new Blackjack(shoe);Sound.Play("carta",.8f);stage=1;}}
  else{float w=(pw-96)/3;if(Ui.Button(px+36,py+414,w,52,"Carta")){hand.Hit();Sound.Play("carta",.8f);}if(Ui.Button(px+48+w,py+414,w,52,"Stai"))hand.Stand();if(Ui.Button(px+60+2*w,py+414,w,52,"Raddoppia",hand.Player.Count==2&&sim.Cash>=bet,Ui.Amber)&&Send("bet "+bet))hand.Double();}
 }
 void BaccaratPage(){
  Window("Baccarat","Punto 1 a 1, banco 0,95, pari 8 a 1",820,540);Ui.Panel(px+28,py,pw-56,206,new Color32(118,32,46,255),18);Ui.Frame(px+34,py+6,pw-68,194,Ui.Gold,14,2);
  Ui.Text(px+60,py+14,"PUNTO "+(deal!=null?Baccarat.Total(deal.Punto).ToString():""),20,Ui.Ivory,true);Ui.Text(px+pw/2+30,py+14,"BANCO "+(deal!=null?Baccarat.Total(deal.Banco).ToString():""),20,Ui.Ivory,true);
  if(deal!=null){Row(deal.Punto,px+60,py+56,false);Row(deal.Banco,px+pw/2+30,py+56,false);}
  Outcome(py+216);string[] n={"Punto","Banco","Pari"};for(int i=0;i<3;i++)if(Ui.Button(px+36+i*252,py+262,240,44,n[i],true,side==i?Ui.Gold:Ui.Mint))side=i;
  Ui.Text(px+36,py+312,"Puntate su "+n[side],15,Ui.Gold,true);Bets(py+340,false);
  if(Ui.Primary(px+570,py+338,214,50,"Dai le carte",sim.Cash>0,19)&&Stake()){shoe??=new Shoe(luck);deal=new Baccarat(shoe);Sound.Play("carta",.8f);int back=bet*deal.Return20(side)/20;Payout(back,n[deal.Winner]+(back>bet?"  ·  vinci $"+(back-bet):back==bet?"  ·  puntata resa":"  ·  perdi $"+bet));}
 }
}
}
