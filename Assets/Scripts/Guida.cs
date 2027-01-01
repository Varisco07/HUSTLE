using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Come si gioca: una voce per ogni cosa della città, in parole semplici. Si apre dalla pausa, in qualunque momento.</summary>
public static class Guida {
 public sealed class Topic {public string Title,Icon,When;public string[] Lines;}
 static Topic T(string title,string icon,string when,params string[] lines)=>new Topic{Title=title,Icon=icon,When=when,Lines=lines};
 public static readonly Topic[] All={
  T("Tre bicchieri","cups","Sempre, con almeno $2 in tasca","Avvicinati a un passante e premi E: se accetta, mette dei soldi sul tavolo.","Trascina un bicchiere sopra un altro col tasto sinistro, per confonderlo.","Con Spazio lo fai scegliere. Se sbaglia vinci quello che ha messo, se indovina lo paghi tu.","Chi si ferma a guardare può puntare anche lui."),
  T("Il trucco","magnet","Mentre giochi ai tre bicchieri","Premi Q per prepararti, poi F quando la barra è verde: la pallina cambia bicchiere.","Se la barra non è verde, il cliente sta guardando: aspetta.","Se ti scopre, paghi tutti e il sospetto sale. Qualcuno può anche alzare le mani.","Chi ti fissa senza battere ciglio può essere un agente in borghese."),
  T("Il sospetto","face_mood2","Sempre: è l'occhio in alto a sinistra","Sale se ti scoprono, se rubi e quando nei retri dei tuoi locali c'è folla.","Scende da solo col tempo, dormendo, con caffè o camomilla e coi fiori per l'ispettrice.","Sopra la metà la polizia può bussare a un tuo locale."),
  T("La polizia","face_bruni","Quando il sospetto è alto","Ti danno poco tempo e tre scelte, coi tasti 1, 2 e 3.","1, paghi: il locale resta aperto.   2, chiudi: niente multa, ma il retro si ferma per qualche giorno.","3, nascondi tutto: se va bene non perdi niente, se va male multa e un giorno in più.","Un palo li sente arrivare prima."),
  T("Vita e pugni","kit","La barra in basso","Sinistro colpisce, destro para, Ctrl schiva.","Mangiare e il kit di pronto soccorso ridanno vita. Da solo risali soltanto fino a metà.","Se vai al tappeto ti svegli nella grotta con una parte dei contanti in meno. I soldi sul conto comune sono al sicuro."),
  T("La borsa","panino","Gli oggetti in basso","I tasti da 1 a 9 usano quello che hai: il cibo si mangia, lo skateboard si mette a terra.","Pomodori e torte si prendono in mano col numero e si tirano col clic. Dopo la banana resta la buccia: clic per buttarla.","Un lancio acceca gli agenti, distrae i clienti e fa arrabbiare i passanti."),
  T("I soldi","cash","Sempre","Da soli i soldi sono uno solo: il numero in alto a sinistra.","Con gli amici ognuno ha la sua tasca, e c'è un conto comune. Dalla tasca si pagano cibo, vestiti e mezzi, dal conto locali, macchine e stipendi.","Si versa e si preleva agli sportelli, segnati sulla mappa."),
  T("La rata del Barone","face_barone","Ogni due giorni, finché il debito è saldato","Lo zio ha lasciato un debito: si paga a rate.","Il giorno della scadenza Tano aspetta fuori dalla grotta: vai da lui e premi E.","Se salti una rata non perdi la partita, ma il giorno dopo costa un quarto in più."),
  T("I locali","SlotMachine","Quando hai i soldi","Si comprano al banco, dentro al negozio. Il retro è compreso ma vuoto.","Slot e tavoli si comprano dal telefono: Locali, Arredi. I clienti entrano dalla porta sul retro.","Ogni macchina tiene i suoi soldi: avvicinati e premi E per prenderli. Quando è piena si ferma.","Palme, divani e lampade fanno guadagnare di più tutto il locale."),
  T("I clienti","cups","Sempre, appena avete un locale","La gente viene dove vi si vede. Finché fate qualcosa, i locali lavorano a pieno.","Dopo quattro ore di gioco senza fare niente i clienti calano, fino a un quinto. Basta una mano, una cassa svuotata o una consegna e tornano.","Da soli, se vi allontanate dal computer, il gioco va in pausa da sé."),
  T("Il personale","crown","Dal telefono: Locali, Personale","Commesso: apre il negozio davanti.   Manager: svuota le macchine e fa rendere il doppio.","Croupier: tiene un tavolo.   Bodyguard: caccia gli ubriachi.   Palo: avvisa della polizia.","Chi cerca lavoro cambia ogni sei ore: a mezzanotte, alle 6, alle 12 e alle 18. Più locali avete, più si presenta gente in gamba.","Assumere costa subito una giornata: dal conto comune, o dalla tua tasca se il conto è vuoto. Poi le paghe partono da sole ogni giorno. Chi non viene pagato per due giorni smette di lavorare finché non saldi."),
  T("La serata piena","spritz","Ogni giorno dalle 17 alle 23, una volta al giorno","Serve un tuo locale con almeno due macchine nel retro. Si comincia dal carrello che trovi lì: premi E.","Per due minuti e mezzo porta a ognuno quello che vedi sopra la sua macchina: da bere o fiches, una cosa alla volta.","Slot inceppata: E tre volte. Ubriaco: E tre volte, o tiragli qualcosa.","Più ne servi di fila, più crescono le mance. Se ne perdi uno la serie riparte. È facoltativa."),
  T("Gli inviti","telefono","Dal telefono: Messaggi","Chi si è divertito ti scrive e ti dà appuntamento. Puoi accettare, trattare o rifiutare.","Presentati all'ora giusta nel posto segnato e gioca una mano a testa col gruppo.","Se ti fai scoprire la serata finisce lì."),
  T("I tavoli da gioco","mazzo","Al Royal e nei tuoi locali","Blackjack: arriva vicino a 21 senza superarlo e batti il banco. Le figure valgono 10, l'asso 1 o 11.","Baccarat: punta su Punto, Banco o pari. Vince chi si avvicina a 9, e conta solo l'ultima cifra della somma.","Roulette: clic su un numero, un colore o una fila. Meno numeri copri, più paga.","Se dai tu le carte il banco sei tu: incassi quello che perdono e paghi quello che vincono."),
  T("Colpi e refurtiva","crowbar","Di notte, a negozio chiuso","Serve il piede di porco, che si compra ai pegni. La finestra davanti alla porta dice cosa ti manca.","Dentro muoviti piano: Ctrl per abbassarti. Il rumore fa arrivare la polizia.","La refurtiva non è ancora denaro: portala al banco dei pegni.","Il sospetto sale parecchio."),
  T("Mezzi e furgone","Van","Da Auto Sprint","E per salire e scendere, Spazio per frenare. Se il mezzo è ammaccato, c'è chi lo ripara: cercalo sulla mappa.","Col furgone compri al magazzino all'ingrosso, a meno, e sposti le macchine fra i locali.","Carica sei casse, poi scarica al punto di carico dietro al locale."),
  T("Mappa e autobus","m_lampada","Tasto M","Clic su un punto per segnarlo: la linea azzurra ti porta lì, anche sulla mappa piccola. Un altro clic la toglie.","Il punto esclamativo è la missione principale. Una lettera è chi ti aspetta: R per Rosa, G per Gino.","L'autobus porta da Borgo Grotta a Riva d'Oro per $5. A piedi si passa dal ponte.","In giro ci sono quattordici luoghi curiosi e otto biglietti dello zio."),
  T("Giorno e notte","Bed","Un secondo vero è un minuto in città","Ogni negozio ha i suoi orari: se è chiuso lo leggi sulla porta.","Si dorme nella grotta dalle 17 in poi e ci si sveglia alle 7. Con gli amici il giorno passa quando siete tutti a letto.","Al mattino vedi i premi di ieri e quanto manca al prossimo locale."),
  T("La festa","m_luna","Dal giorno 3, ogni quattro giorni, dalle 18","Alla Rotonda di Riva d'Oro: banda, tombola e fuochi alle 23.","Ballare fa scendere il sospetto.","Alla tombola compri una cartella: i numeri si segnano da soli, tu premi E quando hai fatto il premio."),
  T("Con gli amici","m_socio","Da una partita in squadra","Nel menu di pausa c'è il codice da dare a chi vuole entrare. Con Steam aperto si invita anche dal telefono, in Banda.","Tieni premuto B per parlare: ti sente chi è vicino. Se urli mentre un amico gioca, arriva gente.","Accanto a un amico che gioca premi E per distrarre il suo cliente.")};
 static int open;
 public static void Show(string title){int i=System.Array.FindIndex(All,t=>t.Title==title);if(i>=0)open=i;}
 public static void Draw(float x,float y,float w,float h){
  const float side=232;float row=Mathf.Min(31,h/All.Length);for(int i=0;i<All.Length;i++){float q=y+i*row;bool on=i==open,over=Ui.Hover(x-10,q,side,row-1);if(on||over)Ui.Panel(x-10,q,side,row-1,on?Ui.Gold:new Color(1,.95f,.86f,.1f),9);Ui.Text(x+2,q+(row-29)/2,All[i].Title,16,on?Ui.Night:Ui.Ivory,true,TextAnchor.MiddleLeft,side,false);if(!on&&Ui.Tap(x-10,q,side,row-1)){open=i;Sound.Play("tasto",.3f);}}
  var t=All[open];float a=x+side+26,k=w-side-26;Ui.Panel(x+side+4,y,1.5f,h,new Color(1,.95f,.86f,.14f),0);Ui.Picture(a,y-2,92,70,t.Icon);Ui.Text(a+104,y+2,t.Title,28,Ui.Gold,true,TextAnchor.MiddleLeft,k-104);Ui.Text(a+104,y+38,t.When,15,Ui.Mint,true,TextAnchor.MiddleLeft,k-104);
  float r=y+90;foreach(var s in t.Lines){Ui.Diamond(a+6,r+13,4,Ui.Orange);r+=Ui.Block(a+24,r,s,18,Ui.Ivory,k-24)+16;}
 }
}
public partial class Town {
 // ---------------------------------------------------------------- la prima serata piena
 /// <summary>Prima di cominciare: cosa succede, quando si può fare, cosa vogliono i clienti. Poi una prova col tempo fermo.</summary>
 void PienonePage(){
  Window("Serata piena","Ogni giorno dalle 17 alle 23, una volta al giorno",860,506);float x=px+36,w=pw-72;string id=hallNow?.Id;
  Ui.Block(x,py,"Per due minuti e mezzo il locale si riempie. Sopra le macchine vedi cosa vuole ognuno: portaglielo prima che si stanchi.",18,Ui.Ivory,w);py+=64;
  var rows=new[]{("spritz","Ha sete","Prendi da bere dal carrello"),("cash","È senza fiches","Prendile dal carrello"),("m_chiave","Slot inceppata","Tre colpi col tasto E"),("","C'è un ubriaco","Tre spinte col tasto E")};float cw=(w-36)/4;
  for(int i=0;i<4;i++){float q=x+i*(cw+12);Ui.Panel(q,py,cw,156,Fill,14);Ui.Panel(q+cw/2-31,py+14,62,62,Ui.Night,31);Ui.Ring(q+cw/2,py+45,28,.8f-i*.15f,AskTone(.8f-i*.15f),40,4);if(rows[i].Item1=="")Ui.Text(q,py+24,"!",30,Ui.Loss,true,TextAnchor.MiddleCenter,cw,false);else Ui.Picture(q+cw/2-20,py+25,40,40,rows[i].Item1);Ui.Text(q,py+84,rows[i].Item2,18,Ui.Gold,true,TextAnchor.MiddleCenter,cw);Ui.Text(q,py+114,rows[i].Item3,13,Ui.Soft,true,TextAnchor.MiddleCenter,cw);}
  py+=174;Ui.Diamond(x+6,py+13,4,Ui.Orange);Ui.Text(x+22,py,"Porti una cosa alla volta. Se ne servi tanti di fila le mance crescono, se ne perdi uno la serie riparte.",16,Ui.Ivory,true,TextAnchor.MiddleLeft,w);py+=30;Ui.Diamond(x+6,py+13,4,Ui.Orange);Ui.Text(x+22,py,"È facoltativa: se non ti va, il locale lavora come sempre.",16,Ui.Ivory,true,TextAnchor.MiddleLeft,w);py+=44;
  void Go(string how){if(id==null){Close();return;}if(Send("rush go "+id+how)){rushHere=true;Sound.Play("missione",.8f);}Close();}
  if(Ui.Primary(x,py,w*.56f,56,"Provo con calma",true,22))Go(" prova");if(Ui.Button(x+w*.56f+14,py,w*.44f-14,56,"So già come si fa",true,null,18))Go("");
 }
 /// <summary>Cosa fare adesso nella prova guidata, e dove.</summary>
 string DrillText(){
  var r=sim.Party;if(r==null||r.Drill<0)return "";switch(r.Drill){case 0:return tray==Need.Drink?"Bene. Ora portalo a chi ha il bicchiere sopra la macchina, e premi E":"Uno ha sete. Vai al carrello, guarda i bicchieri e premi E";
   case 1:return tray==Need.Chips?"Portale a chi ha i soldi sopra la macchina, e premi E":"Un altro ha finito le fiches. Sul carrello guarda le fiches e premi E";case 2:return "Una slot si è inceppata. Avvicinati e premi E tre volte";default:return "È entrato un ubriaco. Spingilo verso la porta: E tre volte";}
 }
 Vector3? DrillAt(){var r=sim.Party;if(r==null||r.Drill<0||hallNow==null||hallNow.Id!=r.Venue)return null;var a=r.Asks.FirstOrDefault();if(a==null)return null;if(a.Kind<2&&tray!=a.Kind)return trolley?Up(trolley.position,1.5f):(Vector3?)null;return AskAt(hallNow,a) is Vector3 q?Up(q,a.Kind==Need.Drunk?2.2f:2.6f):(Vector3?)null;}
 // ---------------------------------------------------------------- le regole, le prime volte, accanto al tavolo
 static readonly Dictionary<string,(string title,string[] lines)> rules=new Dictionary<string,(string,string[])>{
  {"cups",("Tre bicchieri",new[]{"E: accetta quello che mette sul tavolo","Trascina un bicchiere su un altro, per confonderlo","Spazio: fallo scegliere. Se sbaglia, i soldi sono tuoi","Q, poi F sul verde: sposti la pallina di nascosto. Se ti vede, paghi tutti"})},
  {"blackjack",("Blackjack",new[]{"Arriva vicino a 21 senza superarlo, e batti il banco","Figure 10, asso 1 o 11","E chiede una carta, Spazio si ferma","F raddoppia: una carta sola, doppia posta"})},
  {"baccarat",("Baccarat",new[]{"Clic su Punto, Banco o pari: scegli chi vincerà","Vince chi si avvicina di più a 9","Conta l'ultima cifra: 7 più 8 fa 15, cioè 5"})},
  {"roulette",("Roulette",new[]{"Clic sul tappeto per puntare: numero, colore, fila","Un numero solo paga molto, rosso o nero paga quanto hai messo","E lancia la pallina. Lo zero fa vincere il banco"})},
  {"slot",("Slot",new[]{"A e D cambiano la puntata, E tira la leva","Figure uguali pagano: più sono rare, più pagano"})},
  {"deal",("Il banco sei tu",new[]{"Quello che i clienti perdono è tuo","Quello che vincono lo paghi dalla tua tasca","Segui i tasti in basso: ti dicono cosa fare a ogni giro"})}};
 string rulesFor="";float rulesAge;
 void RulesHud(){
  string now=game??(player.seated&&street.Pitched?"cups":"");if(now!=rulesFor){rulesFor=now;rulesAge=0;if(now!=""){string k="regole_"+now;int n=PlayerPrefs.GetInt(k,0);if(n>=3)rulesAge=-1;else PlayerPrefs.SetInt(k,n+1);}}
  if(now==""||rulesAge<0||!Tutorial||!rules.TryGetValue(now,out var r)||phone.Open||map)return;if(Event.current.type==EventType.Repaint)rulesAge+=Time.unscaledDeltaTime;
  float a=1-Mathf.Pow(1-Mathf.Clamp01(rulesAge*3),3);const float w=318;float h=52;foreach(var s in r.lines)h+=Ui.Block(-9999,-9999,s,15,Color.clear,w-52)+9;float x=24-30*(1-a),y=128;Ui.Panel(x,y,w,h,Ui.A(new Color(.115f,.075f,.088f),.9f*a),14);Ui.Panel(x,y+14,3,h-28,Ui.A(Ui.Gold,a),1.5f);Ui.Text(x+20,y+9,r.title,18,Ui.A(Ui.Gold,a),true);
  float q=y+42;foreach(var s in r.lines){Ui.Diamond(x+24,q+11,3.2f,Ui.A(Ui.Orange,a));q+=Ui.Block(x+36,q,s,15,Ui.A(Ui.Ivory,a),w-52)+9;}
 }
}
}
