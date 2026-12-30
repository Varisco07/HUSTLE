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
 static readonly string[] townIds={"borgo","riva"};public static readonly string[] TownNames={"Borgo Grotta","Riva d'Oro"};static readonly string[] townLines={"dove tutto comincia","si prega di arrivare ricchi"};
 public static int TownAt(Vector3 p)=>p.x<72?0:p.x>130?1:-1;
 int townNow=-2;float townAge=99;
 /// <summary>Locale di gioco in cui ci si trova, se esiste.</summary>
 Venue Inside(Vector3 p){foreach(var q in city.plan.places){var v=Venues.Find(q.id);if(v==null)continue;var o=Quaternion.Inverse(Quaternion.Euler(0,q.r,0))*(p-new Vector3(q.x,0,q.z));var h=city.Hall(q.id);if(Mathf.Abs(o.x)<h.w/2&&o.z>.2f&&o.z<h.d)return v;}return null;}
 Layout.Place Spot(string id)=>System.Array.Find(city.plan.places,p=>p.id==id);
 static readonly Color32[] siren={new Color32(255,60,50,255),new Color32(70,130,255,255)};Light flash;float wail;
 void Routes(float dt){
  townAge+=dt;int t=TownAt(Here);if(t>=0&&t!=townNow){townNow=t;townAge=0;if(sim.Done("t_"+townIds[t])==0)Send("see "+townIds[t]);}
  // sirena e lampeggiante sul locale visitato
  bool on=sim.Raid!=null;if(on){var p=Spot(sim.Raid.Venue);if(!flash){flash=new GameObject("Lampeggiante").AddComponent<Light>();flash.type=LightType.Point;flash.range=22;flash.intensity=40;}flash.transform.position=new Vector3(p.x,City.Ground(p.x,p.z)+3,p.z)+Quaternion.Euler(0,p.r,0)*Vector3.back*3;flash.color=siren[(int)(Time.time*4)%2];if((wail-=dt)<0){wail=2.6f;Sound.Play("sirena",.5f);}}
  else wail=0;if(flash)flash.enabled=on;
 }
 // ---------------------------------------------------------------- irruzione
 void RaidCard(){
  var r=sim.Raid;var v=Venues.Find(r.Venue);const float w=470;float x=26,y=Ui.H*.5f-170;float beat=.5f+.5f*Mathf.Sin(Time.unscaledTime*8);
  Ui.Sheet(x,y,w,316);Ui.Panel(x,y+24,3,268,Color.Lerp(new Color32(255,70,62,255),new Color32(70,130,255,255),beat),1.5f);Screens.Avatar(x+20,y+20,62,Tale.Bruni);Ui.Text(x+98,y+18,"Polizia alla porta",25,Ui.Ivory,true);Ui.Text(x+98,y+52,v.Name+"  ·  "+r.Left+" secondi",16,Ui.Amber,true);Ui.Bar(x+20,y+94,w-40,6,Mathf.Clamp01(r.Left/60f),Ui.Loss);
  void Way(int i,string label,string sub,bool can,string cmd){float q=y+112+i*66;Ui.Panel(x+16,q,w-32,58,new Color(1,1,1,can?.06f:.02f),10);Ui.Cap(x+30,q+16,(i+1).ToString());Ui.Text(x+74,q+5,label,18,can?Ui.Ivory:Ui.Soft,true);Ui.Text(x+74,q+31,sub,14,Ui.Soft);if(can&&(Ui.Tap(x+16,q,w-32,58)||Event.current.type==EventType.Repaint&&player.Read().slot==i+1)){Send("raid "+cmd);floor.Refresh();}}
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
  float green=sim.Sleight,c=cursor;bool ok=Mathf.Abs(c-.5f)<green,bad=c<.12f||c>.88f;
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
  float bx=dealKind=="blackjack"?x+440:x+30,bw=dealKind=="blackjack"?350:w-60,by=q+12;float green=sim.Sleight;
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
 // ---------------------------------------------------------------- negozi
 void ShopPage(string shop){
  var list=Shelves.Shops[shop].Select(Shelves.Find).ToList();var spot=Spot(shop);bool theft=sim.Robbable(shop);Window(spot.title,theft?"Aperto fino alle 20":"Prego, si accomodi",860,Mathf.Min(690,206+(list.Count+1)/2*132+(theft?70:0)));
  for(int i=0;i<list.Count;i++){
   var p=list[i];float x=px+34+i%2*400,y=py+i/2*132;bool own=p.Once&&sim.Has(p.Id)||p.Id=="kit"&&sim.Held("kit")>0||Sim.Food.Contains(p.Id)&&sim.Held(p.Id)>=5;Ui.Panel(x,y,390,120,new Color(1,1,1,.07f),18);Ui.Panel(x+10,y+10,100,100,new Color(1,1,1,.07f),14);Ui.Picture(x+16,y+16,88,88,p.Icon);
   Ui.Text(x+124,y+8,p.Name,18,Ui.Ivory,true);Ui.Block(x+124,y+36,p.Text,14,Ui.Soft,254);if(own)Ui.Text(x+270,y+80,Sim.Food.Contains(p.Id)?"Borsa piena":"Ce l'hai",15,Ui.Mint,true,TextAnchor.MiddleCenter,110);else if(Ui.Button(x+276,y+74,104,38,Ui.Money(p.Price),sim.Cash>=p.Price,Ui.Gold,17)&&Send("buy "+p.Id)){Sound.Play("cassa",.7f);if(Sim.Food.Contains(p.Id))Tell(p.Name+" nella borsa: premi "+(sim.Belt.IndexOf(p.Id)+1));}
  }
  py+=(list.Count+1)/2*132+6;if(theft&&Ui.Button(px+34,py,390,46,"Mani svelte, mentre il commesso guarda",sim.CanRob(shop),Ui.Loss,15))Show("rob:"+shop);
 }
 // ---------------------------------------------------------------- abiti e barbiere, provati addosso
 Look trial;int closet;float spinMe;readonly HashSet<string> owned=new HashSet<string>();public bool Fitting=>panel=="fashion"||panel=="barber";float boostLeft;
 static readonly char[] kinds={'s','h','x','f','c','t','p','d'};
 static int Part(Look l,char k)=>k switch{'s'=>l.style,'h'=>l.hair,'x'=>l.extra,'f'=>l.face,'c'=>l.shoe,'t'=>l.top,'p'=>l.pants,_=>l.shade};
 void Fit(string where){trial=look;closet=0;spinMe=0;owned.Clear();foreach(var s in PlayerPrefs.GetString("armadio","").Split('|'))if(s!="")owned.Add(s);foreach(var k in kinds)owned.Add(k+""+Part(look,k));Show(where);}
 public void TryOn(string where)=>Fit(where);
 int Price(char k,int i)=>i==Part(look,k)||owned.Contains(k+""+i)?0:Shelves.Cost(k,i);
 void FitPage(bool barber){
  const float w=560;float h=Mathf.Min(Ui.H-60,800);px=Ui.W-w-40;py=(Ui.H-h)/2;Ui.Sheet(px,py,w,h,26);float x=px+28,y=py+20,k=w-56;Ui.Text(x,y,barber?"Barbiere":"Eleganza",32,Ui.Ivory,true);if(Ui.Button(px+w-100,y+4,72,34,"Esc",true,null,14)){Close();return;}y+=54;
  string[] tabs=barber?new[]{"Tagli","Tinta","Barba"}:new[]{"Capi","Cappelli","Colori","Accessori"};for(int i=0;i<tabs.Length;i++)if(Ui.Chip(x+i*(k/tabs.Length),y,k/tabs.Length-7,38,tabs[i],closet==i))closet=i;y+=54;bool changed=false;
  void Grid(char kind,IEnumerable<int> ids,string[] names,int per){int n=0;float cw=k/per;foreach(int i in ids){float cx=x+n%per*cw,cy=y+n/per*62;bool on=Part(trial,kind)==i,over=Ui.Hover(cx,cy,cw-8,54);int cost=Price(kind,i);Ui.Panel(cx,cy,cw-8,54,on?Ui.A(Ui.Gold,.16f):new Color(1,1,1,over?.16f:.07f),13);if(on)Ui.Frame(cx,cy,cw-8,54,Ui.Gold,13,2.5f);Ui.Text(cx,cy+4,names[i],15,Ui.Ivory,true,TextAnchor.MiddleCenter,cw-8,false);Ui.Text(cx,cy+27,cost==0?"tuo":Ui.Money(cost),13,cost==0?Ui.Mint:Ui.Gold,true,TextAnchor.MiddleCenter,cw-8,false);if(Ui.Tap(cx,cy,cw-8,54)&&!on){Set(kind,i);changed=true;}n++;}y+=(n+per-1)/per*62+10;}
  void Tints(string label,char kind,string[] set){Ui.Over(x,y,label);y+=24;for(int i=0;i<set.Length;i++)if(Ui.Swatch(x+4+i%8*62,y+i/8*56,42,Look.Tone(set[i]),Part(trial,kind)==i)){Set(kind,i);changed=true;}y+=(set.Length+7)/8*56+14;}
  void Set(char kind,int i){switch(kind){case 's':trial.style=i;break;case 'h':trial.hair=i;break;case 'x':trial.extra=i;break;case 'f':trial.face=i;break;case 'c':trial.shoe=i;break;case 't':trial.top=i;break;case 'p':trial.pants=i;break;default:trial.shade=i;break;}Sound.Play("tocco",.4f);}
  if(barber){if(closet==0)Grid('h',Shelves.Cuts,Look.HairNames,3);else if(closet==1)Tints("Colore dei capelli",'d',Look.Shades);else if(look.sex==0)Grid('f',Enumerable.Range(0,3),Look.Faces,3);else Ui.Block(x,y,"Niente barba da sistemare qui: prova tagli e tinta.",17,Ui.Soft,k);}
  else if(closet==0)Grid('s',Enumerable.Range(0,Look.Styles.Length),Look.Styles,3);else if(closet==1)Grid('h',Shelves.Hats,Look.HairNames,3);else if(closet==2){Tints("Sopra",'t',Look.Tops);Tints("Sotto",'p',Look.Bottoms);Tints("Scarpe",'c',Look.Shoes);}else Grid('x',Enumerable.Range(0,Look.Extras.Length),Look.Extras,3);
  if(changed&&self)self.Build(trial);int total=0;foreach(var q in kinds)total+=Price(q,Part(trial,q));bool same=trial.Pack()==look.Pack();y=py+h-84;Ui.Text(x,y-34,same?"Provati qualcosa: ti vedi qui a sinistra":total==0?"È già tutto tuo":"Totale "+Ui.Money(total),18,same?Ui.Soft:Ui.Gold,true);
  if(Ui.Button(x,y,150,52,"Rimetti il mio",!same,null,16)){trial=look;if(self)self.Build(look);}
  if(Ui.Primary(x+162,y,k-162,52,total==0?"Indossa":"Compra e indossa",!same&&sim.Cash>=total,20)&&(total==0||Send("pay "+total))){foreach(var q in kinds)owned.Add(q+""+Part(trial,q));PlayerPrefs.SetString("armadio",string.Join("|",owned));look=trial;PlayerPrefs.SetString("look",look.Pack());PlayerPrefs.Save();Sound.Play("vittoria",.7f);life.Burst(player.transform.position+Vector3.up*1.6f,14,0);}
  Ui.Text(40,Ui.H-54,"Trascina per girarti",16,Ui.Ivory,true);
 }
 // ---------------------------------------------------------------- terza persona
 Puppet self;public bool Third{get;private set;}float orbit;Vector3 lastSelf;
 /// <summary>Il proprio omino: visibile in terza persona e quando ci si prova un vestito.</summary>
 void LateUpdate(){
  if(!player||Lobbying)return;float dt=Time.deltaTime;if(NapView()||PerchView())return;bool fit=Fitting,show=fit||Third&&!driving&&!player.seated&&!player.Down&&panel!="deal";
  if(boostLeft>0)boostLeft-=dt;player.pace=boostLeft>0?1.3f:1;
  if(show&&!self){self=new GameObject("Il mio omino").AddComponent<Puppet>();self.Build(fit?trial:look);}else if(!show&&self){Destroy(self.gameObject);self=null;}
  if(!show)return;if(!fit&&self.look.Pack()!=look.Pack())self.Build(look);
  var feet=player.transform.position;self.transform.position=feet;var eye=player.eye.transform;
  if(fit){
   var seen=player.Read();if(seen.held&&seen.pointer.x<Screen.width*.55f)spinMe-=seen.look.x*.5f;self.transform.rotation=Quaternion.Euler(0,player.transform.eulerAngles.y+180+spinMe,0);self.speed=0;self.pose=Puppet.Pose.Stand;
   float yaw=player.transform.eulerAngles.y;var back=Quaternion.Euler(0,yaw,0);bool face=panel=="barber"||closet==1;var aim=feet+Vector3.up*(face?1.42f:1.0f);var want=aim+back*new Vector3(0,.12f,face?-1.7f:-3.0f);if(Physics.SphereCast(aim,.18f,want-aim,out var hit,(want-aim).magnitude,1,QueryTriggerInteraction.Ignore))want=aim+(want-aim).normalized*Mathf.Max(.9f,hit.distance);
   eye.position=want;eye.rotation=Quaternion.LookRotation(aim-want)*Quaternion.Euler(0,face?11:17,0);return;
  }
  var move=feet-lastSelf;move.y=0;lastSelf=feet;float v=dt>0?move.magnitude/dt:0;self.speed=v<8?Mathf.Lerp(self.speed,v,1-Mathf.Exp(-14*dt)):0;self.pose=Puppet.Pose.Stand;
  float to=v>.4f&&v<20?Quaternion.LookRotation(move).eulerAngles.y:player.transform.eulerAngles.y;self.transform.rotation=Quaternion.Slerp(self.transform.rotation,Quaternion.Euler(0,to,0),1-Mathf.Exp(-11*dt));
  self.air=!player.Grounded;if(self.phoning!=phone.Open){self.phoning=phone.Open;self.Hold(phone.Open?city.Spawn("Food_telefono",transform,Vector3.zero,0,.09f):null);}
  if(player.busy||player.paused&&panel==null)return;var pivot=feet+Vector3.up*1.62f+player.transform.right*.42f;var turn=Quaternion.Euler(player.Pitch,player.transform.eulerAngles.y,0);var goal=pivot-turn*Vector3.forward*2.9f;
  if(Physics.SphereCast(feet+Vector3.up*1.5f,.2f,goal-(feet+Vector3.up*1.5f),out var wall,(goal-feet-Vector3.up*1.5f).magnitude,1,QueryTriggerInteraction.Ignore))goal=feet+Vector3.up*1.5f+(goal-feet-Vector3.up*1.5f).normalized*Mathf.Max(.1f,wall.distance-.05f);eye.SetPositionAndRotation(goal,turn);
  // solo se un muro schiaccia la camera sulla nuca l'omino sparisce
  self.Reveal((goal-(feet+Vector3.up*1.45f)).sqrMagnitude>.8f);
 }
 // ---------------------------------------------------------------- autobus
 void BusPage(string from){
  Window("Autobus","Cinque dollari, venticinque minuti",620,300);for(int i=0;i<2;i++){bool here=townIds[i]==from;if(Offer(TownNames[i],here?"Sei già qui":townLines[i],5,false,!here)){int k=i;foreach(var a in city.plan.acts)if(a.kind=="bus"&&a.place==townIds[k]&&Send("bus")){panel=null;player.busy=false;var p=new Vector3(a.x,0,a.z);p.z-=1.3f;p.y=City.Ground(p.x,p.z)+.1f;player.Teleport(p,180);Sound.Play("clacson",.4f);break;}return;}}
 }
 void Banner(){
  if(townAge>4.5f||townNow<0)return;float a=Mathf.Clamp01(townAge*2)*Mathf.Clamp01((4.5f-townAge)*1.4f);float y=Ui.H*.2f;Ui.Veil(Ui.W/2-430,y-90,860,270,.75f*a);Ui.Text(Ui.W/2-500,y,TownNames[townNow],58,Ui.A(Ui.Ivory,a),true,TextAnchor.MiddleCenter,1000);float lw=Ui.Measure(TownNames[townNow],58,true);Ui.Panel(Ui.W/2-lw/2*a,y+76,lw*a,3,Ui.A(Ui.Gold,a),2);Ui.Text(Ui.W/2-500,y+88,townLines[townNow],19,Ui.A(Ui.Gold,a),true,TextAnchor.MiddleCenter,1000);
 }
}
}
