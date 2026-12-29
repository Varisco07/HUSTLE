using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>HUD, lobby, negozi, gestione e giochi del casinò rivale.</summary>
public partial class Town {
 string panel;float shown,moved,panelAge;int lastCash=-1;float cashAge=9;int cashDelta;
 int bet=10,stage;string choice="rosso",outcome;int[] reels={0,0,0};float spin=-1,wheelAt,ballAt,ballGoal;int landed;
 Blackjack hand;Baccarat deal;int side;Shoe shoe;readonly System.Random luck=new System.Random();
 bool typing;string address="127.0.0.1";int lobbyPage;
 public void Show(string id){panel=id;panelAge=0;stage=0;outcome=null;hand=null;deal=null;spin=-1;player.busy=true;}
 void Close(){
  if(spin>=0||panel=="blackjack"&&hand!=null&&!hand.Done)return; // la giocata aperta va conclusa
  panel=null;player.busy=false;
 }
 void PanelTick(float dt){
  panelAge+=dt;
  if(panel.StartsWith("rob:")){
   if(stage==1&&panelAge>4.2f){string shop=panel.Substring(4);panel=null;player.busy=false;if(!Send("rob "+shop))Tell("Non c'è più niente da prendere.");}
   return;
  }
  if(spin<0)return;spin+=dt;
  if(panel=="slot"&&spin>2.1f){spin=-1;int k=Games.Slot(reels);Payout(bet*k,k>0?"Tre rulli  ·  "+(k==1?"puntata resa":"vinci $"+bet*k):"Niente da fare");}
  if(panel=="roulette"){
   float t=Mathf.Clamp01(spin/4.6f),k=1-Mathf.Pow(1-t,3);wheelAt=Mathf.Repeat(wheelAt-dt*70*(1-t),360);
   ballAt=Mathf.Lerp(0,1440,k)+wheelAt+ballGoal;
   if(t>=1){spin=-1;int m=Games.Roulette(choice,landed);Payout(bet*m,landed+(landed==0?" verde":Games.Red(landed)?" rosso":" nero")+(m>0?"  ·  vinci $"+bet*m:"  ·  perdi $"+bet));}
  }
 }
 void Payout(int value,string text){outcome=text;if(value>0)Send("win "+value);}
 bool Stake(){bet=Mathf.Min(bet,sim.Cash);if(bet<=0||!Send("bet "+bet)){outcome="Contanti insufficienti";return false;}outcome=null;return true;}

