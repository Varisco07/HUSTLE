using UnityEngine;
namespace Hustle {
/// <summary>La pista dello zio: otto biglietti in giro, un gelataio che sa troppo e il bivio alla fine della storia.</summary>
public partial class Town {
 // posti all'aperto già verificati liberi: grotta, vicolo, pegni, palestra, molo, porto, viale alto, Royal
 static readonly Vector2[] corners={new Vector2(5.3f,-35.5f),new Vector2(3.1f,7.9f),new Vector2(7.2f,16.5f),new Vector2(12.6f,28.8f),new Vector2(133.5f,-8),new Vector2(177.3f,-27.7f),new Vector2(-19.5f,72.6f),new Vector2(190.4f,60.1f)};
 readonly Transform[] slips=new Transform[8];Puppet uncle;Transform truck;float forkIn=1,jingle=4;int coneLine;
 static readonly string[] scoops={"Un cono al freddo scalda. È fisica.","Lei ha gli occhi di uno che conosco. Pistacchio?","Io vendo gelati. A novembre. Nessuno mi chiede niente: è perfetto.","Occhio al Barone: prima offre, poi conta.","Tre gusti, tre bicchieri. Quello giusto è sempre in mezzo. Quasi sempre.","La grotta gocciola ancora? Così, per dire.","Panna? La panna oggi no. Nella panna c'è… un problema.","Saluti Rosa. Cioè, la signora. Quella che non conosco."};
 public static readonly Vector3 TruckSpot=new Vector3(204,0,57);
 Vector3 OnGround(float x,float z,float up=0)=>new Vector3(x,City.Ground(x,z)+up,z);
 void Trail(float dt){
  // i biglietti: carta che ondeggia piano, visibile da vicino
  for(int i=0;i<slips.Length;i++){
   bool on=sim.Done("n_"+i)==0;if(!on){if(slips[i]){Destroy(slips[i].gameObject);slips[i]=null;}continue;}
   if(!slips[i]){slips[i]=city.Spawn("Food_giornale",transform,OnGround(corners[i].x,corners[i].y,.5f),i*47,.12f).transform;}
   var t=slips[i];t.position=OnGround(corners[i].x,corners[i].y,.62f+.05f*Mathf.Sin(Time.time*1.7f+i));t.rotation=Quaternion.Euler(-14+6*Mathf.Sin(Time.time*1.1f+i),Time.time*34+i*50,8*Mathf.Sin(Time.time*.9f+i));
  }
  // il furgone vicino al luna park
  bool near1=(TruckSpot-player.transform.position).sqrMagnitude<110*110;
  if(near1&&!truck){
   var car=Traffic.Dress(city,"Gelati",transform,null);truck=car.root;truck.position=OnGround(TruckSpot.x,TruckSpot.z);var b=truck.gameObject.AddComponent<BoxCollider>();b.center=new Vector3(0,1.15f,0);b.size=new Vector3(1.95f,2.3f,4.6f);
   uncle=new GameObject("Il gelataio").AddComponent<Puppet>();uncle.transform.position=OnGround(TruckSpot.x-1.85f,TruckSpot.z-.5f);uncle.transform.rotation=Quaternion.Euler(0,-90,0);uncle.Build(Look.Role("Ottavio",new System.Random(5)));uncle.pose=Motion.Pose.Host;
  }else if(!near1&&truck){Destroy(truck.gameObject);Destroy(uncle.gameObject);truck=null;uncle=null;}
  if(uncle){var d=player.transform.position-uncle.transform.position;d.y=0;float m=d.magnitude;uncle.transform.rotation=Quaternion.Slerp(uncle.transform.rotation,m<6?Quaternion.LookRotation(d+Vector3.forward*.001f):Quaternion.Euler(0,-90,0),dt*4);if((jingle-=dt)<0){jingle=11;Sound.At("moneta",uncle.transform.position,player.transform.position,.4f,26);}}
  // fine della storia: si sceglie che banco essere
  if(sim.Current==null&&sim.Done("end")==0&&!coop.Guest&&sim.Story>0){if(panel==null&&game==null&&!player.busy&&!player.seated&&!driving&&nap<0&&reel.Count==0&&shownNow==null&&(forkIn-=dt)<0){forkIn=90;Show("bivio");}}
 }
 bool Slip(Vector3 p,Transform eye){
  for(int i=0;i<slips.Length;i++){if(!slips[i])continue;var d=slips[i].position-p;d.y=0;if(d.sqrMagnitude>4.5f||Vector3.Dot(eye.forward,(slips[i].position-eye.position).normalized)<.3f)continue;int k=i;
   hotText="Leggi il biglietto";hot=()=>{if(!Send("note "+k))return;Sound.Play("carta",.8f);Card(new Frame{kind=3,big="Biglietto "+Mathf.Max(1,sim.Done("note"))+" di "+Tale.Notes.Length,small=Tale.Notes[k]});if(sim.Done("note")==Tale.Notes.Length)Tell("Li hai tutti. Ultima riga: «davanti a un cono»");Save();};return true;}
  return false;
 }
 void Cone(Vector3 p,Transform eye){
  if(hot!=null||near!=null)return;if(Slip(p,eye)||!uncle)return;var d=uncle.transform.position-p;d.y=0;if(d.sqrMagnitude>8||Vector3.Dot(eye.forward,(uncle.transform.position+Vector3.up*1.4f-eye.position).normalized)<.6f)return;
  if(sim.Done("ledger")>0){hotText="Zio, un altro cono  ·  $2";hot=()=>{if(Send("cone"))crowd.Say(uncle.transform,new[]{"Mangia, che sei uno stecco.","Il registro tienilo asciutto. E anche la grotta, se riesci.","Rosa lo sapeva. Rosa sa sempre tutto.","Quando avrai finito col Barone, ti insegno la stracciatella."}[coneLine++%4]);};return;}
  if(sim.Done("note")>=Tale.Notes.Length){hotText="«Pistacchio, grazie»";hot=()=>{if(!Send("ledger"))return;Card(new Frame{kind=0,who=Tale.Uncle,big=Tale.Uncle,small="Sparito a novecento metri da casa."});Card(new Frame{kind=3,big="Il registro",small="«Ce ne hai messo di tempo. Prendi: è l'altra copia. Ogni nome, ogni debito, compreso il tuo e il mio. Il Barone vive di questo libro. Quando avrai la città in mano decidi tu se tenerlo, bruciarlo o darmi una sedia. Adesso mangia, che si scioglie.»"});Sound.Play("missione",.9f);life.Burst(uncle.transform.position+Vector3.up*1.6f,20,4);Save();};return;}
  hotText="Compra un gelato  ·  $2";hot=()=>{if(Send("cone")){Sound.Play("moneta",.6f);crowd.Say(uncle.transform,scoops[coneLine++%scoops.Length]);}else Tell("Servono due dollari");};
 }
 /// <summary>Il bivio: tre modi di essere il banco. Il terzo c'è solo per chi ha ritrovato lo zio.</summary>
 void Fork(){int n=Screens.Fork(sim.Done("ledger")>0);if(n==4){Close();return;}if(n>0&&Send("end "+n)){Close();finaleAge=-.6f;Sound.Play("timbro",1);Sound.Play("missione",.9f);Save();}}
}
}
