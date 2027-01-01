using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Locali, casse, tavoli diretti da voi, irruzioni, autobus e viaggi fra le cittadine.</summary>
public partial class Town {
 public Floor floor;public Transform Dealing{get;private set;}
 public Vector3 Here=>driving?ride.root.position:player.transform.position;
 string dealKind;int dealStake,mood;float cursor,sweep;string dealt;int[] stakes=new int[3];bool swapped;
 static readonly string[] guests={"Milo","Nora","Elia","Teo","Ada","Bruno","Livia","Santo","Greta","Pietro"};readonly string[] who=new string[3];
 // ---------------------------------------------------------------- dove siamo
 static readonly string[] townIds={"borgo","riva"};public static readonly string[] TownNames={"Borgo Grotta","Riva d'Oro"};static readonly string[] townLines={"dove tutto comincia","si prega di arrivare ricchi"};
 public static int TownAt(Vector3 p)=>p.x<72?0:p.x>130?1:-1;
 int townNow=-2;
 /// <summary>Locale di gioco in cui ci si trova, se esiste.</summary>
 Venue Inside(Vector3 p){foreach(var q in city.plan.places){var v=Venues.Find(q.id);if(v==null)continue;var o=Quaternion.Inverse(Quaternion.Euler(0,q.r,0))*(p-new Vector3(q.x,0,q.z));var h=city.Hall(q.id);if(Mathf.Abs(o.x)<h.w/2&&o.z>.2f&&o.z<h.d)return v;}return null;}
 Layout.Place Spot(string id)=>System.Array.Find(city.plan.places,p=>p.id==id);
 static readonly Color32[] siren={new Color32(255,60,50,255),new Color32(70,130,255,255)};Light flash;float wail;
 void Routes(float dt){
  int t=TownAt(Here);if(t>=0&&t!=townNow){bool first=townNow==-2;townNow=t;if(!first)News(null,TownNames[t],townLines[t],Ui.Gold);if(sim.Done("t_"+townIds[t])==0)Send("see "+townIds[t]);}
  // sirena e lampeggiante sul locale visitato
  bool on=sim.Raid!=null;if(on){var p=Spot(sim.Raid.Venue);if(!flash){flash=new GameObject("Lampeggiante").AddComponent<Light>();flash.type=LightType.Point;flash.range=22;flash.intensity=40;}flash.transform.position=new Vector3(p.x,City.Ground(p.x,p.z)+3,p.z)+Quaternion.Euler(0,p.r,0)*Vector3.back*3;flash.color=siren[(int)(Time.time*4)%2];if((wail-=dt)<0){wail=2.6f;Sound.Play("sirena",.5f);}}
  else wail=0;if(flash)flash.enabled=on;
 }
 // ---------------------------------------------------------------- irruzione
 void RaidCard(){
  var r=sim.Raid;var v=Venues.Find(r.Venue);const float w=470;float x=26,y=Ui.H*.5f-170;float beat=.5f+.5f*Mathf.Sin(Time.unscaledTime*8);
  Ui.Loud=true;Ui.Sharp=11;Ui.Sheet(x,y,w,316);Ui.Panel(x+11,y+104,3,184,Color.Lerp(new Color32(255,70,62,255),new Color32(70,130,255,255),beat),1.5f);Screens.Avatar(x+20,y+20,62,Tale.Bruni);Ui.Text(x+98,y+18,"Polizia alla porta",25,Ui.Ivory,true);Ui.Text(x+98,y+52,v.Name+"  ·  "+r.Left+" secondi",16,Ui.Amber,true);Ui.Bar(x+20,y+94,w-40,6,Mathf.Clamp01(r.Left/60f),Ui.Loss);
  void Way(int i,string label,string sub,bool can,string cmd){float q=y+112+i*66;Ui.Panel(x+16,q,w-32,58,new Color(1,1,1,can?.06f:.02f),10);Ui.Cap(x+30,q+16,(i+1).ToString());Ui.Text(x+74,q+5,label,18,can?Ui.Ivory:Ui.Soft,true);Ui.Text(x+74,q+31,sub,14,Ui.Soft);if(can&&(Ui.Tap(x+16,q,w-32,58)||Event.current.type==EventType.Repaint&&player.Read().slot==i+1)){Send("raid "+cmd);floor.Refresh();}}
  Way(0,"Paga il silenzio  ·  "+Ui.Money(r.Bribe),sim.Bank>=r.Bribe?"Restate aperti, e lei un po' più ricca":"Mancano "+Ui.Money(r.Bribe-sim.Bank)+(sim.Shared?" sul conto comune":""),sim.Bank>=r.Bribe,"pay");Way(1,"Abbassa la serranda","Retro chiuso per "+r.Days+(r.Days==1?" giorno":" giorni")+", nessuna multa",true,"close");
  Way(2,"Nascondi tutto  ·  "+sim.HideChance(v)+"%","Se va male: un giorno in più e multa",true,"hide");Ui.Loud=false;Ui.Sharp=Ui.Square;
 }
 // ---------------------------------------------------------------- tavolo diretto da voi
 void Deal(string kind,Transform at){
  Dealing=at;dealKind=kind;Play("deal",at);floor.Refresh();NewDeal();
 }
 /// <summary>Il tavolo che si sta dirigendo, come lo chiama Sim: locale e numero del mobile.</summary>
 string DeskKey{get{if(hallNow==null||!Dealing)return "";int k=floor.tables.FindIndex(t=>t.at==Dealing);var d=k<0?default:sim.Desks(hallNow).ElementAtOrDefault(k);return d.unit==null?"":hallNow.Id+"."+d.unit;}}
 int DeskChips{get{string k=DeskKey;int c=k.IndexOf('.');return c<0?0:sim.Chips(Venues.Find(k.Substring(0,c)),k.Substring(c+1));}}
 void NewDeal(){
  dealt=null;swapped=false;sweep=0;mood=0;int hour=Venues.Goods[dealKind].Hour;dealStake=0;for(int i=0;i<3;i++){stakes[i]=Mathf.Max(5,Hustle.Deal.Stake(hour,luck)/3/5*5);dealStake+=stakes[i];who[i]=guests[(luck.Next(3)+i*3)%guests.Length];}
  // chi ha prenotato porta i suoi soldi: tre mani, divise fra tutti
  var party=Booked;if(party!=null){dealStake=0;for(int i=0;i<3;i++){stakes[i]=Mathf.Max(5,party.Pay/9/5*5);dealStake+=stakes[i];}who[0]=People.Who(party.Who).Name;}
  int cover=Mathf.Max(9,sim.Cash+DeskChips);if(dealStake>cover){for(int i=0;i<3;i++)stakes[i]=Mathf.Max(1,cover/3);dealStake=stakes.Sum();}
  result=null;after=null;gameAge=0;if(Classic){OpenTable();return;}Lay();
 }
 void Settle(int value,bool caught,string line){dealt=line;var party=Booked;turnOf=9;gameAge=1;Outcome(line,value>0);Send("deal "+value+" "+(caught?1:0)+" "+(party!=null?party.Id:0)+" "+DeskKey);Sound.Play(caught?"sconfitta":value>0?"cassa":"delusione",.8f);if(value>0)life.Burst(Dealing.position+Vector3.up*1.1f,Mathf.Clamp(5+value/14,6,30),Mathf.Clamp(value/40,0,10));}
 /// <summary>Barra che scorre: verde trucco riuscito, rosso ti vedono, il resto è fortuna.</summary>
 void Hand7(){
  float green=sim.Sleight+(covered>0?.12f:0),c=cursor;bool ok=Mathf.Abs(c-.5f)<green,bad=covered<=0&&(c<.12f||c>.88f);
  double p=ok?.9:.53;if(bad&&luck.Next(100)<55){Settle(-dealStake,true,"Qualcuno ha visto la mano muoversi");return;}
  bool win=luck.NextDouble()<p;string s=dealKind=="dice"?(win?"Sette fuori":"Punto dei clienti"):dealKind=="poker"?(win?"Colore del banco":"Full del cliente"):win?"Vince il banco":"Vince il punto";swapped=true;Unfold(win,()=>Settle(win?dealStake:-dealStake,false,s+"  ·  "+(win?"+":"−")+Ui.Money(dealStake)));
 }
 void DealTick(float dt){sweep+=dt;cursor=Mathf.PingPong(sweep*.75f,1);if(after!=null&&!felt.Busy){var f=after;after=null;f();return;}if(dealt==null&&!swapped&&turnOf==2&&!felt.Busy&&player.Read().pulse)Hand7();}
 // ---------------------------------------------------------------- casse e furgone
 bool VanNear(Vector3 at)=>ride!=null&&ride.model=="Van"&&(ride.root.position-at).sqrMagnitude<17*17;
 readonly List<GameObject> cargo=new List<GameObject>();int cargoSeen=-1;
 void Cargo(){
  if(ride==null||ride.model!="Van"){cargoSeen=-1;cargo.Clear();return;}int n=sim.Crates("van");if(n==cargoSeen)return;cargoSeen=n;foreach(var c in cargo)if(c)Destroy(c);cargo.Clear();
  for(int i=0;i<n;i++)cargo.Add(city.Spawn("SlotCrate",ride.root,new Vector3(i%2==0?-.42f:.42f,.48f,.05f-i/2*.86f),i*7%5-2));
 }
 // ---------------------------------------------------------------- acquisto e gestione di un locale
 string sign;
 void OpenApp(string tab,string id){panel=null;if(!phone.Open)phone.Toggle();phone.Halls(tab,id);player.busy=true;}
 // ---------------------------------------------------------------- negozi
 /// <summary>Una cosa in vendita, come la vede ogni bancone: immagine, nome, una riga, prezzo.</summary>
 /// <summary>Tutti i banconi della città sono questa finestra: immagini grandi in griglia, un tasto solo per ognuna.</summary>
 void ShopPage(string shop){
  var list=new List<Ware1>();var spot=Spot(shop);bool theft=sim.Robbable(shop);foreach(var id in Shelves.Shops[shop]){var p=Shelves.Find(id);bool food=Sim.Food.Contains(id),own=p.Once&&sim.Has(id)||id=="kit"&&sim.Held("kit")>=Vigor.Kits||food&&sim.Held(id)>=5||Sim.Toss.TryGetValue(id,out var air1)&&sim.Held(id)+air1.buy>air1.most;
   list.Add(new Ware1{icon=p.Icon,name=p.Name,text=p.Text,price=p.Price,can=true,heal=Vigor.Heal(id),have=food||id=="kit"||Sim.Toss.ContainsKey(id)?sim.Held(id):0,max=Sim.Toss.ContainsKey(id)?Sim.Most(id):food?5:id=="kit"?Vigor.Kits:0,own=own?food||id=="kit"||Sim.Toss.ContainsKey(id)?"Borsa piena":"Ce l'hai":null,buy=()=>{if(!Send("buy "+id))return;Sound.Play("cassa",.7f);bought=id;beltAge=0;if(id=="pasta")Cure("pasta");if(food)Tell(p.Name+" nella borsa: premi "+(sim.Belt.IndexOf(id)+1));}});}
  Counter1(spot!=null?spot.title:"Dolcezze",theft?"Aperto fino alle 20":"Prego, si accomodi",list,theft?"Mani svelte, mentre il commesso guarda":null,theft&&sim.CanRob(shop),()=>Show("rob:"+shop));
 }
 void PawnPage(){
  var l=new List<Ware1>();void Add(string icon,string name,string text,int price,string own,bool can,System.Action buy)=>l.Add(new Ware1{icon=icon,name=name,text=text,price=price,own=own,can=can,buy=buy});
  if(!sim.HasPhone)Add("telefono","Telefono dello zio","Rubrica piena, batteria eterna",Sim.Price["phone"],null,true,()=>{if(Send("buy phone")){Sound.Play("telefono",.9f);Tell("Premi T per aprire il telefono");}});
  Add("Skateboard","Skateboard","Più veloce che a piedi",Sim.Price["skate"],sim.Has("skate")?"Ce l'hai":null,true,()=>Send("buy skate"));Add("loot","Vendi la refurtiva",sim.Loot>0?"Vale "+Ui.Money(sim.Loot)+", ne paga il "+Mathf.RoundToInt(sim.FenceShare*100)+"%":"Non hai niente da vendere",0,sim.Loot>0?null:"Niente",true,()=>Send("fence"));
  Add("crowbar","Piede di porco","Apre i negozi dopo la chiusura",Sim.Price["crowbar"],sim.Held("crowbar")>0?"Ce l'hai":null,true,()=>Send("buy crowbar"));Add("cutter","Tagliavetro",sim.Mine.Any()?"Per vetrine che non si rompono":"Solo a chi ha un'attività vera",Sim.Price["cutter"],sim.Held("cutter")>0?"Ce l'hai":null,sim.Mine.Any(),()=>Send("buy cutter"));
  if(sim.HasPhone||sim.Heat>.05f)Add("cash","Una buona parola","Il sospetto scende del 30%",sim.BribeCost,sim.Heat>.05f?null:"Non serve",true,()=>Send("bribe"));Counter1("Banco dei pegni","Sopra il bancone nessuna domanda, sotto nessuna risposta",l);
 }
 void CavePage(){
  var l=new List<Ware1>();foreach(var (id,icon,name,text) in new[]{("bed1","Bed","Letto vero","Il sonno abbassa il sospetto il doppio"),("light1","Stove","Stufa e luce","Calda contro il gocciolio"),("safe1","Safe","Cassaforte","Dimezza multe e sequestri"),("compare","cups","Compare per oggi","Un finto cliente: puntate più alte del 50%")}){string k=id;l.Add(new Ware1{icon=icon,name=name,text=text,price=Sim.Price[id],can=true,own=sim.Has(id)?id=="compare"?"Al lavoro":"Tuo":null,buy=()=>Send("buy "+k)});}
  Counter1("La grotta","Umida, sporca, vostra",l);
 }
 void CarsPage(){
  var l=new List<Ware1>();foreach(var (id,n,d) in Phone.Rides){string k=id;l.Add(new Ware1{icon=id,name=n,text=d,price=Sim.Price[id],can=true,common=id=="Van",stats=new[]{("Velocità",Mathf.RoundToInt(Pace(id)*3.6f)+" km/h",Pace(id)/30f),("Sull'erba",id=="CarClassic"?"come su strada":"a metà",id=="CarClassic"?1f:.55f),id=="Van"?("Carico",Sim.VanRoom+" casse",1f):("Ingombro",id=="CarLimo"?"enorme":id=="Scooter"?"minimo":id=="Apetta"||id=="CarCity"?"piccolo":"medio",id=="CarLimo"?1f:id=="Scooter"?.15f:id=="Apetta"||id=="CarCity"?.35f:.6f)},own=sim.Has(id)?"Tuo":null,buy=()=>{if(Send("buy "+k))Tell("Preso. Fattelo portare dal telefono, app Garage");}});}
  Counter1("Auto Sprint","Consegna e colore si scelgono dal telefono",l);
 }
 // ---------------------------------------------------------------- abiti e barbiere, provati addosso
 Look trial;int closet;float spinMe;readonly HashSet<string> owned=new HashSet<string>();public bool Fitting=>panel=="fashion"||panel=="barber";float boostLeft;
 static readonly string[] Accents=new[]{"B9B2A6"}.Concat(Look.Tops).ToArray();
 static readonly char[] kinds={'s','h','x','f','c','t','p','d','n','a','w'};
 static int Part(Look l,char k)=>k switch{'s'=>l.style,'h'=>l.hair,'x'=>l.extra,'f'=>l.face,'c'=>l.shoe,'t'=>l.top,'p'=>l.pants,'n'=>l.neck,'a'=>l.tone,'w'=>l.cloth,_=>l.shade};
 void Fit(string where){trial=look;closet=0;spinMe=0;owned.Clear();foreach(var s in PlayerPrefs.GetString("armadio","").Split('|'))if(s!="")owned.Add(s);foreach(var k in kinds)owned.Add(k+""+Part(look,k));Show(where);}
 public void TryOn(string where)=>Fit(where);
 int Price(char k,int i)=>i==Part(look,k)||owned.Contains(k+""+i)?0:Shelves.Cost(k,i);
 void FitPage(bool barber){
  const float w=560;float h=Mathf.Min(Ui.H-60,800);px=Ui.W-w-40;py=(Ui.H-h)/2;Ui.Sheet(px,py,w,h,26);float x=px+28,y=py+20,k=w-56;Ui.Text(x,y,barber?"Barbiere":"Eleganza",32,Ui.Ivory,true);if(Ui.Button(px+w-100,y+4,72,34,"Esc",true,null,14)){Close();return;}y+=54;
  string[] tabs=barber?new[]{"Tagli","Tinta","Barba"}:new[]{"Capi","Cappelli","Collo","Colori","Dettagli"};for(int i=0;i<tabs.Length;i++)if(Ui.Chip(x+i*(k/tabs.Length),y,k/tabs.Length-7,38,tabs[i],closet==i))closet=i;y+=54;bool changed=false;
  // immagine grande sopra, nome e prezzo sotto: la scelta si fa guardando
  void Grid(char kind,IEnumerable<int> ids,string[] names,int per,float ch){int n=0;float cw=k/per;int z=per>4?12:14;foreach(int i in ids){float cx=x+n%per*cw,cy=y+n/per*ch,w1=cw-7,h1=ch-7;bool on=Part(trial,kind)==i,over=Ui.Hover(cx,cy,w1,h1);int cost=Price(kind,i);Ui.Panel(cx,cy,w1,h1,on?Ui.A(Ui.Gold,.16f):new Color(1,1,1,over?.16f:.07f),13);if(on)Ui.Frame(cx,cy,w1,h1,Ui.Gold,13,2.5f);string art="t_"+(kind=='s'?"style":kind=='h'?"hair":kind=='x'?"extra":kind=='n'?"neck":kind=='w'?"cloth":"face")+i;float d=(kind=='s'?h1-41:Mathf.Min(w1-6,h1-41))+(over?4:0);Ui.Picture(cx+(w1-d)/2,cy+3-(over?4:0),d,d,art);Ui.Text(cx,cy+h1-41,names[i],z,Ui.Ivory,true,TextAnchor.MiddleCenter,w1,false);Ui.Text(cx,cy+h1-23,cost==0?"tuo":Ui.Money(cost),13,cost==0?Ui.Mint:Ui.Gold,true,TextAnchor.MiddleCenter,w1,false);if(Ui.Tap(cx,cy,w1,h1)&&!on){Set(kind,i);changed=true;}n++;}y+=(n+per-1)/per*ch+8;}
  void Tints(string label,char kind,string[] set){Ui.Over(x,y,label);y+=24;int per=set.Length>16?10:8;float gap=per>8?50:62,down=per>8?47:56;for(int i=0;i<set.Length;i++)if(Ui.Swatch(x+4+i%per*gap,y+i/per*down,per>8?36:42,Look.Tone(set[i]),Part(trial,kind)==i)){Set(kind,i);changed=true;}y+=(set.Length+per-1)/per*down+14;}
  void Set(char kind,int i){switch(kind){case 's':trial.style=i;break;case 'h':trial.hair=i;break;case 'x':trial.extra=i;break;case 'f':trial.face=i;break;case 'c':trial.shoe=i;break;case 't':trial.top=i;break;case 'p':trial.pants=i;break;case 'n':trial.neck=i;break;case 'a':trial.tone=i;break;case 'w':trial.cloth=i;break;default:trial.shade=i;break;}Sound.Play("tocco",.4f);}
  if(barber){if(closet==0)Grid('h',Shelves.Cuts,Look.HairNames,4,132);else if(closet==1)Tints("Colore dei capelli",'d',Look.Shades);else if(look.sex==0)Grid('f',Enumerable.Range(0,Look.Faces.Length),Look.Faces,3,190);else Ui.Block(x,y,"Niente barba da sistemare qui: prova tagli e tinta.",17,Ui.Soft,k);}
  else if(closet==0)Grid('s',Enumerable.Range(0,Look.Styles.Length),Look.Styles,6,170);else if(closet==1)Grid('h',Shelves.Hats,Look.HairNames,4,132);else if(closet==2){Grid('n',Enumerable.Range(0,Look.Necks.Length),Look.Necks,6,118);Grid('w',Enumerable.Range(0,Look.Cloths.Length),Look.Cloths,6,118);Tints("Colore degli accenti",'a',Accents);}else if(closet==3){Tints("Sopra",'t',Look.Tops);Tints("Sotto",'p',Look.Bottoms);Tints("Scarpe",'c',Look.Shoes);}else Grid('x',Enumerable.Range(0,Look.Extras.Length),Look.Extras,4,132);
  if(changed&&self)self.Build(trial);int total=0;foreach(var q in kinds)total+=Price(q,Part(trial,q));bool same=trial.Pack()==look.Pack();y=py+h-84;Ui.Text(x,y-34,same?"Provati qualcosa: ti vedi qui a sinistra":total==0?"È già tutto tuo":"Totale "+Ui.Money(total),18,same?Ui.Soft:Ui.Gold,true);
  if(Ui.Button(x,y,150,52,"Rimetti il mio",!same,null,16)){trial=look;if(self)self.Build(look);}
  if(Ui.Primary(x+162,y,k-162,52,total==0?"Indossa":"Compra e indossa",!same&&sim.Cash>=total,20)&&(total==0||Send("pay "+total))){foreach(var q in kinds)owned.Add(q+""+Part(trial,q));PlayerPrefs.SetString("armadio",string.Join("|",owned));look=trial;PlayerPrefs.SetString("look",look.Pack());PlayerPrefs.Save();Sound.Play("vittoria",.7f);life.Burst(player.transform.position+Vector3.up*1.6f,14,0);}
  Ui.Text(40,Ui.H-54,"Trascina per girarti",16,Ui.Ivory,true);
 }
 // ---------------------------------------------------------------- terza persona
 Puppet self;public bool Third{get;private set;}float orbit;Vector3 lastSelf;
 /// <summary>Il proprio omino: visibile in terza persona e quando ci si prova un vestito.</summary>
 void LateUpdate(){Shot();FistView(Time.deltaTime);Puppet.Lens=Lobbying?Vector3.down*999:player.eye.transform.position;Puppet.Bubble=game!=null&&game!="deal"?.95f:.14f;}
 void Shot(){
  if(!player||Lobbying)return;float dt=Time.deltaTime;if(PongView()||FairView()||GameView()||NapView()||PerchView())return;bool fit=Fitting,show=fit||Third&&!driving&&!player.seated&&!player.Down;
  if(boostLeft>0)boostLeft-=dt;player.pace=boostLeft>0?1.3f:1;
  if(show&&!self){self=new GameObject("Il mio omino").AddComponent<Puppet>();self.mine=true;self.Build(fit?trial:look);}else if(!show&&self){Destroy(self.gameObject);self=null;}
  if(!show)return;if(!fit&&self.look.Pack()!=look.Pack())self.Build(look);
  var feet=player.transform.position;self.transform.position=feet;var eye=player.eye.transform;
  if(fit){
   var seen=player.Read();if(seen.held&&seen.pointer.x<Screen.width*.55f)spinMe-=seen.look.x*.5f;self.transform.rotation=Quaternion.Euler(0,player.transform.eulerAngles.y+180+spinMe,0);self.speed=0;self.low=false;self.pose=Motion.Pose.Stand;
   float yaw=player.transform.eulerAngles.y;var back=Quaternion.Euler(0,yaw,0);bool face=panel=="barber"||closet==1;var aim=feet+Vector3.up*(face?1.42f:1.0f);var want=aim+back*new Vector3(0,.12f,face?-1.7f:-3.0f);if(Physics.SphereCast(aim,.18f,want-aim,out var hit,(want-aim).magnitude,1,QueryTriggerInteraction.Ignore))want=aim+(want-aim).normalized*Mathf.Max(.9f,hit.distance);
   eye.position=want;eye.rotation=Quaternion.LookRotation(aim-want)*Quaternion.Euler(0,face?11:17,0);return;
  }
  var move=feet-lastSelf;move.y=0;lastSelf=feet;float v=dt>0?move.magnitude/dt:0;self.speed=v<8?Mathf.Lerp(self.speed,v,1-Mathf.Exp(-14*dt)):0;self.pose=dancing>=0?Motion.Pose.Dance:Motion.Pose.Stand;self.low=player.Low;
  float to=v>.4f&&v<20?Quaternion.LookRotation(move).eulerAngles.y:player.transform.eulerAngles.y;self.transform.rotation=Quaternion.Slerp(self.transform.rotation,Quaternion.Euler(0,to,0),1-Mathf.Exp(-11*dt));
  self.air=!player.Grounded;if(self.phoning!=phone.Open){self.phoning=phone.Open;self.Hold(phone.Open?city.Spawn("Food_telefono",transform,Vector3.zero,0,.09f):null);}
  if(dancing>=0){DanceShot(feet,eye);return;}if(player.busy||player.paused&&panel==null)return;var pivot=feet+Vector3.up*(player.Height-.03f)+player.transform.right*.42f;var turn=Quaternion.Euler(player.Pitch,player.transform.eulerAngles.y,0);var goal=pivot-turn*Vector3.forward*2.9f;
  if(Physics.SphereCast(feet+Vector3.up*(player.Height-.15f),.2f,goal-(feet+Vector3.up*(player.Height-.15f)),out var wall,(goal-feet-Vector3.up*(player.Height-.15f)).magnitude,1,QueryTriggerInteraction.Ignore))goal=feet+Vector3.up*(player.Height-.15f)+(goal-feet-Vector3.up*(player.Height-.15f)).normalized*Mathf.Max(.1f,wall.distance-.05f);eye.SetPositionAndRotation(goal,turn);
  // solo se un muro schiaccia la camera sulla nuca l'omino sparisce
  self.Reveal((goal-(feet+Vector3.up*(player.Height-.2f))).sqrMagnitude>.8f);
 }
 // ---------------------------------------------------------------- autobus
}
}
