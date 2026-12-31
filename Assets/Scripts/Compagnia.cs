using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Giocare in tanti: tasche personali, conto comune, un letto a testa, si va in galera insieme e si torna al menu senza chiudere.</summary>
public partial class Town {
 /// <summary>Chi sei tu, sempre uguale su questo computer: così ritrovi la tua tasca nella partita di un amico.</summary>
 public static string Pid{get{string s=PlayerPrefs.GetString("pid","");if(s.Length!=8){s=System.Guid.NewGuid().ToString("N").Substring(0,8);PlayerPrefs.SetString("pid",s);PlayerPrefs.Save();}return s;}}
 // ---------------------------------------------------------------- quello che gli altri devono vedere accanto a me
 /// <summary>Personaggi e mezzi che esistono per causa mia: il cliente al tavolo, chi mi insegue, chi ho davanti, l'auto parcheggiata.</summary>
 public IEnumerable<(string key,string look,Vector3 at,float yaw,Motion.Pose pose,float speed,bool law)> Cast2(){
  (string,string,Vector3,float,Motion.Pose,float,bool) Of(string k,Puppet p)=>(k,p.look.Pack(),p.transform.position,p.transform.eulerAngles.y,p.pose,p.speed,p.uniform!="");
  if(player.seated&&street.Pitched&&street.milo&&street.milo.gameObject.activeSelf)yield return ("cliente",street.Guest.Pack(),street.milo.position,street.milo.eulerAngles.y,Motion.Pose.Bar,0,false);
  for(int i=0;i<foes.Count&&i<3;i++)if(foes[i].body)yield return Of("rissa"+i,foes[i].body);for(int i=0;i<cops.Count;i++)if(cops[i])yield return Of("volante"+i,cops[i]);
  if(figure)yield return Of("incontro",figure);if(victim)yield return Of("vittima",victim);if(fare&&fare.gameObject.activeSelf)yield return Of("corsa",fare);
  if(limo!=null&&limo.boss)yield return Of("barone",limo.boss);
  if(ride!=null&&!driving)yield return ("car",ride.model+":"+Paint1,ride.root.position,ride.root.eulerAngles.y,Motion.Pose.Stand,0,false);
 }
 // ---------------------------------------------------------------- torna al menu
 bool leaving1;
 /// <summary>Si salva subito, ma la scena si ricarica al fotogramma dopo: mai mentre si sta disegnando il menu.</summary>
 public void ToMenu(bool save){if(leaving1)return;if(save)Save();leaving1=true;Time.timeScale=1;AudioListener.pause=false;}
 void GoToMenu(){leaving1=false;street.enabled=false;enabled=false;coop.Stop();Cursor.lockState=CursorLockMode.None;Cursor.visible=true;UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex);}
 /// <summary>Macchine piene in un locale.</summary>
 int FullIn(Venue v){int n=0;foreach(var (unit,_) in sim.Units(v))if(sim.Full(v,unit))n++;return n;}
 // ---------------------------------------------------------------- dove un mezzo non entra
 /// <summary>Soglie dei negozi, porte sul retro e grotta: con le ruote ci si ferma fuori.</summary>
 bool Doorstep(Vector3 p,float reach){
  if(Mathf.Abs(p.x)<5&&p.z<-39.2f+reach&&p.z>-57)return true;
  bool In(float x,float y,float z,float r,float w){if(Mathf.Abs(p.y-y)>2.4f)return false;var o=Quaternion.Inverse(Quaternion.Euler(0,r,0))*(p-new Vector3(x,p.y,z));return Mathf.Abs(o.x)<w*.5f+.9f&&o.z>-reach-.1f&&o.z<1.6f;}
  foreach(var q in city.plan.places)if(q.w>0&&In(q.x,q.y,q.z,q.r,q.w))return true;if(city.plan.rears!=null)foreach(var q in city.plan.rears)if(In(q.x,q.y,q.z,q.r,q.w))return true;return Inside(p)!=null;
 }
 /// <summary>Al chiuso o nella propria grotta: da qui la gente di strada non segue.</summary>
 bool Sheltered(Vector3 p){if(Mathf.Abs(p.x)<5.5f&&p.z<-38.8f&&p.z>-57||Inside(p)!=null)return true;foreach(var q in city.plan.places)if(q.w>0&&City.Indoors(q,p))return true;return false;}
 // ---------------------------------------------------------------- colpi in compagnia
 int bustSeen=-1;string lastBreach="";float shutIn;
 /// <summary>Chi entra partecipa al colpo; se beccano uno, beccano tutti; e nessuno resta chiuso in un negozio.</summary>
 void Together(float dt){
  if(bustSeen<0)bustSeen=sim.Done("busted");var me=player.transform.position;
  if(sim.Breach!=""){lastBreach=sim.Breach;var p=Spot(lastBreach);if(!crook&&p!=null&&floored<0&&nap<0&&City.Indoors(p,me))BeginHeist(lastBreach,!sim.Alarm);}
  int n=sim.Done("busted");if(n>bustSeen){bustSeen=n;var p=lastBreach==""?null:Spot(lastBreach);if(p!=null&&floored<0&&nap<0&&(crook||(me-new Vector3(p.x,me.y,p.z)).sqrMagnitude<30*30))Seized();}
  if(floored>=0||nap>=0||player.paused||sim.Breach!=""){shutIn=0;return;}
  Layout.Place shut=null;foreach(var p in city.plan.places)if(p.w>0&&p.id!="cave"&&!sim.ShopOpen(p.id)&&City.Indoors(p,me)){shut=p;break;}
  if(shut==null||Venues.Find(shut.id) is var v&&v!=null&&sim.Has(v.Id)){shutIn=0;return;}if((shutIn+=dt)<4)return;shutIn=0;Stand();if(panel!=null)Close();
  var door=new Vector3(shut.x,shut.y+.25f,shut.z)+Quaternion.Euler(0,shut.r,0)*Vector3.back*1.5f;player.Teleport(door,shut.r+180);Tell("Si chiude: il commesso ti accompagna fuori");
 }
 void Seized(){int cash=sim.Cash;Floored("Beccati",coop.Online?"Vi hanno presi tutti. Refurtiva sequestrata e multa":"Refurtiva sequestrata e multa");arrested=true;lostCash=Mathf.Min(cash,30+(int)(cash*.12f));Clear();}
 // ---------------------------------------------------------------- letti: uno a testa
 static int BedOf(Layout.Act a){int i=a.place.IndexOf(':');return i<0?0:int.Parse(a.place.Substring(i+1));}
 /// <summary>Letto che non c'è: compare solo quando in partita c'è qualcuno a cui serve.</summary>
 bool Lone(Layout.Act a)=>BedOf(a)>=sim.Crowded;
 int bunk;string BedKind=>(sim.Has("bed1")?"bed1":"bed0")+(bunk>0?":"+bunk:"");
 bool waiting;int sleptSeen;
 /// <summary>In attesa degli altri si resta stesi a occhi aperti; al mattino ci si sveglia insieme.</summary>
 void Doze(Controls input){
  if(!waiting)return;nap=Mathf.Min(nap,2.05f);if(sim.Done("slept")>sleptSeen){waiting=false;nap=3.42f;Rested();return;}
  if(input.use||input.escape){waiting=false;Send("rise");nap=-1;player.busy=player.gazing=false;player.eye.transform.localPosition=Vector3.up*1.65f;player.eye.transform.localRotation=Quaternion.identity;Tell("Ti alzi. Gli altri possono aspettare");}
 }
 void Rested(){health=Vigor.Max;healthAge=0;PlayerPrefs.SetFloat("vita",health);foreach(var c in city.cans)c.gameObject.SetActive(true);Save();}
 void BedHud(){
  int all=sim.Crowded,down=sim.Abed.Count;if(all<2||down==0&&!sim.Late)return;
  Ui.Text(Ui.W-558,146,down>0?down+" su "+all+" a dormire":"È mezzanotte: per passare al giorno "+(sim.Day+1)+" andate tutti a letto",16,Ui.Gold,true,TextAnchor.MiddleRight,528);
 }
 // ---------------------------------------------------------------- missioni sulla mappa e in legenda
 readonly List<Chart.Quest> quests=new List<Chart.Quest>();Vector3? bedHint;
 Layout.Act ActNear(string kind){Layout.Act best=null;float d=1e9f;foreach(var a in city.plan.acts)if(a.kind==kind){float q=(a.Pos-Here).sqrMagnitude;if(q<d){d=q;best=a;}}return best;}
 Vector3? Where(string place){if(string.IsNullOrEmpty(place))return null;if(place=="@duello"){var q=Spot("royal");return new Vector3(q.x,0,q.z);}if(place[0]=='@')return ActNear(place.Substring(1))?.Pos;var p=Spot(place);return p==null?(Vector3?)null:new Vector3(p.x,0,p.z);}
 static string Step1(Mission m,Sim s)=>m.Need>1?m.Progress(s)+"/"+m.Need:"";
 void Sides1(){
  quests.Clear();bedHint=null;var m=sim.Current;if(m!=null)quests.Add(new Chart.Quest{color=Ui.Gold,title=m.Title,text=m.Task+".",state=Step1(m,sim),prize=m.Reward>0?"+"+Ui.Money(m.Reward):"",at=Where(m.Place)});
  int i=0;foreach(var (_,q) in sim.Extra()){
   var c=Screens.Tones[i++%Screens.Tones.Length];var at=Where(q.Place);quests.Add(new Chart.Quest{color=c,title=q.Title,text=q.Task+(q.Text!=q.Task?". "+q.Text:"."),state=Step1(q,sim),prize="+"+Ui.Money(q.Reward),at=at});
   if(at.HasValue)pins.Add(new Chart.Pin{at=at.Value,icon="m_esclama",rank=2,color=c,label=q.Title});
   if(q.Place=="@desk")bedHint=at;
  }
 }
 // ---------------------------------------------------------------- lo sportello
 void Counter(){
  Window("Sportello","Conto comune della banda",760,560);float half=(pw-82)/2;
  void Box(float x,string label,int sum,Color c){Ui.Panel(x,py,half,92,new Color(1,.93f,.8f,.07f),16);Ui.Text(x+20,py+10,label,15,Ui.Soft,true);Ui.Text(x+20,py+32,Ui.Money(sum),36,c,true);}
  Box(px+36,"In tasca tua",sim.Cash,Ui.Gold);Box(px+46+half,"Conto comune",sim.Bank,Ui.Mint);py+=112;int[] cut={20,100,1000};
  void Row(string label,string way,int have,Color tone){Ui.Text(px+36,py+9,label,18,Ui.Ivory,true);for(int i=0;i<4;i++){int n=i<3?cut[i]:have;if(Ui.Button(px+156+i*142,py,132,42,i<3?Ui.Money(n):"Tutto",have>=n&&n>0,tone,16)&&Send("bank "+way+" "+n))Sound.Play("cassa",.7f);}py+=54;}
  Row("Versa","in",sim.Cash,Ui.Mint);Row("Preleva","out",sim.Bank,null1);py+=8;
  Ui.Block(px+36,py,"I soldi in tasca sono solo tuoi e pagano le tue cose: cibo, vestiti, oggetti, mezzi. Se ti stendono, ne perdi una parte.\nIl conto comune è di tutta la banda e paga locali, slot, arredi, stipendi e furgone. Qui i soldi sono al sicuro. Il saldo si guarda quando vuoi dal telefono, app Banca.",16,Ui.Soft,pw-72);py+=128;
  for(int i=0;i<sim.Moves.Count&&i<3;i++){var m=sim.Moves[i];Ui.Text(px+36,py+i*26,"Giorno "+m.day+"  ·  "+m.why+(m.who!=""?"  ·  "+m.who:""),15,Ui.Ivory);Ui.Text(px+36,py+i*26,(m.sum>0?"+":"−")+Ui.Money(Mathf.Abs(m.sum)),15,m.sum>0?Ui.Mint:Ui.Loss,true,TextAnchor.MiddleRight,pw-72);}
 }
 static readonly Color null1=new Color32(206,190,160,255);
}
}
