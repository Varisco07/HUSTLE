using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>HUD, lobby, negozi, gestione e giochi del casinò rivale.</summary>
public partial class Town {
 string panel;float shown,moved,panelAge;int lastCash=-1;float cashAge=9;int cashDelta;
 int bet=10,stage;string choice="rosso",outcome;int[] reels={0,0,0};float spin=-1,wheelAt,ballAt,ballGoal;int landed;
 Blackjack hand;Baccarat deal;int side;Shoe shoe;readonly System.Random luck=new System.Random();
 string address="127.0.0.1";int lobbyPage;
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
  if(Lobbying){LobbyPage();return;}
  if(lastCash<0){lastCash=sim.Cash;shown=sim.Cash;}
  if(sim.Cash!=lastCash){int d=sim.Cash-lastCash;cashDelta=cashAge<1.2f&&Mathf.Sign(d)==Mathf.Sign(cashDelta)?cashDelta+d:d;lastCash=sim.Cash;cashAge=0;}
  if(Event.current.type==EventType.Repaint){cashAge+=Time.unscaledDeltaTime;shown=Mathf.MoveTowards(shown,sim.Cash,Mathf.Max(40,Mathf.Abs(sim.Cash-shown)*4)*Time.unscaledDeltaTime);}
  if(map){chart.Full(driving?ride.root.position:player.transform.position,driving?ride.root.eulerAngles.y:player.transform.eulerAngles.y,pins,sim.Goal());return;}
  Screens.Purse(shown,cashDelta,cashAge,sim.Heat,sim.Loot);bool table=player.seated||monte.Seated;
  if(!table&&!phone.Open)Screens.Clock(sim.Day,sim.Minute,weather.sky.ToString(),sim.Night,coop.Online?coop.Label:"");
  if(!table&&panel==null){
   Screens.Task(sim.Current,sim.Current!=null?sim.Current.Progress(sim):0);if(job!=Job.None)Screens.Errand(JobLine(),loaded?left/total:1);float yaw=driving?ride.root.eulerAngles.y:player.eye.transform.eulerAngles.y;
   chart.Mini(30,Ui.H-200,168,driving?ride.root.position:player.transform.position,yaw,pins);
   if(driving){Ui.Text(Ui.W/2-140,Ui.H-112,Mathf.RoundToInt(Mathf.Abs(rideSpeed)*3.6f).ToString(),64,Ui.Ivory,true,TextAnchor.MiddleCenter,280);Ui.Text(Ui.W/2-140,Ui.H-42,"km/h",16,Ui.Soft,true,TextAnchor.MiddleCenter,280);Ui.Key(Ui.W-150,Ui.H-60,"E","Scendi");}
   else if(!phone.Open){
    Screens.Belt(sim,belt,beltAge);Screens.Growth(sim,levelAge);Ui.Key(Ui.W-160,Ui.H-96,"T","Telefono");Ui.Key(Ui.W-160,Ui.H-58,"M","Mappa");
    string prompt=street.NearTable?null:Prompt();if(prompt!=null)Screens.Prompt("E",prompt);
    if(!player.busy&&!player.Down)foreach(var p in city.plan.places)if((player.transform.position-new Vector3(p.x,player.transform.position.y,p.z)).sqrMagnitude<12&&!sim.ShopOpen(p.id)&&p.w>0)Door(p);
   }
  }
  Voices();
  if(player.Down)Screens.Curtain2("Ti hanno investito",Mathf.Clamp01(cashAge));
  if(panel!=null)Page();
  phone.Draw(sim,Send);
  if(!table&&!phone.Open&&panel==null&&letter!=null&&letterAge>0&&letterAge<8)Screens.Incoming(letter.Who,letter.Text,letterAge);
  if(!table&&!phone.Open&&panel==null&&sim.Pending!=null&&troubleAge<9)Screens.Incoming(sim.Pending.Who,sim.Pending.Title+". "+sim.Pending.Text,troubleAge);
  if(finaleAge>0&&finaleAge<22){Screens.Finale(sim,finaleAge);return;}
  if(curtainAge<4.2f&&!table)Screens.Curtain(curtain,prize,curtainAge);
  if(note!=null&&noteAge<4.8f)Screens.Toast(note,noteAge);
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
  bool sale=p.id=="fortuna"&&!sim.Has("fortuna"),own=p.id=="laundry"||p.id=="fortuna",force=!own&&sim.Robbable(p.id);
  string s=sale?"Sala Fortuna  ·  in vendita":p.title+"  ·  chiuso";float w=Ui.Measure(s,24,true)+40;Ui.Veil(Ui.W/2-380,Ui.H*.52f-90,760,240,.7f);Ui.Text(Ui.W/2-w/2,Ui.H*.52f,s,24,Ui.Gold,true,TextAnchor.MiddleCenter,w);
  if(sale)Ui.Text(Ui.W/2-300,Ui.H*.52f+36,"Venti metri di sala, un'insegna al neon e un passato da dimenticare",15,Ui.Soft,false,TextAnchor.MiddleCenter,600);
  if(!sale&&!force)return;if(near==null)Screens.Prompt("E",sale?"Compra per "+Ui.Money(Sim.Price["fortuna"]):"Forza la serratura");
  if(Event.current.type==EventType.Repaint&&player.Read().use&&near==null){if(sale){if(!Send("buy fortuna"))Tell("Servono "+Ui.Money(Sim.Price["fortuna"]));}else Show("rob:"+p.id);}
 }

 // ---------------------------------------------------------------- lobby
 int tab;string summary;bool looked;
 void LobbyPage(){
  if(!looked){looked=true;var s=new Sim(0);bool ok=false;try{ok=System.IO.File.Exists(File_)&&s.Load(System.IO.File.ReadAllText(File_));}catch(System.IO.IOException){}summary=ok?Screens.Week[(s.Day-1)%7]+", giorno "+s.Day+". In cassa "+Ui.Money(s.Cash)+(s.Current!=null?". Prossima tappa: "+s.Current.Title+".":"."):null;}
  if(lobbyPage==0){
   int go=Screens.Wardrobe(ref look,ref nick,ref tab,Field,out bool changed);if(go==2){look=Look.Any(luck);if(look.style==2)look.style=6;changed=true;}
   if(changed&&model)model.Build(look);if(go==1){if(string.IsNullOrWhiteSpace(nick))nick="Socio";lobbyPage=1;}return;
  }
  switch(Screens.Doorway(nick,summary,coop.Online,coop.Guest,coop.Ready,coop.Label,coop.Online&&!coop.Guest?coop.LocalAddress:"",new List<string>(coop.Names()),ref address,coop.Error,Field)){
   case 1:if(Resume())Launch();break;case 2:Launch();break;case 3:if(summary!=null)Resume();coop.Host();break;case 4:coop.Join(address);break;case 5:Launch();break;case 6:coop.Stop();break;case 7:lobbyPage=0;break;case 8:Application.Quit();break;
  }
 }
 GUIStyle fieldStyle;
 string Field(Rect r,string value,int max){
  fieldStyle??=new GUIStyle(GUI.skin.label){font=Resources.Load<Font>("Lato-Bold"),fontSize=18,alignment=TextAnchor.MiddleLeft};fieldStyle.normal.textColor=fieldStyle.focused.textColor=fieldStyle.hover.textColor=Ui.Ivory;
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
  if(panel.StartsWith("shop:")){string s=panel.Substring(5);Window(s=="jewel"?"Gioielli":"Minimarket","Aperto fino alle 20",680,s=="jewel"?230:300);
   if(s=="market"&&Offer("Caffè in lattina","Va nella borsa: premi 2 per berlo",3,false,sim.Held("coffee")<5,"coffee"))Send("buy coffee");
   if(s=="jewel")Offer("Collana di diamanti","Vetro spesso, allarme nuovo. Non è per voi. Non ancora.",25000,false,false);
   else if(Offer("Mani svelte","Con il commesso davanti il sospetto sale molto",0,false,sim.CanRob(s)))Show("rob:"+s);return;}
  switch(panel){
   case "desk":Window("La caverna","Umida, sporca, vostra",700,466);
    if(Offer("Letto vero","Il sonno abbassa il sospetto il doppio",Sim.Price["bed1"],sim.Has("bed1"),true,"Bed"))Send("buy bed1");if(Offer("Stufa e luce","Calda contro il gocciolio",Sim.Price["light1"],sim.Has("light1"),true,"Stove"))Send("buy light1");
    if(Offer("Cassaforte","Dimezza multe e sequestri",Sim.Price["safe1"],sim.Has("safe1"),true,"Safe"))Send("buy safe1");if(Offer("Compare per oggi","Un finto cliente: puntate più alte del 50%",Sim.Price["compare"],sim.Has("compare"),true,"cups"))Send("buy compare");break;
   case "laundry":Window("Lavanderia","Davanti il bucato, dietro il resto",720,404);
    if(Offer("Lavanderia","$14 l'ora dalle 7 alle 21, guadagno pulito",Sim.Price["laundry"],sim.Has("laundry")))Send("buy laundry");if(Offer("Sala sul retro","$38-62 l'ora, ma il sospetto cresce",Sim.Price["backroom"],sim.Has("backroom"),sim.Has("laundry")))Send("buy backroom");
    Ui.Text(px+36,py+12,"Stanotte",19,Ui.Ivory,true);if(Ui.Chip(px+pw-430,py+6,190,44,"Si resta aperti",sim.NightShift))Send("shift 1");if(Ui.Chip(px+pw-230,py+6,190,44,"Si chiude",!sim.NightShift))Send("shift 0");break;
   case "fortuna":Close();phone.Toggle();phone.App=1;player.busy=true;break;
   case "pawn":Window("Banco dei pegni","Sopra il bancone nessuna domanda, sotto nessuna risposta",720,476);
    if(Offer("Vendi la merce",sim.Loot>0?"Vale "+Ui.Money(sim.Loot)+", ne paga il "+Mathf.RoundToInt(sim.FenceShare*100)+"%":"Non avete merce",0,false,sim.Loot>0,"loot"))Send("fence");
    if(Offer("Piede di porco","Apre i negozi dopo la chiusura",Sim.Price["crowbar"],sim.Held("crowbar")>0,true,"crowbar"))Send("buy crowbar");
    if(Offer("Tagliavetro",sim.Has("laundry")?"Per vetrine che non si rompono":"Solo ai clienti con un'attività vera",Sim.Price["cutter"],sim.Held("cutter")>0,sim.Has("laundry"),"cutter"))Send("buy cutter");
    if(Offer("Una buona parola","Il sospetto scende del 30%",sim.BribeCost,false,sim.Heat>.05f,"cash"))Send("bribe");break;
   case "fashion":Window("Eleganza","Lo stesso omino, un altro vestito",700,556);
    foreach(var (n,d,c,l) in new (string,string,int,Look)[]{("Completo e cravatta","Da titolare",480,Dress(2,9,3,look.hair,look.extra)),("Tuba e completo bordeaux","Da vecchia scuola",980,Dress(2,8,3,10,5)),("Giacca di pelle","Da chi non chiede permesso",260,Dress(7,9,1,look.hair,look.extra)),("Camicia fresca di stiro","Pulita, sobria",90,Dress(6,13,0,look.hair,look.extra)),("Catena d'oro","Si vede dall'altra parte della strada",340,Dress(look.style,look.top,look.pants,look.hair,4))})
     if(Offer(n,d,c,l.Pack()==look.Pack())&&Send("pay "+c)){look=l;PlayerPrefs.SetString("look",look.Pack());Tell("Ti guardano già in un altro modo");}break;
   case "cars":Window("Auto Sprint","Consegna e colore si scelgono dal Garage sul telefono",700,402);
    foreach(var (id,n,d) in new[]{("CarCity","Utilitaria","Piccola, parte sempre"),("CarClassic","Granturismo d'epoca","Cromature vere"),("CarSport","Sprint GT","Si vede che siete arrivati")})if(Offer(n,d,Sim.Price[id],sim.Has(id),true,id)&&Send("buy "+id))Tell("È tua. Apri il telefono, app Garage");break;
   case "slot":SlotPage();break;case "roulette":RoulettePage();break;case "blackjack":BlackjackPage();break;case "baccarat":BaccaratPage();break;
  }
 }
 Look Dress(int style,int top,int pants,int hair,int extra){var l=look;l.style=style;l.top=top;l.pants=pants;l.hair=hair;l.extra=extra;return l;}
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