 // ---------------------------------------------------------------- HUD
 void OnGUI(){
  if(street.hideHud||player.paused&&!Lobbying)return;
  Ui.Begin();
  if(Lobbying){LobbyPage();return;}
  Money();
  if(noteAge<4.5f&&note!=null){
   float a=Mathf.Clamp01(noteAge*5)*Mathf.Clamp01((4.5f-noteAge)*2),w=Ui.Measure(note,19,true)+56,x=(Ui.W-w)/2,y=92-14*(1-a);
   var ink=Ui.Ink;ink.a*=a;var tone=Ui.Ivory;tone.a=a;var bar=Ui.Gold;bar.a=a;Ui.Panel(x,y,w,46,ink,12);Ui.Panel(x+12,y+13,4,20,bar,2);Ui.Text(x,y+8,note,19,tone,true,TextAnchor.MiddleCenter,w);
  }
  if(driving){
   Ui.Panel(Ui.W/2-90,Ui.H-92,180,58,Ui.Ink,14);Ui.Text(Ui.W/2-90,Ui.H-90,Mathf.RoundToInt(Mathf.Abs(rideSpeed)*3.6f)+" km/h",27,Ui.Ivory,true,TextAnchor.MiddleCenter,180);
   Ui.Key(30,Ui.H-60,"E","Scendi");return;
  }
  if(panel!=null){Page();return;}
  if(player.seated||player.busy)return;
  string prompt=street.NearTable?null:Prompt();
  if(prompt!=null){float w=Ui.Measure(prompt,17,true)+82;Ui.Panel(Ui.W/2-w/2,Ui.H-90,w,47,Ui.Ink,11);Ui.Key(Ui.W/2-w/2+20,Ui.H-80,"E",prompt);}
  foreach(var p in city.plan.places)if((player.transform.position-new Vector3(p.x,player.transform.position.y,p.z)).sqrMagnitude<12&&!sim.ShopOpen(p.id)&&p.w>0)Door(p);
 }
 void Door(Layout.Place p){
  bool own=p.id=="laundry"||p.id=="fortuna";
  string s=p.id=="fortuna"&&!sim.Has("fortuna")?"IN VENDITA  ·  Sala Fortuna $"+Sim.Price["fortuna"]:p.title+"  ·  chiuso";
  float w=Ui.Measure(s,18,true)+40;Ui.Panel(Ui.W/2-w/2,Ui.H*.62f,w,42,Ui.Ink,11);Ui.Text(Ui.W/2-w/2,Ui.H*.62f+7,s,18,Ui.Amber,true,TextAnchor.MiddleCenter,w);
  bool buy=p.id=="fortuna"&&!sim.Has("fortuna"),force=!own&&sim.CanRob(p.id);
  if(!buy&&!force)return;
  float y=Ui.H-90;string label=buy?"Compra il locale":"Forza la serratura";float k=Ui.Measure(label,17,true)+82;Ui.Panel(Ui.W/2-k/2,y,k,47,Ui.Ink,11);Ui.Key(Ui.W/2-k/2+20,y+10,"E",label);
  if(Event.current.type==EventType.Repaint&&player.Read().use&&near==null){if(buy)Send("buy fortuna");else Show("rob:"+p.id);}
 }
 /// <summary>Cassa, sospetto, ora, tempo e obiettivo in un solo blocco leggibile.</summary>
 void Money(){
  if(lastCash<0){lastCash=sim.Cash;shown=sim.Cash;}
  if(sim.Cash!=lastCash){int d=sim.Cash-lastCash;cashDelta=cashAge<1.2f&&Mathf.Sign(d)==Mathf.Sign(cashDelta)?cashDelta+d:d;lastCash=sim.Cash;cashAge=0;}
  if(Event.current.type==EventType.Repaint){cashAge+=Time.unscaledDeltaTime;shown=Mathf.MoveTowards(shown,sim.Cash,Mathf.Max(40,Mathf.Abs(sim.Cash-shown)*4)*Time.unscaledDeltaTime);}
  string cash=Mathf.RoundToInt(shown).ToString("N0",System.Globalization.CultureInfo.GetCultureInfo("it-IT"));
  float pulse=Mathf.Clamp01(1-cashAge*2.2f),w=Mathf.Max(236,Ui.Measure(cash,36,true)+122);var tone=cashDelta>=0?Ui.Mint:Ui.Loss;
  Ui.Panel(24,22,w,94,Ui.Ink,16);Ui.Frame(24,22,w,94,Color.Lerp(Ui.Line,tone,pulse),16);
  // mazzetta con fascetta
  for(int i=2;i>=0;i--){Ui.Panel(40+i*3,42-i*4,48,27,new Color32((byte)(52+i*12),(byte)(116+i*14),(byte)(82+i*10),255),4);}
  Ui.Frame(44,46,40,19,new Color(1,1,1,.32f),3,1);Ui.Panel(58,42,12,27,Ui.Ivory,1);Ui.Text(40,41,"$",17,new Color32(36,84,60,255),true,TextAnchor.MiddleCenter,48,false);
  Ui.Text(104,30,cash,36,Color.Lerp(Ui.Ivory,tone,pulse),true);
  Ui.Text(40,82,"SOSPETTO",11,new Color(1,1,1,.62f),true);Ui.Panel(106,91,w-98,7,new Color(1,1,1,.13f),4);
  Ui.Panel(106,91,(w-98)*Mathf.Max(.02f,sim.Heat),7,sim.Heat>.75f?Ui.Loss:sim.Heat>.5f?Ui.Amber:Ui.Mint,4);
  if(cashAge<1.9f&&cashDelta!=0){var c=tone;c.a=Mathf.Clamp01((1.9f-cashAge)*2);string s=(cashDelta>0?"+ $":"− $")+Mathf.Abs(cashDelta);float k=Ui.Measure(s,24,true)+28;var b=Ui.Ink;b.a*=c.a;float x=w+36+Mathf.Min(12,cashAge*40);Ui.Panel(x,30,k,40,b,12);Ui.Text(x,34,s,24,c,true,TextAnchor.MiddleCenter,k);}
  if(sim.Loot>0)Tag(24,124,"Merce $"+sim.Loot,Ui.Amber);
  float r=Ui.W-232;if(player.seated||monte.Seated)return;
  Ui.Panel(r,22,208,64,Ui.Ink,16);Ui.Text(r+18,28,sim.Clock,27,Ui.Ivory,true);
  Ui.Text(r+92,31,"Giorno "+sim.Day,16,Ui.Ivory,true,TextAnchor.MiddleRight,98);Ui.Text(r+18,57,weather.sky.ToString(),14,Ui.Mint);Ui.Text(r+92,57,sim.Night?"Notte":"Giorno",14,sim.Night?Ui.Amber:Ui.Ivory,false,TextAnchor.MiddleRight,98);
  if(coop.Online)Tag(r,94,coop.Label,Ui.Mint);
  if(panel!=null||driving)return;
  string goal=sim.Goal();float g=Ui.Measure(goal,16)+44;Ui.Panel(24,Ui.H-66,g,42,Ui.Ink,12);Ui.Panel(38,Ui.H-54,5,18,Ui.Gold,2);Ui.Text(54,Ui.H-59,goal,16,Ui.Ivory,false,TextAnchor.MiddleLeft,g);
 }
 static void Tag(float x,float y,string s,Color c){float w=Ui.Measure(s,15,true)+26;Ui.Panel(x,y,w,30,Ui.Ink,10);Ui.Text(x,y+3,s,15,c,true,TextAnchor.MiddleCenter,w);}

