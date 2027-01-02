using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Telefono, sette cose e basta: messaggi, locali, banca, garage, lavori, banda, fiches.</summary>
public sealed class Phone {
 public int App=-1;int page,thread=-1;float opened;
 public bool Open{get;private set;}
 /// <summary>Consegna dell'auto scelta, richiesta della mappa, colore della vernice.</summary>
 public Action<string,int> Car;public Action Map;public Action<int> Work;public Func<bool> Busy;public Func<List<string>> Crew;public Action<float,float,float,float> Invite;public int Unread;
 public static int Apps=>apps.Length;
 static readonly (string name,string icon,Color color)[] apps={
  ("Messaggi",null,new Color32(82,150,104,255)),("Locali","SlotMachine",new Color32(180,122,56,255)),("Banca",null,new Color32(38,118,92,255)),("Garage","CarSport",new Color32(168,70,60,255)),("Lavori","crowbar",new Color32(84,74,104,255)),("Banda",null,new Color32(140,84,142,255)),("Fiches","fiches",new Color32(126,40,52,255))};
 public static readonly (string id,string name,string text)[] Rides={("Scooter","Motorino","54 km/h, si infila ovunque"),("Apetta","Apetta","Tre ruote e un cassone di frutta. 50 km/h in discesa"),("CarCity","Utilitaria","68 km/h, parte sempre"),("Van","Furgone","Sei casse di slot e tavoli alla volta"),("CarClassic","Fuoristrada","Il prato non lo ferma"),("CarSpider","Spider","Senza tetto: ti vedono tutti, ed è questo il punto"),("CarSport","Sprint GT","Oltre i 100. Si sente arrivare"),("CarLimo","Limousine","Sei metri di nero. Quella del Barone è uguale")};
 string venue="laundry";int kind;
 /// <summary>Apre arredi e personale già sul locale giusto.</summary>
 public void Halls(string tab,string id){App=1;venue=id;page=0;halls=System.Array.IndexOf(rooms,tab);}
 static readonly string[] rooms={"incassi","arredi","personale","quartieri"};int halls,club;const float B=H-52;
 /// <summary>Le schede in fondo allo schermo, come in un'app vera.</summary>
 int Tabs(string[] names,int now){float w1=(W-2*In)/names.Length;Ui.Panel(In,H-72,W-2*In,1,Ui.A(Ui.Ivory,.12f),0);for(int i=0;i<names.Length;i++){bool on=i==now;Ui.Text(In+i*w1,H-62,names[i],15,on?Ui.Gold:Ui.Hover(In+i*w1,H-70,w1,44)?Ui.Ivory:Ui.Soft,true,TextAnchor.MiddleCenter,w1,false);if(on)Ui.Panel(In+i*w1+w1/2-14,H-34,28,3,Ui.Gold,1.5f);if(!on&&Ui.Tap(In+i*w1,H-70,w1,44)){now=i;page=0;}}return now;}
 void Places(Sim sim,Func<string,bool> send){
  if(!sim.Has("palace")&&halls==3)halls=0;switch(halls){case 0:Business(sim,send);break;case 1:Shop(sim,send);break;case 2:Staff(sim,send);break;default:Empire(sim,send);break;}
  halls=Tabs(sim.Has("palace")?new[]{"Incassi","Arredi","Personale","Quartieri"}:new[]{"Incassi","Arredi","Personale"},halls);
 }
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
  Ui.Panel(-13,210,6,46,new Color32(96,26,40,255),3);Ui.Panel(-13,272,6,70,new Color32(96,26,40,255),3);Ui.Panel(-13,352,6,70,new Color32(96,26,40,255),3);Ui.Panel(W+7,290,6,104,new Color32(96,26,40,255),3);Ui.Panel(-9,-9,W+18,H+18,new Color32(138,44,62,255),62);Ui.Panel(-7,-7,W+14,H+14,new Color32(8,9,14,255),60);
  Ui.Panel(0,0,W,H,App<0?new Color32(94,34,44,255):new Color32(33,23,26,255),53);
  if(App<0)for(int i=0;i<10;i++)Ui.Panel(0,H*.2f+i*46,W,H*.8f-i*46,new Color(.95f,.5f,.16f,.05f),53);
  Ui.Panel(W/2-43,13,86,25,new Color32(8,9,14,255),13);Ui.Panel(W/2+24,21,9,9,new Color32(26,32,52,255),5);Ui.Text(In+8,10,((int)sim.Minute/60).ToString("00")+":"+((int)sim.Minute/10%6)+"0",16,Ui.Ivory,true);
  for(int i=0;i<4;i++)Ui.Panel(W-74+i*7,28-i*3-4,5,6+i*3,Ui.Ivory,2);Ui.Frame(W-42,18,22,12,Ui.Ivory,4,1.5f);Ui.Panel(W-39,21,15,6,Ui.Ivory,2);
  Ui.Limit=W-In+4;if(App<0)Home(sim);else{
   if(Ui.Tap(In-6,52,40,40)&&!Back()){App=-1;page=0;thread=-1;}else if(App>=0){
    Ui.Text(In,53,"‹",32,Ui.Gold,true);Ui.Text(In+28,58,apps[App].name,24,Ui.Ivory,true);
    switch(App){case 0:Messages(sim,send);break;case 1:Places(sim,send);break;case 2:Bank(sim);break;case 3:Garage(sim,send);break;case 4:Jobs(sim);break;case 5:if(club==1)Cups(sim);else Gang(sim);club=Tabs(new[]{"Chi siamo","Traguardi"},club);break;case 6:Chips1(sim,send);break;}
   }
  }
  Ui.Limit=9999;Ui.Panel(W/2-62,H-15,124,5,Ui.A(Ui.Ivory,.75f),3);if(Ui.Tap(W/2-90,H-28,180,28)&&App>=0){App=-1;page=0;}
  Hand("mano_davanti",Skin);GUI.matrix=old;Ui.Sharp=Ui.Square;
 }
 public Color Skin=Color.white,Sleeve=Color.white;
 static void Hand(string layer,Color tone){var p=Ui.Icon(layer);if(!p)return;var c=GUI.color;GUI.color=tone;GUI.DrawTexture(new Rect(layer=="mano_davanti"?-138:-120,H-600,920,920),p);GUI.color=c;}
 static void Glyph(int app,float x,float y,float d){
  var c=Ui.Ivory;
  if(app==0){Ui.Panel(x+d*.2f,y+d*.26f,d*.6f,d*.4f,c,d*.15f);Ui.Diamond(x+d*.36f,y+d*.66f,d*.07f,c);for(int i=0;i<3;i++)Ui.Panel(x+d*(.33f+i*.14f),y+d*.43f,d*.07f,d*.07f,new Color32(60,140,88,255),d*.04f);}
  else if(app==5)for(int i=0;i<4;i++)Ui.SuitAt(x+d*(.19f+i%2*.34f),y+d*(.19f+i/2*.34f),d*.28f,i,c);
  else if(app==2){Ui.Diamond(x+d*.5f,y+d*.3f,d*.13f,c);Ui.Panel(x+d*.2f,y+d*.34f,d*.6f,d*.08f,c,2);for(int i=0;i<4;i++)Ui.Panel(x+d*(.25f+i*.14f),y+d*.46f,d*.07f,d*.22f,c,2);Ui.Panel(x+d*.18f,y+d*.71f,d*.64f,d*.08f,c,2);}
 }
 void Home(Sim sim){
  Ui.Text(0,78,((int)sim.Minute/60).ToString("00")+":"+((int)sim.Minute/10%6)+"0",74,Ui.Ivory,true,TextAnchor.MiddleCenter,W);Ui.Text(0,166,Screens.Week[(sim.Day-1)%7]+", giorno "+sim.Day,18,Ui.Soft,true,TextAnchor.MiddleCenter,W);
  Ui.Panel(In,216,W-2*In,96,new Color(0,0,0,.28f),24);Ui.Text(In+20,226,sim.Shared?"In tasca":"I tuoi soldi",13,Ui.Soft,true);Ui.Text(In+20,246,Ui.Money(sim.Cash),29,Ui.Ivory,true);if(sim.Shared){Ui.Text(In+206,226,"Conto comune",13,Ui.Soft,true);Ui.Text(In+206,246,Ui.Money(sim.Bank),29,Ui.Mint,true);}Ui.Text(In+206,sim.Shared?284:255,Ui.Money(Mathf.RoundToInt(sim.Rate()))+" all'ora",13,Ui.Soft,true);
  const float d=84;float gap=(W-2*In-3*d)/2;
  for(int i=0;i<apps.Length;i++){
   float ax=In+i%3*(d+gap),ay=334+i/3*116;bool over=Ui.Hover(ax,ay,d,d);Ui.Panel(ax,ay+4,d,d,new Color(0,0,0,.25f),22);Ui.Panel(ax,ay,d,d,over?Color.Lerp(apps[i].color,Color.white,.2f):apps[i].color,22);Ui.Panel(ax+4,ay+3,d-8,d*.4f,new Color(1,1,1,.09f),19);
   if(apps[i].icon!=null)Ui.Picture(ax+8,ay+8,d-16,d-16,apps[i].icon);else Glyph(i,ax,ay,d);Ui.Text(ax-14,ay+d+2,apps[i].name,15,Ui.Ivory,true,TextAnchor.MiddleCenter,d+28);
   int badge=i==0?Waiting(sim):0;if(badge>0){Ui.Panel(ax+d-15,ay-8,24,24,Ui.Loss,12);Ui.Text(ax+d-15,ay-12+2,badge.ToString(),14,Ui.Ivory,true,TextAnchor.MiddleCenter,24,false);}
   if(Ui.Tap(ax,ay,d,d+24)){{App=i;page=0;thread=-1;room="";}}
  }
  var m=sim.Current;if(m!=null){Ui.Panel(In,682,W-2*In,82,new Color(0,0,0,.3f),24);Screens.Avatar(In+16,700,44,m.Who);Ui.Text(In+74,688,m.Title,17,Ui.Gold,true);Ui.Block(In+74,714,m.Task,14,Ui.Ivory,W-2*In-92);}
 }
 // ---------------------------------------------------------------- messaggi: storia, clienti, squadra
 string room="";readonly Dictionary<string,float> read=new Dictionary<string,float>();
 /// <summary>Messaggi non letti di una conversazione.</summary>
 int Fresh(Sim sim,string id){float seen=read.TryGetValue(id,out float t)?t:-1;int n=0;foreach(var m in sim.Chats)if(m.Room==id&&m.From!=""&&m.At>seen)n++;return n;}
 public int Waiting(Sim sim){int n=Unread;foreach(var id in sim.Chats.Select(m=>m.Room).Distinct())n+=Fresh(sim,id);return n;}
 /// <summary>All'apertura della partita la posta vecchia conta come letta.</summary>
 public void Archive(Sim sim){read.Clear();foreach(var m in sim.Chats)read[m.Room]=Mathf.Max(m.At,read.TryGetValue(m.Room,out float t)?t:0);}
 /// <summary>Tondo con l'iniziale, nel colore del vestito di quella persona: per strada la riconosci da lì.</summary>
 void Coin(float cx,float cy,float d,string id){if(id==Sim.BaronRoom){Screens.Avatar(cx,cy,d,Tale.Baron);return;}if(id==Sim.Floor1){Ui.Panel(cx,cy,d,d,new Color32(126,40,52,255),d/2);Ui.Picture(cx+d*.12f,cy+d*.12f,d*.76f,d*.76f,"fiches");return;}var b=People.Who(id);var c=Look.Tone(Look.Tops[Town.Portrait(b).top%Look.Tops.Length]);Ui.Panel(cx,cy,d,d,c,d/2);bool pale=c.r+c.g+c.b>1.9f;Ui.Text(cx,cy+d/2-d*.42f,b.Name.StartsWith("Il ")?b.Name.Substring(3,1):b.Name.Substring(0,1),(int)(d*.46f),pale?Ui.Night:Ui.Ivory,true,TextAnchor.MiddleCenter,d,false);}
 void Messages(Sim sim,Func<string,bool> send){
  if(room==""){Inbox(sim);return;}if(room!="storia"){Conversation(sim,send);return;}Story1(sim,send);
 }
 static string State(Invite o)=>o.State==4?"Ti deve "+Ui.Money(o.Pay):o.State==3?"Restituisce alle "+Sim.Hourly(o.To):o.State==0?(o.Kind=="prestito"?"Ti chiede "+Ui.Money(o.Pay):o.Kind=="tavolo"?"Vuole un tavolo":"Ti invita coi bicchieri"):(o.Kind=="tavolo"?"Tavolo alle ":"Appuntamento alle ")+Sim.Hourly(o.From);
 void Inbox(Sim sim){
  float ay=108;bool Row(string title,string line,string side,int fresh,Action<float> pic,bool alert=false){bool over=Ui.Hover(In,ay,W-2*In,70);Ui.Panel(In,ay,W-2*In,70,new Color(1,1,1,over?.11f:.055f),18);pic(ay+11);Ui.Text(In+72,ay+8,title,18,Ui.Ivory,true);Ui.Text(In+72,ay+36,Cut(line,34),14,alert?Ui.Amber:Ui.Soft,alert);Ui.Text(In,ay+9,side,12,Ui.Soft,false,TextAnchor.MiddleRight,W-2*In-14);if(fresh>0){Ui.Panel(W-In-36,ay+36,22,22,Ui.Loss,11);Ui.Text(W-In-36,ay+33,fresh.ToString(),13,Ui.Ivory,true,TextAnchor.MiddleCenter,22,false);}bool hit=Ui.Tap(In,ay,W-2*In,70);ay+=77;return hit;}
  var m=sim.Current;if(Row(sim.Pending!=null?sim.Pending.Who:m!=null?m.Who:Tale.Rosa,sim.Pending!=null?sim.Pending.Title:m!=null?m.Title+": "+m.Task:"La città è vostra","",Unread,y1=>Screens.Avatar(In+12,y1,48,sim.Pending!=null?sim.Pending.Who:m!=null?m.Who:Tale.Rosa),sim.Pending!=null)){room="storia";thread=-1;}
  var ids=People.All.Where(b=>sim.Knows(b.Id)).Select(b=>b.Id).ToList();if(sim.Chats.Any(c=>c.Room==Sim.BaronRoom))ids.Add(Sim.BaronRoom);if(sim.Chats.Any(c=>c.Room==Sim.Floor1))ids.Add(Sim.Floor1);
  var rows=ids.Select(id=>(id,o:sim.Invites.Find(q=>q.Who==id),last:sim.Chats.LastOrDefault(c=>c.Room==id))).OrderBy(q=>q.o==null?2:q.o.State==0||q.o.State==4?0:1).ThenByDescending(q=>q.last?.At??0).ToList();int per=7,pages=Mathf.Max(1,(rows.Count+per-1)/per);page=Mathf.Clamp(page,0,pages-1);
  foreach(var (id,o,last) in rows.Skip(page*per).Take(per)){string who=id==Sim.BaronRoom?Tale.Baron:id==Sim.Floor1?"I croupier":People.Who(id).Name;if(Row(who,o!=null?State(o):last?.Text??"",last!=null?Sim.Hourly(last.At):"",Fresh(sim,id),y1=>Coin(In+12,y1,48,id),o!=null&&(o.State==0||o.State==4)))room=id;}
  if(rows.Count==0)Ui.Block(In,ay+8,"Qui arriveranno gli inviti. Chi si diverte coi tre bicchieri ti lascia il numero, e poi ti cerca lui.",15,Ui.Soft,W-2*In);if(pages>1)Pages(pages);
 }
 static string Cut(string s0,int n)=>Snip(Lingua.T(s0),n);static string Snip(string s,int n)=>s.Length>n?s.Substring(0,n-1).TrimEnd()+"…":s;
 void Conversation(Sim sim,Func<string,bool> send){
  bool boss=room==Sim.BaronRoom,hall=room==Sim.Floor1;var b=boss||hall?null:People.Who(room);if(!boss&&!hall&&b==null){room="";return;}read[room]=sim.Chats.Where(c=>c.Room==room).Select(c=>c.At).DefaultIfEmpty(0).Max();
  Coin(In,106,46,room);Ui.Text(In+60,102,boss?Tale.Baron:hall?"I croupier":b.Name,20,Ui.Ivory,true);if(boss)Ui.Text(In+60,130,"Mosse sventate: "+sim.Defied,14,Ui.Soft);else if(hall)Ui.Text(In+60,130,"Scrivono quando le fiches finiscono",14,Ui.Soft);else{int t=sim.Trust(room);Ui.Text(In+60,130,t>70?"Si fida di te":t>35?"Ti conosce":"Ti sta studiando",14,Ui.Soft);Ui.Bar(W-In-110,141,110,5,t/100f,Ui.Mint);}
  var o=boss||hall?null:sim.Invites.Find(q=>q.Who==room);bool plot=boss&&sim.Plot!="";float foot=plot?H-140:o==null?H-44:o.State==0?H-236:o.State==3?H-128:H-188,q0=foot-10;var talk=sim.Chats.Where(c=>c.Room==room).ToList();
  for(int i=talk.Count-1;i>=0;i--){var m=talk[i];bool me=m.From=="";string s=hall?m.From+". "+Lingua.T(m.Text):m.Text;const float bw=300;float h=Measure(s,16,bw-30)+22;q0-=h+8;if(q0<166)break;float w=Mathf.Min(bw,Ui.Measure(s,16)+34);if(h>46)w=bw;float bx=me?W-In-w:In;Ui.Panel(bx,q0,w,h,me?new Color32(46,104,80,255):new Color32(62,54,60,255),16);Ui.Block(bx+15,q0+9,s,16,Ui.Ivory,w-28);}
  if(plot){var s=Sim.Schemes[sim.Plot];Ui.Panel(In,foot,W-2*In,108,new Color(1,1,1,.07f),18);Ui.Text(In+18,foot+8,s.name,17,Ui.Gold,true);Ui.Block(In+18,foot+36,s.todo,14,Ui.Ivory,W-2*In-36);return;}
  if(o==null)return;Ui.Panel(In,foot,W-2*In,74,new Color(1,1,1,.07f),18);bool loan=o.Kind=="prestito";string day=(int)(o.From/1440)>sim.Day?"Domani ":"";
  Ui.Text(In+18,foot+8,loan?"Prestito":o.Kind=="tavolo"?o.N+" amici al tavolo":o.N+" mani coi bicchieri",17,Ui.Ivory,true);Ui.Text(In+18,foot+38,loan?o.State>2?"Ti deve "+Ui.Money(o.State==4?o.Pay*12/10:Sim.Back1(o.Pay)):"Domani ne torna "+Ui.Money(Sim.Back1(o.Pay)):day+Sim.Hourly(o.From)+" - "+Sim.Hourly(o.To)+"  ·  "+(o.Kind=="tavolo"?sim.TableAt?.Name??"nessun tavolo pronto":People.Spots[b.Place].name),14,Ui.Soft);Ui.Text(In,foot+8,Ui.Money(o.Pay),22,Ui.Mint,true,TextAnchor.MiddleRight,W-2*In-18);
  float y2=foot+86,half=(W-2*In-10)/2;
  if(o.State==0){if(Ui.Button(In,y2,W-2*In,48,loan?"Presta "+Ui.Money(o.Pay):o.Kind=="tavolo"?"Vi tengo il tavolo":"Ci vado",!loan||sim.Bank>=o.Pay,Ui.Mint,17))send("chat "+o.Id+" yes");if(!loan&&Ui.Button(In,y2+58,half,42,o.Haggled?"Già trattato":"Chiedi di più",!o.Haggled,Ui.Gold,15))send("chat "+o.Id+" more");if(Ui.Button(loan?In:In+half+10,y2+58,loan?W-2*In:half,42,"No, grazie",true,null,15))send("chat "+o.Id+" no");}
  else if(o.State==4){if(Ui.Button(In,y2,half,44,"Vai a riscuotere",true,Ui.Gold,15))Meet?.Invoke(o);if(Ui.Button(In+half+10,y2,half,44,"Lascia stare",true,null,15))send("chat "+o.Id+" forgive");}
  else if(o.State<3&&Ui.Button(In,y2,W-2*In,44,"Segna sulla mappa",true,Ui.Gold,16))Meet?.Invoke(o);
 }
 public Action<Invite> Meet;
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
  int p=done?m.Need:m.Progress(sim);Ui.Bar(In+20,q+118,190,7,p/(float)m.Need,done?Ui.Mint:Ui.Gold);Ui.Text(In+222,q+107,done?"Completata":m.Need>1?p+" / "+m.Need:"Da fare",14,done?Ui.Mint:Ui.Soft,true);if(m.Reward>0)Ui.Text(In,q+104,"+"+Ui.Money(sim.Prize(m.Reward)),18,Ui.Mint,true,TextAnchor.MiddleRight,W-2*In-20);
 }
 bool yard1;
 /// <summary>Fiches: quante ne restano a ogni tavolo, cosa c'è in laboratorio, il livello della banda.</summary>
 void Chips1(Sim sim,Func<string,bool> send){
  Ui.Panel(In,104,W-2*In,84,new Color32(94,34,44,255),20);Ui.Over(In+18,112,"Livello  ·  "+Lingua.T(Sim.Rank(sim.Level)),Ui.A(Ui.Ivory,.7f));Ui.Text(In+18,128,sim.Level.ToString(),34,Ui.Ivory,true);Ui.Text(In,140,(Sim.Toll(sim.Level+1)-sim.Xp)+" punti al prossimo",13,Ui.A(Ui.Ivory,.75f),false,TextAnchor.MiddleRight,W-2*In-18);Ui.Bar(In+18,174,W-2*In-36,5,sim.Climb,Ui.Gold);
  float ay=198;var l=sim.Works;if(!sim.LabOpen)ay+=Ui.Block(In,ay,"Le macchine per le fiches le vende Chipnos, dietro la porta del molo. Riceve chi ha l'officina.",14,Ui.Soft,W-2*In)+8;
  else{float w3=(W-2*In-16)/3;void Cell(int i,string v,string s,Color c){float q=In+i*(w3+8);Ui.Panel(q,ay,w3,56,new Color(1,1,1,.055f),14);Ui.Text(q,ay+4,v,19,c,true,TextAnchor.MiddleCenter,w3);Ui.Text(q,ay+31,s,12,Ui.Soft,true,TextAnchor.MiddleCenter,w3);}
   Cell(0,l.Stock.ToString(),"sullo scaffale",l.Stock>0?Ui.Mint:Ui.Soft);Cell(1,l.Jobs.Count(j=>j>0)+"/"+l.Jobs.Count,"stanno stampando",Ui.Ivory);Cell(2,l.Bin+"/"+Lab.Bins,"sacchi di scarti",l.Bin>=Lab.Bins?Ui.Loss:Ui.Ivory);ay+=62;Cell(0,l.Spools.ToString(),"bobine",l.Spools>0?Ui.Ivory:Ui.Amber);Cell(1,l.Empties.ToString(),"valigette vuote",l.Empties>0?Ui.Ivory:Ui.Amber);Cell(2,l.Packs.ToString(),"valigette piene",l.Packs>0?Ui.Mint:Ui.Soft);ay+=64;
   if(sim.HandsOpen){float h2=(W-2*In-8)/2;if(Ui.Chip(In,ay,h2,32,"Tavoli",!yard1))yard1=false;if(Ui.Chip(In+h2+8,ay,h2,32,"Operai",yard1))yard1=true;ay+=42;}
   if(sim.HandsOpen&&yard1){ // gli operai, uno per riga
    for(int i=0;i<Sim.Yard.Length;i++){var q=Sim.Yard[i];var h=sim.Hand(q.role);float w2=W-2*In;Ui.Panel(In,ay,w2,36,new Color(1,1,1,.055f),11);Ui.Text(In+12,ay,q.role,14,h!=null?Ui.Mint:Ui.Ivory,true,TextAnchor.MiddleLeft,w2-130);Ui.Text(In+12,ay+17,h!=null&&h.Owed>0?"Da pagare":q.name+"  ·  "+Ui.Money(q.wage)+" al giorno",11,h!=null&&h.Owed>0?Ui.Loss:Ui.Soft);
     if(h==null){if(Ui.Button(In+w2-122,ay+4,116,28,"Assumi "+Ui.Money(q.price),sim.Bank>=q.price,Ui.Gold,12))send("lab hire "+i);}else if(h.Owed>0){if(Ui.Button(In+w2-122,ay+4,116,28,"Paga "+Ui.Money(h.Settle),sim.CanPay(h.Settle),Ui.Gold,12))send("settle "+sim.Staff.IndexOf(h));}else if(Ui.Button(In+w2-122,ay+4,116,28,"Congeda",true,Ui.Loss,12))send("lab leave "+i);ay+=40;}
    Ui.Block(In,ay+6,l.Bench==null?"Al confezionatore serve il banco delle valigette: lo vende Chipnos.":"Lasciate filo e valigette vuote sugli scaffali: gli operai li prendono da lì.",13,Ui.Soft,W-2*In);}}
  if(!(sim.LabOpen&&sim.HandsOpen&&yard1)){
  var rows=sim.Mine.SelectMany(v=>sim.Desks(v).Select(d=>(v,d))).OrderBy(q=>q.d.dealer==null?1:0).ThenBy(q=>sim.Chips(q.v,q.d.unit)).ToList();int per=(int)((B-118-ay)/52),pages=Mathf.Max(1,(rows.Count+per-1)/per);page=Mathf.Clamp(page,0,pages-1);
  if(rows.Count==0)Ui.Block(In,ay+4,"Nessun tavolo, per ora. Le slot non usano fiches: servono ai croupier, dall'officina in poi.",15,Ui.Soft,W-2*In);
  foreach(var (v,d) in rows.Skip(page*per).Take(per)){int n=sim.Chips(v,d.unit);bool on=d.dealer!=null;var c=!on?Ui.Soft:n==0?Ui.Loss:n<=Sim.Low?Ui.Amber:Ui.Mint;Ui.Panel(In,ay,W-2*In,46,new Color(1,1,1,on?.055f:.025f),13);Ui.Text(In+14,ay+1,v.Name+"  ·  tavolo "+d.number,15,on?Ui.Ivory:Ui.Soft,true);Ui.Text(In+14,ay+22,on?d.dealer.Name+"  ·  "+d.good.Name:"Manca il croupier",12,Ui.Soft);Ui.Text(In,ay+2,n.ToString(),17,c,true,TextAnchor.MiddleRight,W-2*In-14);Ui.Bar(W-In-94,ay+33,80,4,n/(float)Sim.Tray,c);ay+=52;}
  if(pages>1){if(Ui.Button(In,B-64-46,50,34,"‹",page>0))page--;if(Ui.Button(W-In-50,B-64-46,50,34,"›",page<pages-1))page++;Ui.Text(In,B-64-44,(page+1)+" di "+pages,14,Ui.Soft,true,TextAnchor.MiddleCenter,W-2*In);}}
  float by=B-64;
  Ui.Text(In,by,"Con te  ·  fiches "+sim.Carried+", valigette "+sim.Loaded,14,Ui.Gold,true);Ui.Text(In,by+20,"Usate, da Gino: pronte subito, ma care",13,Ui.Soft);float half=(W-2*In-10)/2;
  for(int i=0;i<2;i++){int n=i==0?100:500;if(Ui.Button(In+i*(half+10),by+46,half,42,n+"  ·  "+Ui.Money(Sim.Used(n)),sim.Carried+n<=Sim.Case&&Mathf.Max(sim.Cash,sim.Bank)>=Sim.Used(n),Ui.Gold,15))send("lab used "+n);}
 }
 static float Measure(string s,int size,float w){float total=0;foreach(var para in s.Split('\n')){float line=0;int rows=1;foreach(var word in para.Split(' ')){float q=Ui.Measure(word+" ",size);if(line+q>w){rows++;line=0;}line+=q;}total+=rows*size*1.22f;}return total;}
 bool Item(float ay,string icon,string name,string text,string right,int price,bool can,bool done){
  Ui.Panel(In,ay,W-2*In,92,new Color(1,1,1,.05f),20);Ui.Panel(In+8,ay+8,96,76,new Color(1,1,1,.05f),15);Ui.Picture(In+12,ay+10,88,72,icon);Ui.Text(In+116,ay+6,name,17,Ui.Ivory,true);Ui.Block(In+116,ay+33,text,13,Ui.Soft,132);
  if(right!="")Ui.Text(In,ay+4,right,13,Ui.Gold,true,TextAnchor.MiddleRight,W-2*In-16);if(done){Ui.Text(W-In-116,ay+42,"Vostro",16,Ui.Mint,true,TextAnchor.MiddleCenter,100);return false;}
  return Ui.Button(W-In-116,ay+38,102,40,price>0?Ui.Money(price):"Scegli",can,Ui.Gold,15);
 }
 void Pages(int count){if(count<2)return;float H=App==1||App==5?B:Phone.H;if(Ui.Button(In,H-74,60,40,"‹",page>0))page--;if(Ui.Button(W-In-60,H-74,60,40,"›",page<count-1))page++;for(int i=0;i<count;i++)Ui.Panel(W/2-count*9+i*18+4,H-59,10,10,i==page?Ui.Gold:Ui.A(Ui.Ivory,.2f),5);}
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
  var list=v.Room.Keys.Where(g=>Venues.Goods[g].Hour>0==(kind==0)).ToList();int per=4,pages=(list.Count+per-1)/per;page=Mathf.Clamp(page,0,Mathf.Max(0,pages-1));
  for(int i=0;i<per&&page*per+i<list.Count;i++){var g=Venues.Goods[list[page*per+i]];int have=sim.Number(v,g.Id),room=v.Room[g.Id];if(Item(206+i*99,g.Icon,g.Name,g.Text,have+"/"+room,g.Price,have<room&&sim.Bank>=g.Price,have>=room))send("fit "+v.Id+" "+g.Id);}
  if(pages>1)Pages(pages);else Ui.Text(In,B-66,sim.Has("Van")?"Al magazzino sul molo costa il 25% in meno":(sim.Shared?"Paga il conto comune: ":"Hai ")+Ui.Money(sim.Bank),14,Ui.Soft);
 }
 static Color Mood(Worker w)=>w.Trait=="Pigro"||w.Trait=="Mano lesta"?Ui.Loss:Ui.Mint;
 static readonly Dictionary<string,string> traits=new Dictionary<string,string>{{"Veloce","+25% al suo tavolo"},{"Carismatico","+15% al suo tavolo"},{"Discreto","il sospetto cala prima"},{"Onesto","nessuna sorpresa"},{"Pigro","−25% al suo tavolo"},{"Mano lesta","ruba dalla cassa"}};
 void Person(float ay,Worker w,string button,bool can,Color tone,Action act){
  Ui.Panel(In,ay,W-2*In,78,new Color(1,1,1,.05f),20);Screens.Avatar(In+12,ay+11,56,w.Name,w.Role+(w.Girl?1:0));Ui.Text(In+76,ay+8,w.Name+"  ·  "+w.Role,17,Ui.Ivory,true);if(w.Late>0)Ui.Text(In+76,ay+36,w.Idle?"Braccia incrociate: non è stato pagato":"Paga saltata: domani si ferma",14,w.Idle?Ui.Loss:Ui.Amber,true);else{Ui.Text(In+76,ay+36,w.Trait,14,Mood(w),true);Ui.Text(In+76+Ui.Measure(w.Trait,14,true)+8,ay+36,traits[w.Trait],13,Ui.Soft);}if(Ui.Button(W-In-104,ay+8,92,32,button,can,tone,13))act();
 }
 void Staff(Sim sim,Func<string,bool> send){
  var v=Pick(sim);if(v==null){Ui.Block(In,120,"Prima serve un locale. Il primo è la lavanderia: costa "+Ui.Money(Venues.All[0].Price)+", retro compreso, e si compra al banco dentro il negozio. All'inizio ci pensate voi: croupier, buttafuori, tutto.",17,Ui.Soft,W-2*In);return;}
  var crew=sim.Staff.Where(w=>w.Place==v.Id).ToList();if(Ui.Chip(In,160,150,34,"Si presentano",page==0))page=0;if(Ui.Chip(In+158,160,150,34,"In squadra  "+crew.Count,page>0))page=1;int tables=sim.Tables(v);
  if(page==0){
   // un posto per riquadro: quanti ce ne sono e quanti ne servono. Toccandone uno si vedono solo quelli
   var roles=Sim.Roles.Where(r=>sim.Posts(v,r)>0||sim.Manned(v,r)>0).ToList();if(!roles.Contains(only))only="";float cw=(W-2*In-16)/3,top=204;
   for(int i=0;i<roles.Count;i++){string r=roles[i];int have=sim.Manned(v,r),need=sim.Posts(v,r);float x=In+i%3*(cw+8),y=top+i/3*40;bool on=only==r;Ui.Panel(x,y,cw,34,on?Ui.A(Ui.Gold,.28f):new Color(1,1,1,.06f),10);Ui.Text(x+9,y+6,r,13,Ui.Ivory,true,TextAnchor.MiddleLeft,cw-44);Ui.Text(x,y+6,have+"/"+need,14,have>=need?Ui.Mint:Ui.Amber,true,TextAnchor.MiddleRight,cw-9);if(Ui.Tap(x,y,cw,34)){only=on?"":r;slide=0;}}
   float ay=top+(roles.Count+2)/3*40+4;var who=sim.Queue(v).Where(w=>only==""||w.Role==only).ToList();int per0=4,all0=Mathf.Max(1,(who.Count+per0-1)/per0);slide=Mathf.Clamp(slide,0,all0-1);
   for(int i=0;i<per0&&slide*per0+i<who.Count;i++){var w=who[slide*per0+i];int k=sim.Candidates.IndexOf(w);Person(ay+i*82,w,"$"+w.Wage+"/dì",sim.CanPay(w.Wage),Ui.Gold,()=>send("hire "+k+" "+v.Id+" "+w.Name));if(!sim.CanPay(w.Wage))Ui.Text(W-In-104,ay+i*82+42,"ti mancano $"+(w.Wage-Mathf.Max(sim.Bank,sim.Shared?sim.Cash:0)),12,Ui.Amber,true,TextAnchor.MiddleCenter,92,false);}
   if(who.Count==0)Ui.Block(In,ay+8,only!=""?"Posti di "+only.ToLowerInvariant()+" tutti occupati.":"Squadra al completo: qui non manca nessuno.",16,Ui.Mint,W-2*In);
   float by=B-92;if(all0>1){if(Ui.Button(In,by-40,52,32,"‹",slide>0))slide--;if(Ui.Button(W-In-52,by-40,52,32,"›",slide<all0-1))slide++;Ui.Text(In,by-36,(slide+1)+" di "+all0,14,Ui.Soft,true,TextAnchor.MiddleCenter,W-2*In);}
   var wait=sim.Queue(v).ToList();int sum=wait.Sum(w=>w.Wage);if(wait.Count>0&&Ui.Button(In,by,W-2*In,42,"Assumi tutti  ·  "+wait.Count+"  ·  "+Ui.Money(sum)+" al giorno",sim.CanPay(wait.Min(w=>w.Wage)),Ui.Gold,15))send("crew "+v.Id);
   string note=!sim.Served(v)?"Davanti è chiuso: manca il commesso":tables>1?"Un tavolo resta libero: lo tenete voi":tables==0&&v.Room.Keys.Any(g=>Venues.Goods[g].Table)?"Croupier: prima monta un tavolo":"Facce nuove alle "+sim.FreshAt+(sim.FreshAt==0?" (mezzanotte)":"");Ui.Text(In,by+48,note,13,!sim.Served(v)?Ui.Amber:Ui.Soft,true,TextAnchor.MiddleCenter,W-2*In);return;}
  int pages=Mathf.Max(1,(crew.Count+4)/5),at=Mathf.Clamp(page-1,0,pages-1);if(crew.Count==0)Ui.Block(In,212,"Nessuno, per ora: tocca a voi.",16,Ui.Soft,W-2*In);var own=sim.Mine.Where(sim.Back).ToList();
  for(int i=0;i<5&&at*5+i<crew.Count;i++){var w=crew[at*5+i];int k=sim.Staff.IndexOf(w);float ay=204+i*82;if(w.Owed>0)Person(ay,w,"Paga "+Ui.Money(w.Settle),sim.CanPay(w.Settle),Ui.Gold,()=>send("settle "+k));else Person(ay,w,"Congeda",true,Ui.Loss,()=>send("fire "+k));if(k<sim.Staff.Count&&sim.Staff[k]==w&&own.Any(o=>o!=v&&sim.Vacant(o,w.Role)>0)&&Ui.Button(W-In-104,ay+43,92,28,"Sposta ›",true,null,12)){int n=own.FindIndex(o=>o.Id==v.Id);for(int q=1;q<own.Count;q++){var to=own[(n+q)%own.Count];if(sim.Vacant(to,w.Role)>0){send("move "+k+" "+to.Id);break;}}}}
  Ui.Text(In,B-68,"Paghe  "+Ui.Money(crew.Sum(w=>w.Wage))+" al giorno",16,Ui.Gold,true);if(pages>1&&Ui.Button(W-In-60,B-74,60,40,"›"))page=at+1>=pages?1:page+1;
 }
 int slide;string only="";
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
 void Cups(Sim sim){
  int have=sim.Trophies.Count,per=8,pages=(Fate.Trophies.Length+per-1)/per;page=Mathf.Clamp(page,0,pages-1);Ui.Text(In,106,have+" su "+Fate.Trophies.Length,18,Ui.Gold,true);Ui.Bar(In+110,117,W-2*In-110,7,have/(float)Fate.Trophies.Length,Ui.Gold);
  for(int i=0;i<per&&page*per+i<Fate.Trophies.Length;i++){var c=Fate.Trophies[page*per+i];bool got=sim.Trophies.Contains(c.Name);float ay=144+i*64;Ui.Panel(In,ay,W-2*In,57,new Color(1,1,1,got?.09f:.035f),16);Ui.Picture(In+8,ay+6,48,45,"trophy",got?1:.18f);Ui.Text(In+68,ay+3,c.Name,16,got?Ui.Gold:Ui.Soft,true);Ui.Text(In+68,ay+27,c.Text,13,Ui.Soft);}
  Pages(pages);
 }
 void Gang(Sim sim){
  int heart=sim.Heart;float ay=112;var crew=Crew?.Invoke()??new List<string>{"Tu"};foreach(var n in crew){Ui.Panel(In,ay,W-2*In,58,new Color(1,1,1,.05f),18);Ui.Panel(In+16,ay+18,22,22,Ui.Gold,11);Ui.Text(In+54,ay+15,n,18,Ui.Ivory,true);ay+=68;}
  Ui.Text(In,ay+4,"In città  ",16,Ui.Soft);Ui.Text(In,ay+4,heart>=8?"vi vogliono bene":heart>=3?"brave persone, dicono":heart>-3?"non hanno ancora deciso":heart>-8?"meglio non incrociarvi":"abbassano la voce",16,heart>=3?Ui.Mint:heart<=-3?Ui.Loss:Ui.Ivory,true,TextAnchor.MiddleRight,W-2*In);ay+=38;
  foreach(var (a,b) in new[]{("Serate su invito",sim.Done("gigs")),("Mosse del Barone sventate",sim.Defied),("Biglietti dello zio",sim.Done("note")),("Mani giocate",sim.Done("hand")),("Mani vinte",sim.Done("won")),("Trucchi scoperti",sim.Done("caught")),("Colpi riusciti",sim.Done("rob")),("Lattine raccolte",sim.Done("can")),("Caffè bevuti",sim.Done("coffee")),("Investimenti subiti",sim.Done("hurt"))}){if(ay>H-(Invite!=null?350:120))break;Ui.Text(In,ay,a,17,Ui.Soft);Ui.Text(In,ay,b.ToString(),17,Ui.Ivory,true,TextAnchor.MiddleRight,W-2*In-12);ay+=34;}
  Invite?.Invoke(In-6,H-330,W-2*In+12,250);
 }
}
}
