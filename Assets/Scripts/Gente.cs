using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>Mette insieme tutti quelli che si vedono, in strada e nei locali, e li tiene alla giusta distanza. I conti stanno in Spazio.</summary>
public partial class Town {
 readonly List<Spazio.Body> bodies=new List<Spazio.Body>();readonly HashSet<Transform> known1=new HashSet<Transform>();
 readonly Dictionary<Transform,Spazio.Body> still=new Dictionary<Transform,Spazio.Body>();readonly Spazio.Body me1=new Spazio.Body(),client1=new Spazio.Body{Free=true};
 Vector3 clientWas;readonly List<(float score,int nth,Transform at,bool staffed,string kind)> close1=new List<(float,int,Transform,bool,string)>();
 string noted="";float noteIn;
 /// <summary>Entrando in un proprio locale coi tavoli fermi si sa subito perché.</summary>
 void HallNote(float dt){
  if((noteIn-=dt)>0)return;noteIn=1;var v=hallNow;string id=v!=null&&sim.Has(v.Id)?v.Id:"";if(id==noted)return;noted=id;if(id==""||sim.Tables(v)<1||game!=null||sim.Party!=null)return;
  int dry=0;foreach(var d in sim.Desks(v))if(d.dealer!=null&&sim.Chips(v,d.unit)<1)dry++;
  if(dry>0&&sim.BackOpen(v))Tell(dry==1?"Un tavolo è fermo: porta le fiches al croupier":"Tavoli fermi: "+dry+". Porta le fiches ai croupier");
 }
 void Apart(float dt){
  if(Lobbying||player.paused||dt<=0)return;bodies.Clear();known1.Clear();var eye=Here;
  HallNote(dt);crowd.Bodies(bodies,known1,eye);floor.Bodies(bodies,known1);if(!driving){me1.At=player.transform.position;bodies.Add(me1);}
  // il cliente dei tre bicchieri esce dalla gente girandole attorno
  var m=street.milo;if(m&&m.gameObject.activeInHierarchy){var d=m.position-clientWas;d.y=0;client1.T=m;client1.At=m.position;client1.Free=d.sqrMagnitude>1e-7f&&d.sqrMagnitude<.25f;if(client1.Free)client1.Head=d.normalized;client1.Close=(m.position-street.Desk).sqrMagnitude<1.3f;bodies.Add(client1);}
  // gli altri personaggi e gli amici stanno fermi: ci si gira attorno
  if(still.Count>80)still.Clear();
  foreach(var p in Puppet.All){var t=p.transform;if(known1.Contains(t)||m&&t.IsChildOf(m)||(t.position-eye).sqrMagnitude>50*50||(t.position-eye).sqrMagnitude<.04f)continue;if(!still.TryGetValue(t,out var b))still[t]=b=new Spazio.Body{T=t};b.At=t.position;bodies.Add(b);}
  Spazio.Step(bodies,dt);
  foreach(var b in bodies)if(b.Free&&b.T){var from=b.T.position;if((b.At-from).sqrMagnitude<1e-8f)continue;var to=City.Slide(from,b.At);to.y=from.y;b.T.position=to;}
  // nessuno sta dentro la lamiera: chi cammina gira attorno ai mezzi, chi è fermo viene scansato
  foreach(var b in bodies){if(!b.T||b==client1)continue;var at=b.T.position;if(b.T.parent&&b.T.parent.GetComponent<Rigidbody>())continue;var push=traffic.Skirt(at,b.Free?b.Head:Vector3.zero,.24f);if(push==Vector3.zero)continue;float most=3.2f*dt;if(push.sqrMagnitude>most*most)push=push.normalized*most;var to=City.Slide(at,at+push);to.y=at.y;b.T.position=to;}
  if(m)clientWas=m.position;
 }
 /// <summary>I tavoli a portata di mano, prima quello che si guarda. Con un croupier conta anche quanto si è vicini a lui: le fiches si danno da ogni lato.</summary>
 List<(float score,int nth,Transform at,bool staffed,string kind)> TablesBy1(Vector3 p,Transform eye){
  close1.Clear();int nth=-1;var view=eye.forward;view.y=0;view.Normalize();
  foreach(var (kind,at,staffed) in floor.tables){
   nth++;var d=at.position-p;if(Mathf.Abs(d.y)>2)continue;d.y=0;float far=d.magnitude,reach=far;if(staffed&&floor.Hands.TryGetValue(at,out var hand)&&hand){var h=hand.position-p;h.y=0;if(h.magnitude+.7f<reach){reach=h.magnitude+.7f;d=h;}}
   if(reach>(staffed?2.9f:2.65f))continue;close1.Add((reach-1.4f*Vector3.Dot(view,d.normalized),nth,at,staffed,kind));}
  close1.Sort((a,b)=>a.score.CompareTo(b.score));return close1;
 }
 IEnumerable<(int nth,Transform at,bool staffed,string kind)> TablesBy(Vector3 p,Transform eye){foreach(var q in TablesBy1(p,eye))yield return (q.nth,q.at,q.staffed,q.kind);}
}
}