 // ---------------------------------------------------------------- lobby
 void LobbyPage(){
  float x=Ui.W*.07f,y=Ui.H*.09f;Ui.Panel(0,0,Ui.W*.46f+40,Ui.H,new Color(.02f,.03f,.035f,.72f),0);
  Ui.Text(x,y,"HUSTLE",84,Ui.Ivory,true,TextAnchor.MiddleLeft,600);Ui.Text(x+4,y+98,"PARTI DA ZERO.   DIVENTI IL BANCO.",15,Ui.Gold,true,TextAnchor.MiddleLeft,600);y+=150;
  if(lobbyPage==0){
   Ui.Text(x,y,"Il tuo omino",22,Ui.Ivory,true);Ui.Text(x+250,y+2,"Nome",16,Ui.Ivory);
   Ui.Panel(x+306,y-1,176,34,new Color(1,1,1,.09f),8);GUI.SetNextControlName("nome");
   nick=Field(new Rect(x+316,y+3,160,28),nick,14);y+=48;
   bool changed=false;
   int Pick(string label,int v,int n,string value){
    Ui.Text(x,y+5,label,17,Ui.Ivory);Ui.Text(x+190,y+5,value,17,Ui.Mint,true,TextAnchor.MiddleCenter,210);
    if(Ui.Button(x+150,y,36,36,"‹")){v=(v+n-1)%n;changed=true;}if(Ui.Button(x+404,y,36,36,"›")){v=(v+1)%n;changed=true;}y+=43;return v;
   }
   look.skin=Pick("Carnagione",look.skin,Look.Skins.Length,"Tono "+(look.skin+1));look.hair=Pick("Testa",look.hair,Look.HairNames.Length,Look.HairNames[look.hair]);
   look.shade=Pick("Colore capelli",look.shade,Look.Shades.Length,"Tinta "+(look.shade+1));look.face=Pick("Viso",look.face,Look.Faces.Length,Look.Faces[look.face]);
   look.extra=Pick("Accessorio",look.extra,Look.Extras.Length,Look.Extras[look.extra]);look.style=Pick("Vestito",look.style==2?0:look.style,Look.Styles.Length,Look.Styles[look.style]);
   if(look.style==2)look.style=3; // il completo si compra da Eleganza
   look.top=Pick("Colore sopra",look.top,Look.Tops.Length,"Tinta "+(look.top+1));look.pants=Pick("Colore sotto",look.pants,Look.Bottoms.Length,"Tinta "+(look.pants+1));
   if(changed&&model)model.Build(look);y+=8;
   if(Ui.Button(x,y,440,50,"Avanti",true,Ui.Gold,21))lobbyPage=1;
   return;
  }
  Ui.Text(x,y,"Lobby  ·  "+nick,22,Ui.Ivory,true);y+=52;bool saved=System.IO.File.Exists(File_);
  if(!coop.Online){
   if(Ui.Button(x,y,440,50,"Continua la partita",saved,Ui.Gold,20)&&Resume())Launch();y+=60;
   if(Ui.Button(x,y,440,50,saved?"Nuova partita (sostituisce il salvataggio)":"Nuova partita",true,Ui.Mint,20))Launch();y+=76;
   Ui.Text(x,y,"Insieme, fino a 4, sulla stessa rete",18,Ui.Ivory,true);y+=38;
   if(Ui.Button(x,y,440,46,"Ospita la partita")){if(saved)Resume();coop.Host();}y+=56;
   Ui.Panel(x,y,210,42,new Color(1,1,1,.09f),8);address=Field(new Rect(x+12,y+7,190,28),address,40);
   if(Ui.Button(x+222,y-2,218,46,"Entra a questo indirizzo"))coop.Join(address);y+=58;
  }else{
   Ui.Text(x,y,coop.Label,18,Ui.Mint,true);y+=34;foreach(var n in coop.Names()){Ui.Text(x+8,y,"•  "+n,18,Ui.Ivory);y+=30;}y+=14;
   if(!coop.Guest){Ui.Text(x,y,"Indirizzo da dare agli amici: "+coop.LocalAddress,16,Ui.Ivory);y+=40;}
   if(Ui.Button(x,y,440,50,coop.Guest?"Entra in città":"Inizia",!coop.Guest||coop.Ready,Ui.Gold,21))Launch();y+=62;
   if(Ui.Button(x,y,210,42,"Lascia la lobby",true,Ui.Loss))coop.Stop();y+=50;
  }
  if(coop.Error!=null)Ui.Text(x,y,coop.Error,16,Ui.Loss,false,TextAnchor.MiddleLeft,520);
  if(Ui.Button(x,Ui.H-84,150,40,"Indietro")){lobbyPage=0;}
  if(Ui.Button(x+290,Ui.H-84,150,40,"Esci",true,Ui.Loss))Application.Quit();
 }
 GUIStyle fieldStyle;
 string Field(Rect r,string value,int max){
  fieldStyle??=new GUIStyle(GUI.skin.label){font=Resources.Load<Font>("Lato-Bold"),fontSize=18,alignment=TextAnchor.MiddleLeft};fieldStyle.normal.textColor=fieldStyle.focused.textColor=fieldStyle.hover.textColor=Ui.Ivory;
  // ; e spazi separano i campi nei messaggi di rete
  return GUI.TextField(r,value??"",max,fieldStyle).Replace(";","").Replace("|","").Replace("\n","");
 }

