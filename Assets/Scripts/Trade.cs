using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Locali, casse, tavoli diretti da voi, irruzioni, autobus e viaggi fra le cittadine.</summary>
public partial class Town {
 public Floor floor;public Transform Dealing{get;private set;}
 public Vector3 Here=>driving?ride.root.position:player.transform.position;
 string dealKind;int dealStake,mood;float cursor,sweep;string dealt;readonly List<List<int>> hands=new List<List<int>>();List<int> own=new List<int>();int[] stakes=new int[3];bool acting,swapped;
 static readonly string[] guests={"Milo","Nora","Elia","Teo","Ada","Bruno","Livia","Santo","Greta","Pietro"};readonly string[] who=new string[3];
 // ---------------------------------------------------------------- dove siamo
 static readonly string[] townIds={"borgo","porto","colle","riva"};public static readonly string[] TownNames={"Borgo Grotta","Porto Ruggine","Collefiore","Riva d'Oro"};static readonly string[] townLines={"dove tutto comincia","mani sporche, conti puliti","aria buona, lingue lunghe","si prega di arrivare ricchi"};
 public static int TownAt(Vector3 p)=>p.x<76&&p.z<114?0:p.x>206&&p.z<62?1:p.x<76&&p.z>202?2:p.x>206&&p.z>202?3:-1;
 int townNow=-2;float townAge=99;
 /// <summary>Locale di gioco in cui ci si trova, se esiste.</summary>
 Venue Inside(Vector3 p){foreach(var q in city.plan.places){var v=Venues.Find(q.id);if(v==null)continue;var o=Quaternion.Inverse(Quaternion.Euler(0,q.r,0))*(p-new Vector3(q.x,0,q.z));var h=city.Hall(q.id);if(Mathf.Abs(o.x)<h.w/2&&o.z>.2f&&o.z<h.d)return v;}return null;}
 Layout.Place Spot(string id)=>System.Array.Find(city.plan.places,p=>p.id==id);
 static readonly Color32[] siren={new Color32(255,60,50,255),new Color32(70,130,255,255)};Light flash;float wail;
 void Routes(float dt){
  townAge+=dt;int t=TownAt(Here);if(t>=0&&t!=townNow){townNow=t;townAge=0;if(sim.Done("t_"+townIds[t])==0)Send("see "+townIds[t]);}
  // sirena e lampeggiante sul locale visitato
  bool on=sim.Raid!=null;if(on){var p=Spot(sim.Raid.Venue);if(!flash){flash=new GameObject("Lampeggiante").AddComponent<Light>();flash.type=LightType.Point;flash.range=22;flash.intensity=40;}flash.transform.position=new Vector3(p.x,3,p.z)+Quaternion.Euler(0,p.r,0)*Vector3.back*3;flash.color=siren[(int)(Time.time*4)%2];if((wail-=dt)<0){wail=2.6f;Sound.Play("sirena",.5f);}}
  else wail=0;if(flash)flash.enabled=on;
 }
 // ---------------------------------------------------------------- irruzione
 void RaidCard(){
  var r=sim.Raid;var v=Venues.Find(r.Venue);const float w=470;float x=26,y=Ui.H*.5f-170;float beat=.5f+.5f*Mathf.Sin(Time.unscaledTime*8);
  Ui.Panel(x-3,y-3,w+6,322,Color.Lerp(new Color32(200,44,40,255),new Color32(46,96,210,255),beat),24);Ui.Panel(x,y,w,316,Ui.Deep,22);Screens.Avatar(x+20,y+20,62,Tale.Bruni);Ui.Text(x+98,y+18,"Polizia alla porta",25,Ui.Ivory,true);Ui.Text(x+98,y+52,v.Name+"  ·  "+r.Left+" secondi",16,Ui.Amber,true);Ui.Bar(x+20,y+94,w-40,6,Mathf.Clamp01(r.Left/60f),Ui.Loss);
  void Way(int i,string label,string sub,bool can,string cmd){float q=y+112+i*66;Ui.Panel(x+16,q,w-32,58,new Color(1,1,1,can?.07f:.03f),16);Ui.Cap(x+30,q+16,(i+1).ToString());Ui.Text(x+74,q+5,label,18,can?Ui.Ivory:Ui.Soft,true);Ui.Text(x+74,q+31,sub,14,Ui.Soft);if(can&&(Ui.Tap(x+16,q,w-32,58)||Event.current.type==EventType.Repaint&&player.Read().slot==i+1)){Send("raid "+cmd);floor.Refresh();}}
  Way(0,"Paga il silenzio  ·  "+Ui.Money(r.Bribe),"Restate aperti, e lei un po' più ricca",sim.Cash>=r.Bribe,"pay");Way(1,"Abbassa la serranda","Retro chiuso per "+r.Days+(r.Days==1?" giorno":" giorni")+", nessuna multa",true,"close");
  Way(2,"Nascondi tutto  ·  "+sim.HideChance(v)+"%","Se va male: un giorno in più e multa",true,"hide");
 }
 // ---------------------------------------------------------------- tavolo diretto da voi
 void Deal(string kind,Transform at){
  Dealing=at;dealKind=kind;Show("deal");floor.Refresh();NewDeal();player.eye.transform.localRotation=Quaternion.Euler(14,0,0);player.Teleport(at.TransformPoint(Floor.Dealer(kind)+Vector3.forward*.15f)+Vector3.up*.1f,at.eulerAngles.y+180);
 }
 void NewDeal(){
  dealt=null;acting=false;swapped=false;sweep=0;mood=0;int hour=Venues.Goods[dealKind].Hour;dealStake=0;for(int i=0;i<3;i++){stakes[i]=Mathf.Max(5,Hustle.Deal.Stake(hour,luck)/3/5*5);dealStake+=stakes[i];who[i]=guests[(luck.Next(3)+i*3)%guests.Length];}
  dealStake=Mathf.Min(dealStake,Mathf.Max(10,sim.Cash));hands.Clear();own=new List<int>();
  if(dealKind=="blackjack"){shoe??=new Shoe(luck);for(int i=0;i<3;i++)hands.Add(new List<int>{shoe.Draw(),shoe.Draw()});own.Add(shoe.Draw());own.Add(shoe.Draw());foreach(var h in hands)while(Blackjack.Total(h)<15+luck.Next(3))h.Add(shoe.Draw());acting=true;}
  Sound.Play(dealKind=="dice"?"dado":dealKind=="roulette"?"roulette":"carta",.8f);
 }
 void Settle(int value,bool caught,string line){dealt=line;acting=false;panelAge=0;Send("deal "+value+" "+(caught?1:0));Sound.Play(caught?"sconfitta":value>0?"cassa":"delusione",.8f);if(value>0)life.Burst(Dealing.position+Vector3.up*1.1f,Mathf.Clamp(5+value/14,6,30),Mathf.Clamp(value/40,0,10));}
 void EndBlackjack(){
  int b=Blackjack.Total(own),sum=0;for(int i=0;i<3;i++){int g=Blackjack.Total(hands[i]);int part=stakes[i];sum+=g>21?part:b>21?-part:b>g?part:b<g?-part:0;}sum=Mathf.Clamp(sum,-dealStake,dealStake);Settle(sum,false,b>21?"Il banco sballa":sum>0?"Il banco incassa "+Ui.Money(sum):sum==0?"Pari":"Il banco paga "+Ui.Money(-sum));
 }
 /// <summary>Barra che scorre: verde trucco riuscito, rosso ti vedono, il resto è fortuna.</summary>
 void Hand7(){
  float green=.13f+.03f*sim.Rank("mano"),c=cursor;bool ok=Mathf.Abs(c-.5f)<green,bad=c<.12f||c>.88f;
  if(dealKind=="blackjack"){swapped=true;if(bad&&luck.Next(2)==0){Settle(-dealStake,true,"Ti hanno visto cambiare la carta");return;}if(ok){int need=21-Blackjack.Total(own.Take(own.Count-1).ToList());int rank=Mathf.Clamp(need,1,10)-1;own[own.Count-1]=rank;Sound.Play("striscio",.6f);mood=1;}else mood=2;return;}
  double p=ok?.9:.53;if(bad&&luck.Next(100)<55){Settle(-dealStake,true,"Qualcuno ha visto la mano muoversi");return;}
  bool win=luck.NextDouble()<p;string s=dealKind=="dice"?(win?"Sette fuori":"Punto dei clienti"):dealKind=="roulette"?(win?"Zero. Verde":"Esce il loro numero"):dealKind=="poker"?(win?"Colore del banco":"Full del cliente"):win?"Vince il banco":"Vince il punto";Settle(win?dealStake:-dealStake,false,s+"  ·  "+(win?"+":"−")+Ui.Money(dealStake));
 }
 void DealPage(){
  var g=Venues.Goods[dealKind];const float w=820;float h=dealKind=="blackjack"?470:360,x=(Ui.W-w)/2,y=Ui.H-h-24;Ui.Sheet(x,y,w,h,26);Ui.Text(x+30,y+18,g.Name+"  ·  il croupier sei tu",24,Ui.Ivory,true);if(Ui.Button(x+w-102,y+20,72,34,"Esc",true,null,14)&&!acting){Close();Dealing=null;floor.Refresh();return;}
  float q=y+66;for(int i=0;i<3;i++){float cx=x+30+i*256;Ui.Panel(cx,q,246,dealKind=="blackjack"?124:62,new Color(1,1,1,.05f),16);Ui.Text(cx+14,q+8,who[i],17,Ui.Ivory,true);Ui.Text(cx,q+8,Ui.Money(stakes[i]),17,Ui.Gold,true,TextAnchor.MiddleRight,232);
   if(dealKind=="blackjack"){for(int k=0;k<hands[i].Count;k++){var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(cx+14+k*34,q+38,0),Quaternion.identity,new Vector3(.58f,.58f,1));Ui.Card(0,0,hands[i][k],false);GUI.matrix=old;}int total=Blackjack.Total(hands[i]);Ui.Text(cx,q+84,total>21?"Sballa":total.ToString(),18,total>21?Ui.Mint:Ui.Ivory,true,TextAnchor.MiddleRight,232);}else Ui.Text(cx+14,q+32,new[]{"Trattiene il fiato","Sicuro di sé","Guarda le fiches"}[(i+who[i].Length)%3],14,Ui.Soft);}
  q+=dealKind=="blackjack"?138:78;
  if(dealKind=="blackjack"){for(int k=0;k<own.Count;k++)Ui.Card(x+30+k*62,q,own[k],false);int t=Blackjack.Total(own);Ui.Text(x+30+own.Count*62+44,q+36,"Voi "+t,26,t>21?Ui.Loss:Ui.Gold,true);}
  float bx=dealKind=="blackjack"?x+440:x+30,bw=dealKind=="blackjack"?350:w-60,by=q+12;float green=.13f+.03f*sim.Rank("mano");
  if(dealt==null&&!swapped){Ui.Panel(bx,by,bw,22,new Color(1,1,1,.12f),11);Ui.Panel(bx,by,bw*.12f,22,Ui.Loss,11);Ui.Panel(bx+bw*.88f,by,bw*.12f,22,Ui.Loss,11);Ui.Panel(bx+bw*(.5f-green),by,bw*green*2,22,Ui.Mint,8);Ui.Panel(bx+bw*cursor-3,by-7,6,36,Ui.Ivory,3);Ui.Text(bx,by+30,dealKind=="blackjack"?"Q cambia l'ultima carta: ferma sul verde":"Q accompagna la mano: verde aiuta, rosso si vede",14,Ui.Soft);}
  else if(dealt==null)Ui.Text(bx,by,mood==1?"Fatto. Nessuno ha visto":"Troppo lento: la carta resta",18,mood==1?Ui.Mint:Ui.Amber,true);
  float fy=y+h-72;
  if(dealt!=null){Ui.Text(x+30,fy+8,dealt,23,dealt.StartsWith("Ti hanno")||dealt.StartsWith("Qualcuno")?Ui.Loss:Ui.Gold,true);if(Ui.Primary(x+w-250,fy,220,50,"Altra mano",sim.Cash>5,19))NewDeal();}
  else if(dealKind=="blackjack"){if(Ui.Button(x+30,fy,180,48,"Carta",Blackjack.Total(own)<21)){own.Add(shoe.Draw());Sound.Play("carta",.7f);if(Blackjack.Total(own)>21)EndBlackjack();}if(Ui.Primary(x+224,fy,220,50,"Il banco sta",true,19))EndBlackjack();Ui.Text(x+464,fy+12,"Nel piatto "+Ui.Money(stakes.Sum()),17,Ui.Soft,true);}
  else{if(Ui.Primary(x+30,fy,250,50,dealKind=="dice"?"Lancia i dadi":dealKind=="roulette"?"Lancia la pallina":"Gira le carte",true,19))Hand7();Ui.Text(x+300,fy+12,"Nel piatto "+Ui.Money(stakes.Sum()),17,Ui.Soft,true);}
 }
 void DealTick(float dt){sweep+=dt;cursor=Mathf.PingPong(sweep*(dealKind=="blackjack"?.85f:.75f),1);if(dealt==null&&!swapped&&player.Read().pulse)Hand7();}
 // ---------------------------------------------------------------- casse e furgone
 bool VanNear(Vector3 at)=>ride!=null&&ride.model=="Van"&&(ride.root.position-at).sqrMagnitude<17*17;
 readonly List<GameObject> cargo=new List<GameObject>();int cargoSeen=-1;
 void Cargo(){
  if(ride==null||ride.model!="Van"){cargoSeen=-1;cargo.Clear();return;}int n=sim.Crates("van");if(n==cargoSeen)return;cargoSeen=n;foreach(var c in cargo)if(c)Destroy(c);cargo.Clear();
  for(int i=0;i<n;i++)cargo.Add(city.Spawn("SlotCrate",ride.root,new Vector3(i%2==0?-.42f:.42f,.48f,.05f-i/2*.86f),i*7%5-2));
 }
 void DockPage(string place){
  bool depot=place=="depot";var v=depot?null:Venues.Find(place);var spot=Spot(place);bool van=VanNear(new Vector3(spot.x,0,spot.z));var here=sim.Boxes(place).GroupBy(b=>b).ToList();
  Window(depot?"Magazzino all'ingrosso":v.Name+"  ·  carico e scarico",depot?"Prezzi da grossista, 25% in meno. Il trasporto è affar vostro":"Le casse viaggiano nel furgone, sei alla volta",880,650);
  Ui.Picture(px+36,py-6,96,72,"Van",sim.Has("Van")?1:.3f);Ui.Text(px+146,py,!sim.Has("Van")?"Serve il furgone: lo vende Auto Sprint":van?"Furgone qui accanto  ·  "+sim.Crates("van")+" casse su "+Sim.VanRoom:"Porta il furgone qui vicino",18,van?Ui.Mint:Ui.Amber,true);
  if(sim.Crates("van")>0)Ui.Text(px+146,py+28,string.Join(", ",sim.Boxes("van").GroupBy(b=>b).Select(b=>(b.Count()>1?b.Count()+" ":"")+Venues.Goods[b.Key].Name)),14,Ui.Soft);
  if(!depot&&Ui.Primary(px+pw-256,py,220,48,"Scarica una cassa",van&&sim.Crates("van")>0,17)){if(Send("unload "+place)){Sound.Play("striscio",.8f);floor.Refresh();}}
  py+=78;float lw=(pw-84)/2;Ui.Over(px+36,py,depot?"Listino":"Montati in sala");Ui.Over(px+48+lw,py,depot?"Pronte da caricare":"Casse in deposito");py+=26;
  var list=depot?Venues.Goods.Values.ToList():Venues.Goods.Values.Where(g=>sim.Number(v,g.Id)>0).ToList();float step=Mathf.Min(48,392f/Mathf.Max(1,list.Count));
  for(int i=0;i<list.Count;i++){var g=list[i];float q=py+i*step;Ui.Panel(px+36,q,lw,step-4,new Color(1,1,1,.05f),10);Ui.Picture(px+42,q+1,40,step-6,g.Icon);Ui.Text(px+90,q+(step-4)/2-13,g.Name+(depot?"":"  ×"+sim.Number(v,g.Id)),14,Ui.Ivory,true);
   if(depot){if(Ui.Button(px+36+lw-92,q+2,86,step-8,Ui.Money(Sim.Trade(g.Id)),sim.Has("Van")&&sim.Cash>=Sim.Trade(g.Id)&&sim.Crates("depot")<24,Ui.Gold,13))Send("order "+g.Id);}else if(Ui.Button(px+36+lw-92,q+2,86,step-8,"Smonta",true,null,13)){Send("pack "+place+" "+g.Id);floor.Refresh();}}
  for(int i=0;i<here.Count&&i<9;i++){var g=Venues.Goods[here[i].Key];float q=py+i*44,rx=px+48+lw;Ui.Panel(rx,q,lw,40,new Color(1,1,1,.05f),10);Ui.Picture(rx+6,q+1,40,36,"SlotCrate");Ui.Text(rx+54,q+7,g.Name+"  ×"+here[i].Count(),14,Ui.Ivory,true);
   if(Ui.Button(rx+lw-86,q+3,80,34,"Carica",van&&sim.Crates("van")<Sim.VanRoom,Ui.Gold,13)&&Send("load "+place+" "+g.Id))Sound.Play("striscio",.8f);
   if(!depot&&v.Room.TryGetValue(g.Id,out int room)&&sim.Back(v)&&sim.Number(v,g.Id)<room&&Ui.Button(rx+lw-170,q+3,80,34,"Monta",true,Ui.Mint,13)){Send("set "+place+" "+g.Id);floor.Refresh();}}
  if(here.Count==0)Ui.Text(px+48+lw,py+4,depot?"Ordina dal listino, poi carica":"Nessuna cassa",15,Ui.Soft);
 }
 // ---------------------------------------------------------------- acquisto e gestione di un locale
 void VenuePage(string id){
  var v=Venues.Find(id);bool mine=sim.Has(id),back=sim.Back(v);int stage0=!mine?0:!back?1:2;Window(v.Name,v.Cover,760,stage0==2?520:430);
  Ui.Picture(px+pw-250,py-20,200,150,v.Palace?"crown":v.Room.ContainsKey("roulette")?"RouletteTable":v.Room.ContainsKey("baccarat")?"BaccaratTable":v.Room.ContainsKey("blackjack")?"BlackjackTable":"SlotMachine");
  Ui.Block(px+36,py,v.Pitch,18,Ui.Ivory,430);float q=py+58;Ui.Over(px+36,q,"Nel retro ci stanno");q+=24;float cx=px+36;foreach(var r in v.Room){string s=r.Value+" "+Venues.Goods[r.Key].Name.ToLowerInvariant();float cw=Ui.Measure(s,14,true)+24;if(cx+cw>px+pw-(q<py+130?260:36)){cx=px+36;q+=36;}Ui.Panel(cx,q,cw,30,new Color(1,1,1,.08f),14);Ui.Text(cx,q+2,s,14,Ui.Soft,true,TextAnchor.MiddleCenter,cw);cx+=cw+8;}
  q=Mathf.Max(q+52,py+150);
  if(stage0==0){bool can=sim.Unlocked(v);if(!can)Ui.Text(px+36,q,"Prima apri il retro di: "+Venues.All[System.Array.IndexOf(Venues.All,v)-1].Name,17,Ui.Amber,true);else if(!v.Palace)Ui.Text(px+36,q,"La facciata rende "+Ui.Money(v.Front)+" l'ora, puliti. Il retro costa altri "+Ui.Money(v.Back),16,Ui.Soft);if(Ui.Primary(px+36,q+36,pw-72,56,"Compra per "+Ui.Money(v.Price),can&&sim.Cash>=v.Price,22)&&Send("venue "+id)){Sound.Play("missione",.8f);life.Burst(player.transform.position+player.eye.transform.forward*1.5f+Vector3.up*1.2f,24,8);floor.Refresh();}}
  else if(stage0==1){Ui.Text(px+36,q,"La facciata è vostra. Dietro quella porta, però…",16,Ui.Soft);if(Ui.Primary(px+36,q+36,pw-72,56,"Apri il retro per "+Ui.Money(v.Back),sim.Cash>=v.Back,22)&&Send("back "+id)){Sound.Play("porta",.9f);floor.Refresh();}}
  else{
   int close=sim.Reopens(v);Ui.Text(px+36,q,close>0?"Sigillato fino al giorno "+close:sim.BackOpen(v)?"Aperto  ·  "+sim.Guests(v)+(sim.Guests(v)==1?" cliente  ·  ":" clienti  ·  ")+Ui.Money(Mathf.RoundToInt(sim.Rate(v)))+" l'ora":"Chiuso adesso",18,close>0?Ui.Loss:sim.BackOpen(v)?Ui.Mint:Ui.Amber,true);
   if(sim.Hired(v,"Manager")==0)Ui.Text(px+36,q+28,"Senza manager il retro rende poco più di metà",15,Ui.Amber);bool shut=sim.Closed.Contains(id);if(Ui.Chip(px+36,q+62,160,42,"Aperto",!shut))Send("open "+id+" 1");if(Ui.Chip(px+206,q+62,160,42,"Chiuso",shut))Send("open "+id+" 0");
   if(Ui.Button(px+386,q+62,160,42,"Arredi",sim.HasPhone,Ui.Gold))OpenApp(1,id);if(Ui.Button(px+556,q+62,168,42,"Personale",sim.HasPhone,Ui.Gold))OpenApp(2,id);
   if(v.Palace){Ui.Text(px+36,q+124,"Insegna",17,Ui.Soft,true);Ui.Panel(px+130,q+118,300,42,Ui.Lift,12);sign=Field(new Rect(px+146,q+124,270,30),sign??sim.Sign,12);if(Ui.Button(px+446,q+118,140,42,"Accendi",true,Ui.Gold))if(Send("name "+sign))city.Letters(sim.Sign);}
  }
 }
 string sign;
 void OpenApp(int app,string id){panel=null;if(!phone.Open)phone.Toggle();phone.App=app;phone.Focus(id);player.busy=true;}
 // ---------------------------------------------------------------- autobus
 void BusPage(string from){
  Window("Autobus","Cinque dollari, venticinque minuti",620,470);for(int i=0;i<4;i++){bool here=townIds[i]==from;if(Offer(TownNames[i],here?"Sei già qui":townLines[i],5,false,!here)){int k=i;foreach(var a in city.plan.acts)if(a.kind=="bus"&&a.place==townIds[k]&&Send("bus")){panel=null;player.busy=false;var p=new Vector3(a.x,0,a.z);p.z+=k==0||k==1?-1.2f:-1.4f;if(k==0||k==1)p.z=a.z-1.3f;p.y=City.Ground(p.x,p.z)+.1f;player.Teleport(p,180);Sound.Play("clacson",.4f);break;}return;}}
 }
 void Banner(){
  if(townAge>4.5f||townNow<0)return;float a=Mathf.Clamp01(townAge*2)*Mathf.Clamp01((4.5f-townAge)*1.4f);float y=Ui.H*.2f;Ui.Veil(Ui.W/2-430,y-90,860,270,.75f*a);Ui.Text(Ui.W/2-500,y,TownNames[townNow],58,Ui.A(Ui.Ivory,a),true,TextAnchor.MiddleCenter,1000);float lw=Ui.Measure(TownNames[townNow],58,true);Ui.Panel(Ui.W/2-lw/2*a,y+76,lw*a,3,Ui.A(Ui.Gold,a),2);Ui.Text(Ui.W/2-500,y+88,townLines[townNow],19,Ui.A(Ui.Gold,a),true,TextAnchor.MiddleCenter,1000);
 }
}
}
