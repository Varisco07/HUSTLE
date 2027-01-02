using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>
/// Si impara facendo: una freccia sopra la cosa da usare e una riga corta. Quando l'hai fatta davvero, la freccia passa alla prossima.
/// Ogni lezione compare la prima volta che serve, una volta sola per partita e per persona.
/// </summary>
public partial class Town {
 sealed class Lesson {public string Id,Title;public Func<bool> When,Done;public Func<string> Text;public Func<Vector3?> At;}
 public static bool Tutorial{get=>PlayerPrefs.GetInt("tutorial",1)==1;set=>PlayerPrefs.SetInt("tutorial",value?1:0);}
 List<Lesson> lessons;Lesson lesson;readonly HashSet<string> learned=new HashSet<string>();string learnedIn;float lessonIn,lessonAge,praise=9;string praised="";Vector3? lessonAt;
 Vector3 Up(Vector3 p,float h)=>p+Vector3.up*h;
 Vector3? ActAt(string kind,string place=null){foreach(var a in city.plan.acts)if(a.kind==kind&&(place==null||a.place==place))return Up(a.Pos,.75f);return null;}
 Vector3? Unit1(Func<string,bool> pick){var v=hallNow??sim.Mine.FirstOrDefault(q=>sim.Till(q)>0);if(v==null)return null;var n=new Dictionary<string,int>();foreach(var (kind,at) in city.Fitted(v.Id)){n.TryGetValue(kind,out int k);n[kind]=k+1;if(pick(v.Id+"."+kind+k))return Up(at.position,2.1f);}return null;}
 Vector3? Rear1(string id){var r=city.plan.rears==null?null:Array.Find(city.plan.rears,q=>q.place==id);return r==null?(Vector3?)null:new Vector3(r.x,r.y+2.9f,r.z);}
 void Teach(){
  Lesson L(string id,string title,Func<bool> when,Func<bool> done,Func<string> text,Func<Vector3?> at)=>new Lesson{Id=id,Title=title,When=when,Done=done,Text=text,At=at};var wash=Venues.All[0];
  lessons=new List<Lesson>{
   L("lattine","Spiccioli",()=>sim.Story==0&&sim.Cash<2,()=>sim.Done("can")>0||sim.Cash>=2,()=>"Raccogli quello che trovi per terra: premi E",()=>{Transform c=null;float d=1e9f;foreach(var q in city.cans){if(!q.gameObject.activeSelf)continue;float m=(q.position-Here).sqrMagnitude;if(m<d){d=m;c=q;}}return c?Up(c.position,.7f):(Vector3?)null;}),
   L("gino","Uno che ti aspetta",()=>sim.Story==1&&sim.Done("hand")==0&&!Seen1("gino")&&!player.seated,()=>Seen1("gino")||sim.Done("hand")>0,()=>"Gino lavorava con lo zio. È nel vicolo, fuori dalla grotta",()=>Up(GinoLane,2.6f)),
   L("mani","Tre bicchieri",()=>sim.Cash>=2&&sim.Done("hand")==0&&!player.seated,()=>sim.Done("hand")>0,()=>"Avvicinati a un passante e premi E per proporre una mano",()=>{Crowd.Walker b=null;float d=1e9f;foreach(var w in crowd.people){if(w.clerk||w.inside||w.lent||w.body.uniform!=""||!w.t.gameObject.activeInHierarchy)continue;float m=(w.t.position-Here).sqrMagnitude;if(m<d){d=m;b=w;}}return b==null?(Vector3?)null:Up(b.t.position,2.5f);}),
   L("consiglio","Un consiglio da Gino",()=>sim.Story==2&&sim.Done("won")<4&&sim.Done("hand")>=3&&!Seen1("trucco")&&!player.seated,()=>Seen1("trucco")||sim.Story>2,()=>"Passa da Gino, nel vicolo: ha qualcosa da insegnarti",()=>Up(GinoLane,2.6f)),
   L("telefono","Il telefono dello zio",()=>!sim.HasPhone&&sim.Story>=3&&sim.Cash>=Sim.Price["phone"],()=>sim.HasPhone,()=>"Riscattalo al banco dei pegni",()=>ActAt("pawn")),
   L("letto","A dormire",()=>sim.Night&&sim.Done("slept")==0,()=>sim.Done("slept")>0,()=>sim.Shared?"Torna nella grotta e mettiti a letto. La notte passa quando ci siete tutti":"Torna nella grotta e mettiti a letto",()=>ActAt("bed")),
   L("chat","Ti hanno scritto",()=>sim.HasPhone&&sim.Done("deal1")==0&&sim.Invites.Any(o=>o.State==0),()=>sim.Done("deal1")>0,()=>phone.Open?"Apri Messaggi, scegli chi ha scritto e rispondi":"Premi T per aprire il telefono",()=>null),
   L("serata","La gente ti cerca",()=>sim.Done("gigs")==0&&sim.Invites.Any(o=>o.Kind=="bicchieri"&&o.State==1),()=>sim.Done("gigs")>0,()=>{var o=sim.Invites.Find(q=>q.Kind=="bicchieri"&&(q.State==1||q.State==2));return o==null?"":sim.Now<o.From?"Appuntamento alle "+Sim.Hourly(o.From)+" "+People.Spots[People.Who(o.Who).Place].name:"Ti aspettano fino alle "+Sim.Hourly(o.To)+": avvicinati e premi E";},()=>{var o=sim.Invites.Find(q=>q.Kind=="bicchieri"&&(q.State==1||q.State==2));return o==null?(Vector3?)null:Up(SpotOf(o.Who),2.6f);}),
   L("mossa","Il Barone si muove",()=>sim.Defied==0&&(sim.Plot=="strillone"||sim.Plot=="esca"),()=>sim.Defied>0,()=>"Un suo uomo ti porta via la gente. Vai da lui e premi E: si può pagare, o litigare",()=>(Vector3?)Up(ThugAt(),2.6f)),
   L("festa","Stasera si balla",()=>sim.Festa&&sim.Done("ballo")==0&&sim.Done("tombola")==0&&!InFesta,()=>InFesta,()=>"La banda suona alla Rotonda, a Riva d'Oro: attraversa il ponte o prendi il bus",()=>Up(Rotonda1,6.5f)),
   L("sportello","Il conto comune",()=>sim.Shared&&sim.Cash>=150&&sim.Done("deposit")==0,()=>sim.Done("deposit")>0,()=>"Locali e slot si pagano dal conto comune: versa qualcosa allo sportello",()=>ActNear("atm") is Layout.Act a?Up(a.Pos,1.5f):(Vector3?)null),
   L("locale","Il primo locale",()=>!sim.Has(wash.Id)&&sim.Bank>=wash.Price,()=>sim.Has(wash.Id),()=>"Puoi comprare la lavanderia: si fa al banco, dentro il negozio",()=>ActAt("venue",wash.Id)),
   L("nastro","Ti aspettano fuori",()=>Ribbon,()=>Seen1("nastro"),()=>"C'è gente davanti alla lavanderia: esci un attimo",()=>Up(Before("laundry",0,2.8f),2.8f)),
   L("slot","La prima slot",()=>sim.Has(wash.Id)&&sim.Number(wash,"slot")==0&&sim.Bank>=Venues.Goods["slot"].Price,()=>sim.Number(wash,"slot")>0,()=>"Telefono, Locali, Arredi: compra una slot. Finisce nel retro della lavanderia",()=>null),
   L("retro","Da dietro",()=>sim.Number(wash,"slot")>0&&sim.Done("till")==0&&hallNow!=wash,()=>hallNow==wash||sim.Done("till")>0,()=>"La gente entra da qui per giocare. Vai a vedere",()=>Rear1(wash.Id)),
   L("cassetta","Svuota le macchine",()=>hallNow!=null&&sim.Done("till")==0&&sim.Till(hallNow)-sim.Till(hallNow,"front")>4&&sim.Hired(hallNow,"Manager")==0,()=>sim.Done("till")>0,()=>"I soldi restano nella slot: avvicinati e premi E. Se si riempie, si ferma",()=>Unit1(k=>{int c=k.IndexOf('.');return sim.Till(Venues.Find(k.Substring(0,c)),k.Substring(c+1))>0;})),
   L("cassa","La cassa del negozio",()=>hallNow!=null&&sim.Has(hallNow.Id)&&sim.Done("till")>0&&sim.Till(hallNow,"front")>30&&sim.Hired(hallNow,"Manager")==0,()=>panel!=null&&panel.StartsWith("venue:"),()=>"Anche il negozio incassa: apri il banco e ritira dalla cassa",()=>hallNow==null?null:ActAt("venue",hallNow.Id)),
   L("manager","Un manager",()=>sim.Done("till")>=6&&sim.Hired("Manager")==0&&sim.Bank>=150,()=>sim.Hired("Manager")>0,()=>"Stanco di svuotare macchine? Telefono, Locali, Personale: un manager fa tutto da solo",()=>null),
   L("commesso","Dietro al banco",()=>sim.Mine.Any(v=>!sim.Served(v)),()=>sim.Mine.All(sim.Served),()=>"Senza un commesso il negozio davanti resta chiuso: assumilo dal telefono",()=>null),
   L("prova","Serata piena  ·  la prova",()=>sim.Party!=null&&sim.Party.Drill>=0,()=>sim.Done("rush")>0||sim.Party!=null&&sim.Party.Drill<0,DrillText,DrillAt),
   L("pienone","La sala è pronta",()=>trolley&&sim.Party==null&&sim.Done("rush")==0&&hallNow!=null,()=>sim.Done("rush")>0||sim.Party!=null,()=>"Ogni giorno dalle 17 alle 23 puoi fare una serata piena. Vai al carrello e premi E: ti spiega tutto",()=>trolley?Up(trolley.position,1.5f):(Vector3?)null),
   L("tavolo","Dai le carte",()=>hallNow!=null&&sim.Tables(hallNow)>0&&sim.Done("dealt")==0&&sim.Hired(hallNow,"Croupier")==0,()=>sim.Done("dealt")>0,()=>"Un tavolo senza croupier è chiuso. Fallo tu con E: le perdite le pagano le fiches del tavolo, poi la tua tasca",()=>{foreach(var (_,at,staffed) in floor.tables)if(!staffed)return Up(at.position,1.8f);return null;}),
   L("croupier","Un croupier",()=>sim.Done("dealt")>=4&&sim.Hired("Croupier")==0&&sim.Bank>=200,()=>sim.Hired("Croupier")>0,()=>"Un croupier tiene il tavolo al posto tuo: gli incassi restano nel cassetto del tavolo",()=>null),
   L("fiches","Il croupier resta senza fiches",()=>sim.Done("fed")==0&&sim.Mine.Any(v=>sim.Desks(v).Any(d=>d.dealer!=null&&sim.Chips(v,d.unit)<=Sim.Low)),()=>sim.Done("fed")>0,()=>sim.Carried>0?"Hai la valigetta: vai dal croupier e premi E":Hint1,()=>sim.Carried>0?LowDesk():sim.Works.Jobs.Count>0?Toward(true,sim.Works.Shelves.Count>0?Spot1(sim.Works.Shelves[0]):Middle1,2.3f):Toward(false,Throne,2.5f)),
   L("stampa","La prima stampata",()=>(InLab||sim.Works.Owned>0)&&sim.Done("made")==0&&sim.Hand("Stampatore")==null,()=>sim.Done("made")>0,LabStep,LabAt),
   L("scarti","Gli scarti",()=>sim.Done("dumped")==0&&(sim.Sacks>0||InDepot&&sim.Works.Bin>1),()=>sim.Done("dumped")>0,()=>sim.Sacks>0?"Butta il sacco nel cassone verde, sul molo":"Il bidone si riempie: svuotalo, o le stampanti si fermano",()=>sim.Sacks>0?InLab?Up(Room0+new Vector3(0,0,.3f),2.2f):Up((Here-Skip1).sqrMagnitude<(Here-Skip2).sqrMagnitude?Skip1:Skip2,1.8f):Toward(true,Waste,1.6f)),
   L("arretrati","Braccia incrociate",()=>sim.Staff.Any(w=>w.Idle),()=>!sim.Staff.Any(w=>w.Idle),()=>"Qualcuno non è stato pagato e si è fermato: salda gli arretrati in Personale",()=>null),
   L("ubriaco","Un cliente molesto",()=>sim.Brawl!=""&&sim.Done("bounce")==0,()=>sim.Done("bounce")>0,()=>"Un ubriaco dà fastidio: "+(Venues.Find(sim.Brawl)?.Name??"")+". Vai e premi E per cacciarlo, prima che rompa qualcosa. Un bodyguard lo farebbe da solo",()=>Venues.Find(sim.Brawl) is Venue v?hallNow==v?Up(floor.Drunk,2.2f):Rear1(v.Id)??ActAt("venue",v.Id):null),
   L("refurtiva","Roba che scotta",()=>sim.Loot>0&&sim.Done("fence")==0,()=>sim.Done("fence")>0,()=>"La refurtiva non è ancora denaro: portala al banco dei pegni",()=>ActAt("pawn")),
   L("rata","Oggi si paga",()=>sim.DebtDue&&sim.Paid==0&&Mathf.Max(sim.Cash,sim.Bank)>=sim.Rate1,()=>sim.Paid>0,()=>"Tano è fuori dalla grotta: dagli i "+Ui.Money(sim.Rate1)+" della rata con E. Domani costerebbe un quarto in più",()=>Up(TanoAt,2.6f)),
   L("furgone","Il furgone",()=>sim.Has("Van")&&sim.Done("unload")==0,()=>sim.Done("unload")>0,()=>sim.Crates("van")>0?"Ora guida fino al punto di carico dietro a un tuo locale, premi E e scarica":sim.Crates("depot")>0?"Porta il furgone al magazzino e carica le casse":"Al magazzino di Riva d'Oro slot e tavoli costano meno: ordina, poi carica col furgone vicino",()=>sim.Crates("van")>0?ActAt("dock",sim.Mine.FirstOrDefault()?.Id):ActAt("depot")),
   L("riparare","Mezzo ammaccato",()=>!driving&&ride!=null&&Worn>40&&sim.Done("fixed")==0,()=>sim.Done("fixed")>0,()=>"Più è ammaccato, peggio va. Portalo dal meccanico e premi E",()=>ActAt("fix")),
   L("mappa","La mappa",()=>sim.Done("won")>0&&!player.seated,()=>map,()=>"Premi M. Con un clic segni dove vuoi andare, e la linea azzurra ti ci porta",()=>null),
   L("barra","Nella borsa",()=>sim.Belt.Any(Sim.Food.Contains)&&sim.Done("ate")==0,()=>sim.Done("ate")>0,()=>"Gli oggetti in basso si usano col loro numero. Mangiare ridà vita",()=>null),
   L("vita","Sei ammaccato",()=>health<60&&!Fighting,()=>Told("vita",11),()=>"La barra in basso è la vita: mangia o usa un kit. Se finisce, ti svegli nella grotta con meno contanti",()=>null),
   L("sospetto","Ti tengono d'occhio",()=>sim.Heat>.22f,()=>Told("sospetto",14),()=>"L'occhio in alto a sinistra è il sospetto. Sale se ti scoprono e con la folla nei retri, scende dormendo o con un caffè. Sopra la metà può bussare la polizia",()=>null),
   L("debito","Il debito dello zio",()=>sim.Debt>0&&sim.Paid==0&&sim.Done("hand")>1&&!sim.DebtDue,()=>Told("debito",13),()=>"Il Barone vuole "+Ui.Money(sim.Rate1)+" il giorno "+sim.DueDay+". Quel giorno Tano ti aspetta fuori dalla grotta. Se non ce la fai non perdi, ma la rata cresce",()=>null),
   L("guida","Un dubbio?",()=>sim.Done("won")>1,()=>Told("guida",10),()=>"Premi Esc e apri Come si gioca: c'è una pagina per ogni cosa della città",()=>null),
   L("quartieri","La città",()=>sim.Has("palace")&&sim.Turf.Count==0,()=>sim.Turf.Count>0,()=>"Ora puoi prendere i quartieri: telefono, Locali, Quartieri. Rendono ogni ora, ma alzano il sospetto",()=>null)};
 }
 /// <summary>Una cosa solo da sapere: dopo averla letta per un po' si considera detta.</summary>
 bool Told(string id,float seconds)=>lesson!=null&&lesson.Id==id&&lessonAge>seconds;
 string Book=>"lezioni_"+(world?.Id??"prova");
 void Lessons(float dt){
  if(SkipLobby||Capture.Enabled)return;if(lessons==null)Teach();if(learnedIn!=Book){learnedIn=Book;learned.Clear();foreach(var s in PlayerPrefs.GetString(Book,"").Split(','))if(s!="")learned.Add(s);lesson=null;}
  if(!player.seated&&!player.busy&&!player.paused&&game==null||lessonAge<1)lessonAge+=dt;praise+=dt;lessonAt=null;if(!Tutorial||introAge>=0||arrival>=0){lesson=null;return;}
  if((lessonIn-=dt)<0){lessonIn=.3f;
   // chi ha già fatto una cosa per conto suo non deve sentirsela spiegare
   foreach(var l in lessons)if(!learned.Contains(l.Id)&&l.Done()&&(l==lesson||l.Id!="commesso"&&l.Id!="arretrati"&&l.Id!="retro"&&l.Id!="cassa"&&l.Id!="lattine"&&l.Id!="mossa"&&l.Id!="serata"&&l.Id!="festa")){learned.Add(l.Id);PlayerPrefs.SetString(Book,string.Join(",",learned));if(l==lesson){praised=l.Title;praise=0;Sound.Play("missione",.45f);lesson=null;}}
   var next=lessons.Find(l=>!learned.Contains(l.Id)&&l.When());if(next!=lesson&&(lesson==null||!lesson.When())){lesson=next;lessonAge=0;}}
  if(lesson!=null&&!Raiding&&sim.Raid==null&&nap<0)lessonAt=lesson.At();
 }
 void LessonHud(){
  if(praise<1.6f&&lesson==null){float a=Mathf.Clamp01((1.6f-praise)*3);Ui.Text(32,122,"Fatto: "+praised,17,Ui.A(Ui.Mint,a),true);return;}
  if(lesson==null||nap>=0||Raiding)return;string s=lesson.Text();if(s=="")return;float k=1-Mathf.Pow(1-Mathf.Clamp01(lessonAge*4),3);const float w=330;float h=Ui.Block(-9999,-9999,s,16,Color.clear,w-40)+54,x=24-30*(1-k),y=122;
  Ui.Panel(x,y,w,h,Ui.A(new Color(.115f,.075f,.088f),.9f*k),14);Ui.Panel(x,y+14,3,h-28,Ui.A(Ui.Mint,k),1.5f);Ui.Text(x+20,y+8,lesson.Title,18,Ui.A(Ui.Mint,k),true);Ui.Block(x+20,y+34,s,16,Ui.A(Ui.Ivory,k),w-40);
 }
}
}