 // ---------------------------------------------------------------- pannelli
 float px,py,pw;
 void Window(string title,string sub,float w,float h){
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(0,0,0,.42f),0);pw=w;px=(Ui.W-w)/2;py=(Ui.H-h)/2+10;
  Ui.Panel(px,py,w,h,Ui.Deep,20);Ui.Frame(px,py,w,h,Ui.Line,20);Ui.Panel(px+28,py+26,5,38,Ui.Gold,2);
  Ui.Text(px+46,py+18,title,28,Ui.Ivory,true,TextAnchor.MiddleLeft,w);Ui.Text(px+46,py+54,sub,15,new Color(1,1,1,.66f),false,TextAnchor.MiddleLeft,w);
  if(Ui.Button(px+w-104,py+22,76,34,"Esc",true,Ui.Loss,15))Close();py+=96;
 }
 bool Offer(string title,string detail,int price,bool done,bool can=true){
  Ui.Panel(px+28,py,pw-56,58,new Color(1,1,1,.045f),12);Ui.Text(px+48,py+5,title,18,Ui.Ivory,true,TextAnchor.MiddleLeft,pw);Ui.Text(px+48,py+30,detail,14,new Color(1,1,1,.62f),false,TextAnchor.MiddleLeft,pw);
  bool hit=false;if(done)Ui.Text(px+pw-190,py+13,"Vostro",17,Ui.Mint,true,TextAnchor.MiddleCenter,140);else hit=Ui.Button(px+pw-190,py+9,140,40,price>0?"$"+price.ToString("N0"):"Scegli",can&&sim.Cash>=price,Ui.Gold);
  py+=66;return hit;
 }
 void Page(){
  if(panel.StartsWith("rob:")){Robbery(panel.Substring(4));return;}
  if(panel.StartsWith("shop:")){string s=panel.Substring(5);Window(s=="jewel"?"Gioielli":"Minimarket","Aperto fino alle 20",640,270);
   if(s=="market"&&Offer("Bibita e panino","Una pausa: il sospetto cala un poco",3,false))Send("coffee");
   if(s=="jewel")Offer("Collana di diamanti","Non è per voi. Non ancora.",25000,false,false);
   if(Offer("Mani svelte","Con il commesso davanti il sospetto sale molto",0,false,sim.CanRob(s)))Show("rob:"+s);return;}
  switch(panel){
   case "desk":Window("La caverna","Umida, sporca, vostra",660,400);
    if(Offer("Letto vero","Dormire abbassa il sospetto il doppio",Sim.Price["bed1"],sim.Has("bed1")))Send("buy bed1");
    if(Offer("Stufa e luce","Calda contro il gocciolio",Sim.Price["light1"],sim.Has("light1")))Send("buy light1");
    if(Offer("Cassaforte","Dimezza multe e sequestri",Sim.Price["safe1"],sim.Has("safe1")))Send("buy safe1");
    if(Offer("Compare per oggi","Un finto cliente: puntate più alte del 50%",Sim.Price["compare"],sim.Has("compare")))Send("buy compare");break;
   case "laundry":Window("Lavanderia","Davanti il bucato, dietro il resto",680,380);
    if(Offer("Lavanderia","$14 l'ora dalle 7 alle 21, guadagno pulito",Sim.Price["laundry"],sim.Has("laundry")))Send("buy laundry");
    if(Offer("Sala sul retro","$38–62 l'ora, ma il sospetto cresce",Sim.Price["backroom"],sim.Has("backroom"),sim.Has("laundry")))Send("buy backroom");
    Shift();break;
   case "fortuna":Hall();break;
   case "pawn":Window("Banco dei pegni","Nessuna domanda",640,270);
    if(Offer("Vendi la merce",sim.Loot>0?"Valore $"+sim.Loot+", ne paga il 70%":"Non avete merce",0,false,sim.Loot>0))Send("fence");
    if(Offer("Una buona parola","Il sospetto scende del 30%",60+(int)(sim.Heat*340),false,sim.Heat>.05f))Send("bribe");break;
   case "fashion":Window("Eleganza","Lo stesso omino, un altro vestito",640,470);
    var wear=new (string,string,int,Look)[]{("Completo e cravatta","Da titolare",480,Dress(2,9,3,look.hair)),("Fedora e completo bordeaux","Da vecchia scuola",760,Dress(2,8,3,7)),("Maglia di città","Pulita, sobria",90,Dress(1,6,0,look.hair)),("Gonna e felpa nuova","Comoda",110,Dress(5,4,1,look.hair)),("Occhiali scuri","Anche di notte",60,Shades())};
    foreach(var (n,d,c,l) in wear)if(Offer(n,d,c,l.Pack()==look.Pack())&&Send("pay "+c)){look=l;PlayerPrefs.SetString("look",look.Pack());Tell("Vi guardano già in un altro modo.");}break;
   case "cars":Window("Auto Sprint","Si guida con WASD, Spazio frena, E per scendere",660,336);
    foreach(var (id,n,d) in new[]{("CarCity","Utilitaria","Piccola, parte sempre"),("CarClassic","Granturismo d'epoca","Vernice verde bottiglia"),("CarSport","Sprint GT","Si vede che siete arrivati")}){
     if(sim.Has(id)){if(Offer(n,d,0,false)){Deliver(id,new Vector3(24,0,63.8f),90);Tell("L'auto vi aspetta davanti, sul Viale.");Close();}}else if(Offer(n,d,Sim.Price[id],false))Send("buy "+id);}break;
   case "slot":SlotPage();break;case "roulette":RoulettePage();break;case "blackjack":BlackjackPage();break;case "baccarat":BaccaratPage();break;
  }
 }
 Look Dress(int style,int top,int pants,int hair){var l=look;l.style=style;l.top=top;l.pants=pants;l.hair=hair;return l;}
 Look Shades(){var l=look;l.extra=2;return l;}
 void Shift(){
  Ui.Text(px+48,py+10,"Stanotte",18,Ui.Ivory,true);
  if(Ui.Button(px+170,py+4,210,42,"Si resta aperti",!sim.NightShift,Ui.Amber))Send("shift 1");if(Ui.Button(px+394,py+4,210,42,"Si chiude",sim.NightShift,Ui.Mint))Send("shift 0");py+=60;
 }
 void Hall(){
  Window("Sala Fortuna","Incasso attuale $"+Mathf.RoundToInt(sim.Rate())+" l'ora   ·   Paghe $"+sim.Staff.Sum(w=>w.Wage)+" al giorno",1060,680);float top=py,left=px;pw=560;
  foreach(var (id,n,d) in new[]{("slot","Slot machine","$12 l'ora, nessun personale"),("blackjack","Tavolo da blackjack","$32 l'ora con croupier"),("roulette","Roulette","$46 l'ora con croupier"),("baccarat","Baccarat","$40 l'ora con croupier"),("bar","Bancone bar","$14 l'ora, invoglia a restare"),("decor","Arredo","Ogni pezzo vale +8% in sala")})
   if(Offer(n+"   "+sim.Number(id)+"/"+Sim.Room[id],d,Sim.Price[id],false,sim.Number(id)<Sim.Room[id]))Send("buy "+id);
  Shift();
  float x=left+580,y=top;Ui.Text(x,y,"Personale  "+sim.Staff.Count+"/8",19,Ui.Ivory,true);y+=36;
  for(int i=0;i<sim.Staff.Count;i++){var w=sim.Staff[i];Ui.Text(x,y,w.Name+"  ·  "+w.Role,16,Ui.Ivory,true);Ui.Text(x+210,y,w.Trait,15,Trait(w));if(Ui.Button(x+352,y-1,92,27,"Congeda",true,Ui.Loss,13)){Send("fire "+i);break;}y+=32;}
  if(sim.Staff.Count==0){Ui.Text(x,y,"Nessuno. I tavoli aspettano un croupier.",15,new Color(1,1,1,.6f));y+=32;}
  y=top+310;Ui.Text(x,y,"Oggi si presentano",19,Ui.Ivory,true);y+=36;
  for(int i=0;i<sim.Candidates.Count;i++){var w=sim.Candidates[i];Ui.Panel(x-10,y-4,460,54,new Color(1,1,1,.045f),10);Ui.Text(x,y-1,w.Name+"  ·  "+w.Role,16,Ui.Ivory,true);Ui.Text(x,y+21,w.Trait,14,Trait(w));
   if(Ui.Button(x+308,y+3,130,38,"$"+w.Wage+" al dì",sim.Cash>=w.Wage&&sim.Staff.Count<8,Ui.Gold,15)){Send("hire "+i);break;}y+=62;}
 }
 static Color Trait(Worker w)=>w.Trait=="Pigro"||w.Trait=="Mano lesta"?Ui.Loss:Ui.Mint;
 void Robbery(string shop){
  bool shut=!sim.ShopOpen(shop);Window(shut?"Serratura":"Mani svelte",shut?"Di notte si nota meno":"Il commesso è lì davanti",560,250);
  if(!sim.CanRob(shop)){Ui.Text(px+48,py,"Scaffali vuoti: riprova fra un giorno o due.",17,Ui.Amber);return;}
  if(stage==0){Ui.Text(px+48,py,shut?"Il sospetto salirà di circa il 20%.":"Il sospetto salirà di circa il 36%.",17,Ui.Ivory);if(Ui.Button(px+48,py+48,220,46,"Procedi",true,Ui.Amber)){stage=1;panelAge=0;}}
  else{Ui.Panel(px+48,py+22,pw-96,14,new Color(1,1,1,.12f),7);Ui.Panel(px+48,py+22,(pw-96)*Mathf.Clamp01(panelAge/4.2f),14,Ui.Amber,7);Ui.Text(px+48,py+48,"Riempi la borsa…",17,Ui.Ivory,true);}
 }
 // ---------------------------------------------------------------- casinò rivale
 void Bets(float y,bool locked){
  Ui.Text(px+36,y+9,"Puntata",17,Ui.Ivory,true);int[] v={5,10,25,50,100,250};
  for(int i=0;i<v.Length;i++){float x=px+118+i*66;bool on=bet==v[i];Ui.Panel(x,y,46,46,on?Ui.Gold:new Color32(60,70,78,255),23);Ui.Panel(x+6,y+6,34,34,new Color32[]{new(196,60,52,255),new(52,104,176,255),new(48,134,86,255),new(38,38,44,255),new(110,74,154,255),new(210,140,50,255)}[i],17);
   Ui.Text(x,y+9,v[i].ToString(),15,Color.white,true,TextAnchor.MiddleCenter,46);if(!locked&&GUI.Button(new Rect(x,y,46,46),GUIContent.none,GUIStyle.none))bet=v[i];}
 }
 void Outcome(float y){if(outcome!=null)Ui.Text(px,y,outcome,24,outcome.Contains("vinci")||outcome.Contains("Vinci")?Ui.Mint:Ui.Amber,true,TextAnchor.MiddleCenter,pw);}
 void SlotPage(){
  Window("Slot","Tre uguali pagano, due 7 pagano 6 volte",600,470);
  for(int i=0;i<3;i++){
   float x=px+72+i*158;Ui.Panel(x,py,140,150,Ui.Gold,16);Ui.Panel(x+6,py+6,128,138,new Color32(248,244,232,255),12);
   int s=spin>=0&&spin<.8f+i*.55f?(int)(Time.unscaledTime*19+i*2)%6:reels[i];
   if(s==0)Ui.Text(x,py+24,"7",86,new Color32(208,42,40,255),true,TextAnchor.MiddleCenter,140);else if(s==1){Ui.Panel(x+18,py+53,104,44,new Color32(30,32,38,255),8);Ui.Text(x,py+55,"BAR",30,Ui.Gold,true,TextAnchor.MiddleCenter,140);}
   else if(s==2)Ui.Text(x,py+24,"$",82,new Color32(44,132,82,255),true,TextAnchor.MiddleCenter,140);else Ui.SuitAt(x+32,py+37,76,s==3?0:s==4?2:3);
  }
  Outcome(py+166);Bets(py+216,spin>=0);if(Ui.Button(px+36,py+286,pw-72,52,"Tira la leva",spin<0&&sim.Cash>0,Ui.Gold,21)&&Stake()){reels=Games.Spin(luck);spin=0;}
 }
 void RoulettePage(){
  Window("Roulette","Numero singolo 36 a 1, dozzine 3, semplici 2",1080,590);bool on=spin>=0;Ui.Wheel(px+36,py+6,330,wheelAt,ballAt);
  float gx=px+400,gy=py;
  bool Cell(float x,float y,float w,float h,string label,string id,Color c){Ui.Panel(x,y,w,h,c,6);if(choice==id)Ui.Frame(x,y,w,h,Ui.Gold,6,4);Ui.Text(x,y+(h-26)/2,label,16,Color.white,true,TextAnchor.MiddleCenter,w);return !on&&GUI.Button(new Rect(x,y,w,h),GUIContent.none,GUIStyle.none);}
  var red=(Color)new Color32(172,42,42,255);var black=(Color)new Color32(34,35,41,255);var green=(Color)new Color32(34,112,74,255);
  if(Cell(gx,gy,44,152,"0","n0",green))choice="n0";
  for(int n=1;n<=36;n++){int c=(n-1)/3,r=2-(n-1)%3;if(Cell(gx+50+c*48,gy+r*52,44,48,n.ToString(),"n"+n,Games.Red(n)?red:black))choice="n"+n;}
  for(int i=0;i<3;i++)if(Cell(gx+50+i*192,gy+160,188,42,new[]{"1ª dozzina","2ª dozzina","3ª dozzina"}[i],"d"+(i+1),green))choice="d"+(i+1);
  string[] ids={"rosso","nero","pari","dispari"};for(int i=0;i<4;i++)if(Cell(gx+50+i*144,gy+208,140,42,new[]{"Rosso","Nero","Pari","Dispari"}[i],ids[i],i==0?red:i==1?black:green))choice=ids[i];
  Outcome(py+356);px+=364;Bets(py+280,on);px-=364;
  if(Ui.Button(px+36,py+410,pw-72,52,"Lancia la pallina",!on&&sim.Cash>0,Ui.Gold,21)&&Stake()){landed=luck.Next(37);ballGoal=System.Array.IndexOf(Games.Wheel,landed)*360f/37;spin=0;}
 }
 void Row(List<int> h,float x,float y,bool hide){for(int i=0;i<h.Count;i++)Ui.Card(x+i*(h.Count>5?52:92),y,h[i],hide&&i==1);}
 void BlackjackPage(){
  Window("Blackjack","Il banco sta su 17. Blackjack paga 3 a 2",760,590);Ui.Panel(px+28,py,pw-56,300,new Color32(26,92,62,255),18);Ui.Frame(px+34,py+6,pw-68,288,Ui.Gold,14,2);
  if(hand!=null){
   Row(hand.Dealer,px+170,py+16,!hand.Done);Row(hand.Player,px+170,py+162,false);
   Ui.Text(px+52,py+56,"Banco "+(hand.Done?Blackjack.Total(hand.Dealer).ToString():""),19,Ui.Ivory,true);Ui.Text(px+52,py+204,"Voi "+Blackjack.Total(hand.Player),19,Ui.Ivory,true);
  }
  if(hand!=null&&hand.Done&&stage==1){stage=2;int back=bet*hand.HalfReturn()/2,put=bet*(hand.Doubled?2:1);Payout(back,back>put?"Vinci $"+(back-put):back==put?"Pari, puntata resa":"Vince il banco");}
  Outcome(py+308);
  if(hand==null||hand.Done){Bets(py+350,false);if(Ui.Button(px+36,py+414,pw-72,52,"Dai le carte",sim.Cash>0,Ui.Gold,21)&&Stake()){shoe??=new Shoe(luck);hand=new Blackjack(shoe);stage=1;}}
  else{float w=(pw-96)/3;if(Ui.Button(px+36,py+414,w,52,"Carta"))hand.Hit();if(Ui.Button(px+48+w,py+414,w,52,"Stai"))hand.Stand();if(Ui.Button(px+60+2*w,py+414,w,52,"Raddoppia",hand.Player.Count==2&&sim.Cash>=bet,Ui.Amber)&&Send("bet "+bet))hand.Double();}
 }
 void BaccaratPage(){
  Window("Baccarat","Punto 1 a 1, banco 0,95, pari 8 a 1",820,560);Ui.Panel(px+28,py,pw-56,206,new Color32(118,32,46,255),18);Ui.Frame(px+34,py+6,pw-68,194,Ui.Gold,14,2);
  Ui.Text(px+60,py+14,"PUNTO "+(deal!=null?Baccarat.Total(deal.Punto).ToString():""),20,Ui.Ivory,true);Ui.Text(px+pw/2+30,py+14,"BANCO "+(deal!=null?Baccarat.Total(deal.Banco).ToString():""),20,Ui.Ivory,true);
  if(deal!=null){Row(deal.Punto,px+60,py+56,false);Row(deal.Banco,px+pw/2+30,py+56,false);}
  Outcome(py+216);string[] n={"Punto","Banco","Pari"};for(int i=0;i<3;i++)if(Ui.Button(px+36+i*252,py+262,240,44,n[i],true,side==i?Ui.Gold:Ui.Mint))side=i;
  Ui.Text(px+36,py+312,"Puntate su "+n[side],15,Ui.Gold,true);Bets(py+340,false);
  if(Ui.Button(px+470+116,py+338,200,50,"Dai le carte",sim.Cash>0,Ui.Gold,19)&&Stake()){shoe??=new Shoe(luck);deal=new Baccarat(shoe);int back=bet*deal.Return20(side)/20;Payout(back,n[deal.Winner]+(back>bet?"  ·  vinci $"+(back-bet):back==bet?"  ·  puntata resa":"  ·  perdi $"+bet));}
 }
}
}
