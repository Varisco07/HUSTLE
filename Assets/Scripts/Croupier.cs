using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Dietro al tavolo sul serio: si dà la carta a chi la chiede, si pagano le puntate giuste, si lancia la pallina. Le mance dicono come è andata.</summary>
public partial class Town {
 HouseBlackjack bank;HouseRoulette ruota;readonly List<Transform> guestPiles=new List<Transform>();readonly Dictionary<HouseRoulette.Bet,Transform> chips=new Dictionary<HouseRoulette.Bet,Transform>();
 float phaseAge,throwPower=-1,lateAge=-1,grade=9;string gradeText="";bool gradeGood,holeUp,nudged;int betsLeft;bool Classic=>dealKind=="blackjack"||dealKind=="roulette";
 static readonly string[] thanks1={"Grazie","Buona, questa","Ecco","Ci voleva"},moans={"Ma io stavo!","Ehi! Volevo una carta!","Scusi, e io?","Il croupier di prima era più bravo"};
 void Grade(bool ok,string text){grade=0;gradeGood=ok;gradeText=text;Sound.Play(ok?"tocco":"urto",ok?.5f:.35f);}
 void OpenTable(){
  phaseAge=0;holeUp=nudged=false;throwPower=-1;lateAge=-1;grade=9;guestPiles.Clear();chips.Clear();mineCards.Clear();felt.Clear();turnOf=2;
  if(dealKind=="blackjack"){
   shoe??=new Shoe(luck);bank=new HouseBlackjack(shoe,luck,stakes);float w=.3f;for(int i=0;i<3;i++){var at=GuestSpot("blackjack",i);guestPiles.Add(felt.Stack(stakes[i],at+new Vector3(0,.15f,-.35f),at,.1f*i));}
   for(int r=0;r<2;r++){for(int g=0;g<3;g++){felt.Card(bank.Hands[g][r],ShoeAt,GuestCard(g,r),GuestYaw(GuestSpot("blackjack",g)),true,w);w+=.15f;}mineCards.Add(felt.Card(bank.Own[r],ShoeAt,OwnCard(r),180,r==0,w));w+=.15f;}Gesture("push");Speak("Signori, le carte");}
  else{ruota=new HouseRoulette(luck,stakes);betsLeft=5+luck.Next(2);Speak("Fate il vostro gioco");}
 }
 void GuestSay(int g,string s){grade=Mathf.Min(grade,9);guestLine=s;guestWho=g;guestAge=0;}
 string guestLine="";int guestWho;float guestAge=9;
 void ServeTick(Controls input,float dt){
  phaseAge+=dt;grade+=dt;guestAge+=dt;if(covered>0)covered-=dt;sweep+=dt;cursor=Mathf.PingPong(sweep*.85f,1);
  if(turnOf==9){if(!felt.Busy&&gameAge>1.4f&&(input.use||input.press)){if(sim.Cash>5)NewDeal();else LeaveTable();}return;}
  if(dealKind=="blackjack")CardsTick(input);else BallTick(input,dt);
 }
 // ---------------------------------------------------------------- blackjack
 void CardsTick(Controls input){
  if(felt.Busy||bank==null)return;
  if(bank.Turn<3){int g=bank.Turn;
   if(input.use||input.press){int n=bank.Hands[g].Count;bool ok=bank.Card();felt.Card(bank.Hands[g][n],ShoeAt,GuestCard(g,n),GuestYaw(GuestSpot("blackjack",g)),true,0);Gesture("push");bool bust=Blackjack.Total(bank.Hands[g])>21;Grade(ok,ok?"Servito":"Non l'aveva chiesta");GuestSay(g,ok?bust?"Sballato…":thanks1[luck.Next(4)]:moans[0]);if(bust&&ok)Sound.Play("delusione",.3f);}
   else if(input.jump||input.lift){bool ok=bank.Pass();Gesture("wave");Grade(ok,ok?"Sta":"Ne voleva un'altra");if(!ok)GuestSay(g,moans[1]);}
   return;}
  if(!holeUp){holeUp=true;felt.Flip(mineCards[1],180,.15f);Speak("Il banco ha "+Blackjack.Total(bank.Own));swapped=false;return;}
  if(bank.Turn==3){
   if(input.pulse&&!swapped){swapped=true;float green=sim.Sleight+(covered>0?.12f:0);bool ok=Mathf.Abs(cursor-.5f)<green,bad=covered<=0&&(cursor<.12f||cursor>.88f);if(bad&&luck.Next(2)==0){Settle(-stakes.Sum(),true,"Ti hanno visto cambiare la carta");return;}if(ok){int c=bank.Switch();var last=mineCards[mineCards.Count-1];mineCards.RemoveAt(mineCards.Count-1);felt.Remove(last);OwnHit(c,bank.Own.Count-1);Sound.Play("striscio",.6f);Grade(true,"Nessuno ha visto");}else Grade(false,"Troppo lento: la carta resta");return;}
   if(input.use||input.press){if(bank.Draw()){OwnHit(bank.Own[bank.Own.Count-1],bank.Own.Count-1);Gesture("push");}else{Grade(false,"Da 17 il banco sta");Speak("Il banco ha già diciassette!");}}
   else if(input.jump||input.lift){if(bank.Stay()){Gesture("wave");Speak("Il banco sta a "+Blackjack.Total(bank.Own));}else{Grade(false,"Sotto il 17 il banco tira");Speak("Il banco deve tirare");}}
   return;}
  if(bank.Turn==4){int g=bank.Paying,call=9;float x=input.move.x;if(x<-.5f&&pushed>=-.5f)call=-1;else if(x>.5f&&pushed<=.5f)call=1;else if(input.jump)call=0;pushed=x;if(call==9||g>2)return;
   int truth=bank.Verdict(g);bool ok=bank.Settle(call);var spot=GuestSpot("blackjack",g);if(truth<0)felt.Stack(stakes[g],Rack,spot+new Vector3(.09f,0,0),.05f);else if(truth>0)felt.Move(guestPiles[g],Rack+Vector3.up*.02f,.05f,.4f,"striscio");Gesture(truth>0?"tap":"push");
   Grade(ok,ok?truth<0?"Pagato":truth>0?"Ritirato":"Pari":truth<0?"Aveva vinto lui":truth>0?"Aveva perso":"Era pari");GuestSay(g,ok?truth<0?thanks1[luck.Next(4)]:truth>0?"Uffa":"Meglio di niente":moans[3]);return;}
  if(bank.Turn==5)Balance(bank,Mathf.Clamp(bank.Sum,-sim.Cash,99999));
 }
 /// <summary>Conto finale: quello che ha vinto il banco, più le mance per come si è lavorato.</summary>
 void Balance(House h,int sum){int tip=h.Tip;string how=h.Service>=100?"Servizio perfetto":h.Service>=60?"Buon servizio":h.Service>=30?"Così così":"Un disastro";Settle(sum+tip,false,(sum>0?"Banco +"+Ui.Money(sum):sum<0?"Banco −"+Ui.Money(-sum):"Banco pari")+"  ·  mance "+Ui.Money(tip));Speak(how+". "+(sum>=0?"La casa ringrazia":"La casa si rifarà"));}
 // ---------------------------------------------------------------- roulette
 void ThrowIn(bool late){var b=ruota.Place(luck.Next(3),late);var at=Middle(b.Cell)+new Vector3((b.Who-1)*.022f,0,.01f*chips.Count%.03f);chips[b]=felt.Stack(b.Amount,at+new Vector3(0,.25f,-.5f),at,0);GuestSay(b.Who,late?"Aspetti! Anch'io!":Name(b.Cell)+", grazie");}
 void BallTick(Controls input,float dt){
  switch(turnOf){
   case 2: // la gente punta; quando il tavolo è pieno si chiama la chiusura
    if(betsLeft>0&&phaseAge>.8f&&!felt.Busy){phaseAge=0;betsLeft--;ThrowIn(false);}
    if((input.use||input.press)&&betsLeft<3&&!felt.Busy){turnOf=3;phaseAge=0;Speak("Rien ne va plus!");Gesture("wave");lateAge=luck.Next(100)<55?0:-1;}break;
   case 3:
    if(lateAge>=0){lateAge+=dt;if(lateAge>.5f&&lateAge-dt<=.5f)ThrowIn(true);var late=ruota.Bets.Find(b=>b.Late);if(late!=null&&(input.jump||input.lift)){var t=chips[late];chips.Remove(late);ruota.Refuse();felt.Move(t,Middle(late.Cell)+new Vector3(0,.1f,-.7f),0,.35f,"striscio",()=>felt.Remove(t));Grade(true,"Rimandata indietro");lateAge=-1;}else if(lateAge>2.4f){ruota.Overlook();Grade(false,"Puntata fuori tempo");lateAge=-1;}return;}
    if(throwPower<0){if(input.pulse&&!nudged){nudged=true;swapped=Mathf.Abs(cursor-.5f)<sim.Sleight+(covered>0?.12f:0);Grade(swapped,swapped?"Il freno è a posto":"Troppo lento: la ruota è pulita");if(!swapped&&covered<=0&&(cursor<.12f||cursor>.88f)&&luck.Next(2)==0){Settle(-stakes.Sum(),true,"Ti hanno visto toccare la ruota");return;}}if(input.use||input.press)throwPower=0;return;}throwPower+=dt*.9f;
    if(!(input.held||UseHeld())||throwPower>=1.15f){bool clean=throwPower>.5f&&throwPower<.92f;if(!clean)ruota.Fumble(12);Grade(clean,clean?"Bel lancio":throwPower<=.5f?"Pallina fiacca":"Pallina impazzita");int n=luck.Next(37);if(swapped)for(int i=0,low=int.MaxValue;i<14;i++){int k=luck.Next(37);ruota.Number=k;int loss=ruota.Bets.Sum(b=>ruota.Pays(b));if(loss<low){low=loss;n=k;}}ruota.Number=n;turnOf=4;Gesture("push");wheel.Spin(n,()=>{turnOf=5;phaseAge=0;Speak("Che numero è uscito?");});}break;
   case 5:{string cell=Aim(input,out var q)?Cell(q,out var mid):null;mid=default;if(cell!=null)Cell(q,out mid);bool number=cell!=null&&cell[0]=='n'&&cell!="nero";Hover(number?cell:null,mid);if(!number||!input.press)break;bool ok=ruota.Announce(cell);int n=ruota.Number;Grade(ok,ok?"Annunciato":"Era il "+n);Speak(n+(n==0?", verde":Games.Red(n)?", rosso":", nero")+"!");felt.Stack(1,Middle("n"+n)+Vector3.up*.3f,Middle("n"+n)+Vector3.up*.03f,.05f,"bicchiere");Hover(null,default);turnOf=6;phaseAge=0;break;}
   case 6:{HouseRoulette.Bet hit=null;float best=.09f;if(Aim(input,out var q))foreach(var c in chips){if(c.Key.Done)continue;var d=c.Value.localPosition-q;d.y=0;if(d.magnitude<best){best=d.magnitude;hit=c.Key;}}Hover(hit!=null?hit.Cell:null,hit!=null?chips[hit].localPosition+Vector3.up*.03f:default);
    if(hit!=null&&input.press){bool ok=ruota.Pick(hit);if(ok)felt.Stack(Mathf.Min(ruota.Pays(hit),hit.Amount*8),new Vector3(.4f,.95f,.55f),chips[hit].localPosition+new Vector3(.05f,0,-.03f),0);Grade(ok,ok?"Pagata "+Ui.Money(ruota.Pays(hit)):"Quella perde");GuestSay(hit.Who,ok?thanks1[luck.Next(4)]:"Davvero? Grazie!");}
    if(input.use&&!felt.Busy){ruota.Rake();Hover(null,default);foreach(var c in chips)if(!ruota.Wins(c.Key))felt.Move(c.Value,new Vector3(.4f,.95f,.58f),0,.55f,"striscio");Gesture("tap");Balance(ruota,Mathf.Clamp(ruota.Sum,-sim.Cash,99999));}break;}
  }
 }
 static bool UseHeld()=>UnityEngine.InputSystem.Keyboard.current!=null&&UnityEngine.InputSystem.Keyboard.current.eKey.isPressed;
 // ---------------------------------------------------------------- scritte
 void ServeHud(){
  House h=dealKind=="blackjack"?(House)bank:ruota;if(h==null)return;float r=Ui.W-40;Ui.Text(r-240,34,"Servizio",14,Ui.Soft,true,TextAnchor.MiddleRight,240);Ui.Bar(r-160,64,160,6,h.Service/100f,h.Service>=60?Ui.Mint:h.Service>=30?Ui.Amber:Ui.Loss);
  if(guestAge<1.8f&&guestLine!=""){var at=dealKind=="blackjack"?GuestSpot("blackjack",guestWho)+new Vector3(0,.62f,-.55f):new Vector3(-.5f+guestWho*.75f,1.45f,-1.05f);Tag(at,guestLine,Ui.Ivory,17);}
  if(grade<1.2f)Ui.Text(Ui.W/2-300,Ui.H-176,gradeText,24,Ui.A(gradeGood?Ui.Mint:Ui.Loss,Mathf.Clamp01((1.2f-grade)*3)),true,TextAnchor.MiddleCenter,600);
  if(turnOf==9){Hints(("E","Altra mano"),("Esc","Lascia il tavolo"));return;}
  if(dealKind=="blackjack"){
   if(felt.Busy)return;for(int g=0;g<3;g++){int t=Blackjack.Total(bank.Hands[g]);bool now=bank.Turn==g||bank.Turn==4&&bank.Paying==g;Tag(GuestSpot("blackjack",g)+new Vector3(0,.1f,-.04f),t>21?"sballa":t.ToString(),now?Ui.Gold:t>21?Ui.Loss:Ui.Ivory,now?24:18);}
   if(holeUp){int m=Blackjack.Total(bank.Own);Tag(new Vector3(.27f,.95f,-.02f),m.ToString(),m>21?Ui.Loss:Ui.Gold,24);}
   if(bank.Turn<3){Tag(GuestSpot("blackjack",bank.Turn)+new Vector3(0,.42f,-.5f),bank.Wants?"Carta!":"Sto così",Ui.Gold,21);Hints(("E","Dai la carta"),("Spazio","Passa oltre"));}
   else if(bank.Turn==3&&holeUp){if(!swapped)Blade();if(swapped)Hints(("E","Carta al banco"),("Spazio","Il banco sta"));else Hints(("E","Carta al banco"),("Spazio","Il banco sta"),("Q","Cambia l'ultima carta"));}
   else if(bank.Turn==4)Hints(("A","Paga"),("Spazio","Pari"),("D","Ritira"));return;}
  if(turnOf==2){Ui.Text(Ui.W/2-300,Ui.H-96,betsLeft>0?"I clienti stanno puntando":"Puntate fatte",18,Ui.Soft,true,TextAnchor.MiddleCenter,600);if(betsLeft<3)Hints(("E","Rien ne va plus"));}
  else if(turnOf==3){if(lateAge>.5f)Hints(("Spazio","Rimanda indietro la puntata"));else if(lateAge<0){float bw=360,x=(Ui.W-bw)/2,y=Ui.H-112;if(throwPower>=0){Ui.Panel(x,y,bw,10,new Color(1,1,1,.16f),5);Ui.Panel(x+bw*.5f/1.15f,y,bw*.42f/1.15f,10,Ui.Mint,5);Ui.Panel(x+bw*Mathf.Clamp01(throwPower/1.15f)-2,y-8,4,26,Ui.Ivory,2);}if(throwPower<0&&!nudged){Blade();Hints(("E","Tieni premuto e lancia"),("Q","Accompagna la ruota"));}else Hints(("E",throwPower<0?"Tieni premuto e lancia":"Lascia nel verde"));}}
  else if(turnOf==5){if(hover!=null)Tag(ghost.localPosition+Vector3.up*.09f,Name(hover),Ui.Gold,18);Hints(("SX","Indica il numero uscito"));}
  else if(turnOf==6){if(hover!=null)Tag(ghost.localPosition+Vector3.up*.09f,Name(hover),Ui.Gold,18);Hints(("SX","Paga le puntate vincenti"),("E","Rastrella il resto"));}
 }
 void Blade(){const float bw=420;float bx=(Ui.W-bw)/2,by=Ui.H-112,green=sim.Sleight+(covered>0?.12f:0);Ui.Panel(bx,by,bw,6,new Color(1,1,1,.16f),3);Ui.Panel(bx+bw*(.5f-green),by,bw*green*2,6,Ui.Mint,3);Ui.Panel(bx+bw*cursor-2,by-8,4,22,Ui.Ivory,2);}
 // ---------------------------------------------------------------- la sfida al Barone: primo a tre
 bool duello;int mineWon,hisWon;float sleeve=-1;bool cheats,decoy;public bool Duelling=>sim.Current!=null&&sim.Current.Place=="@duello";
 bool Challenge1(Transform at){if(!at||!Send("duel open")){Tell("Servono "+Ui.Money(Sim.DuelStake)+" per sedersi col Barone");return false;}duello=true;mineWon=hisWon=0;Play("blackjack",at);Speak("Si accomodi. Primo a tre. E mi guardi le maniche, se ci riesce.");return true;}
 /// <summary>Alzarsi a metà vuol dire perdere.</summary>
 void Forfeit(){if(!duello)return;duello=false;Send("duel lose");Tell("Ti sei alzato: la posta resta al Barone");}
 /// <summary>Dopo che il banco ha scoperto: il Barone può infilare la mano nella manica. Vero finché dura il gesto.</summary>
 bool Sleeve(Controls input){
  int d=Blackjack.Total(hand.Dealer),p=Blackjack.Total(hand.Player);
  if(sleeve<0){bool losing=p<=21&&(d>21||d<p);cheats=losing&&covered<=0&&luck.Next(100)<62;decoy=!cheats&&luck.Next(100)<34;if(!cheats&&!decoy)return false;sleeve=0;Sound.Play("striscio",.25f);}
  if(sleeve>1.7f)return false;sleeve+=Time.deltaTime;if(dealer){var m=dealer.move;float k=Mathf.Sin(Mathf.Clamp01(sleeve/1.7f)*Mathf.PI);m.hold[0]=1;m.grab[0]=cheats?new Vector3(.2f,1.02f+.06f*k,.3f):new Vector3(-.06f,1.62f,.26f);}
  if(input.fire){sleeve=9;if(cheats){cheats=false;Speak("…Ottimo occhio. La mano è sua.");Point1(true,"Beccato! La carta era nella manica");}else{Speak("Mi stavo grattando il naso. La mano è mia.");Point1(false,"Non stava barando");}return true;}
  if(sleeve>1.7f&&cheats){int n=hand.Dealer.Count-1,rest=Blackjack.Total(hand.Dealer.Take(n).ToList()),want=Mathf.Clamp(Mathf.Min(21,Blackjack.Total(hand.Player)+1)-rest,1,10);var at=dealerCards[n].localPosition;felt.Remove(dealerCards[n]);hand.Dealer[n]=want-1;dealerCards[n]=felt.Card(want-1,at+Vector3.up*.02f,at,0,true,0,1.36f);cheats=false;return true;}
  return sleeve<=1.7f;
 }
 void Point1(bool me,string line){if(me)mineWon++;else hisWon++;Outcome(line+"  ·  "+mineWon+" a "+hisWon,me);Sound.Play(me?"vittoria":"delusione",.6f);turnOf=9;gameAge=1;}
 void DuelScore(){
  int d=Blackjack.Total(hand.Dealer),p=Blackjack.Total(hand.Player);if(p<=21&&d<=21&&p==d){Outcome("Pari  ·  "+mineWon+" a "+hisWon,false);turnOf=9;gameAge=1;Speak("Pari. Si rifà.");return;}bool me=p<=21&&(d>21||p>d);Speak(me?mineWon==2?"…":"Questa è sua":p>21?"Troppa fretta":"Come suo zio");Point1(me,me?"Mano tua":"Mano al Barone");
 }
 /// <summary>Tre mani: la partita è chiusa.</summary>
 bool DuelOver(){if(!duello||mineWon<3&&hisWon<3)return false;bool won=mineWon>2;duello=false;Send(won?"duel win":"duel lose");LeaveTable();if(won){Sound.Play("missione",1);life.Burst(player.transform.position+player.transform.forward*1.5f+Vector3.up,40,14);}else Tell("Il Barone si tiene la posta. Il tavolo resta lì.");return true;}
 void DuelHud(){if(!duello)return;float c=Ui.W/2;Ui.Text(c-330,30,"Tu",20,Ui.Ivory,true,TextAnchor.MiddleRight,240);Ui.Text(c+90,30,Tale.Baron,20,Ui.Ivory,true);for(int i=0;i<3;i++){Ui.Diamond(c-20-i*22,46,7,i<mineWon?Ui.Mint:Ui.A(Ui.Ivory,.2f));Ui.Diamond(c+20+i*22,46,7,i<hisWon?Ui.Loss:Ui.A(Ui.Ivory,.2f));}if(sleeve>=0&&sleeve<=1.7f)Hints(("F","«Ti ho visto!»"));}
}
}
