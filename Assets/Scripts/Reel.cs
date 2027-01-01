using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>La regia: titoli di testa, fermo immagine sui personaggi, cartelli del giorno, il debito col Barone e Tano che lo riscuote.</summary>
public partial class Town {
 readonly Queue<Frame> reel=new Queue<Frame>();float reelAge;bool slowed;int daySeen=-1;
 static readonly Dictionary<string,(string id,string line)> cast1=new Dictionary<string,(string,string)>{{Tale.Rosa,("rosa","Ha cresciuto mezzo Borgo. L'altra metà la teme.")},{Tale.Gino,("gino","Mani veloci, gambe di più.")},{Tale.Bruni,("bruni","Sei caffè al giorno. Zero sorrisi.")},{Tale.Nives,("nives","La miglior croupier del Royal. Ex.")},{Tale.Baron,("barone","Possiede la città. Quasi tutta.")},{Tale.Tano,("tano","Non è cattivo. È puntuale.")},{Tale.Uncle,("ottavio","Sparito a novecento metri da casa.")}};
 /// <summary>Volti e biglietti fermano la scena; il resto passa dalla striscia degli avvisi.</summary>
 void Card(Frame f){if(SkipLobby||Capture.Enabled)return;
  switch(f.kind){case 1:News(sim.DebtDue?"Oggi scade la rata":"Buongiorno",f.big,f.small,sim.DebtDue?Ui.Amber:Ui.Gold);return;case 2:News(f.stars==0?"Andata male":f.stars==3?"Tre stelle su tre":f.stars+(f.stars==1?" stella su tre":" stelle su tre"),f.big,f.small,f.stars==0?Ui.Loss:Ui.Mint);return;case 4:News("Scoperta "+f.stars+" di "+Tale.Finds.Count,f.big,f.small,Ui.Amber,"m_lampada",5);return;case 5:News(f.who,f.big,f.small,Ui.Gold);return;}
  reel.Enqueue(f);if(reel.Count==1)reelAge=0;}
 /// <summary>Il primo incontro con ognuno è un fermo immagine: nome, faccia e una riga.</summary>
 readonly HashSet<string> seenNow=new HashSet<string>();
 void Meet(string who){if(SkipLobby||Capture.Enabled||!cast1.TryGetValue(who,out var c)||sim.Done("met_"+c.id)>0||!seenNow.Add(c.id))return;Send("meet "+c.id);Card(new Frame{kind=0,who=who,big=who,small=c.line});Sound.Play("missione",.7f);}
 /// <summary>Mentre c'è la tavola del capitolo il gioco tiene fermo chi la guarda; E la chiude.</summary>
 bool plate1;
 void Plates(Controls input){
  bool on=reel.Count>0&&reel.Peek().kind==6;if(on!=plate1){plate1=on;player.busy=on;if(on)Sound.Play("missione",.9f);}
  if(on&&reelAge>1.6f&&(input.use||input.jump||input.escape)){float end=Cards.Length(reel.Peek())-.75f;if(reelAge<end)reelAge=end;}
 }
 void Reel(){
  bool freeze=reel.Count>0&&reel.Peek().kind==0&&reelAge<2.7f&&!coop.Online&&!player.paused;
  if(freeze){Time.timeScale=.04f;slowed=true;}else if(slowed&&!player.paused){Time.timeScale=1;slowed=false;}
  if(reel.Count>0&&!player.paused&&(reelAge+=Time.unscaledDeltaTime)>Cards.Length(reel.Peek())){reel.Dequeue();reelAge=0;}
  if(introAge>=0||nap>=0)return;
  if(daySeen!=sim.Day){bool first=daySeen<0;daySeen=sim.Day;if(!first)Card(new Frame{kind=1,big="Giorno "+sim.Day,small=(sim.Tallied>0?"Ieri i locali hanno reso "+Ui.Money(sim.Tallied):"")+(sim.Debt==0||!sim.DebtDue?"":(sim.Tallied>0?"  ·  ":"")+Ui.Money(sim.Rate1)+" al Barone, Tano aspetta fuori dalla grotta"+(sim.Missed>0?", ritardo compreso":""))});}
 }
 // ---------------------------------------------------------------- titoli di testa
 float introAge=-1;
 void Curtains(){
  daySeen=sim.Day;if(SkipLobby||Capture.Enabled)return;
  if(sim.Debt==0&&sim.Done("free")==0&&!coop.Guest)Send("debt open");
  if(sim.Earned==0&&sim.Done("hand")==0&&!coop.Guest){introAge=0;player.busy=true;}
 }
 bool Intro(Controls input){
  if(introAge<0)return false;introAge+=Time.unscaledDeltaTime;if(input.use||input.jump||input.escape||introAge>Cards.Opening.Length*Cards.Panel){introAge=-1;player.busy=false;return false;}return true;
 }
 // ---------------------------------------------------------------- Tano e la rata
 Puppet tano;public static readonly Vector3 TanoSpot=new Vector3(4.2f,0,-35.4f);Vector3 TanoAt=>new Vector3(TanoSpot.x,City.Ground(TanoSpot.x,TanoSpot.z),TanoSpot.z);
 /// <summary>Il giorno della scadenza Tano aspetta fuori dalla grotta.</summary>
 void Collector(){
  bool here=sim.DebtDue&&(TanoAt-player.transform.position).sqrMagnitude<70*70;if(here&&!tano){tano=new GameObject(Tale.Tano).AddComponent<Puppet>();tano.transform.position=TanoAt;tano.Build(Look.Role("Tano",new System.Random(77)));tano.pose=Motion.Pose.Cross;}else if(!here&&tano){Destroy(tano.gameObject);tano=null;}
  if(tano){var d=player.transform.position-tano.transform.position;d.y=0;if(d.sqrMagnitude<60)tano.transform.rotation=Quaternion.Slerp(tano.transform.rotation,Quaternion.LookRotation(d),Time.deltaTime*4);}
 }
 void Dun(Vector3 p){
  if(!tano||(tano.transform.position-p).sqrMagnitude>7)return;Meet(Tale.Tano);
  hotText="Paga la rata del Barone  ·  "+Ui.Money(sim.Rate1);hot=()=>{int n=sim.Rate1;if(sim.Cash<n&&sim.Bank<n){crowd.Say(tano.transform,"Mancano "+Ui.Money(n-Mathf.Max(sim.Cash,sim.Bank))+". Passo domani, ma costa un quarto in più.");return;}
   if(Send("debt pay")){Sound.Play("cassa",.8f);if(sim.Debt==0&&!coop.Guest)Card(new Frame{kind=2,big="Debito saldato",small="Il Barone non ha più niente da chiedervi",stars=3});else Tell("Rata pagata. Al Barone restano "+Ui.Money(sim.Debt));}};
 }
}
}
