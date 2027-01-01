using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Le finestre della città, tutte con la stessa regola: a sinistra si sceglie, a destra si vede bene cosa si sta scegliendo.
/// Niente numeri nascosti: quanto hai, quanto ti resta, cosa cambia. Le foto dei posti escono da Tools/Blender/Locandina/facciate.py.
/// </summary>
public partial class Town {
 float px,py,pw;string focus="";int looked=-1;float lookAge;
 static readonly Color Fill=new Color(1,.95f,.86f,.055f),FillOver=new Color(1,.95f,.86f,.11f),Dark=new Color(0,0,0,.22f);
 // ---------------------------------------------------------------- pezzi comuni
 /// <param name="money">0 niente, 1 le tue tasche, 2 il conto da cui paga la banda.</param>
 void Window(string title,string sub,float w,float h,int money=0){
  // con il testo grande la finestra può non starci: si rimpicciolisce attorno al centro
  Ui.Panel(0,0,Ui.W,Ui.H,new Color(.05f,.035f,.04f,.5f),0);float fit=Mathf.Min(1,Mathf.Min((Ui.H-28)/h,(Ui.W-28)/w));if(fit<1)GUI.matrix=GUI.matrix*Matrix4x4.TRS(new Vector3(Ui.W/2*(1-fit),Ui.H/2*(1-fit),0),Quaternion.identity,new Vector3(fit,fit,1));pw=w;px=(Ui.W-w)/2;py=(Ui.H-h)/2;
  // la finestra arriva con un piccolo slancio invece di comparire di colpo
  float pop=1-Mathf.Pow(1-Mathf.Clamp01(panelAge*5.5f),3);if(pop<1){float z=Mathf.Lerp(.94f,1,pop);GUI.matrix=GUI.matrix*Matrix4x4.TRS(new Vector3(Ui.W/2*(1-z),Ui.H/2*(1-z)+26*(1-pop),0),Quaternion.identity,new Vector3(z,z,1));}
  Ui.Sheet(px,py,w,h,28);Ui.Text(px+34,py+22,title,28,Ui.Ivory,true,TextAnchor.MiddleLeft,w);Ui.Text(px+34,py+60,sub,16,Ui.Soft,false,TextAnchor.MiddleLeft,w);
  if(Ui.Button(px+w-104,py+26,72,36,"Esc",true,null,14))Close();
  if(money>0){bool pool=money==2&&sim.Shared;Ui.Text(px+w-430,py+22,pool?"Conto comune":"In tasca",13,Ui.Soft,true,TextAnchor.MiddleRight,310);Ui.Text(px+w-430,py+40,Ui.Money(pool?sim.Bank:sim.Cash),22,pool?Ui.Mint:Ui.Gold,true,TextAnchor.MiddleRight,310);}
  if(focus!=title){focus=title;looked=-1;}py+=100;
 }
 /// <summary>La cosa guardata cambia: l'anteprima riparte con un piccolo movimento.</summary>
 void Look1(int i){if(looked==i)return;looked=i;lookAge=Time.unscaledTime;}
 float Fresh1=>1-Mathf.Pow(1-Mathf.Clamp01((Time.unscaledTime-lookAge)*5),3);
 /// <summary>Foto incorniciata di un posto, sedici noni.</summary>
 static void Photo(float x,float y,float w,string id,float alpha=1){float h=w*9/16;Ui.Panel(x-5,y-3,w+10,h+12,new Color(0,0,0,.3f),9);Ui.Panel(x-5,y-5,w+10,h+10,Ui.A(Ui.Ivory,.92f*alpha+.08f),8);Ui.Panel(x,y,w,h,Ui.Night,4);Ui.Picture(x,y,w,h,"foto_"+id,alpha);}
 /// <summary>Un dato con la sua barra.</summary>
 static void Gauge(float x,float y,float w,string label,string value,float part,Color c){Ui.Text(x,y,label,14,Ui.Soft,true);Ui.Text(x,y,value,14,Ui.Ivory,true,TextAnchor.MiddleRight,w);Ui.Bar(x,y+26,w,6,part,c);}
 /// <summary>Numero grande con sotto cosa vuol dire.</summary>
 static void Tile(float x,float y,float w,string value,string label,Color c){Ui.Panel(x,y,w,70,Fill,12);Ui.Text(x,y+7,value,22,c,true,TextAnchor.MiddleCenter,w);Ui.Text(x,y+41,label,13,Ui.Soft,true,TextAnchor.MiddleCenter,w);}
 static void Pips(float x,float y,int have,int max,Color c){for(int i=0;i<max;i++)Ui.Panel(x+i*20,y,14,14,i<have?c:new Color(1,.95f,.86f,.14f),7);}
 void Left(float x,float y,float w,int price,bool pool){int have=pool?sim.Bank:sim.Cash,rest=have-price;Ui.Text(x,y,rest>=0?"Ti restano":"Ti mancano",14,Ui.Soft,true);Ui.Text(x,y-3,Ui.Money(Mathf.Abs(rest)),18,rest>=0?Ui.Ivory:Ui.Loss,true,TextAnchor.MiddleRight,w);}
 /// <summary>Risposta numerata: si preme il tasto o si clicca.</summary>
 bool Choice(int n,float x,float y,float w,string text,string note=null,bool strong=false,bool can=true){
  float h=note==null?46:64;Ui.Cap(x,y+h/2-14,n.ToString());bool hit=Ui.Button(x+46,y,w-46,h,note==null?text:"",can,strong?Ui.Gold:(Color?)null,18);
  if(note!=null){bool over=can&&Ui.Hover(x+46,y,w-46,h);var c=!can?Ui.A(Ui.Ivory,.34f):over?Ui.Night:strong?Ui.Gold:Ui.Ivory;Ui.Text(x+46,y+8,text,18,c,true,TextAnchor.MiddleCenter,w-46,false);Ui.Text(x+46,y+35,note,14,over?Ui.Night:Ui.Soft,false,TextAnchor.MiddleCenter,w-46,false);}
  return hit||can&&panelAge>.25f&&Event.current.type==EventType.Repaint&&player.Read().slot==n;
 }
 bool Offer(string title,string detail,int price,bool done,bool can=true,string icon=null,bool common=false){
  bool over=Ui.Hover(px+30,py,pw-60,72);Ui.Panel(px+30,py,pw-60,72,over?FillOver:Fill,14);if(over)Ui.Panel(px+30,py+14,4,44,Ui.Gold,2);float x=px+50;if(icon!=null){Ui.Picture(px+40,py+6,70,60,icon);x=px+124;}
  Ui.Text(x,py+9,title,19,Ui.Ivory,true,TextAnchor.MiddleLeft,pw);Ui.Text(x,py+39,detail,15,Ui.Soft,false,TextAnchor.MiddleLeft,pw);
  bool hit=false;if(done)Ui.Text(px+pw-190,py+20,"Vostro",18,Ui.Mint,true,TextAnchor.MiddleCenter,140);else hit=Ui.Button(px+pw-186,py+15,136,42,price>0?Ui.Money(price):"Scegli",can&&(common?sim.Bank:sim.Cash)>=price,Ui.Gold);py+=82;return hit;
 }
 // ---------------------------------------------------------------- banconi
 /// <summary>Una cosa in vendita: immagine, nome, effetto, prezzo. have e max: quante ne hai in borsa. stats: barre dell'anteprima.</summary>
 struct Ware1 {public string icon,name,text,own;public int price,have,max,heal;public bool can,common;public (string label,string value,float part)[] stats;public System.Action buy;}
 void Counter1(string title,string sub,List<Ware1> list,string extra=null,bool extraOn=false,System.Action more=null){
  int n=list.Count,cols=n<=4?2:n<=6?3:4,rows=(n+cols-1)/cols;const float cw=176,side=304;float left=cols*(cw+12)-12,tall=Mathf.Max(rows*200-12,list.Exists(g=>g.stats!=null)?446:388),ch=Mathf.Min(222,(tall-(rows-1)*12)/rows),w=34+left+22+side+34,h=100+tall+30+(extra!=null?54:0);
  Window(title,sub,w,h,1);if(looked<0||looked>=n)Look1(Mathf.Max(0,list.FindIndex(g=>g.own==null)));
  for(int i=0;i<n;i++){var g=list[i];float x=px+34+i%cols*(cw+12),y=py+i/cols*(ch+12);bool over=Ui.Hover(x,y,cw,ch),on=looked==i;if(over)Look1(i);bool rich=(g.common?sim.Bank:sim.Cash)>=g.price;
   Ui.Panel(x,y,cw,ch,on?FillOver:Fill,14);if(on)Ui.Frame(x,y,cw,ch,Ui.A(Ui.Gold,.85f),14,2);Ui.Picture(x+32,y+10,cw-64,ch-96,g.icon,g.own!=null||g.can?1:.45f);Ui.Text(x,y+ch-81,g.name,16,Ui.Ivory,true,TextAnchor.MiddleCenter,cw,false);
   if(g.own!=null)Ui.Text(x,y+ch-43,g.own,15,Ui.Mint,true,TextAnchor.MiddleCenter,cw,false);else if(Ui.Button(x+14,y+ch-46,cw-28,36,g.price>0?Ui.Money(g.price):"Scegli",g.can&&rich,Ui.Gold,17))g.buy();
   if(g.have>0){Ui.Panel(x+cw-38,y+9,28,24,Ui.Gold,12);Ui.Text(x+cw-38,y+8,"×"+g.have,13,Ui.Night,true,TextAnchor.MiddleCenter,28,false);}}
  // anteprima
  var s=list[looked];float sx=px+34+left+22,sy=py,k=Fresh1;Ui.Panel(sx,sy,side,tall,Dark,16);Ui.Veil(sx+side/2-150,sy-16,300,230,.35f);float big=150+12*k;Ui.Picture(sx+side/2-big*.72f,sy+92-big/2+8*(1-k),big*1.44f,big,s.icon,s.own!=null||s.can?1:.6f);
  float q=sy+182;Ui.Text(sx+22,q,s.name,21,Ui.Gold,true,TextAnchor.MiddleLeft,side-30);q+=34;q+=Ui.Block(sx+22,q,s.text+(s.text.EndsWith(".")?"":"."),16,Ui.Ivory,side-44)+12;
  if(s.stats!=null)foreach(var (label,value,part) in s.stats){Gauge(sx+22,q,side-44,label,value,part,Ui.Gold);q+=42;}
  else if(s.heal>0){float now=health/Vigor.Max;Ui.Text(sx+22,q,"Vita",14,Ui.Soft,true);Ui.Text(sx+22,q,"+"+s.heal,14,Ui.Mint,true,TextAnchor.MiddleRight,side-44);Ui.Bar(sx+22,q+26,side-44,7,Mathf.Min(1,now+s.heal/(float)Vigor.Max),Ui.A(Ui.Mint,.45f));if(now>.02f)Ui.Panel(sx+22,q+26,(side-44)*now,7,Ui.Mint,3.5f);q+=44;}
  float foot=sy+tall-34;if(s.max>0){Ui.Text(sx+22,foot-34,"Nella borsa",14,Ui.Soft,true);Pips(sx+side-22-s.max*20+6,foot-28,s.have,s.max,Ui.Gold);}
  if(s.own!=null)Ui.Text(sx+22,foot,s.own,16,Ui.Mint,true);else if(s.price>0)Left(sx+22,foot,side-44,s.price,s.common);
  if(extra!=null&&Ui.Button(px+34,py+tall+16,w-68,40,extra,extraOn,Ui.Loss,16))more();
 }
 // ---------------------------------------------------------------- un locale: comprarlo o mandarlo avanti
 void VenuePage(string id){
  var v=Venues.Find(id);bool mine=sim.Has(id);const float shot=392;float deep=Mathf.Max(0,(v.Room.Count-1)/5-1)*74,h=(mine?v.Palace?662:608:540)+deep;Window(v.Name,v.Cover,880,h,2);float x=px+36,rx=px+36+shot+28,rw=pw-shot-100;
  Photo(x,py+4,shot,id);Ui.Block(rx,py,v.Pitch+".",17,Ui.Ivory,rw);float q=py+56;Ui.Over(rx,q,v.Palace?"Ci stanno":"Nel retro ci stanno",Ui.Gold);q+=24;
  // quello che ci sta, con la sua immagine e quante ne hai già messe
  string told1=null;int i=0;const float cell=78;foreach(var r in v.Room){float cx=rx+i%5*(cell+5),cy=q+i/5*(cell-4);var g=Venues.Goods[r.Key];int has=sim.Number(v,r.Key);bool over=Ui.Hover(cx,cy,cell,cell-9);if(over)told1=(r.Value>1?r.Value+" ":"")+g.Some(r.Value)+"  ·  "+g.Text;Ui.Panel(cx,cy,cell,cell-9,over?FillOver:Fill,10);Ui.Picture(cx+12,cy+3,cell-24,42,g.Icon,mine&&has==0?.5f:1);Ui.Text(cx,cy+44,mine?has+" di "+r.Value:"×"+r.Value,13,mine&&has>=r.Value?Ui.Mint:Ui.Ivory,true,TextAnchor.MiddleCenter,cell,false);i++;}
  float low=py+4+shot*9/16+24+deep;Ui.Text(x,low,told1??(mine?"Passa sugli arredi per sapere quanto rendono":"Passa sugli arredi per sapere cosa rendono: si comprano a parte"),15,told1!=null?Ui.Gold:Ui.Soft,told1!=null,TextAnchor.MiddleLeft,pw);low+=36;
  if(!mine){
   bool can=sim.Unlocked(v);Ui.Block(x,low,!can?"Prima compra: "+Venues.All[System.Array.IndexOf(Venues.All,v)-1].Name+".":v.Palace?"Un prezzo solo per tutti e tre i piani.":"Nel prezzo ci sono il locale e il retro, con la sua porta dietro."+(v.Id=="laundry"?" L'operaio al banco c'è già.":" Per aprire davanti ti serve un commesso.")+(v.Front>0?" Il negozio davanti rende "+Ui.Money(v.Front)+" l'ora.":""),16,can?Ui.Ivory:Ui.Amber,pw-72);
   if(Ui.Primary(x,py+h-100-90,pw-72-250,56,"Compra per "+Ui.Money(v.Price),can&&sim.Bank>=v.Price,22)&&Send("venue "+id)){Sound.Play("missione",.8f);floor.Refresh();}Left(px+pw-36-226,py+h-100-74,226,v.Price,true);return;}
  int close=sim.Reopens(v),till=sim.Till(v),desk=sim.Till(v,"front");bool boss=sim.Hired(v,"Manager")>0;float tw=(pw-72-36)/4;
  Tile(x,low,tw,close>0?"Sigillato":sim.BackOpen(v)?"Aperto":"Chiuso",close>0?"fino al giorno "+close:sim.BackOpen(v)?"il retro lavora":"il retro è fermo",close>0?Ui.Loss:sim.BackOpen(v)?Ui.Mint:Ui.Amber);Tile(x+(tw+12),low,tw,sim.Guests(v).ToString(),sim.Guests(v)==1?"cliente adesso":"clienti adesso",Ui.Ivory);Tile(x+2*(tw+12),low,tw,Ui.Money(Mathf.RoundToInt(sim.Rate(v))),"all'ora",Ui.Gold);Tile(x+3*(tw+12),low,tw,Ui.Money(till),boss?"ritira il manager":"da ritirare",till>0?Ui.Mint:Ui.Soft);low+=86;
  string warn=sim.Bustle<1?"Non vi si vede in giro: clienti al "+Mathf.RoundToInt(sim.Bustle*100)+"%. Fate qualcosa e tornano":!sim.Served(v)?"Davanti non c'è nessuno: assumi un commesso":!boss?"Senza manager rendi metà, e le macchine le svuoti tu una per una":null;if(warn!=null){Ui.Diamond(x+7,low+13,5,Ui.Amber);Ui.Text(x+24,low,warn,15,Ui.Amber,true,TextAnchor.MiddleLeft,pw);}else Ui.Text(x,low,sim.Shared?"Il manager versa ogni giocata sul conto comune":"Il manager ti accredita ogni giocata",15,Ui.Soft);low+=26;
  {string bar=sim.RushBar(v);int won=sim.StarsOf(id);Ui.Diamond(x+7,low+13,5,bar==""?Ui.Mint:Ui.Gold);Ui.Text(x+24,low,"Serata piena, ogni giorno dalle 17 alle 23  ·  "+(bar==""?"si può fare adesso: carrello nel retro":bar)+(won>0?"  ·  migliore "+won+(won==1?" stella":" stelle"):""),15,bar==""?Ui.Mint:Ui.Soft,true,TextAnchor.MiddleLeft,pw);low+=36;}
  bool shut=sim.Closed.Contains(id);if(Ui.Chip(x,low,110,42,"Aperto",!shut))Send("open "+id+" 1");if(Ui.Chip(x+118,low,110,42,"Chiuso",shut))Send("open "+id+" 0");if(Ui.Button(x+252,low,150,42,"Arredi",sim.HasPhone))OpenApp("arredi",id);if(Ui.Button(x+412,low,150,42,"Personale",sim.HasPhone))OpenApp("personale",id);
  if(!v.Palace&&!boss&&Ui.Button(x+572,low,pw-72-572,42,desk>0?"Ritira "+Ui.Money(desk)+" dalla cassa":"Cassa vuota",desk>0,Ui.Gold)&&Send("till "+id+" front"))Sound.Play("cassa",.8f);
  if(v.Palace){low+=54;Ui.Text(x,low+6,"Insegna",17,Ui.Soft,true);Ui.Panel(x+94,low,300,42,Ui.Lift,12);sign=Field(new Rect(x+110,low+6,270,30),sign??sim.Sign,12);if(Ui.Button(x+410,low,140,42,"Accendi",true,Ui.Gold))if(Send("name "+sign))city.Letters(sim.Sign);}
 }
 // ---------------------------------------------------------------- casse e furgone
 void DockPage(string place){
  bool depot=place=="depot";var v=depot?null:Venues.Find(place);var spot=Spot(place);bool van=VanNear(new Vector3(spot.x,0,spot.z));var here=sim.Boxes(place).GroupBy(b=>b).ToList();
  var list=depot?Venues.Goods.Values.ToList():Venues.Goods.Values.Where(g=>sim.Number(v,g.Id)>0).ToList();int per=7,rows=Mathf.Max(1,(list.Count+per-1)/per);const float cw=112,ch=144;
  Window(depot?"Magazzino all'ingrosso":v.Name+"  ·  carico e scarico",depot?"Prezzi da grossista, 25% in meno. Il trasporto è affar vostro":"Le casse viaggiano nel furgone, sei alla volta",72+per*(cw+8)-8,100+100+34+rows*(ch+8)+40+ch+26,2);float x=px+36;string told1=null;int load1=sim.Crates("van");
  // il furgone coi suoi sei posti
  Ui.Panel(x,py,pw-72,88,Dark,14);Ui.Picture(x+10,py+6,112,76,"Van",sim.Has("Van")?van?1:.55f:.25f);Ui.Text(x+134,py+12,!sim.Has("Van")?"Serve il furgone":van?"Furgone qui accanto":"Furgone lontano",17,van?Ui.Mint:Ui.Amber,true);Ui.Text(x+134,py+42,!sim.Has("Van")?"Lo vende Auto Sprint":van?depot?load1+" casse a bordo, "+(Sim.VanRoom-load1)+" posti liberi":"Clicca una cassa per scaricare":"Portalo qui vicino",14,Ui.Soft);
  var load=sim.Boxes("van");for(int i=0;i<Sim.VanRoom;i++){float cx=x+392+i*71;bool full=i<load.Count,over=Ui.Hover(cx,py+10,64,68);Ui.Panel(cx,py+10,64,68,over&&full?FillOver:Fill,10);if(!full){Ui.Frame(cx+8,py+18,48,52,new Color(1,.95f,.86f,.12f),8,1.5f);continue;}var g=Venues.Goods[load[i]];Ui.Picture(cx+5,py+15,54,54,g.Icon);if(over)told1=g.Name+(depot?"  ·  in viaggio":"  ·  clicca per scaricare qui");if(!depot&&i==0)Ui.Frame(cx,py+10,64,68,Ui.A(Ui.Gold,.8f),10,2);if(!depot&&van&&Ui.Tap(cx,py+10,64,68)&&Send("unload "+place)){Sound.Play("striscio",.8f);floor.Refresh();}}
  py+=100;
  void Cards1(List<Good> l,System.Func<Good,string> tag,System.Action<Good,float,float> foot,float y){for(int i=0;i<l.Count;i++){var g=l[i];float cx=x+i%per*(cw+8),cy=y+i/per*(ch+8);bool over=Ui.Hover(cx,cy,cw,ch);if(over)told1=g.Name+"  ·  "+g.Text;Ui.Panel(cx,cy,cw,ch,over?FillOver:Fill,11);Ui.Picture(cx+14,cy+6,cw-28,66,g.Icon);int z=Ui.Measure(g.Name,13,true)>cw-10?11:13;Ui.Text(cx,cy+73,g.Name,z,Ui.Ivory,true,TextAnchor.MiddleCenter,cw,false);string t=tag(g);if(t!=null){Ui.Panel(cx+cw-34,cy+6,28,22,Ui.Gold,11);Ui.Text(cx+cw-34,cy+4,t,13,Ui.Night,true,TextAnchor.MiddleCenter,28,false);}foot(g,cx,cy+ch-40);}}
  float head=py;py+=30;
  if(list.Count>0)Cards1(list,g=>depot?null:"×"+sim.Number(v,g.Id),(g,cx,cy)=>{if(depot){if(Ui.Button(cx+6,cy,cw-12,34,Ui.Money(Sim.Trade(g.Id)),sim.Has("Van")&&sim.Bank>=Sim.Trade(g.Id)&&sim.Crates("depot")<24,Ui.Gold,14))Send("order "+g.Id);}else if(Ui.Button(cx+6,cy,cw-12,34,"Smonta",true,null,14)){Send("pack "+place+" "+g.Id);floor.Refresh();}},py);else Ui.Text(x,py+40,"La sala è ancora vuota",16,Ui.Soft);
  py+=rows*(ch+8)+2;float mid=py;py+=30;var wait=here.Take(per).Select(b=>Venues.Goods[b.Key]).ToList();
  if(wait.Count>0)Cards1(wait,g=>"×"+here.First(b=>b.Key==g.Id).Count(),(g,cx,cy)=>{bool set=!depot&&v.Room.TryGetValue(g.Id,out int room)&&sim.Back(v)&&sim.Number(v,g.Id)<room;if(Ui.Button(cx+6,cy,set?46:cw-12,34,set?"Su":"Carica",van&&load.Count<Sim.VanRoom,Ui.Gold,14)&&Send("load "+place+" "+g.Id))Sound.Play("striscio",.8f);if(set&&Ui.Button(cx+56,cy,cw-62,34,"Monta",true,Ui.Mint,13)){Send("set "+place+" "+g.Id);floor.Refresh();}},py);else Ui.Text(x,py+40,depot?"Ordina dal listino: le casse arrivano qui, pronte da caricare":"Nessuna cassa in deposito",16,Ui.Soft);
  Ui.Over(x,head,depot?"Listino":"Montati in sala",Ui.Gold);Ui.Over(x,mid,depot?"Pronte da caricare":"Casse in deposito",Ui.Gold);if(told1!=null)Ui.Text(x+200,head-4,told1,15,Ui.Ivory,true,TextAnchor.MiddleRight,pw-72-200);
 }
 // ---------------------------------------------------------------- sportello: prima di premere si vede come cambiano i due saldi
 void Counter(){
  Window("Sportello","Conto comune della banda",760,500);float half=(pw-72-64)/2;int shift=0;float top=py;py+=124;int[] cut={20,100,1000};
  void Row(string label,string way,int have,Color tone,int sign1){Ui.Text(px+36,py+9,label,18,Ui.Ivory,true);for(int i=0;i<4;i++){int n=i<3?cut[i]:have;bool ok=have>=n&&n>0;if(ok&&Ui.Hover(px+156+i*142,py,132,42))shift=n*sign1;if(Ui.Button(px+156+i*142,py,132,42,i<3?Ui.Money(n):"Tutto",ok,tone,16)&&Send("bank "+way+" "+n))Sound.Play("cassa",.7f);}py+=54;}
  Row("Versa","in",sim.Cash,Ui.Mint,1);Row("Preleva","out",sim.Bank,null1,-1);
  void Box(float x,string label,string note,int sum,int d,Color c){Ui.Panel(x,top,half,104,Fill,16);Ui.Text(x+20,top+9,label,15,Ui.Soft,true);Ui.Text(x+20,top+30,Ui.Money(sum+d),34,d==0?c:Color.Lerp(c,Color.white,.25f),true);Ui.Text(x+20,top+74,d==0?note:(d>0?"+":"−")+Ui.Money(Mathf.Abs(d)),14,d==0?Ui.Soft:d>0?Ui.Mint:Ui.Loss,d!=0);}
  Box(px+36,"In tasca tua","paga cibo, vestiti e mezzi",sim.Cash,-shift,Ui.Gold);Box(px+36+half+64,"Conto comune","paga locali, slot e stipendi",sim.Bank,shift,Ui.Mint);float ax=px+36+half+32,ay=top+52;var c1=shift==0?Ui.A(Ui.Ivory,.25f):Ui.Gold;for(int i=0;i<3;i++)Ui.Text(ax-30+(shift<0?2-i:i)*14,ay-20,shift<0?"‹":"›",26,Ui.A(c1,shift==0?1:.45f+.55f*Mathf.Repeat(Time.unscaledTime*2-i*.33f,1)),true,TextAnchor.MiddleCenter,32,false);
  py+=6;Ui.Text(px+36,py,"Se ti stendono perdi una parte di quello che hai in tasca. Sul conto i soldi sono al sicuro.",15,Ui.Soft);py+=34;Ui.Over(px+36,py,"Ultimi movimenti",Ui.Gold);py+=24;
  if(sim.Moves.Count==0)Ui.Text(px+36,py,"Ancora nessuno",15,Ui.Soft);for(int i=0;i<sim.Moves.Count&&i<3;i++){var m=sim.Moves[i];Ui.Text(px+36,py+i*26,"Giorno "+m.day+"  ·  "+m.why+(m.who!=""?"  ·  "+m.who:""),15,Ui.Ivory);Ui.Text(px+36,py+i*26,(m.sum>0?"+":"−")+Ui.Money(Mathf.Abs(m.sum)),15,m.sum>0?Ui.Mint:Ui.Loss,true,TextAnchor.MiddleRight,pw-72);}
 }
 // ---------------------------------------------------------------- autobus
 void BusPage(string from){
  Window("Autobus","Cinque dollari, venticinque minuti",800,430,1);const float cw=352;for(int i=0;i<2;i++){bool here=townIds[i]==from;float x=px+36+i*(cw+24);bool over=!here&&Ui.Hover(x,py,cw,300);Ui.Panel(x-8,py-4,cw+16,304,over?FillOver:Fill,16);Photo(x+5,py+9,cw-10,townIds[i],here?.55f:1);Ui.Text(x+8,py+222,TownNames[i],22,here?Ui.Soft:Ui.Gold,true);Ui.Text(x+8,py+254,here?"Sei già qui":townLines[i],15,Ui.Soft);
   if(!here&&Ui.Button(x+cw-112,py+232,104,44,"$5",sim.Cash>=5,Ui.Gold,18)){int k=i;foreach(var a in city.plan.acts)if(a.kind=="bus"&&a.place==townIds[k]&&Send("bus")){panel=null;player.busy=false;var p=new Vector3(a.x,0,a.z);p.z-=1.3f;p.y=City.Ground(p.x,p.z)+.1f;player.Teleport(p,180);Sound.Play("clacson",.4f);break;}return;}}
 }
 // ---------------------------------------------------------------- il colpo: cosa serve, cosa si rischia, cosa si porta via
 void Robbery(string shop){
  bool shut=!sim.ShopOpen(shop);var needs=sim.Needs(shop);Window(shut?"La serratura":"Mani svelte",shut?"Di notte si nota meno":"Il commesso è lì davanti",800,Mathf.Max(400,236+needs.Count*34));float x=px+36+372,w=pw-36-372-36;Photo(px+41,py+5,340,shop);
  if(!sim.Restocked(shop)){Ui.Block(x,py,"Scaffali vuoti. Riprova fra un giorno o due.",18,Ui.Amber,w,true);return;}
  float risk=shut?.2f:.36f;float gy=py+222;Ui.Text(px+36,gy,"Sospetto",14,Ui.Soft,true);Ui.Text(px+36,gy,Mathf.RoundToInt(sim.Heat*100)+"%  ›  "+Mathf.RoundToInt(Mathf.Min(1,sim.Heat+risk)*100)+"%",14,Ui.Loss,true,TextAnchor.MiddleRight,350);Ui.Bar(px+36,gy+27,350,8,Mathf.Min(1,sim.Heat+risk),Ui.A(Ui.Loss,.5f));if(sim.Heat>.02f)Ui.Panel(px+36,gy+27,350*sim.Heat,8,Ui.Loss,4);
  float q=py;if(needs.Count>0){Ui.Over(x,q,"Cosa serve",Ui.Gold);q+=28;foreach(var (text,met) in needs){Ui.Panel(x,q+5,18,18,met?Ui.Mint:new Color(1,.95f,.86f,.14f),9);if(met)Ui.Diamond(x+9,q+14,3.5f,Ui.Night);Ui.Text(x+30,q,text,17,met?Ui.Ivory:Ui.Soft,true,TextAnchor.MiddleLeft,w);q+=34;}q+=8;}
  if(!sim.CanRob(shop)){Ui.Text(x,q,"Non sei ancora pronto per questo",17,Ui.Amber,true);return;}
  int low=shop=="jewel"?420:shop=="fashion"?170:80;Ui.Picture(x-4,q-2,76,64,"loot");Ui.Text(x+82,q+2,"Refurtiva da "+Ui.Money(low)+" a "+Ui.Money(low+59),17,Ui.Ivory,true);Ui.Text(x+82,q+30,"I pegni ne pagano il "+Mathf.RoundToInt(sim.FenceShare*100)+"%",14,Ui.Soft);q+=84;
  if(stage==0){if(Ui.Primary(x,q,w,52,"Procedi",true,20)){stage=1;panelAge=0;Sound.Play("grimaldello",.8f);}}else{Ui.Text(x,q,"Riempi la borsa…",18,Ui.Ivory,true);Ui.Bar(x,q+36,w,10,panelAge/4.2f,Ui.Gold);}
 }
 // ---------------------------------------------------------------- faccia a faccia
 void BaronPage(){
  if(baronStage<0||sim.Done("baron"+baronStage)>0){Close();return;}var s=scenes[baronStage];const float w=860;float h=326;px=(Ui.W-w)/2;py=Ui.H-h-56;pw=w;Ui.Sheet(px,py,w,h);Screens.Avatar(px+34,py+32,116,Tale.Baron);Ui.Text(px+180,py+24,Tale.Baron,26,Ui.Gold,true);Ui.Block(px+180,py+66,s.says,20,Ui.Ivory,w-220);
  void Say1(int i,string text){if(Choice(i+1,px+34,py+196+i*54,w-68,text,null,i==1))BaronAnswer(i,true,nick);}
  Say1(0,s.soft);if(panel=="barone")Say1(1,s.hard);
  if(coop.Company>0&&panel=="barone")Ui.Text(px+180,py+h-22,"Risponde chi si decide per primo, a nome di tutti",13,Ui.Soft,true);
 }
 void ThugPage(){
  if(!thug){Close();return;}Window("Uomo del Barone",sim.Plot=="esca"?"Porta via i clienti davanti a "+Venues.Find(sim.PlotAt).Name:"Grida che i tuoi bicchieri sono truccati",700,300,1);Screens.Avatar(px+40,py+12,120,"Uomo del Barone","Bodyguard0");float x=px+190,w=pw-190-36;
  if(Choice(1,x,py,w,"Offrigli un lavoro migliore  ·  "+Ui.Money(Payoff),"Lo paghi tu, e cambia marciapiede",true,sim.Cash>=Payoff)&&Send("pay "+Payoff)){Send("foil "+sim.Plot);Sound.Play("cassa",.7f);if(thug)crowd.Say(thug.transform,"Il Barone paga meno. Buona serata!");Close();return;}
  if(Choice(2,x,py+80,w,"Le maniere forti","Sinistro colpisce, destro para, Ctrl schiva")){var at=thug.transform.position;var l=thug.look;Destroy(thug.gameObject);thug=null;Close();brawler=Challenge(l,at,null,"");crowd.Say(brawler.body.transform,"Il Barone mi paga anche per questo");}
 }
 // ---------------------------------------------------------------- inviti
 static readonly Color Lilac=new Color32(170,92,230,255);
 static void Initial(float x,float y,float d,string name,Color c){Ui.Panel(x-2,y-2,d+4,d+4,Ui.Night,d/2+2);Ui.Panel(x,y,d,d,c,d/2);Ui.Text(x,y+d/2-d*.42f,name.Substring(0,1).ToUpperInvariant(),(int)(d*.46f),Ui.Ivory,true,TextAnchor.MiddleCenter,d,false);}
 void Invited(){
  if(coop.steam==null||!coop.steam.On||coop.steam.Invites.Count==0)return;var q=coop.steam.Invites[coop.steam.Invites.Count-1];bool loud=Ui.Loud;Ui.Loud=true;const float w=480;float x=Ui.W/2-w/2,y=26;Ui.Sheet(x,y,w,128,22);Initial(x+26,y+30,62,q.from,Lilac);Ui.Text(x+108,y+16,q.from+" ti invita",22,Ui.Ivory,true);Ui.Text(x+108,y+47,Lobbying?"Entra nella sua partita":"Lasci questa città ed entri nella sua. F9 accetta",14,Ui.Soft,true);
  if(Lobbying||Cursor.visible){if(Ui.Button(x+108,y+76,130,36,"Entra",true,Ui.Mint,15))coop.steam.Join(q.lobby);if(Ui.Button(x+248,y+76,130,36,"Più tardi",true,null,15))coop.steam.Invites.Clear();}
  if(Event.current.type==EventType.KeyDown&&Event.current.keyCode==KeyCode.F9){coop.steam.Join(q.lobby);Event.current.Use();}Ui.Loud=loud;
 }
 readonly HashSet<ulong> invited=new HashSet<ulong>();int friendPage;
 /// <summary>Amici Steam in linea, con invito diretto.</summary>
 void Invites(float x,float y,float w,float h){
  bool loud=Ui.Loud;Ui.Loud=true;Ui.Sheet(x,y,w,h,26);Ui.Text(x+28,y+22,"Invita su Steam",24,Ui.Ivory,true);if(coop.steam==null||!coop.steam.On){Ui.Block(x+28,y+72,(coop.steam?.Problem??"Steam non attivo")+". Chi è nella tua stessa casa trova la partita da solo, sotto «Entra da un amico».",16,Ui.Soft,w-56);Ui.Loud=loud;return;}
  var l=coop.steam.Friends();int per=(int)((h-130)/58),pages=Mathf.Max(1,(l.Count+per-1)/per);friendPage=Mathf.Clamp(friendPage,0,pages-1);if(l.Count==0)Ui.Block(x+28,y+72,"Nessun amico in linea in questo momento.",16,Ui.Soft,w-56);
  for(int i=0;i<per&&friendPage*per+i<l.Count;i++){var f=l[friendPage*per+i];float q=y+70+i*58;Ui.Panel(x+20,q,w-40,52,Ui.Hover(x+20,q,w-40,52)?FillOver:Fill,13);Initial(x+32,q+8,36,f.Name,f.Playing?Ui.Teal:new Color32(92,80,88,255));string n=f.Name.Length>18?f.Name.Substring(0,17)+"…":f.Name;Ui.Text(x+82,q+4,n,16,Ui.Ivory,true);Ui.Text(x+82,q+26,f.Playing?"sta giocando":"in linea",13,f.Playing?Ui.Mint:Ui.Soft,true);bool sent=invited.Contains(f.Id);if(f.Lobby!=0&&!coop.Hosting){if(Ui.Button(x+w-122,q+9,90,34,"Entra",true,Ui.Mint,14))coop.steam.Join(f.Lobby);}else if(Ui.Button(x+w-122,q+9,90,34,sent?"Inviato":"Invita",!sent,Ui.Gold,14)&&coop.steam.Invite(f.Id))invited.Add(f.Id);}
  if(pages>1){if(Ui.Button(x+20,y+h-52,54,36,"‹",friendPage>0))friendPage--;if(Ui.Button(x+w-74,y+h-52,54,36,"›",friendPage<pages-1))friendPage++;}Ui.Loud=loud;
 }
}
}
