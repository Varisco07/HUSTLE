using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Telefono: messaggi della storia, catalogo arredi, personale, affari, garage, colpi, banda e mappa.</summary>
public sealed class Phone {
 public int App=-1;int page,thread=-1;float opened;
 public bool Open{get;private set;}
 /// <summary>Consegna dell'auto scelta, richiesta della mappa, colore della vernice.</summary>
 public Action<string,int> Car;public Action Map;public Action<int> Work;public Func<bool> Busy;public Func<List<string>> Crew;public Action<float,float,float,float> Invite;public int Unread;
 static readonly (string name,string icon,Color color)[] apps={
  ("Messaggi",null,new Color32(82,176,112,255)),("Arredi","Sofa",new Color32(224,152,70,255)),("Personale","face_croupier0",new Color32(92,122,206,255)),("Affari","cash",new Color32(42,120,96,255)),
  ("Garage","CarSport",new Color32(196,76,66,255)),("Lavori","crowbar",new Color32(74,62,92,255)),("Banda",null,new Color32(166,92,172,255)),("Fornitore","merce",new Color32(150,104,62,255)),
  ("Banca",null,new Color32(24,132,96,255)),("Impero","crown",new Color32(112,58,118,255)),("Oggi","news",new Color32(120,130,146,255)),("Traguardi","trophy",new Color32(44,72,116,255))};
 public static readonly (string id,string name,string text)[] Rides={("Scooter","Motorino","54 km/h, si infila ovunque"),("Apetta","Apetta","Tre ruote e un cassone di frutta. 50 km/h in discesa"),("CarCity","Utilitaria","68 km/h, parte sempre"),("Van","Furgone","Sei casse di slot e tavoli alla volta"),("CarClassic","Fuoristrada","Il prato non lo ferma"),("CarSpider","Spider","Senza tetto: ti vedono tutti, ed è questo il punto"),("CarSport","Sprint GT","Oltre i 100. Si sente arrivare"),("CarLimo","Limousine","Sei metri di nero. Quella del Barone è uguale")};
 string venue="laundry";int kind;
 /// <summary>Apre arredi e personale già sul locale giusto.</summary>
 public void Focus(string id){venue=id;page=0;}
 static readonly (string id,string icon,string name,string text)[] cave={("bed1","Bed","Letto vero","Il sonno abbassa il sospetto il doppio"),("light1","Stove","Stufa e luce","Calda contro il gocciolio"),("safe1","Safe","Cassaforte","Dimezza multe e sequestri")};
 public void Toggle(){Open=!Open;App=-1;page=0;thread=-1;opened=Time.unscaledTime;}
 /// <summary>Esc: prima torna alla schermata principale, poi chiude.</summary>
 public bool Back(){if(!Open)return false;if(App==0&&room!="")room="";else if(App>=0){App=-1;page=0;thread=-1;}else Open=false;return true;}
 float x,y;const float W=430,H=800,In=24;
 public void Draw(Sim sim,Func<string,bool> send){
  if(!Open)return;float t=Mathf.Clamp01((Time.unscaledTime-opened)*5),ease=1-(1-t)*(1-t);x=Ui.W-W-60;y=(Ui.H-Mathf.Min(H,Ui.H-40))/2+(1-ease)*120;
  float k=Mathf.Min(1,(Ui.H-40)/H);var old=GUI.matrix;GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,y,0),Quaternion.identity,new Vector3(k,k,1));x=0;y=0;
  // la mano sta dietro, le dita davanti: 100 punti per unità del modello, stessi colori dell'omino
  Ui.Sharp=80;float sway=3*Mathf.Sin(Time.unscaledTime*1.3f);GUI.matrix=GUI.matrix*Matrix4x4.Translate(new Vector3(0,sway,0));Hand("mano_manica",Sleeve);Hand("mano_dietro",Skin);
  for(int i=3;i>0;i--)Ui.Panel(-i*7,-i*4+10,W+i*14,H+i*8,new Color(0,0,0,.1f),60+i*6);
  Ui.Panel(-9,-9,W+18,H+18,new Color32(206,186,148,255),62);Ui.Panel(-7,-7,W+14,H+14,new Color32(8,9,14,255),60);
  Ui.Panel(0,0,W,H,App<0?new Color32(94,34,44,255):new Color32(33,23,26,255),53);if(App>=0)Ui.Wash(4,40,W-8,H-80,.05f);
  if(App<0){for(int i=0;i<10;i++)Ui.Panel(0,H*.2f+i*46,W,H*.8f-i*46,new Color(.95f,.5f,.16f,.06f),53);Ui.Bow(W-2,H*.62f,300,.35f,180);Ui.Wash(4,40,W-8,H-80,.07f);}
  Ui.Panel(W/2-54,12,108,27,new Color32(8,9,14,255),14);Ui.Text(In+8,10,((int)sim.Minute/60).ToString("00")+":"+((int)sim.Minute/10%6)+"0",16,Ui.Ivory,true);
  for(int i=0;i<4;i++)Ui.Panel(W-74+i*7,28-i*3-4,5,6+i*3,Ui.Ivory,2);Ui.Frame(W-42,18,22,12,Ui.Ivory,4,1.5f);Ui.Panel(W-39,21,15,6,Ui.Ivory,2);
  if(App<0)Home(sim);else{
   if(Ui.Tap(In-6,52,40,40)&&!Back()){App=-1;page=0;thread=-1;}else{
    Ui.Text(In,54,"‹",34,Ui.Gold,true);Ui.Text(In+30,58,apps[App].name,27,Ui.Ivory,true);Ui.Stripes(W-In-92,70,92,4);
    switch(App){case 0:Messages(sim,send);break;case 1:Shop(sim,send);break;case 2:Staff(sim,send);break;case 3:Business(sim,send);break;case 4:Garage(sim,send);break;case 5:Jobs(sim);break;case 6:Gang(sim);break;case 7:Supplier(sim,send);break;case 8:Bank(sim);break;case 9:Empire(sim,send);break;case 10:Today(sim,send);break;case 11:Cups(sim);break;}
   }
  }
  Ui.Panel(W/2-62,H-15,124,5,Ui.A(Ui.Ivory,.75f),3);if(Ui.Tap(W/2-90,H-28,180,28)&&App>=0){App=-1;page=0;}
  Hand("mano_davanti",Skin);GUI.matrix=old;Ui.Sharp=Ui.Square;
 }
 public Color Skin=Color.white,Sleeve=Color.white;
 static void Hand(string layer,Color tone){var p=Ui.Icon(layer);if(!p)return;var c=GUI.color;GUI.color=tone;GUI.DrawTexture(new Rect(layer=="mano_davanti"?-138:-120,H-600,920,920),p);GUI.color=c;}
 static void Glyph(int app,float x,float y,float d){
  var c=Ui.Ivory;
  if(app==0){Ui.Panel(x+d*.2f,y+d*.26f,d*.6f,d*.4f,c,d*.15f);Ui.Diamond(x+d*.36f,y+d*.66f,d*.07f,c);for(int i=0;i<3;i++)Ui.Panel(x+d*(.33f+i*.14f),y+d*.43f,d*.07f,d*.07f,new Color32(60,140,88,255),d*.04f);}
  else if(app==2){Ui.Panel(x+d*.36f,y+d*.2f,d*.28f,d*.28f,c,d*.14f);Ui.Panel(x+d*.24f,y+d*.53f,d*.52f,d*.27f,c,d*.13f);}
  else if(app==6)for(int i=0;i<4;i++)Ui.SuitAt(x+d*(.19f+i%2*.34f),y+d*(.19f+i/2*.34f),d*.28f,i,c);
  else if(app==8){Ui.Diamond(x+d*.5f,y+d*.3f,d*.13f,c);Ui.Panel(x+d*.2f,y+d*.34f,d*.6f,d*.08f,c,2);for(int i=0;i<4;i++)Ui.Panel(x+d*(.25f+i*.14f),y+d*.46f,d*.07f,d*.22f,c,2);Ui.Panel(x+d*.18f,y+d*.71f,d*.64f,d*.08f,c,2);}
 }
 void Home(Sim sim){
  Ui.Text(0,78,((int)sim.Minute/60).ToString("00")+":"+((int)sim.Minute/10%6)+"0",74,Ui.Ivory,true,TextAnchor.MiddleCenter,W);Ui.Text(0,166,Screens.Week[(sim.Day-1)%7]+", giorno "+sim.Day,18,Ui.Soft,true,TextAnchor.MiddleCenter,W);
  Ui.Panel(In,216,W-2*In,96,new Color(0,0,0,.28f),24);Ui.Text(In+20,226,sim.Shared?"In tasca":"I tuoi soldi",13,Ui.Soft,true);Ui.Text(In+20,246,Ui.Money(sim.Cash),29,Ui.Ivory,true);if(sim.Shared){Ui.Text(In+206,226,"Conto comune",13,Ui.Soft,true);Ui.Text(In+206,246,Ui.Money(sim.Bank),29,Ui.Mint,true);}Ui.Text(In+206,sim.Shared?284:255,Ui.Money(Mathf.RoundToInt(sim.Rate()))+" all'ora",13,Ui.Soft,true);
  const float d=76;float gap=(W-2*In-4*d)/3;
  for(int i=0;i<apps.Length;i++){
   float ax=In+i%4*(d+gap),ay=334+i/4*114;bool over=Ui.Hover(ax,ay,d,d);Ui.Panel(ax,ay+4,d,d,new Color(0,0,0,.25f),22);Ui.Panel(ax,ay,d,d,over?Color.Lerp(apps[i].color,Color.white,.2f):apps[i].color,22);Ui.Panel(ax+4,ay+3,d-8,d*.4f,new Color(1,1,1,.09f),19);
   if(apps[i].icon!=null)Ui.Picture(ax+8,ay+8,d-16,d-16,apps[i].icon);else Glyph(i,ax,ay,d);Ui.Text(ax-14,ay+d+5,apps[i].name,14,Ui.Ivory,true,TextAnchor.MiddleCenter,d+28);
   int badge=i==0?Waiting(sim):i==10?Ready(sim):0;if(badge>0){Ui.Panel(ax+d-15,ay-8,24,24,Ui.Loss,12);Ui.Text(ax+d-15,ay-12+2,badge.ToString(),14,Ui.Ivory,true,TextAnchor.MiddleCenter,24,false);}
   if(Ui.Tap(ax,ay,d,d+24)){{App=i;page=0;thread=-1;room="";}}
  }
  var m=sim.Current;if(m!=null){Ui.Panel(In,682,W-2*In,82,new Color(0,0,0,.3f),24);Screens.Avatar(In+16,700,44,m.Who);Ui.Text(In+74,688,m.Title,17,Ui.Gold,true);Ui.Block(In+74,714,m.Task,14,Ui.Ivory,W-2*In-92);}
 }
 int Ready(Sim sim){int n=0;var l=sim.Today();for(int i=0;i<3;i++)if(!sim.DareTaken(i)&&sim.DareProgress(l[i])>=l[i].Need)n++;return n;}
 // ---------------------------------------------------------------- messaggi: storia, clienti, squadra
 string room="";readonly Dictionary<string,float> read=new Dictionary<string,float>();float now1;
 /// <summary>Messaggi non letti di una conversazione.</summary>
 int Fresh(Sim sim,string id){float seen=read.TryGetValue(id,out float t)?t:-1;int n=0;foreach(var m in sim.Chats)if(m.Room==id&&m.From!=""&&m.At>seen)n++;return n;}
 public int Waiting(Sim sim){int n=Unread;foreach(var id in sim.Chats.Select(m=>m.Room).Distinct())n+=Fresh(sim,id);return n;}
 /// <summary>All'apertura della partita la posta vecchia conta come letta.</summary>
 public void Archive(Sim sim){read.Clear();foreach(var m in sim.Chats)read[m.Room]=Mathf.Max(m.At,read.TryGetValue(m.Room,out float t)?t:0);}
 static Look Face(Buyer b)=>Look.Any(new System.Random(b.Seed*131+9),b.Sex);
 /// <summary>Tondo con l'iniziale, nel colore del vestito di quella persona: per strada la riconosci da lì.</summary>
 void Coin(float cx,float cy,float d,string id){if(id==Sim.Team){Ui.Panel(cx,cy,d,d,new Color32(150,104,62,255),d/2);Ui.Picture(cx+d*.14f,cy+d*.14f,d*.72f,d*.72f,"merce");return;}var b=Shady.Who(id);var c=Look.Tone(Look.Tops[Face(b).top%Look.Tops.Length]);Ui.Panel(cx-2,cy-2,d+4,d+4,Ui.Ivory,(d+4)/2);Ui.Panel(cx,cy,d,d,c,d/2);bool pale=c.r+c.g+c.b>1.9f;Ui.Text(cx,cy+d/2-d*.42f,b.Name.StartsWith("Il ")?b.Name.Substring(3,1):b.Name.Substring(0,1),(int)(d*.5f),pale?Ui.Night:Ui.Ivory,true,TextAnchor.MiddleCenter,d,!pale);}
 void Messages(Sim sim,Func<string,bool> send){
  if(room==""){Inbox(sim);return;}if(room!="storia"){Conversation(sim,send);return;}Story1(sim,send);
 }
 void Inbox(Sim sim){
  float ay=108;bool Row(string title,string line,string side,int fresh,Action<float> pic,bool alert=false){bool over=Ui.Hover(In,ay,W-2*In,70);Ui.Panel(In,ay,W-2*In,70,new Color(1,1,1,over?.11f:.055f),18);pic(ay+11);Ui.Text(In+72,ay+8,title,18,Ui.Ivory,true);Ui.Text(In+72,ay+36,Cut(line,34),14,alert?Ui.Amber:Ui.Soft,alert);Ui.Text(In,ay+9,side,12,Ui.Soft,false,TextAnchor.MiddleRight,W-2*In-14);if(fresh>0){Ui.Panel(W-In-36,ay+36,22,22,Ui.Loss,11);Ui.Text(W-In-36,ay+33,fresh.ToString(),13,Ui.Ivory,true,TextAnchor.MiddleCenter,22,false);}bool hit=Ui.Tap(In,ay,W-2*In,70);ay+=77;return hit;}
  var m=sim.Current;if(Row(sim.Pending!=null?sim.Pending.Who:m!=null?m.Who:Tale.Rosa,sim.Pending!=null?sim.Pending.Title:m!=null?m.Title+": "+m.Task:"La città è vostra","",Unread,y1=>Screens.Avatar(In+12,y1,48,sim.Pending!=null?sim.Pending.Who:m!=null?m.Who:Tale.Rosa),sim.Pending!=null)){room="storia";thread=-1;}
  if(sim.AnyTool&&(sim.Crew("Artigiano").Any()||sim.Crew("Corriere").Any()||sim.Chats.Any(c=>c.Room==Sim.Team))){var last=sim.Chats.LastOrDefault(c=>c.Room==Sim.Team);if(Row("La squadra",last!=null?last.From+": "+last.Text:"Nessun messaggio",last!=null?Sim.Hourly(last.At):"",Fresh(sim,Sim.Team),y1=>Coin(In+12,y1,48,Sim.Team)))room=Sim.Team;}
  var ids=Shady.Buyers.Where(b=>sim.Knows(b.Id)).Select(b=>(b,o:sim.Orders.Find(q=>q.Who==b.Id),at:sim.Chats.Where(c=>c.Room==b.Id).Select(c=>c.At).DefaultIfEmpty(0).Max())).OrderBy(q=>q.o==null?2:q.o.State==0?0:1).ThenByDescending(q=>q.at).ToList();int per=6,pages=Mathf.Max(1,(ids.Count+per-1)/per);page=Mathf.Clamp(page,0,pages-1);
  foreach(var (b,o,at) in ids.Skip(page*per).Take(per)){var last=sim.Chats.LastOrDefault(c=>c.Room==b.Id);string line=o!=null&&o.State==0?"Vuole "+Sim.Piece(Shady.Find(o.Ware),o.Qty)+", "+Ui.Money(o.Pay):o!=null?(o.State==2?"Ci pensa il corriere":"Appuntamento "+Sim.Hourly(o.From)+"-"+Sim.Hourly(o.To)):last?.Text??"";if(Row(b.Name,line,last!=null?Sim.Hourly(last.At):"",Fresh(sim,b.Id),y1=>Coin(In+12,y1,48,b.Id),o!=null&&o.State==0))room=b.Id;}
  if(ids.Count==0)Ui.Block(In,ay+8,sim.LabOpen?"Nessun cliente, per ora. Chi si diverte ai tre bicchieri ti lascia il numero, e poi ti scrive.":"Qui arriveranno i clienti. Intanto fatti conoscere coi tre bicchieri.",15,Ui.Soft,W-2*In);if(pages>1)Pages(pages);
 }
 static string Cut(string s,int n)=>s.Length>n?s.Substring(0,n-1).TrimEnd()+"…":s;
 void Conversation(Sim sim,Func<string,bool> send){
  bool team=room==Sim.Team;var b=team?null:Shady.Who(room);if(!team&&b==null){room="";return;}read[room]=sim.Chats.Where(c=>c.Room==room).Select(c=>c.At).DefaultIfEmpty(0).Max();
  Coin(In,106,46,room);Ui.Text(In+60,102,team?"La squadra":b.Name,20,Ui.Ivory,true);if(team)Ui.Text(In+60,130,sim.Crew("Artigiano").Count()+" ai banchi, "+sim.Crew("Corriere").Count()+" in strada",14,Ui.Soft);else{int t=sim.Trust(room);Ui.Text(In+60,130,t>70?"Si fida di te":t>35?"Ti conosce":"Ti sta studiando",14,Ui.Soft);Ui.Bar(W-In-110,141,110,5,t/100f,Ui.Mint);}
  var o=team?null:sim.Orders.Find(q=>q.Who==room);float foot=team?H-172:o==null?H-60:o.State==0?H-250:H-196,q0=foot-10;var talk=sim.Chats.Where(c=>c.Room==room).ToList();
  for(int i=talk.Count-1;i>=0;i--){var m=talk[i];bool me=m.From=="";string s=team&&!me?m.From+": "+m.Text:m.Text;const float bw=290;float h=Measure(s,15,bw-30)+22;q0-=h+8;if(q0<166)break;float w=Mathf.Min(bw,Ui.Measure(s,15)+34);if(h>45)w=bw;float bx=me?W-In-w:In;Ui.Panel(bx,q0,w,h,me?new Color32(46,116,86,255):new Color32(58,60,80,255),16);Ui.Block(bx+15,q0+9,s,15,Ui.Ivory,w-28);}
  if(team){
   bool Toggle(float y1,string a,string sub,bool on){Ui.Panel(In,y1,W-2*In,52,new Color(1,1,1,.06f),16);Ui.Text(In+16,y1+5,a,15,Ui.Ivory,true);Ui.Text(In+16,y1+26,sub,12,Ui.Soft);Ui.Panel(W-In-66,y1+13,50,26,on?Ui.Mint:Ui.A(Ui.Ivory,.2f),13);Ui.Panel(on?W-In-42:W-In-64,y1+15,22,22,Ui.Ivory,11);return Ui.Tap(In,y1,W-2*In,52);}
   if(Toggle(foot,"Ordinano il materiale da soli","Dieci pezzi quando stanno per finire",sim.AutoRaw))send("auto raw "+(sim.AutoRaw?0:1));if(Toggle(foot+58,"Rispondono loro ai clienti","Se la merce c'è e il corriere pure",sim.AutoSell))send("auto sell "+(sim.AutoSell?0:1));return;}
  if(o==null)return;var ware=Shady.Find(o.Ware);bool rider=sim.Crew("Corriere").Any();Ui.Panel(In,foot,W-2*In,82,new Color(1,1,1,.07f),18);Ui.Picture(In+10,foot+8,66,66,ware.Icon);Ui.Text(In+88,foot+6,Sim.Piece(ware,o.Qty),16,Ui.Ivory,true);Ui.Text(In+88,foot+30,(o.Min==3?"Solo perfetti  ·  ":o.Min==2?"Fatti bene  ·  ":"")+Shady.Spots[b.Place].name,13,o.Min>1?Ui.Amber:Ui.Soft);Ui.Text(In+88,foot+52,((int)(o.From/1440)>sim.Day?"Domani ":"")+Sim.Hourly(o.From)+" - "+Sim.Hourly(o.To),14,Ui.Gold,true);Ui.Text(In,foot+10,Ui.Money(o.Pay),24,Ui.Mint,true,TextAnchor.MiddleRight,W-2*In-16);
  int have=sim.Ready(o.Ware,o.Min)+sim.Carried(o.Ware,o.Min);Ui.Text(In,foot+52,"Ne hai "+have,13,have>=o.Qty?Ui.Mint:Ui.Soft,true,TextAnchor.MiddleRight,W-2*In-16);float y2=foot+92,half=(W-2*In-10)/2;
  if(o.State==0){if(Ui.Button(In,y2,half,46,"Ci vado io",true,Ui.Mint,16))send("chat "+o.Id+" yes");if(Ui.Button(In+half+10,y2,half,46,rider?"Manda il corriere":"Nessun corriere",rider,Ui.Mint,15))send("chat "+o.Id+" send");if(Ui.Button(In,y2+54,half,42,o.Haggled?"Già trattato":"Tratta: "+Ui.Money(o.Pay*12/10),!o.Haggled,Ui.Gold,15))send("chat "+o.Id+" more");if(Ui.Button(In+half+10,y2+54,half,42,"No, grazie",true,Ui.Loss,15))send("chat "+o.Id+" no");}
  else{if(Ui.Button(In,y2,half,44,"Segna sulla mappa",o.State==1,Ui.Gold,15))Meet?.Invoke(o);if(Ui.Button(In+half+10,y2,half,44,o.State==2?"Ci vado io":rider?"Manda il corriere":"Nessun corriere",o.State==2||rider,null,15))send("switch "+o.Id);}
 }
 public Action<Order> Meet;
 // ---------------------------------------------------------------- fornitore: macchine e materiale a domicilio
 void Supplier(Sim sim,Func<string,bool> send){
  if(!sim.LabOpen){Ui.Block(In,116,"Il fornitore non risponde ai numeri che non conosce. Vinci qualche mano ai tre bicchieri e fatti un nome.",16,Ui.Soft,W-2*In);return;}
  float ay=108;for(int i=0;i<Shady.All.Length;i++){var w=Shady.All[i];bool own=sim.Tool(w.Id),can=i==0||sim.Tool(Shady.All[i-1].Id);Ui.Panel(In,ay,W-2*In,150,new Color(1,1,1,can?.06f:.025f),20);Ui.Picture(In+10,ay+10,84,84,own?w.Icon:i==0?"BancoDadi":i==1?"BancoCarte":"BancoStampa",can?1:.3f);Ui.Text(In+106,ay+8,own?w.Name:w.Tool,18,can?Ui.Ivory:Ui.Soft,true);
   if(!own){Ui.Block(In+106,ay+36,can?w.ToolText:"Prima serve: "+Shady.All[i-1].Tool,14,Ui.Soft,250);if(Ui.Button(In+14,ay+102,W-2*In-28,38,Ui.Money(w.ToolCost)+"  ·  montato nella grotta",can&&sim.Bank>=w.ToolCost,Ui.Gold,15))send("tool "+w.Id);}
   else{Ui.Text(In+106,ay+36,w.Raw+": "+sim.Raw(w.Id),14,sim.Raw(w.Id)<3?Ui.Amber:Ui.Soft,true);Ui.Text(In+106,ay+58,"Pronti: "+sim.Ready(w.Id)+(sim.Carried(w.Id)>0?"  ·  in borsa "+sim.Carried(w.Id):""),14,Ui.Mint,true);Ui.Text(In,ay+10,"vale "+Ui.Money(w.Price),13,Ui.Gold,true,TextAnchor.MiddleRight,W-2*In-16);float bw=(W-2*In-38)/2;for(int k=0;k<2;k++){int n=k==0?5:20;if(Ui.Button(In+14+k*(bw+10),ay+102,bw,38,"Ordina "+n+"  ·  "+Ui.Money(Sim.Delivery(w,n)),sim.Bank>=Sim.Delivery(w,n)&&sim.Freight.Count<6,Ui.Gold,14))send("ship "+w.Id+" "+n);}}
   ay+=158;}
  ay+=2;Ui.Text(In,ay,sim.Freight.Count>0?"In viaggio: "+string.Join(", ",sim.Freight.Select(f=>f.n+" "+Shady.Find(f.ware).Raw.ToLowerInvariant()+" ("+Sim.Hourly(f.at)+")").Take(2)):"Il furgoncino lascia le casse fuori dalla grotta",14,sim.Freight.Count>0?Ui.Gold:Ui.Soft,true);Ui.Text(In,ay+24,"Di persona dal Robivecchi costa meno.",13,Ui.Soft);
 }
 void Story1(Sim sim,Func<string,bool> send){
  Unread=0;var trouble=sim.Pending;
  if(trouble!=null){
   // un imprevisto ha la precedenza: due strade, nessuna garanzia
   Screens.Avatar(In,112,54,trouble.Who);Ui.Text(In+68,110,trouble.Who,21,Ui.Ivory,true);Ui.Text(In+68,140,"Aspetta una risposta",14,Ui.Amber,true);
   float bw=W-2*In-24,bh=Measure(trouble.Text,17,bw-36);Ui.Text(In,186,trouble.Title,24,Ui.Gold,true);Ui.Panel(In,232,bw,bh+34,new Color32(50,54,74,255),22);Ui.Block(In+18,248,trouble.Text,17,Ui.Ivory,bw-36);float z=232+bh+66;
   if(Ui.Primary(In,z,W-2*In,54,trouble.A,true,17))send("choose 0");if(Ui.Button(In,z+70,W-2*In,54,trouble.B,true,null,17))send("choose 1");Ui.Block(In,z+144,"Chi sceglie, sceglie per tutta la banda.",14,Ui.Soft,W-2*In);return;
  }
int last=Mathf.Min(sim.Story,Tale.Missions.Length-1);if(thread<0||thread>last)thread=last;var m=Tale.Missions[thread];bool done=thread<sim.Story;
  Screens.Avatar(In,112,54,m.Who);Ui.Text(In+68,110,m.Who,21,Ui.Ivory,true);Ui.Text(In+68,140,done?"Fatto":"Adesso",14,done?Ui.Soft:Ui.Mint,true);
  if(Ui.Button(W-In-96,118,44,40,"‹",thread>0))thread--;if(Ui.Button(W-In-46,118,44,40,"›",thread<last))thread++;
  var g=new GUIStyle();float w=W-2*In-40,h=Measure(m.Text,17,w-36);Ui.Panel(In,190,w,h+34,new Color32(50,54,74,255),22);Ui.Panel(In,190+h+14,22,20,new Color32(50,54,74,255),5);Ui.Block(In+18,206,m.Text,17,Ui.Ivory,w-36);
  float q=190+h+58;Ui.Panel(In,q,W-2*In,150,new Color(1,1,1,.05f),22);Ui.Frame(In,q,W-2*In,150,Ui.A(Ui.Gold,done?.15f:.5f),22,1.5f);Ui.Diamond(In+26,q+30,6,Ui.Gold);Ui.Text(In+44,q+13,m.Title,20,Ui.Gold,true);Ui.Block(In+20,q+50,m.Task,16,Ui.Ivory,W-2*In-40);
  int p=done?m.Need:m.Progress(sim);Ui.Bar(In+20,q+118,190,7,p/(float)m.Need,done?Ui.Mint:Ui.Gold);Ui.Text(In+222,q+107,done?"Completata":m.Need>1?p+" / "+m.Need:"Da fare",14,done?Ui.Mint:Ui.Soft,true);if(m.Reward>0)Ui.Text(In,q+104,"+"+Ui.Money(m.Reward),18,Ui.Mint,true,TextAnchor.MiddleRight,W-2*In-20);
 }
 static float Measure(string s,int size,float w){float total=0;foreach(var para in s.Split('\n')){float line=0;int rows=1;foreach(var word in para.Split(' ')){float q=Ui.Measure(word+" ",size);if(line+q>w){rows++;line=0;}line+=q;}total+=rows*size*1.22f;}return total;}
 bool Item(float ay,string icon,string name,string text,string right,int price,bool can,bool done){
  Ui.Panel(In,ay,W-2*In,92,new Color(1,1,1,.05f),20);Ui.Panel(In+8,ay+8,96,76,new Color(1,1,1,.05f),15);Ui.Picture(In+12,ay+10,88,72,icon);Ui.Text(In+116,ay+6,name,17,Ui.Ivory,true);Ui.Block(In+116,ay+33,text,13,Ui.Soft,132);
  if(right!="")Ui.Text(In,ay+4,right,13,Ui.Gold,true,TextAnchor.MiddleRight,W-2*In-16);if(done){Ui.Text(W-In-116,ay+42,"Vostro",16,Ui.Mint,true,TextAnchor.MiddleCenter,100);return false;}
  return Ui.Button(W-In-116,ay+38,102,40,price>0?Ui.Money(price):"Scegli",can,Ui.Gold,15);
 }
 void Pages(int count){if(count<2)return;if(Ui.Button(In,H-74,60,40,"‹",page>0))page--;if(Ui.Button(W-In-60,H-74,60,40,"›",page<count-1))page++;for(int i=0;i<count;i++)Ui.Panel(W/2-count*9+i*18+4,H-59,10,10,i==page?Ui.Gold:Ui.A(Ui.Ivory,.2f),5);}
 /// <summary>Selettore del locale, comune ad arredi e personale.</summary>
 Venue Pick(Sim sim){
  var own=sim.Mine.Where(sim.Back).ToList();if(own.Count==0)return null;int at=own.FindIndex(v=>v.Id==venue);if(at<0)at=own.Count-1;venue=own[at].Id;
  Ui.Panel(In,106,W-2*In,44,new Color(1,1,1,.07f),15);if(Ui.Button(In+4,110,40,36,"‹",own.Count>1)){venue=own[(at+own.Count-1)%own.Count].Id;page=0;}if(Ui.Button(W-In-44,110,40,36,"›",own.Count>1)){venue=own[(at+1)%own.Count].Id;page=0;}Ui.Text(In,112,own[at].Name,19,Ui.Ivory,true,TextAnchor.MiddleCenter,W-2*In);return own[at];
 }
 void Shop(Sim sim,Func<string,bool> send){
  string[] tabs={"Giochi","Stile","Colori","Caverna"};var v=kind==3?null:Pick(sim);if(v==null&&kind!=3)kind=3;float ty=kind==3?108:160;for(int i=0;i<4;i++)if(Ui.Chip(In+i*96,ty,90,34,tabs[i],kind==i)){kind=i;page=0;}
  if(kind==3){for(int i=0;i<cave.Length;i++){var (id,icon,name,text)=cave[i];if(Item(166+i*102,icon,name,text,"",Sim.Price[id],sim.Cash>=Sim.Price[id],sim.Has(id)))send("buy "+id);}if(!sim.Hall)Ui.Block(In,490,"Slot e tavoli si montano nei tuoi locali. Il primo è la lavanderia: il retro è compreso nel prezzo.",15,Ui.Soft,W-2*In);return;}
  if(v==null)return;
  if(kind==2){int cost=150+v.Price/50;for(int i=0;i<Venues.ThemeNames.Length;i++){float ay=208+i*86;bool ok=i<v.Themes,on=sim.Theme(v)==i;Ui.Panel(In,ay,W-2*In,78,new Color(1,1,1,ok?.05f:.02f),18);Ui.Panel(In+10,ay+10,96,36,ok?Look.Tone(Venues.Walls[i]):Ui.A(Ui.Ivory,.1f),9);Ui.Panel(In+10,ay+48,96,20,ok?Look.Tone(Venues.Floors[i]):Ui.A(Ui.Ivory,.07f),6);Ui.Text(In+122,ay+10,Venues.ThemeNames[i],17,ok?Ui.Ivory:Ui.Soft,true);if(!ok)Ui.Text(In+122,ay+38,"Nei locali più grandi",13,Ui.Soft);else if(on)Ui.Text(In+122,ay+38,"In uso",15,Ui.Mint,true);else if(Ui.Button(W-In-116,ay+20,102,38,Ui.Money(cost),sim.Bank>=cost,Ui.Gold,15))send("style "+v.Id+" "+i);}return;}
  var list=v.Room.Keys.Where(g=>Venues.Goods[g].Hour>0==(kind==0)).ToList();int per=5,pages=(list.Count+per-1)/per;page=Mathf.Clamp(page,0,Mathf.Max(0,pages-1));
  for(int i=0;i<per&&page*per+i<list.Count;i++){var g=Venues.Goods[list[page*per+i]];int have=sim.Number(v,g.Id),room=v.Room[g.Id];if(Item(206+i*99,g.Icon,g.Name,g.Text,have+"/"+room,g.Price,have<room&&sim.Bank>=g.Price,have>=room))send("fit "+v.Id+" "+g.Id);}
  if(pages>1)Pages(pages);else Ui.Text(In,H-66,sim.Has("Van")?"Al magazzino sul molo costa il 25% in meno":(sim.Shared?"Paga il conto comune: ":"Hai ")+Ui.Money(sim.Bank),14,Ui.Soft);
 }
 static Color Mood(Worker w)=>w.Trait=="Pigro"||w.Trait=="Mano lesta"?Ui.Loss:Ui.Mint;
 static readonly Dictionary<string,string> labTraits=new Dictionary<string,string>{{"Veloce","il più svelto di tutti"},{"Carismatico","simpatico ai clienti"},{"Discreto","mano precisa"},{"Onesto","mano precisa"},{"Pigro","se la prende comoda"},{"Mano lesta","tiene d'occhio la cassa"}};
 static readonly Dictionary<string,string> traits=new Dictionary<string,string>{{"Veloce","+25% al suo tavolo"},{"Carismatico","+15% al suo tavolo"},{"Discreto","il sospetto cala prima"},{"Onesto","nessuna sorpresa"},{"Pigro","−25% al suo tavolo"},{"Mano lesta","ruba dalla cassa"}};
 void Person(float ay,Worker w,string button,bool can,Color tone,Action act){
  Ui.Panel(In,ay,W-2*In,78,new Color(1,1,1,.05f),20);Screens.Avatar(In+12,ay+11,56,w.Name,w.Role+(w.Girl?1:0));Ui.Text(In+76,ay+8,w.Name+"  ·  "+w.Role,17,Ui.Ivory,true);if(w.Late>0)Ui.Text(In+76,ay+36,w.Idle?"Braccia incrociate: non è stato pagato":"Paga saltata: domani si ferma",14,w.Idle?Ui.Loss:Ui.Amber,true);else{Ui.Text(In+76,ay+36,w.Trait,14,Mood(w),true);Ui.Text(In+76+Ui.Measure(w.Trait,14,true)+8,ay+36,Sim.LabRole(w.Role)?labTraits[w.Trait]:traits[w.Trait],13,Ui.Soft);}if(Ui.Button(W-In-104,ay+8,92,32,button,can,tone,13))act();
 }
 static readonly Dictionary<string,string> jobs=new Dictionary<string,string>{{"Commesso","apre il locale davanti"},{"Croupier","tiene un tavolo"},{"Manager","svuota le macchine da solo"},{"Bodyguard","butta fuori i molesti"},{"Palo","sente arrivare la polizia"}};
 void Staff(Sim sim,Func<string,bool> send){
  if(sim.AnyTool){if(Ui.Chip(In,H-112,184,34,"I locali",!lab)){lab=false;page=0;}if(Ui.Chip(In+194,H-112,184,34,"La grotta",lab)){lab=true;page=0;}}else lab=false;if(lab){Cellar(sim,send);return;}
  var v=Pick(sim);if(v==null){Ui.Block(In,120,"Prima serve un locale. Il primo è la lavanderia: costa "+Ui.Money(Venues.All[0].Price)+", retro compreso, e si compra al banco dentro il negozio. All'inizio ci pensate voi: croupier, buttafuori, tutto.",17,Ui.Soft,W-2*In);return;}
  var crew=sim.Staff.Where(w=>w.Place==v.Id).ToList();if(Ui.Chip(In,160,150,34,"Si presentano",page==0))page=0;if(Ui.Chip(In+158,160,150,34,"In squadra  "+crew.Count,page>0))page=1;int tables=sim.Tables(v),deal=sim.Hired(v,"Croupier");
  if(page==0){
   var who=sim.Candidates.Where(w=>!Sim.LabRole(w.Role)).ToList();int per0=4,all0=Mathf.Max(1,(who.Count+per0-1)/per0);slide=Mathf.Clamp(slide,0,all0-1);int shown=Mathf.Min(per0,who.Count-slide*per0);if(all0>1&&Ui.Button(W-In-52,160,52,34,(slide+1)+"/"+all0,true,null,13))slide=(slide+1)%all0;for(int i=0;i<shown;i++){var w=who[slide*per0+i];int k=sim.Candidates.IndexOf(w);Person(204+i*86,w,"$"+w.Wage+"/dì",sim.Bank>=w.Wage,Ui.Gold,()=>send("hire "+k+" "+v.Id));}
   float q=204+shown*86;foreach(var j in jobs){Ui.Text(In,q,j.Key,14,Ui.Gold,true);Ui.Text(In+100,q,j.Value,14,Ui.Soft);q+=19;}if(!sim.Served(v))Ui.Text(In,q+3,"Davanti è chiuso: manca il commesso",15,Ui.Amber,true);else Ui.Text(In,q+3,deal<tables?"Tavoli senza croupier: "+(tables-deal):"Ogni tavolo ha il suo croupier",15,deal<tables?Ui.Amber:Ui.Mint,true);return;}
  int pages=Mathf.Max(1,(crew.Count+5)/6),at=Mathf.Clamp(page-1,0,pages-1);if(crew.Count==0)Ui.Block(In,212,"Nessuno, per ora: tocca a voi.",16,Ui.Soft,W-2*In);var own=sim.Mine.Where(sim.Back).ToList();
  for(int i=0;i<6&&at*6+i<crew.Count;i++){var w=crew[at*6+i];int k=sim.Staff.IndexOf(w);float ay=204+i*82;if(w.Owed>0)Person(ay,w,"Paga "+Ui.Money(w.Settle),sim.Bank>=w.Settle,Ui.Gold,()=>send("settle "+k));else Person(ay,w,"Congeda",true,Ui.Loss,()=>send("fire "+k));if(k<sim.Staff.Count&&sim.Staff[k]==w&&own.Count>1&&Ui.Button(W-In-104,ay+43,92,28,"Sposta ›",true,null,12)){int n=own.FindIndex(o=>o.Id==v.Id);send("move "+k+" "+own[(n+1)%own.Count].Id);}}
  Ui.Text(In,H-68,"Paghe  "+Ui.Money(crew.Sum(w=>w.Wage))+" al giorno",16,Ui.Gold,true);if(pages>1&&Ui.Button(W-In-60,H-74,60,40,"›"))page=at+1>=pages?1:page+1;
 }
 bool lab;int slide;
 /// <summary>Chi lavora nella grotta: artigiani ai banchi e corrieri sullo skateboard.</summary>
 void Cellar(Sim sim,Func<string,bool> send){
  var crew=sim.Staff.Where(w=>w.Place==Sim.Lab).ToList();Ui.Text(In,104,"La grotta",20,Ui.Ivory,true);Ui.Text(In,134,"Artigiani "+sim.Crew("Artigiano").Count()+"  ·  corrieri "+sim.Crew("Corriere").Count()+" su 2",14,Ui.Soft);float ay=162;
  foreach(var w in crew){int k=sim.Staff.IndexOf(w);if(w.Owed>0)Person(ay,w,"Paga "+Ui.Money(w.Settle),sim.Bank>=w.Settle,Ui.Gold,()=>send("settle "+k));else Person(ay,w,"Congeda",true,Ui.Loss,()=>send("fire "+k));ay+=82;}
  if(crew.Count<5&&ay<H-220){Ui.Text(In,ay+2,"Si presentano",16,Ui.Gold,true);ay+=30;foreach(var w in sim.Candidates.Where(w=>Sim.LabRole(w.Role)).ToList()){if(ay>H-200)break;int k=sim.Candidates.IndexOf(w);bool room1=sim.Vacancy(w.Role);Person(ay,w,room1?"$"+w.Wage+"/dì":"Al completo",room1&&sim.Bank>=w.Wage,Ui.Gold,()=>send("hire "+k+" "+Sim.Lab));ay+=82;}}
  if(crew.Count==0)Ui.Block(In,H-178,"L'artigiano lavora a un banco dalle 8 alle 22. Il corriere porta gli ordini con lo skateboard, e i soldi arrivano da soli.",14,Ui.Soft,W-2*In);
 }
 void Business(Sim sim,Func<string,bool> send){
  float ay=108;foreach(var v in Venues.All){
   bool own=sim.Has(v.Id),back=own&&!v.Palace,on=own&&(sim.BackOpen(v)||sim.FrontOpen(v));int shut=sim.Reopens(v);Ui.Panel(In,ay,W-2*In,72,new Color(1,1,1,own?.07f:.03f),18);Ui.Panel(In+14,ay+15,12,12,!own?Ui.A(Ui.Ivory,.2f):shut>0?Ui.Loss:on?Ui.Mint:Ui.Amber,6);Ui.Text(In+36,ay+6,v.Name,17,own?Ui.Ivory:Ui.Soft,true);
   Ui.Text(In+36,ay+34,!own?(sim.Unlocked(v)?"In vendita: "+Ui.Money(v.Price):"Più avanti"):shut>0?"Sigillato fino al giorno "+shut:!sim.Served(v)?"Davanti chiuso: serve un commesso":sim.Guests(v)+(sim.Guests(v)==1?" cliente  ·  ":" clienti  ·  ")+sim.Staff.Count(w=>w.Place==v.Id)+" al lavoro",14,shut>0?Ui.Loss:Ui.Soft);
   if(own)Ui.Text(In,ay+6,Ui.Money(Mathf.RoundToInt(sim.Rate(v)))+"/h",16,Ui.Mint,true,TextAnchor.MiddleRight,W-2*In-16);if(back){bool c=sim.Closed.Contains(v.Id);if(Ui.Button(W-In-92,ay+36,80,28,c?"Apri":"Chiudi",true,c?Ui.Mint:null,12))send("open "+v.Id+" "+(c?1:0));}ay+=78;}
  ay+=2;Ui.Panel(In,ay,W-2*In,118,new Color32(30,74,62,255),22);Ui.Over(In+20,ay+10,"Incasso all'ora",Ui.A(Ui.Ivory,.7f));Ui.Text(In+20,ay+28,Ui.Money(Mathf.RoundToInt(sim.Rate())),36,Ui.Ivory,true);Ui.Text(In+20,ay+82,"Oggi "+Ui.Money(sim.LastIncome)+"   ·   Paghe "+Ui.Money(sim.Staff.Sum(w=>w.Wage)),15,Ui.Ivory);
  Ui.Text(In,ay+130,sim.Tills>0?"Da ritirare nei locali: "+Ui.Money(sim.Tills):"Il sospetto sale con la folla. I retri chiudono a mezzanotte.",13,Ui.Soft);
 }
 int paint;static readonly string[] paints={"CarA","CarB","CarC","CarD","CarE","CarF","CarG","CarH","CarI","CarJ"};static readonly string[] hues={"B8322A","E0A52E","3F6F96","EDE3CE","7A2230","4A7F5E","D06A28","7FB0B8","8A6FA0","A8835A"};
 public static string Paint(int i)=>paints[Mathf.Clamp(i,0,paints.Length-1)];
 void Garage(Sim sim,Func<string,bool> send){
  const int per=5;page=Mathf.Clamp(page,0,(Rides.Length-1)/per);for(int i=0;i<per&&page*per+i<Rides.Length;i++){var (id,name,text)=Rides[page*per+i];bool own=sim.Has(id);if(own){if(Item(108+i*97,id,name,text,sim.Wear(id)>0?"Danni "+sim.Wear(id)+"%":"Vostro",0,true,false))Car?.Invoke(id,paint);}else if(Item(108+i*97,id,name,text,"",Sim.Price[id],(id=="Van"?sim.Bank:sim.Cash)>=Sim.Price[id],false))send("buy "+id);}
  Ui.Over(In,598,"Vernice");for(int i=0;i<hues.Length;i++)if(Ui.Swatch(In+2+i*37.5f,622,30,Look.Tone(hues[i]),paint==i))paint=i;
  Ui.Block(In,668,"Te lo lasciano al bordo della strada più vicina. WASD per guidare, Spazio frena, E per scendere.",14,Ui.Soft,W-2*In);Pages((Rides.Length+per-1)/per);
 }
 void Jobs(Sim sim){
  bool busy=Busy!=null&&Busy();float half=(W-2*In-12)/2;
  void Task(float jx,string icon,string name,string text,int kind,bool can){Ui.Panel(jx,110,half,190,new Color(1,1,1,.05f),22);Ui.Picture(jx+half/2-52,116,104,74,icon);Ui.Text(jx,190,name,18,Ui.Ivory,true,TextAnchor.MiddleCenter,half);Ui.Text(jx,216,text,13,Ui.Soft,false,TextAnchor.MiddleCenter,half);if(Ui.Button(jx+14,250,half-28,38,busy?"Annulla":"Accetta",busy||can,busy?Ui.Loss:Ui.Gold,15))Work?.Invoke(kind);}
  Task(In,"CarCity","Corsa in taxi",sim.Car?"Serve la tua auto":"Prima compra un'auto",2,sim.Car);Ui.Text(In+half+30,120,"Colpi",20,Ui.Gold,true);Ui.Block(In+half+30,152,"Cinque scatti giusti su cinque e nessuno si accorge di niente. Ogni errore è una ronda in più.",14,Ui.Soft,half-30);
  float ay=316;foreach(var (id,name,gain) in new[]{("market","Minimarket","$80-140"),("fashion","Eleganza","$170-230"),("jewel","Gioielli","$420-480")}){
   var needs=sim.Needs(id);bool stock=sim.Restocked(id);float h=48+(stock?Mathf.Max(1,needs.Count):1)*21;Ui.Panel(In,ay,W-2*In,h,new Color(1,1,1,.05f),18);Ui.Text(In+18,ay+6,name,18,Ui.Ivory,true);Ui.Text(In,ay+7,gain,15,Ui.Mint,true,TextAnchor.MiddleRight,W-2*In-18);float q=ay+37;
   if(!stock)Ui.Text(In+18,q-2,"Scaffali vuoti: serve un altro giorno",13,Ui.Amber,true);else if(needs.Count==0)Ui.Text(In+18,q-2,"Mani svelte, con il commesso davanti",13,Ui.Soft,true);else foreach(var (text,met) in needs){Ui.Panel(In+20,q+7,8,8,met?Ui.Mint:Ui.A(Ui.Ivory,.18f),4);Ui.Text(In+38,q-1,text,13,met?Ui.Ivory:Ui.Soft,met);q+=21;}ay+=h+8;}
 }
 /// <summary>Il conto della banda, da guardare: per versare e prelevare ci vuole uno sportello.</summary>
 void Bank(Sim sim){
  if(!sim.Shared){Ui.Panel(In,108,W-2*In,112,new Color32(20,96,72,255),22);Ui.Over(In+20,118,"I tuoi soldi",Ui.A(Ui.Ivory,.75f));Ui.Text(In+20,136,Ui.Money(sim.Cash),42,Ui.Ivory,true);Ui.Text(In+20,188,sim.Tills>0?"Altri "+Ui.Money(sim.Tills)+" da ritirare nei locali":"Un saldo solo, per tutto",14,Ui.A(Ui.Ivory,.8f));Ui.Text(In,244,"Ultimi movimenti",17,Ui.Gold,true);float z1=276;if(sim.Moves.Count==0)Ui.Text(In,z1,"Ancora nessuno",14,Ui.Soft);foreach(var m in sim.Moves){Ui.Text(In,z1,"Giorno "+m.day+"  ·  "+m.why,15,Ui.Ivory);Ui.Text(In,z1,(m.sum>0?"+":"−")+Ui.Money(Mathf.Abs(m.sum)),15,m.sum>0?Ui.Mint:Ui.Loss,true,TextAnchor.MiddleRight,W-2*In);z1+=30;}return;}
  Ui.Panel(In,108,W-2*In,112,new Color32(20,96,72,255),22);Ui.Over(In+20,118,"Conto comune",Ui.A(Ui.Ivory,.75f));Ui.Text(In+20,136,Ui.Money(sim.Bank),42,Ui.Ivory,true);Ui.Text(In+20,188,"Lo vedono e lo usano tutti",14,Ui.A(Ui.Ivory,.8f));
  float half=(W-2*In-10)/2;Ui.Panel(In,230,half,72,new Color(1,1,1,.05f),18);Ui.Text(In+16,236,"In tasca tua",13,Ui.Soft,true);Ui.Text(In+16,256,Ui.Money(sim.Cash),24,Ui.Gold,true);Ui.Panel(In+half+10,230,half,72,new Color(1,1,1,.05f),18);Ui.Text(In+half+26,236,"Da ritirare nei locali",13,Ui.Soft,true);Ui.Text(In+half+26,256,Ui.Money(sim.Tills),24,Ui.Mint,true);
  Ui.Text(In,316,"Come funziona",17,Ui.Gold,true);Ui.Block(In,342,"I tuoi soldi pagano le tue cose: cibo, vestiti, oggetti, mezzi. Il conto comune paga locali, slot, arredi, stipendi e furgone. Si versa e si preleva agli sportelli, segnati in verde sulla mappa. Quello che è qui non lo perdi se ti stendono.",14,Ui.Soft,W-2*In);
  Ui.Text(In,452,"Ultimi movimenti",17,Ui.Gold,true);float y1=482;if(sim.Moves.Count==0)Ui.Text(In,y1,"Ancora nessuno",14,Ui.Soft);
  foreach(var m in sim.Moves){if(y1>H-70)break;Ui.Text(In,y1,m.why+(m.who!=""?"  ·  "+m.who:""),15,Ui.Ivory);Ui.Text(In,y1,(m.sum>0?"+":"−")+Ui.Money(Mathf.Abs(m.sum)),15,m.sum>0?Ui.Mint:Ui.Loss,true,TextAnchor.MiddleRight,W-2*In);y1+=27;}
 }
 void Empire(Sim sim,Func<string,bool> send){
  if(!sim.Has("palace")){Ui.Block(In,120,"I quartieri si conquistano uno alla volta, ma prima serve una reggia: il Fortuna Palace, in cima al viale di Borgo.",17,Ui.Soft,W-2*In);return;}
  Ui.Text(In,106,sim.Turf.Count+" quartieri su 6",18,Ui.Gold,true);
  for(int i=0;i<Fate.Districts.Length;i++){
   var d=Fate.Districts[i];float ay=144+i*92;int rank=sim.Turf.TryGetValue(d.Id,out int n)?n:0;bool lost=sim.Lost==i&&rank>0;Ui.Panel(In,ay,W-2*In,84,lost?new Color(1,.45f,.38f,.13f):new Color(1,1,1,rank>0?.085f:.045f),20);
   Ui.Text(In+18,ay+6,d.Name,18,rank>0?Ui.Ivory:Ui.Soft,true);Ui.Text(In+18,ay+32,lost?"Bloccato dal Barone fino a domani":d.Text,13,lost?Ui.Loss:Ui.Soft,lost);Ui.Text(In+18,ay+54,Ui.Money((int)(d.Income*(1+.6f*Mathf.Max(0,rank-1))))+" l'ora",14,Ui.Mint,true);
   for(int k=0;k<3;k++)Ui.Diamond(W-In-60+k*18,ay+20,6,k<rank?Ui.Gold:Ui.A(Ui.Ivory,.16f));int price=sim.TurfPrice(d);if(rank<3){if(Ui.Button(W-In-122,ay+40,110,36,Ui.Money(price),sim.Bank>=price,Ui.Gold,14))send("turf "+d.Id);}else Ui.Text(W-In-122,ay+45,"Al massimo",14,Ui.Mint,true,TextAnchor.MiddleCenter,110);
  }
  Ui.Block(In,704,"Più quartieri, più attenzioni dal Barone. I bodyguard lo tengono a bada.",14,Ui.Soft,W-2*In);
 }
 void Today(Sim sim,Func<string,bool> send){
  var p=sim.Paper;Ui.Panel(In,110,W-2*In,176,new Color32(238,232,216,255),14);var dark=new Color32(40,38,40,255);Ui.Text(In,116,"LA VOCE DEL CORSO",22,dark,true,TextAnchor.MiddleCenter,W-2*In,false);Ui.Panel(In+16,152,W-2*In-32,2,dark,0);Ui.Text(In+20,160,p.Title,23,dark,true,TextAnchor.MiddleLeft,W-2*In-40,false);Ui.Block(In+20,198,p.Text,16,dark,W-2*In-40);
  float bx=In+20;foreach(var (k,s) in new[]{(p.Crowd,"folla"),(p.Offer,"puntate"),(p.Income,"incassi"),(p.Cool,"discrezione")})if(Mathf.Abs(k-1)>.01f){string v=s+" "+(k>1?"+":"−")+Mathf.RoundToInt(Mathf.Abs(k-1)*100)+"%";float bw=Ui.Measure(v,13,true)+20;Ui.Panel(bx,250,bw,25,k>1?new Color32(52,132,84,255):new Color32(184,64,54,255),12);Ui.Text(bx,250,v,13,Ui.Ivory,true,TextAnchor.MiddleCenter,bw,false);bx+=bw+6;}
  Ui.Text(In,304,"Sfide di oggi",22,Ui.Ivory,true);var l=sim.Today();
  for(int i=0;i<3;i++){var d=l[i];float ay=344+i*102;int done=sim.DareProgress(d);bool taken=sim.DareTaken(i),ok=done>=d.Need;Ui.Panel(In,ay,W-2*In,92,new Color(1,1,1,taken?.03f:.06f),20);if(ok&&!taken)Ui.Frame(In,ay,W-2*In,92,Ui.Gold,20,2);Ui.Text(In+18,ay+10,d.Text,18,taken?Ui.Soft:Ui.Ivory,true);Ui.Bar(In+18,ay+56,170,7,done/(float)d.Need,taken?Ui.Mint:Ui.Gold);Ui.Text(In+198,ay+44,done+"/"+d.Need,14,Ui.Soft,true);
   if(taken)Ui.Text(W-In-126,ay+42,"Riscossa",16,Ui.Mint,true,TextAnchor.MiddleCenter,110);else if(Ui.Button(W-In-126,ay+38,110,40,Ui.Money(sim.DareMoney(d)),ok,Ui.Gold,15))send("dare "+i);}
  int heart=sim.Heart;float mid=W/2;Ui.Over(In,652,"Che cosa dice la città di voi");Ui.Text(In,676,heart>=8?"Vi vogliono bene":heart>=3?"Brave persone, dicono":heart>-3?"Non hanno ancora deciso":heart>-8?"Meglio non incrociarvi":"Abbassano la voce",19,heart>=3?Ui.Mint:heart<=-3?Ui.Loss:Ui.Ivory,true);Ui.Bar(In,712,W-2*In,8,0,Ui.Gold);float reach=(W-2*In)/2*Mathf.Clamp(heart/12f,-1,1);Ui.Panel(reach<0?mid+reach:mid,712,Mathf.Max(4,Mathf.Abs(reach)),8,heart<0?Ui.Loss:Ui.Mint,4);Ui.Panel(mid-2,707,4,18,Ui.Ivory,2);Ui.Text(In,722,"temuti",13,Ui.Soft);Ui.Text(In,722,"amati",13,Ui.Soft,false,TextAnchor.MiddleRight,W-2*In);
  if(sim.Done("note")>0||sim.Day>2)Ui.Text(In,744,"Biglietti dello zio: "+sim.Done("note")+" su "+Tale.Notes.Length,15,Ui.Gold,true,TextAnchor.MiddleCenter,W-2*In);
 }
 void Cups(Sim sim){
  int have=sim.Trophies.Count,per=9,pages=(Fate.Trophies.Length+per-1)/per;page=Mathf.Clamp(page,0,pages-1);Ui.Text(In,106,have+" su "+Fate.Trophies.Length,18,Ui.Gold,true);Ui.Bar(In+110,117,W-2*In-110,7,have/(float)Fate.Trophies.Length,Ui.Gold);
  for(int i=0;i<per&&page*per+i<Fate.Trophies.Length;i++){var c=Fate.Trophies[page*per+i];bool got=sim.Trophies.Contains(c.Name);float ay=144+i*64;Ui.Panel(In,ay,W-2*In,57,new Color(1,1,1,got?.09f:.035f),16);Ui.Picture(In+8,ay+6,48,45,"trophy",got?1:.18f);Ui.Text(In+68,ay+3,c.Name,16,got?Ui.Gold:Ui.Soft,true);Ui.Text(In+68,ay+27,c.Text,13,Ui.Soft);}
  Pages(pages);
 }
 void Gang(Sim sim){
  float ay=112;var crew=Crew?.Invoke()??new List<string>{"Tu"};foreach(var n in crew){Ui.Panel(In,ay,W-2*In,58,new Color(1,1,1,.05f),18);Ui.Panel(In+16,ay+18,22,22,Ui.Gold,11);Ui.Text(In+54,ay+15,n,18,Ui.Ivory,true);ay+=68;}
  ay+=10;foreach(var (a,b) in new[]{("Mani giocate",sim.Done("hand")),("Mani vinte",sim.Done("won")),("Trucchi scoperti",sim.Done("caught")),("Colpi riusciti",sim.Done("rob")),("Lattine raccolte",sim.Done("can")),("Caffè bevuti",sim.Done("coffee")),("Investimenti subiti",sim.Done("hurt"))}){if(ay>H-(Invite!=null?300:70))break;Ui.Text(In,ay,a,17,Ui.Soft);Ui.Text(In,ay,b.ToString(),18,Ui.Ivory,true,TextAnchor.MiddleRight,W-2*In);ay+=36;}
  Invite?.Invoke(In-6,H-290,W-2*In+12,250);
 }
}
}
