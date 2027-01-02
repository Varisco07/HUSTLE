using UnityEngine;
namespace Hustle {
/// <summary>La strada viva: ogni tanto capita qualcosa. Uno scippo, un turista perso, qualcuno che vi riconosce.</summary>
public partial class Town {
 enum Chance{None,Thief,Tourist,Fan}
 Chance chance;Puppet figure,victim;float chanceIn=75,chanceAge,quip;int stepTo;string goalPlace="";Vector3 goalAt;bool settled;
 static readonly (string id,string name)[] sights={("cave","la grotta"),("royal","il Casinò Royal"),("market","il minimarket"),("palace","il Palace"),("garage","l'officina del porto"),("laundry","la lavanderia"),("pizzeria","la pizzeria"),("gym","la palestra"),("club","il Luna Rossa"),("cars","Auto Sprint")};
 Puppet player1;Transform bellows,leftBox,rightBox;static readonly Vector3 Corner1=new Vector3(-18.9f,0,14.95f);float tipped=-99,shoreIn,shore;int thanks;
 static readonly string[] bravo={"Grazie! La prossima è allegra. Quasi.","Suonavo al Royal. Poi hanno messo le slot.","Questa la chiedeva sempre un signore coi baffi e tre bicchieri.","Dal vivo costa uguale."};
 /// <summary>Suoni che stanno in un posto: il mare, la fisarmonica al caffè, il carillon della giostra.</summary>
 void Around(float dt,Vector3 p,bool roof){
  if((shoreIn-=dt)<0){shoreIn=.5f;float best=1e9f;var w=city.plan.water;for(int i=0;i+1<w.Length;i+=2){float dx=w[i]-p.x,dz=w[i+1]-p.z;best=Mathf.Min(best,dx*dx+dz*dz);}shore=Mathf.Clamp01(1-Mathf.Sqrt(best)/42);}
  float wet=1-Mathf.Clamp01(weather.rain*1.6f);Sound.Loop("mare",roof?0:shore*shore*.6f);Sound.Loop("uccelli",roof||sim.Night?0:.3f*wet);
  float Near2(Vector3 at,float reach){at.y=p.y;return Mathf.Pow(Mathf.Clamp01(1-(at-p).magnitude/reach),1.6f)*(roof?.35f:1);}
  bool plays=!sim.Night&&wet>.5f;float band0=plays?Near2(Corner1,30):0;Sound.Loop("fisarmonica",band0*.6f);Sound.Loop("carillon",Near2(new Vector3(193.6f,0,45),46)*.3f);float fest=FestaSound(p,roof);Sound.Duck=1-.75f*Mathf.Clamp01(band0*2)-(band0>.1f?0:.9f*fest);
  bool here=plays&&(Corner1-p).sqrMagnitude<70*70;
  if(here&&!player1){var l=Look.Any(new System.Random(12),0);l.skin=2;l.hair=17;l.shade=3;l.face=2;l.top=12;l.style=0;l.pants=2;l.neck=3;l.cloth=2;l.size=1;l.girth=4;l.walk=2;l.tool=0;l.extra=0;player1=Cast1("Il fisarmonicista",l,OnGround(Corner1.x,Corner1.z));var t=player1.transform;leftBox=city.Spawn("FisarFianco",t,Vector3.zero,180).transform;rightBox=city.Spawn("FisarFianco",t,Vector3.zero,0).transform;bellows=city.Spawn("FisarMantice",t,Vector3.zero,0).transform;city.Spawn("Custodia",t,new Vector3(.1f,0,1.05f),0);}
  else if(!here&&player1){Destroy(player1.gameObject);player1=null;}
  if(player1){float b=Time.time*2.6f,open=.17f+.075f*Mathf.Sin(b),y=player1.move.at.y+.88f,z=.37f;player1.pose=Motion.Pose.Stand;
   leftBox.localPosition=new Vector3(-open,y,z);rightBox.localPosition=new Vector3(open,y,z);bellows.localPosition=new Vector3(0,y,z);bellows.localScale=new Vector3(open*2,1,1);leftBox.localRotation=Quaternion.Euler(0,180,4*Mathf.Sin(b));rightBox.localRotation=Quaternion.Euler(0,0,4*Mathf.Sin(b));
   var m=player1.move;m.hold[0]=m.hold[1]=1;m.grab[0]=new Vector3(-open-.12f,y+.16f,z+.02f);m.grab[1]=new Vector3(open+.12f,y+.16f+.03f*Mathf.Sin(b*4),z+.02f);}
 }
 float exploreIn;
 /// <summary>Arrivare in un posto mai visto è una scoperta: cartolina, qualche spicciolo e un segno sulla mappa.</summary>
 void Explore(float dt){
  if((exploreIn-=dt)>0)return;exploreIn=.5f;if(city.plan.finds==null||Raiding||nap>=0||game!=null)return;var p=Here;Layout.Find best=null;float gap=1e9f;
  foreach(var f in city.plan.finds){if(sim.Done("f_"+f.id)>0||!Tale.Finds.ContainsKey(f.id))continue;var d=f.Pos-p;if(Mathf.Abs(d.y)>4)continue;d.y=0;if(d.sqrMagnitude>f.reach*f.reach||d.sqrMagnitude>=gap)continue;gap=d.sqrMagnitude;best=f;}
  // con due luoghi vicini vale quello che si ha davvero davanti, uno alla volta
  if(best!=null&&reel.Count==0){var f=best;var t=Tale.Finds[f.id];if(!Send("find "+f.id))return;Card(new Frame{kind=4,who=f.id,big=t.name,small=t.line,stars=Mathf.Max(1,sim.Done("find"))});Sound.Play("livello",.8f);Sound.Play("timbro",.6f);pinIn=0;return;}
 }
 bool Street0=>game==null&&fair==null&&!driving&&!player.seated&&!player.busy&&!Raiding&&nap<0&&panel==null&&introAge<0&&arrival<0&&sim.Raid==null&&cops.Count==0;
 void Clear1(){if(figure)Destroy(figure.gameObject);if(victim)Destroy(victim.gameObject);figure=victim=null;chance=Chance.None;chanceIn=70+(float)dice.NextDouble()*70;}
 Puppet Cast1(string label,Look l,Vector3 at){var p=new GameObject(label).AddComponent<Puppet>();p.transform.SetParent(transform,false);p.transform.position=at;p.Build(l);return p;}
 void Happen(float dt){
  if(chance==Chance.None){if(!Street0||sim.Earned<1||(chanceIn-=dt)>0)return;Begin1();return;}
  chanceAge+=dt;quip-=dt;var me=player.transform.position;if(!figure||(figure.transform.position-me).sqrMagnitude>70*70||sim.Raid!=null||Raiding){Clear1();return;}
  var at=figure.transform.position;var to=me-at;to.y=0;float far=to.magnitude;
  void Face(Vector3 d,float k=7){d.y=0;if(d.sqrMagnitude>.01f)figure.transform.rotation=Quaternion.Slerp(figure.transform.rotation,Quaternion.LookRotation(d),dt*k);}
  bool home=Sheltered(me);
  void Go(Vector3 goal,float pace){var d=goal-at;d.y=0;if(d.sqrMagnitude<.05f){figure.speed=0;return;}var next=City.Slide(at,at+d.normalized*Mathf.Min(d.magnitude,pace*dt));next.y=City.Near(next);figure.transform.position=next;figure.speed=pace;Face(d);}
  switch(chance){
   case Chance.Thief:
    if(settled){figure.speed=0;Face(to);if(chanceAge>4)Clear1();return;}
    var node=crowd.Node(stepTo);if((new Vector2(node.x-at.x,node.z-at.z)).sqrMagnitude<.5f)stepTo=crowd.Away(stepTo,me);Go(crowd.Node(stepTo),far<7?5.1f:4.3f);
    if(victim){var v=at-victim.transform.position;v.y=0;victim.transform.rotation=Quaternion.LookRotation(v+Vector3.forward*.001f);victim.pose=Motion.Pose.Wave;if(quip<0&&chanceAge<14){quip=4.5f;crowd.Say(victim.transform,chanceAge<1?"Al ladro! La borsa!":"Fermatelo! C'è dentro la foto del gatto!");}}
    if(chanceAge>26){Tell("Lo scippatore è sparito nei vicoli");Clear1();}break;
   case Chance.Tourist:
    if(settled){Go(goalAt,1.35f);if(chanceAge>9)Clear1();return;}
    if(home){figure.speed=0;if(chanceAge>14)Clear1();return;}if(far>2.1f)Go(me,far>5?2.2f:1.4f);else{figure.speed=0;Face(to);}if(quip<0){quip=9;crowd.Say(figure.transform,"Scusi, dov'è "+goalPlace+"?");}if(chanceAge>40){crowd.Say(figure.transform,"Vabbè, chiederò a un piccione");settled=true;goalAt=at-to;chanceAge=5;}break;
   case Chance.Fan:
    if(settled){Go(at-to,1.3f);if(chanceAge>7)Clear1();return;}
    if(home){figure.speed=0;if(chanceAge>14)Clear1();return;}if(far>1.9f)Go(me,2.4f);else{figure.speed=0;Face(to);bool loved=sim.Heart>0;settled=true;chanceAge=0;crowd.Say(figure.transform,loved?new[]{"Lei è quello che ha aiutato Ada! Tenga.","Mia madre la saluta. E le manda questo.","Se passa dal bar, offro io."}[dice.Next(3)]:new[]{"Non mi guardi così. Tenga, tenga.","Io non ho visto niente. Mai.","Prego, passi pure. Anzi, prenda."}[dice.Next(3)]);if(Send("street gift")){Sound.Play("moneta",.7f);life.Burst(at+Vector3.up*1.1f,5,1);}}
    if(chanceAge>25)Clear1();break;
  }
 }
 void Begin1(){
  chanceIn=20;if(Sheltered(player.transform.position))return;int n=crowd.Spot(player.transform.position,player.eye.transform.forward,12,24);if(n<0)return;var at=crowd.Node(n);at.y=City.Near(at);chanceAge=0;settled=false;quip=0;
  bool known=Mathf.Abs(sim.Heart)>=4;int roll=dice.Next(known?5:3);
  if(roll==0){chance=Chance.Thief;var l=Look.Role("Palo",dice);l.tool=2;l.walk=8;figure=Cast1("Scippatore",l,at);stepTo=crowd.Away(n,player.transform.position);var v=Look.Any(dice,1);v.walk=2;v.shade=3;v.tool=0;victim=Cast1("Scippata",v,at-Vector3.forward*1.4f);victim.transform.position=new Vector3(at.x,City.Near(at),at.z);}
  else if(roll<3){chance=Chance.Tourist;var l=Look.Any(dice);l.badge=7;l.hair=29;l.style=13;l.cloth=3;l.neck=2;l.extra=10;l.tool=0;l.walk=3;figure=Cast1("Turista",l,at);var near1=player.transform.position;for(int i=0;i<20;i++){var s=sights[dice.Next(sights.Length)];var p=System.Array.Find(city.plan.places,q=>q.id==s.id);if(p==null)continue;goalAt=new Vector3(p.x,p.y,p.z);if((goalAt-near1).sqrMagnitude<28*28)continue;goalPlace=s.name;break;}}
  else{chance=Chance.Fan;figure=Cast1("Qualcuno che vi conosce",Look.Any(dice),at);}
 }
 /// <summary>Che cosa si può fare con chi si ha davanti.</summary>
 void Meddle(Vector3 p,Transform eye){
  if(hot==null&&player1&&(player1.transform.position-p).sqrMagnitude<9&&Vector3.Dot(eye.forward,(player1.transform.position+Vector3.up-eye.position).normalized)>.7f&&Time.time-tipped>6){hotText="Lascia una moneta  ·  $1";hot=()=>{if(!Send("street tip")){Tell("Nemmeno un dollaro in tasca");return;}tipped=Time.time;Sound.Play("moneta",.8f);crowd.Say(player1.transform,bravo[thanks++%bravo.Length]);};return;}
  if(chance==Chance.None||!figure||settled||hot!=null)return;var d=figure.transform.position-p;d.y=0;float far=d.magnitude;
  if(chance==Chance.Thief&&far<2.3f){hotText="Prendilo!";hot=()=>{settled=true;chanceAge=0;player.Jolt(1.1f);Sound.Play("urto",.7f);crowd.Say(figure.transform,"Va bene, va bene! Tenga la borsa!");if(Send("street thief"))Tell("Borsa restituita. La città se lo ricorda");life.Puff(figure.transform.position+Vector3.up*.6f,9,.22f,2);life.Burst(figure.transform.position+Vector3.up,8,2);};}
  else if(chance==Chance.Tourist&&far<3.4f){hotText="Indica "+goalPlace+": guarda da quella parte";hot=()=>{var a=goalAt-p;a.y=0;var f=eye.forward;f.y=0;bool right=Vector3.Angle(a,f)<34;settled=true;chanceAge=0;crowd.Say(figure.transform,right?"Gentilissimo! Tenga, per il disturbo.":"Di là? Curioso, vengo proprio di là. Grazie lo stesso!");if(!right)goalAt=p+f*40;if(Send(right?"street guide":"street wrong")&&right)Sound.Play("moneta",.8f);if(!right)Tell("L'hai mandato dalla parte sbagliata");};}
 }
}
}
