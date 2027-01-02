using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// La prima ora: le persone si incontrano davvero. Si parla faccia a faccia, si sceglie come rispondere, e ogni scena accade una volta sola per partita e per persona.
/// </summary>
public partial class Town {
 public sealed class Line {public string who,text;public (string say,Line[] then)[] picks;public Motion.Pose pose=Motion.Pose.Host;}
 static Line L(string who,string text,Motion.Pose pose=Motion.Pose.Host)=>new Line{who=who,text=text,pose=pose};
 static Line Ask(params (string say,Line[] then)[] picks)=>new Line{picks=picks};
 // ---------------------------------------------------------------- il dialogo
 List<Line> chat1;Dictionary<string,Puppet> cast2;Action talkEnd;float lineAge,talkGap=1;int talkPick=-1;string talkName;Line told;
 public bool Talking=>chat1!=null;
 void Speak(Dictionary<string,Puppet> who,Action end,params Line[] lines){chat1=new List<Line>(lines);cast2=who;talkEnd=end;lineAge=0;talkPick=-1;told=null;player.busy=true;near=null;hot=null;hotText=null;Open1();}
 void Open1(){lineAge=0;talkPick=-1;var l=chat1[0];if(l.picks!=null)return;told=l;var b=Body1(l.who);float said=Sound.Speak(l.text,l.who,false,1,b?.62f:.45f);letters1=said>.3f?l.text.Length/said*1.06f:46;if(b&&cast1.ContainsKey(l.who))Meet1(l.who);}
 /// <summary>Chi si presenta di persona non ha bisogno del fermo immagine.</summary>
 void Meet1(string who){var id=cast1[who].id;if(sim.Done("met_"+id)==0&&seenNow.Add(id))Send("meet "+id);}
 Puppet Body1(string who)=>cast2!=null&&who!=null&&cast2.TryGetValue(who,out var b)&&b?b:null;
 /// <summary>Le lettere escono al passo della voce.</summary>
 float letters1=46;
 bool TalkTick(Controls input,float dt){
  if(chat1==null)return false;if(player.Down||sim.Raid!=null&&hallNow!=null){Hush1();return false;}lineAge+=Time.unscaledDeltaTime;var l=chat1[0];
  if(cast2!=null)foreach(var q in cast2){var b=q.Value;if(!b||b==boss1)continue;b.speed=0;b.pose=told!=null&&told.who==q.Key&&l.picks==null&&lineAge<told.text.Length/letters1+.6f?told.pose:Motion.Pose.Stand;Turn1(b,player.transform.position-b.transform.position,dt);}
  var look1=Body1(told?.who);if(look1){var d=look1.transform.position-player.transform.position;d.y=0;if(d.sqrMagnitude>.05f)player.transform.rotation=Quaternion.Slerp(player.transform.rotation,Quaternion.LookRotation(d),1-Mathf.Exp(-5*dt));
   // in prima persona l'inquadratura si stringe piano sul volto di chi parla
   if(!Third){var eye=player.eye.transform;var face=look1.transform.position+Vector3.up*(look1==boss1?2.1f:1.38f)-eye.position;float tilt=-Mathf.Atan2(face.y,new Vector2(face.x,face.z).magnitude)*Mathf.Rad2Deg;eye.localRotation=Quaternion.Slerp(eye.localRotation,Quaternion.Euler(Mathf.Clamp(tilt,-25,25),0,0),1-Mathf.Exp(-4*dt));player.eye.fieldOfView=Mathf.Lerp(player.eye.fieldOfView,Mathf.Min(player.eye.fieldOfView,44),1-Mathf.Exp(-1.6f*dt));}}
  if(input.escape){Hush1();return true;}
  if(l.picks!=null){int k=input.slot>0?input.slot-1:talkPick;if(k>=0&&k<l.picks.Length){Sound.Play("tocco",.6f);chat1.RemoveAt(0);chat1.InsertRange(0,l.picks[k].then);Next1();}return true;}
  if(input.use||input.jump||input.press&&lineAge>.15f){if(lineAge*letters1<l.text.Length){lineAge=l.text.Length/letters1;return true;}Sound.Quiet();chat1.RemoveAt(0);Next1();}
  return true;
 }
 void Next1(){if(chat1.Count==0)Hush1();else Open1();}
 void Hush1(){Sound.Quiet();var end=talkEnd;if(cast2!=null)foreach(var b in cast2.Values)if(b)b.pose=Motion.Pose.Stand;chat1=null;cast2=null;talkEnd=null;player.busy=false;talkGap=1.2f;end?.Invoke();}
 void TalkHud(){
  Ui.Loud=true;Ui.Sharp=11;float k=Mathf.Clamp01(lineAge*4+(told!=null?1:0));Ui.Panel(0,0,Ui.W,46*k,Color.black,0);Ui.Panel(0,Ui.H-46*k,Ui.W,47,Color.black,0);
  var l=chat1[0];const float w=860;bool ask=l.picks!=null;float h=ask?96+l.picks.Length*54:176,x=(Ui.W-w)/2,y=Ui.H-h-74;Ui.Sheet(x,y,w,h);string who=told?.who??"";
  if(ask){Ui.Text(x+36,y+22,"Cosa rispondi?",20,Ui.Gold,true);for(int i=0;i<l.picks.Length;i++){Ui.Cap(x+36,y+70+i*54,(i+1).ToString());if(Ui.Button(x+80,y+62+i*54,w-116,44,l.picks[i].say,true,Ui.Gold,17))talkPick=i;}}
  else{
   if(Body1(who)||cast1.ContainsKey(who))Screens.Avatar(x+32,y+30,112,who);else{Ui.Panel(x+29,y+27,118,118,Ui.Night,59);Ui.Panel(x+32,y+30,112,112,new Color32(74,62,70,255),56);Ui.Text(x+32,y+52,"?",60,Ui.Ivory,true,TextAnchor.MiddleCenter,112);}
   Ui.Text(x+172,y+22,who,26,Ui.Gold,true);string full=Lingua.T(l.text);int n=Mathf.Min(full.Length,(int)(lineAge*letters1*full.Length/Mathf.Max(1,l.text.Length)));Ui.Typed(x+172,y+64,full.Substring(0,n),20,Ui.Ivory,w-212);
   if(n>=full.Length){float b=3*Mathf.Sin(Time.unscaledTime*5);Ui.Cap(x+w-62,y+h-46+b,"E",24);}
  }
  Ui.Text(Ui.W-260,Ui.H-37,"Esc  ·  salta",14,Ui.Soft,true,TextAnchor.MiddleRight,230);Ui.Loud=false;Ui.Sharp=Ui.Square;
 }
 // ---------------------------------------------------------------- le scene
 readonly HashSet<string> acted=new HashSet<string>();string actedIn;Puppet rosa,gino;readonly List<Puppet> guests1=new List<Puppet>();float quiet;string ginoAt="";
 string Script=>"scene_"+(world?.Id??"prova");
 public bool Seen1(string id)=>acted.Contains(id);
 void Act(string id){if(acted.Add(id))PlayerPrefs.SetString(Script,string.Join(",",acted));}
 static Vector3 OnFloor(Vector3 p){p.y=City.Near(p);return p;}
 Vector3 RosaCave=>OnFloor(new Vector3(-1.25f,.3f,-43.1f));Vector3 GinoLane=>OnFloor(new Vector3(-2.7f,.1f,-6.4f));
 Vector3 Before(string id,float side,float front){var p=Spot(id);return OnFloor(new Vector3(p.x,p.y+.14f,p.z)+Quaternion.Euler(0,p.r,0)*new Vector3(side,0,-front));}
 bool Close(Vector3 at,float r){var d=at-player.transform.position;return Mathf.Abs(d.y)<2&&d.x*d.x+d.z*d.z<r*r;}
 void Enter1(ref Puppet b,string who,string role,Vector3 at){if(b)return;b=Cast1(who,Look.Role(role,new System.Random(5)),at);Turn1(b,player.transform.position-at,9);}
 void Exit1(ref Puppet b,Vector3 to){if(!b)return;b.pose=Motion.Pose.Stand;if((b.transform.position-player.transform.position).sqrMagnitude<50*50)bye.Add((b,to,.4f));else Destroy(b.gameObject);b=null;}
 bool Slept1=>sim.Done("slept")>0&&!Seen1("mattino")&&!sim.Has("laundry")&&sim.Story<8;
 bool Ribbon=>sim.Has("laundry")&&!Seen1("nastro")&&sim.Done("fit")==0;
 bool RosaHome=>sim.Story==0||sim.Story==1&&sim.Done("hand")==0||Slept1;
 bool GinoLane1=>(sim.Story==1||sim.Story==2)&&!sim.Has("laundry");
 void Acts(float dt){
  if(SkipLobby||Capture.Enabled||world==null)return;if(actedIn!=Script){actedIn=Script;acted.Clear();foreach(var s in PlayerPrefs.GetString(Script,"").Split(','))if(s!="")acted.Add(s);}
  if(chat1!=null||introAge>=0||arrival>=0||nap>=0||HonoursDue)return;talkGap-=dt;quiet-=dt;bool free=Street0&&!player.paused&&talkGap<0&&reel.Count==0&&!player.Down&&!phone.Open&&!map&&player.Grounded;var me=player.transform.position;
  if(CatchUp(free))return;
  // Zia Rosa nella grotta: il primo minuto e la mattina dopo la prima notte
  if(RosaHome&&!Ribbon){if((RosaCave-me).sqrMagnitude<45*45)Enter1(ref rosa,Tale.Rosa,"Rosa",RosaCave);if(rosa&&free&&Close(rosa.transform.position,7)){if(sim.Story==0&&!Seen1("rosa")){FirstTalk();return;}if(Slept1){Morning();return;}}}
  else if(rosa&&!Ribbon)Exit1(ref rosa,new Vector3(0,.2f,-30));
  // Gino nel vicolo: prima i bicchieri, poi il trucco
  if(GinoLane1&&!Ribbon){if((GinoLane-me).sqrMagnitude<60*60){Enter1(ref gino,Tale.Gino,"Gino",GinoLane);ginoAt="vicolo";}if(gino&&free&&Close(gino.transform.position,4.6f)){if(sim.Story==1&&!Seen1("gino")){Lesson1();return;}if(sim.Story==2&&!Seen1("trucco")&&sim.Done("won")<4){Lesson2();return;}}}
  else if(gino&&ginoAt=="vicolo"&&!Ribbon)Exit1(ref gino,new Vector3(-2.6f,.1f,-22));
  // il telefono squilla e nessuno parla
  if(sim.HasPhone&&!Seen1("squillo")&&sim.Story<=6){if(ringIn<0)ringIn=5;else if(free&&(ringIn-=dt)<0){Silent();return;}}
  // il nastro della lavanderia
  if(Ribbon)Opening1(free,me);else if(guests1.Count>0){foreach(var g in guests1)if(g)bye.Add((g,g.transform.position+(g.transform.position-me).normalized*13,0));guests1.Clear();Exit1(ref rosa,me+new Vector3(14,0,0));Exit1(ref gino,me+new Vector3(-14,0,0));}
  if(sim.Has("garage")&&!Seen1("cap3")&&free){Act("cap3");Chapter(3);}if(sim.Has("palace")&&!Seen1("cap4")&&free){Act("cap4");Chapter(4);}
  foreach(var b in new[]{rosa,gino}){if(!b)continue;var d=me-b.transform.position;b.pose=b==gino&&d.sqrMagnitude>30?Motion.Pose.Cross:Motion.Pose.Stand;if(d.sqrMagnitude<80)Turn1(b,d,dt);}
  // la prima mano la guarda da lontano, e commenta
  if(gino&&sim.Done("hand")!=handsSeen){bool first=handsSeen==0;handsSeen=sim.Done("hand");if(first&&Close(gino.transform.position,30))crowd.Say(gino.transform,sim.Done("won")>0?"Visto? Naturale!":"Capita. Anche a tuo zio. Soprattutto a tuo zio.");}
 }
 float ringIn=-1;int handsSeen;
 Dictionary<string,Puppet> With(params (string who,Puppet b)[] l)=>l.ToDictionary(q=>q.who,q=>q.b);
 static readonly string[] chapters={"","Dal fondo","Il banco","Oltre la baia","In cima al viale"},openers={"","Una grotta, tre bicchieri e nessuno che ci creda.","Davanti si lavano i panni. Dietro si lava il resto.","Dall'altra parte ci sono i soldi. E chi li conta.","Tre piani di luci. Il Barone li vede dalla finestra."};
 void Chapter(int n,string line=null)=>Card(new Frame{kind=6,stars=n,who="Capitolo "+new[]{"","uno","due","tre","quattro"}[n],big=chapters[n],small=line??openers[n]});
 void FirstTalk(){
  Act("rosa");Speak(With((Tale.Rosa,rosa)),()=>Chapter(1),
   L(Tale.Rosa,"Eccolo qua. Vent'anni di ritardo, ma il caffè è ancora caldo. Più o meno."),
   L(Tale.Rosa,"Questa grotta era di tuo zio Ottavio. Con tre bicchieri si è comprato mezza città. In una notte sola, al Royal, l'ha ridata indietro."),
   Ask(("E adesso lui dov'è?",new[]{L(Tale.Rosa,"Se lo sapessi gli porterei i calzini. È sparito che pioveva. Tutti dicono scappato. Io dico nascosto bene.",Motion.Pose.Cross)}),
    ("E i soldi?",new[]{L(Tale.Rosa,"Quali soldi? Ti ha lasciato un debito, uno scatolone e me. Mettili tu in ordine di spavento.",Motion.Pose.Cross)}),
    ("Io volevo solo un letto per stanotte.",new[]{L(Tale.Rosa,"E ce l'hai. È quello per terra. Si dorme meglio di quanto si guarda.",Motion.Pose.Cross)})),
   L(Tale.Rosa,"Il Barone vuole la sua rata, e non è uno che dimentica. Quindi si comincia oggi, e si comincia da terra."),
   L(Tale.Rosa,"Fuori è pieno di lattine che nessuno vuole. Raccoglile. Il primo dollaro è l'unico che ti ricorderai per sempre.",Motion.Pose.Wave));
 }
 void Lesson1(){
  Act("gino");Speak(With((Tale.Gino,gino)),null,
   L(Tale.Gino,"Fermo lì. Fammi vedere le mani. Ecco: dita lunghe e coscienza corta. Sei di famiglia.",Motion.Pose.Cross),
   L(Tale.Gino,"Gino. Detto il Lesto, perché quando arriva Bruni io non ci sono già più. Lavoravo con tuo zio."),
   Ask(("Allora insegnami.",new[]{L(Tale.Gino,"Oh, così mi piaci. Niente curriculum, niente domande.")}),
    ("Lavoravi o facevi il palo?",new[]{L(Tale.Gino,"Facevo il cliente che vince sempre. È recitazione, socio. Ho il ruolo ancora addosso.")})),
   L(Tale.Gino,"Tre bicchieri, una pallina. La fai vedere, mescoli, e loro sono sicuri di sapere dov'è. La gente paga per essere sicura."),
   L(Tale.Gino,"Regola uno: guarda la pallina, mai la faccia. Regola due: chi ha fretta perde, quindi non averne. Regola tre: se uno ti fissa e non ride, offrigli un caffè e cambia strada."),
   L(Tale.Gino,"Vai dal primo che passa e proponiti. Io resto qui e faccio finta di non conoscerti.",Motion.Pose.Wave));
 }
 void Lesson2(){
  Act("trucco");Speak(With((Tale.Gino,gino)),null,
   L(Tale.Gino,sim.Done("won")>0?"Ne hai già vinte "+sim.Done("won")+". Con le buone. Ammirevole. Adesso la parte che a scuola non spiegano.":"Finora hai giocato onesto, e si vede dal portafoglio. Adesso la parte che a scuola non spiegano."),
   L(Tale.Gino,"Mentre mescoli premi Q. La pallina cambia bicchiere e non lo sa nemmeno lei.",Motion.Pose.Deal),
   L(Tale.Gino,"Ma aspetta che distolgano lo sguardo. Se ti vedono, il problema non è la mano persa: è che lo raccontano."),
   Ask(("E se mi beccano?",new[]{L(Tale.Gino,"Ti scusi, sorridi e stai buono un paio d'ore. La città ha la memoria corta. Bruni no, ma la città sì.")}),
    ("Tuo zio, no, mio zio lo faceva?",new[]{L(Tale.Gino,"Tuo zio lo faceva anche per dividere il conto al ristorante.")})),
   L(Tale.Gino,"Ultima cosa: metti da parte qualcosa. Al banco dei pegni c'è un telefono che ti riguarda.",Motion.Pose.Wave));
 }
 void Silent(){
  Act("squillo");Sound.Play("telefono",.9f);const string anon="Numero nascosto";Speak(null,()=>Tell("Il numero non risulta. Chi vuoi che sia"),
   L(anon,"…"),L(anon,"(Qualcuno respira. In fondo si sente una musichetta, di quelle dei furgoni dei gelati.)"),
   Ask(("Zio?",new[]{L(anon,"… Hai mangiato?")}),("Chi parla?",new[]{L(anon,"… Copriti, che la sera scende l'umido.")}),("(Resta in ascolto)",new[]{L(anon,"… Ah. Sai aspettare. Questo non l'hai preso da me.")})),
   L(anon,"(Riattacca.)"));
 }
 void Morning(){
  Act("mattino");Speak(With((Tale.Rosa,rosa)),()=>{if(goalShown1<0)goalShown1=0;},
   L(Tale.Rosa,"Buongiorno. Hai russato in dialetto. Tuo zio almeno russava in italiano."),
   L(Tale.Rosa,"Ho chiesto in giro. La lavanderia sul Corso è in vendita: "+Ui.Money(Venues.All[0].Price)+". Non ridere, la vecchia vuole andare al mare."),
   Ask(("Ci serve una lavanderia?",new[]{L(Tale.Rosa,"Ci serve quello che c'è dietro la lavanderia: uno sgabuzzino con la porta sul retro. Ogni impero comincia da uno sgabuzzino.")}),
    ("È un sacco di soldi.",new[]{L(Tale.Rosa,"È un sacco di mani di bicchieri. Una alla volta sono poche, te lo giuro.")})),
   L(Tale.Rosa,"Gira, fatti conoscere, di' di sì agli inviti. E la sera della festa vieni alla Rotonda: lì si gioca tutti, anche chi non ha da perdere.",Motion.Pose.Wave));
 }
 void Opening1(bool free,Vector3 me){
  const string v="laundry";var at=Before(v,0,2.8f);if((at-me).sqrMagnitude>55*55)return;
  if(ginoAt!="nastro"){if(rosa)Destroy(rosa.gameObject);if(gino)Destroy(gino.gameObject);rosa=gino=null;ginoAt="nastro";}
  Enter1(ref rosa,Tale.Rosa,"Rosa",Before(v,-1.1f,3.1f));Enter1(ref gino,Tale.Gino,"Gino",Before(v,1.0f,3.3f));
  if(guests1.Count==0)for(int i=0;i<4;i++){var l=Look.Any(new System.Random(300+i*17));l.tool=0;guests1.Add(Cast1("Vicino",l,Before(v,i<2?-2.0f-i*.75f:2.0f+(i-2)*.75f,1.7f+i%2*.45f)));}
  foreach(var g in guests1)if(g){Turn1(g,Before(v,0,0)-g.transform.position,Time.deltaTime);g.pose=Motion.Pose.Stand;}
  if(!free||City.Indoors(Spot(v),me)||!Close(at,5.2f))return;Act("nastro");int day=sim.Day;
  Speak(With((Tale.Rosa,rosa),(Tale.Gino,gino)),()=>{
    Sound.Play("vittoria",.9f);Sound.Play("esulta",.8f);life.Burst(at+Vector3.up*2.2f,26,18);Applaud();foreach(var g in guests1)if(g)g.pose=Motion.Pose.Cheer;crowd.React(false);talkGap=4;
    Chapter(2,"Da zero a "+Ui.Money(Venues.All[0].Price)+" in "+day+(day==1?" giorno.":" giorni.")+" "+openers[2]);},
   L(Tale.Rosa,"Guardala. Puzza di candeggina e di futuro."),
   L(Tale.Gino,"Il retro l'ho già misurato. Di notte. Non chiedere."),
   L(Tale.Rosa,"Tuo zio, il primo giorno, su questo marciapiede disse una cosa. Poi pestò una cacca, ma prima la disse."),
   L(Tale.Rosa,"Allora? A cosa brindiamo?"),
   Ask(("Allo zio Ottavio.",new[]{L(Tale.Rosa,"… Allo zio. Dovunque stia facendo finta di niente.",Motion.Pose.Cheer)}),
    ("A noi tre.",new[]{L(Tale.Gino,"A noi! Io porto fortuna. Agli altri, di solito, ma stavolta anche a noi.",Motion.Pose.Cheer)}),
    ("Al Barone, che ci guarda.",new[]{L(Tale.Gino,"Mi piaci. Vivrai poco, ma mi piaci.",Motion.Pose.Cheer)})),
   L(Tale.Rosa,"Bene. E adesso dentro, che le slot non si montano da sole.",Motion.Pose.Wave));
 }
 static readonly string[] rosaSays={"Le lattine non si raccolgono guardandomi.","Il debito dorme meno di te.","Se vedi un biglietto con la grafia storta, è di tuo zio. Portamelo."},ginoSays={"Io non ti conosco, ricordi?","Mostra la pallina con calma. La calma costa cara.","Se arriva Bruni, ero qui per il panorama."};
 void Greet1(Vector3 p,Transform eye){
  if(hot!=null||near!=null||canAt)return;foreach(var b in new[]{rosa,gino}){if(!b)continue;var d=b.transform.position-p;d.y=0;if(d.sqrMagnitude>6.5f||Vector3.Dot(eye.forward,d.normalized)<.55f)continue;bool r=b==rosa;var body=b;
   hotText="Parla con "+(r?"Zia Rosa":"Gino");hot=()=>{if(quiet>0)return;quiet=2.5f;crowd.Say(body.transform,(r?rosaSays:ginoSays)[dice.Next(3)]);};return;}
 }
 /// <summary>Quanto manca al primo locale: una riga e una barra, finché non è vostro.</summary>
 float goalShown1=-1;
 void SavingHud(){
  var v=Venues.All[0];if(sim.Has(v.Id)||!(Seen1("mattino")||sim.Story>=5&&sim.Story<8))return;int have=Mathf.Min(sim.Bank,v.Price);float r=Ui.W-30,part=have/(float)v.Price;
  Ui.Text(r-420,150,"Per la lavanderia  ·  "+Ui.Money(have)+" di "+Ui.Money(v.Price),14,part>=1?Ui.Mint:Ui.Soft,true,TextAnchor.MiddleRight,420);Ui.Bar(r-190,176,190,6,part,part>=1?Ui.Mint:Ui.Gold);
 }
}
}
