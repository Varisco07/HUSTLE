using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
namespace Hustle {
/// <summary>Qualcuno che vi ha lasciato il numero: dove si fa trovare e come scrive.</summary>
public sealed class Regular {public string Id,Name,Place;public int Seed,Sex;public string Cups,Table,Loan,Happy,Angry,Sorry;}
/// <summary>
/// Un invito in chat. Kind: bicchieri (andate da loro), tavolo (vengono da voi), prestito.
/// State: 0 aspetta risposta, 1 accettato, 2 in corso, 3 soldi prestati, 4 non vuole restituirli.
/// </summary>
public sealed class Invite {public int Id,N,Pay,State,Left,Won;public string Who,Kind;public float From,To,Sent;public bool Haggled;}
/// <summary>Un messaggio: conversazione, chi scrive (vuoto se siete voi), testo e minuto.</summary>
public sealed class Chat {public string Room,From,Text;public float At;}
public static class People {
 /// <summary>Punti d'incontro in città.</summary>
 public static readonly Dictionary<string,(float x,float z,string name)> Spots=new Dictionary<string,(float,float,string)>{{"osteria",(-6,0,"davanti all'osteria")},{"market",(-31,14,"al minimarket")},{"cafe",(-11,14,"al Caffè Luna")},{"fashion",(31,14,"da Eleganza")},{"laundry",(-30,30,"davanti alla lavanderia")},{"gym",(18,30,"fuori dalla palestra")},{"cars",(17,59,"da Auto Sprint")},{"palace",(0,77,"sotto il Palace")},{"barber",(164,15,"dal barbiere, a Riva")},{"garage",(170,-25,"al porto, vicino all'officina")},{"club",(170,32,"fuori dal Luna Rossa")},{"pizzeria",(242,31,"in pizzeria, a Riva")},{"farmacia",(6,-8,"in farmacia, nel vicolo")}};
 static Regular R(string id,string name,int sex,int seed,string place,string happy,string angry,string cups,string table,string loan,string sorry)=>new Regular{Id=id,Name=name,Sex=sex,Seed=seed,Place=place,Happy=happy,Angry=angry,Cups=cups,Table=table,Loan=loan,Sorry=sorry};
 /// <summary>In ordine di comparsa: i primi stanno vicino alla grotta, gli ultimi a Riva d'Oro.</summary>
 public static readonly Regular[] All={
  R("piero","Piero",0,11,"osteria","Mio cognato non mi parla più. Serata perfetta.","Abbiamo aspettato un'ora. Al freddo. Coi suoceri.","Ciao, sono Piero dell'osteria. Siamo rimasti in pochi dopo cena e mio cognato fa lo sbruffone. Porta i bicchieri.","Stasera porto i suoceri a giocare. Tienici un tavolo, e fai perdere lui.","Ho finito i soldi della spesa. Mia moglie torna tra un'ora.","Mia moglie ha trovato i soldi. Anche i tuoi. Dammi qualche giorno."),
  R("wanda","Wanda",1,23,"laundry","Le ragazze del burraco vogliono la rivincita. Sono del '48, hanno pazienza.","Alla mia età non si fa aspettare una signora.","Tesoro, sono Wanda, quella del burraco. Oggi le ragazze si annoiano. Vieni coi bicchieri, ma con garbo.","Vorremmo un tavolo tranquillo. Beviamo tisane e puntiamo forte.","Mi mancano due spiccioli per la quota del torneo. Ines non deve saperlo.","Tesoro, li ho persi contro Ines. Capisci la gravità."),
  R("don","Don Fausto",0,37,"cafe","Il tetto della parrocchia ringrazia. Io mi confesso domani.","Figliolo, ho pregato per te. Ma ho anche preso nota.","Sono Don Fausto. Il coro ha finito le prove e ha voglia di svago. Un quarto d'ora di bicchieri, a fin di bene.","Il comitato del tetto vorrebbe un tavolo. Diremo che era una riunione.","Servirebbe un prestito per il tetto. Il Signore restituisce, io pure.","Il tetto è costato di più. Il Signore restituisce, io ci sto lavorando."),
  R("kevin","Kevin",0,41,"gym","bro. BRO. rifacciamolo","bro non si fa così","bro sono kevin della palestra. siamo carichi e abbiamo i soldi della paghetta. vieni coi bicchieri","bro portiamo la squadra a giocare. tienici il tavolo. tipo quello grosso","bro mi presti qualcosa? tipo fino a domani. giuro sui bicipiti","bro è un periodo"),
  R("ines","Ines",1,53,"market","Wanda ha pianto. È stato bellissimo.","Racconterò tutto a Wanda. No, a Wanda no.","So che hai giocato con le ragazze di Wanda. Vieni dalle mie: siamo più brave e paghiamo meglio.","Un tavolo per me e le mie. Lontano da quello di Wanda.","Mi serve una cifra per battere Wanda. È un investimento.","L'investimento è andato male. Wanda bara."),
  R("tito","Tito il ragioniere",0,67,"cars","Morale dell'ufficio: alto. Bilancio dell'ufficio: non chieda.","Ho segnato il ritardo a registro.","Buongiorno, ragionier Tito. Pausa caffè dell'ufficio, clima teso. I suoi bicchieri gioverebbero.","Cena aziendale. Il direttore vuole provare il brivido. Riservi un tavolo.","Una piccola anticipazione di cassa, a titolo personale. Glielo metto per iscritto.","Risulta un disavanzo. La pratica è in lavorazione."),
  R("marisa","Marisa",1,71,"fashion","Ho deciso io chi porta fuori il cane per due anni. Grazie!","Il cane l'ho portato fuori io. Di nuovo.","Ciao! Addio al nubilato di mia cugina, siamo in giro e su di giri. Ci raggiungi coi bicchieri?","Porto le amiche a giocare. Una ha appena divorziato, e ha vinto lei.","Mi presti qualcosa? C'è un cappotto che mi guarda.","Il cappotto mi sta benissimo. I soldi un po' meno."),
  R("lupo","Il Lupo",0,83,"farmacia","Non ci siamo mai visti. Ottimo lavoro.","Il Lupo non aspetta.","Mi chiamano il Lupo. Io e i miei cerchiamo un gioco serio. Porta i bicchieri. Vieni solo. O in compagnia, decidi tu.","Il Lupo vuole un tavolo. Il Lupo gioca in silenzio.","Il Lupo ha bisogno di liquidità. Il Lupo non lo chiede due volte.","Il Lupo è in letargo."),
  R("olga","Olga",1,97,"barber","I clienti non parlano d'altro. Hanno perfino smesso di lamentarsi del taglio.","Mi hai fatto fare una figura da phon.","Ciao, sono Olga, dal barbiere di Riva. Sala d'attesa piena e nessuno che ride. Vieni a farli giocare.","Chiudo prima e porto i clienti da te. Un tavolo, bella gente.","Mi si è rotto il casco asciugacapelli. Mi anticipi qualcosa?","Il casco nuovo è già rotto. Pazienza?"),
  R("ugo","Ugo del porto",0,103,"garage","I marinai sono ripartiti leggeri. Di portafoglio.","Qui si aspetta la marea, non te.","Ugo, porto di Riva. È attraccata una nave intera, con la paga in tasca. Vieni coi bicchieri prima che trovino il bar.","I marinai vogliono un tavolo vero. Non bevono, il che è peggio.","Mi servono soldi per la barca. Galleggia, ma con poca convinzione.","La barca non galleggia più. Capisci che ho altri pensieri."),
  R("bianca","Bianca",1,113,"club","Quel tizio con troppi anelli adesso ne ha tre di meno. Ti devo un ballo.","Le luci si sono accese e tu non c'eri.","Bianca, Luna Rossa. Fuori c'è la fila e la fila si annoia. Portami quei bicchieri.","Un tizio con troppi anelli vuole giocare. Gli ho detto che conosco il posto giusto.","Un prestito piccolo. Vestito nuovo, serata importante.","La serata era meno importante del vestito."),
  R("alfio","Alfio",0,127,"pizzeria","Hanno ordinato quaranta margherite per festeggiare. Torna quando vuoi!","La pizza si è raffreddata, e pure io.","Sono Alfio, della pizzeria. Tavolata da venti, il forno è lento. Intrattienili tu coi bicchieri.","Dopo la chiusura porto i camerieri a giocare. Se lo meritano. Più o meno.","È finita la mozzarella e il fornitore vuole contanti.","La mozzarella è arrivata. I contanti no.")};
 public static Regular Who(string id)=>All.FirstOrDefault(b=>b.Id==id);
}
/// <summary>La gente vi cerca: numeri, inviti, serate, prestiti. Le regole stanno tutte qui.</summary>
public sealed partial class Sim {
 public float Now=>Day*1440+Minute;
 public readonly List<Invite> Invites=new List<Invite>();public readonly List<Chat> Chats=new List<Chat>();int inviteIds;float gigIn;
 public bool Knows(string id)=>Done("k_"+id)>0;public int Trust(string id)=>Math.Max(0,Math.Min(100,Done("tr_"+id)));
 void Trusted(string id,int d)=>Stat["tr_"+id]=Math.Max(1,Math.Min(100,Trust(id)+d));
 static string Clean(string s)=>s.Replace(";",",").Replace("|","/").Replace("~","-").Replace("=",":");
 public void Write(string room,string from,string text){Chats.Add(new Chat{Room=room,From=from,Text=Clean(text),At=Now});if(Chats.Count>70)Chats.RemoveAt(0);}
 public static string Hourly(float at)=>((int)(at%1440)/60).ToString("00")+":"+((int)(at%60)/10)+"0";
 public bool HasAnyPhone=>HasPhone||Purses.Values.Any(p=>p.Own.Contains("phone"));
 /// <summary>Un numero nuovo in rubrica: lo lascia chi si è divertito.</summary>
 bool Meet(string via){var next=People.All.FirstOrDefault(b=>!Knows(b.Id));if(next==null)return false;Mark("k_"+next.Id);Trusted(next.Id,20);Mark("contact");Write(next.Id,next.Name,via);Say(next.Name+" ti ha lasciato il numero");return true;}
 void Chatty(bool caught){if(!HasAnyPhone||caught||Done("won")<4)return;int have=People.All.Count(b=>Knows(b.Id));if(have==0||random.Next(100)<Math.Max(5,26-have*3))Meet("Ciao, abbiamo giocato prima. Bella mano. Magari ti scrivo.");}
 /// <summary>Serata coi bicchieri in corso: qui si punta più che per strada.</summary>
 public Invite Playing(int id)=>Invites.FirstOrDefault(i=>i.Id==id&&i.Kind=="bicchieri"&&i.State==2);
 /// <summary>Puntata più alta a un invito: cinquanta, mai di più.</summary>
 public const int GigLimit=50;
 public bool TableReady(out Venue at){at=Mine.Where(v=>Tables(v)>0&&Reopens(v)==0&&!Closed.Contains(v.Id)).OrderByDescending(v=>v.Price).FirstOrDefault();return at!=null;}
 public Venue TableAt=>TableReady(out var v)?v:null;
 bool Request(string only=null){
  var free=People.All.Where(b=>Knows(b.Id)&&!Invites.Any(o=>o.Who==b.Id)).ToList();if(free.Count==0)return false;
  // da vicino si comincia: chi sta a Riva d'Oro scrive solo a chi ci è già stato
  if(Done("t_riva")==0){var near=free.Where(b=>People.Spots[b.Place].x<72).ToList();if(near.Count==0)return false;free=near;}
  var w=free[random.Next(free.Count)];int trust=Trust(w.Id);var kinds=new List<string>{"bicchieri","bicchieri","bicchieri"};if(TableReady(out _)){kinds.Add("tavolo");kinds.Add("tavolo");}
  if(Done("gigs")>0&&Bank>=80&&!Invites.Any(o=>o.Kind=="prestito"))kinds.Add("prestito");string kind=only??kinds[random.Next(kinds.Count)];
  float from=(float)Math.Ceiling((Now+45+random.Next(kind=="tavolo"?160:75))/30)*30;if(from%1440>21*60||from%1440<9*60)from=(float)Math.Floor(from/1440+(from%1440>21*60?1:0))*1440+10*60+random.Next(6)*30;
  var o=new Invite{Id=++inviteIds,Who=w.Id,Kind=kind,From=from,To=from+(kind=="tavolo"?180:200),Sent=Now};string when=((int)(from/1440)>Day?"domani ":"")+"dalle "+Hourly(from),say;
  // la presentazione si fa una volta sola, poi si va al sodo
  bool known=Done("ask_"+w.Id+kind)>0;Mark("ask_"+w.Id+kind);string Open1(string first,params string[] later)=>known?later[random.Next(later.Length)]:first;
  if(kind=="bicchieri"){o.N=3+random.Next(3);o.Left=o.N;o.Pay=Math.Min(GigLimit,18+Math.Min(18,Done("won")/2)+trust/5+random.Next(6));say=Open1(w.Cups,"Ci sei? Oggi si gioca.","Hanno chiesto di te. Porta i bicchieri.","Stessa compagnia, tasche nuove.","Vogliono la rivincita.")+" "+char.ToUpper(People.Spots[w.Place].name[0])+People.Spots[w.Place].name.Substring(1)+", "+when+". Siamo in "+o.N+", $"+o.Pay+" a mano.";}
  else if(kind=="tavolo"){TableReady(out var v);int top=Venues.Goods.Values.Where(g=>g.Table&&Number(v,g.Id)>0).Max(g=>g.Hour);o.N=2+random.Next(3);o.Left=3;o.Pay=(int)(top*(2.2f+trust*.02f)/10)*10;say=Open1(w.Table,"Torniamo a trovarti. Tienici un tavolo.","Serata grande, ci serve il tuo tavolo.")+" Veniamo "+when+", "+v.Name+". Abbiamo $"+o.Pay+" da giocarci.";}
  else{o.N=1;o.Pay=Math.Max(20,Math.Min(400,(int)(Bank*(.08f+random.Next(8)*.01f)/10)*10));o.To=Now+240;say=Open1(w.Loan,"Lo so, lo so. Un'altra volta.","È l'ultima, giuro.")+" Mi presti $"+o.Pay+"? Domani te ne torno $"+Back1(o.Pay)+".";}
  Invites.Add(o);Write(w.Id,w.Name,say);if(!asleep)Say(w.Name+" ti ha scritto");return true;
 }
 public static int Back1(int loan)=>loan*13/10;
 void Close(Invite o,int trust,string say){Invites.Remove(o);Trusted(o.Who,trust);var w=People.Who(o.Who);if(say!=null)Write(o.Who,w.Name,say);}
 /// <summary>Una mano a un invito coi bicchieri. Farsi scoprire chiude la serata.</summary>
 void GigHand(Invite o,int v,bool caught){
  o.Left--;o.Won+=v;if(caught){Mark("gigsbad");Close(o,-15,"Ti abbiamo visto la mano. Tutti. Anche quello che dormiva.");Say("Serata finita male");return;}
  if(o.Left>0)return;Mark("gigs");var w=People.Who(o.Who);Close(o,8,w.Happy);Say("Serata finita: "+(o.Won>=0?"+$"+o.Won:"−$"+-o.Won));if(random.Next(100)<45)Meet("Mi manda "+w.Name+". Dice che con te ci si diverte.");
 }
 /// <summary>Il gruppo si alza dal tavolo: tre mani vostre, oppure una serata col croupier.</summary>
 void TableDone(Invite o,string say){Mark("gigs");Mark("hosted");Close(o,8,say);if(random.Next(100)<35)Meet("Sono un amico di "+People.Who(o.Who).Name+". Bel posto, il tuo.");}
 /// <summary>Ogni dieci minuti di gioco: appuntamenti, serate al tavolo, prestiti.</summary>
 void Gigs(){
  foreach(var o in Invites.ToList()){var w=People.Who(o.Who);
   if(o.State==0&&(o.Kind=="prestito"?Now>o.To:Now>Math.Min(o.Sent+150,o.To))){Close(o,-1,"Va bene, ci arrangiamo.");continue;}
   if(o.Kind=="bicchieri"&&(o.State==1||o.State==2)&&Now>o.To){if(o.State==2){Mark("gigs");Close(o,2,"Si è fatta una certa. Alla prossima.");}else{Mark("late");Close(o,-10,w.Angry);Say("Appuntamento saltato con "+w.Name);}}
   if(o.Kind=="tavolo"&&o.State==1&&Now>=o.From){
    if(!TableReady(out var v)||!BackOpen(v)){Mark("late");Close(o,-12,"Era chiuso. Bella figura.");Say(w.Name+" ha trovato chiuso");continue;}
    // col croupier la serata si gioca da sola, con più rischio di una sera qualunque: possono anche vincere
    if(Hired(v,"Croupier")>0&&Now>=o.From+60){bool win=random.Next(100)<66;int sum=win?o.Pay:-Math.Min(Bank,o.Pay*6/10);if(win){Post(sum,"Serata di "+w.Name);Earned+=sum;LastIncome+=sum;}else Post(sum,"Serata di "+w.Name);TableDone(o,win?w.Happy:"Abbiamo vinto noi! Torniamo di sicuro.");Say(w.Name+" e compagnia: "+(win?"+$"+sum:"hanno vinto $"+-sum));}
    else if(Now>o.To){Mark("late");Close(o,-10,"Nessuno ci ha dato le carte. "+w.Angry);Say("Nessuno al tavolo per "+w.Name);}}
   if(o.Kind=="prestito"&&o.State==3&&Now>=o.To){if(random.Next(100)<48+Trust(o.Who)/2){int n=Back1(o.Pay);Post(n,"Prestito restituito");Mark("loanback");Close(o,6,"Ecco i tuoi $"+n+". Sono una persona seria.");Say(w.Name+" ha restituito $"+n);}else{o.State=4;Write(o.Who,w.Name,w.Sorry);Say(w.Name+" non ha restituito i soldi");}}
  }
 }
 /// <summary>Ogni ora: qualcuno scrive. Più numeri avete, più vi cercano, ma mai più di tre risposte in sospeso.</summary>
 void Market(){
  int known=People.All.Count(b=>Knows(b.Id));if(known==0||!HasAnyPhone||asleep||Minute<9*60||Minute>21*60||Invites.Count(o=>o.State==0)>2||Invites.Count>5)return;
  if(Done("gigs")==0&&Invites.Count==0){Request("bicchieri");return;}if(random.NextDouble()<Math.Min(.42,.16+.035*known))Request();
 }
 bool Reply(string[] a){
  int Num(int i)=>a.Length>i&&int.TryParse(a[i],NumberStyles.Integer,CultureInfo.InvariantCulture,out int n)?n:0;var o=Invites.FirstOrDefault(q=>q.Id==Num(1));if(o==null)return false;var w=People.Who(o.Who);
  switch(a[0]){
   case "chat":switch(a.Length>2?a[2]:""){
     case "yes":if(o.State!=0)return false;if(o.Kind=="prestito"){if(!Charge(o.Pay,"Prestito a "+w.Name))return false;o.State=3;o.To=Now+1440;Write(o.Who,"","Ecco qua. Domani.");}else{o.State=1;Write(o.Who,"",o.Kind=="tavolo"?"Vi tengo il tavolo.":"Ci sarò.");}Mark("deal1");return true;
     case "no":if(o.State!=0)return false;Write(o.Who,"","Stavolta non posso.");Close(o,0,"Peccato. Alla prossima.");return true;
     case "more":{if(o.State!=0||o.Haggled||o.Kind=="prestito")return false;o.Haggled=true;int up=o.Kind=="bicchieri"?Math.Min(GigLimit,o.Pay*13/10):o.Pay*13/10;Write(o.Who,"","Per $"+up+" si può fare.");if(random.Next(100)<40+Trust(o.Who)/2){o.Pay=up;Write(o.Who,w.Name,"E va bene, $"+up+".");}else if(random.Next(3)>0)Write(o.Who,w.Name,"No, restiamo a $"+o.Pay+".");else Close(o,-3,"Allora lascia perdere.");return true;}
     case "forgive":if(o.State!=4)return false;Write(o.Who,"","Lascia stare. Siamo a posto così.");Mark("cuore",2);Close(o,30,"Non me lo dimentico. Davvero.");return true;}return false;
   case "gig":if(o.Kind!="bicchieri"||o.State!=1||Now<o.From||Now>o.To)return false;o.State=2;return true;
   case "collect":{if(o.State!=4)return false;int n=o.Pay*12/10;Post(n,"Prestito riscosso");Mark("collected");Mark("paura");Close(o,-12,"Ho pagato. Contento?");Tip(w.Name+" ha pagato $"+n);return true;}
  }
  return false;
 }
 // ---------------------------------------------------------------- la prima ora: ogni cinque minuti veri qualcosa di nuovo
 float freshAt;static readonly string[] fresh={"numero","folla","invito","imprevisto","mossa","invito","ricchi","prestito","mossa","invito"};
 /// <summary>Nei primi giorni, se da cinque ore di gioco non succede niente, succede qualcosa.</summary>
 void Novelty(){
  if(asleep||Day>4||Minute<8*60||Minute>22*60||Trouble!=""||Raid!=null)return;if(freshAt<=0||freshAt>Now)freshAt=Now;if(Now-freshAt<290)return;freshAt=Now;
  for(int guard=0;guard<fresh.Length;guard++){string k=fresh[Done("fresh")%fresh.Length];Mark("fresh");bool ok=false;
   switch(k){
    case "numero":ok=HasAnyPhone&&Meet("Ti ho visto giocare da lontano. Sembrava facile. Non lo era.");break;case "invito":ok=HasAnyPhone&&Request("bicchieri");break;case "prestito":ok=HasAnyPhone&&Bank>=80&&!Invites.Any(o=>o.Kind=="prestito")&&Request("prestito");break;
    case "folla":crowdy=Now+240;Say("È arrivato un pullman di turisti: per qualche ora più gente intorno ai bicchieri");ok=true;break;case "ricchi":richy=Now+240;Say("Matrimonio a Riva d'Oro: in giro ci sono invitati col portafoglio gonfio");ok=true;break;
    case "imprevisto":{var able=Fate.Dilemmas.Where(d=>d.When(this)&&Done("d_"+d.Id)==0).ToList();if(able.Count>0){Trouble=able[random.Next(able.Count)].Id;calm=9;ok=true;}break;}case "mossa":ok=Scheme();break;}
   if(ok)return;}
 }
 float crowdy,richy;public bool Crowdy=>Now<crowdy;public bool Richy=>Now<richy;
 // ---------------------------------------------------------------- salvataggio
 string SaveGigs(){
  var c=CultureInfo.InvariantCulture;return ";fresh="+F(freshAt)+";crowdy="+F(crowdy)+";richy="+F(richy)+";inv="+inviteIds+";plot="+Plot+","+PlotAt+","+F(PlotEnd)
   +";invites="+string.Join("|",Invites.Select(o=>string.Join(",",o.Id,o.Who,o.Kind,o.N,o.Pay,o.State,o.Left,o.Won,F(o.From),F(o.To),F(o.Sent),o.Haggled?1:0)))+";chats="+string.Join("|",Chats.Select(m=>m.Room+"~"+m.From+"~"+(int)m.At+"~"+m.Text));
 }
 /// <summary>Legge senza toccare nulla: se qualcosa non torna lancia, e il caricamento si ferma intero.</summary>
 Action LoadGigs(Func<string,string[]> list){
  var c=CultureInfo.InvariantCulture;float R(string k)=>list(k).Length>0?float.Parse(list(k)[0],c):0;
  var all=list("invites").Select(s=>s.Split(',')).Select(s=>new Invite{Id=int.Parse(s[0],c),Who=s[1],Kind=s[2],N=int.Parse(s[3],c),Pay=int.Parse(s[4],c),State=int.Parse(s[5],c),Left=int.Parse(s[6],c),Won=int.Parse(s[7],c),From=float.Parse(s[8],c),To=float.Parse(s[9],c),Sent=float.Parse(s[10],c),Haggled=s[11]=="1"}).ToList();
  // le stanze del vecchio laboratorio non esistono più: restano solo persone in rubrica e il Barone
  var chats=list("chats").Select(s=>s.Split('~')).Select(s=>new Chat{Room=s[0],From=s[1],At=int.Parse(s[2],c),Text=s[3]}).Where(m=>m.Room==BaronRoom||m.Room==Floor1||People.Who(m.Room)!=null).ToList();
  if(all.Any(o=>People.Who(o.Who)==null||o.Pay<0||o.State<0||o.State>4))throw new FormatException();float a1=R("fresh"),a2=R("crowdy"),a3=R("richy");int ids=(int)R("inv");
  string plot="",at="";float end=0;if(list("plot").Length>0){var p=list("plot")[0].Split(',');plot=p[0];at=p[1];end=float.Parse(p[2],c);if(plot!=""&&!Schemes.ContainsKey(plot)||at!=""&&Venues.Find(at)==null)throw new FormatException();}
  return()=>{Invites.Clear();Invites.AddRange(all);Chats.Clear();Chats.AddRange(chats);freshAt=a1;crowdy=a2;richy=a3;inviteIds=ids;Plot=plot;PlotAt=at;PlotEnd=end;};
 }
}
}
