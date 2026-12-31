using System.Collections.Generic;
using UnityEngine;
namespace Hustle {
/// <summary>I trucchi che si imparano vincendo e il modo in cui chi gioca prende bene, o male, com'è andata.</summary>
public partial class Street {
 /// <summary>Mani vinte per imparare ogni trucco: nome e a cosa serve.</summary>
 public static readonly (int won,string name,string text)[] Learned={(8,"Guarda là!","Premi 1 durante la mano: per un attimo nessuno ti fissa le dita"),(18,"La finta","Premi 2: i prossimi due scambi sono impossibili da seguire"),(30,"L'esca","Premi 3: lasci vincere questa mano, e alla prossima puntano il doppio")};
 bool Knows(int i)=>town&&town.sim.Done("won")>=Learned[i].won;
 bool lookUsed,feintUsed,bait;int feint,lastStake;float glancing;
 static readonly string[] hey={"Guarda là, un gabbiano!","Quello non è il Barone?","Le si è slacciata la scarpa"};
 List<(string,string)> Moves(){var l=new List<(string,string)>{("Q","Scambia la pallina")};if(Knows(0)&&!lookUsed)l.Add(("1",Learned[0].name));if(Knows(1)&&!feintUsed)l.Add(("2",Learned[1].name));if(Knows(2)&&Gig==0)l.Add(("3",Learned[2].name));l.Add(("Spazio","Fai scegliere"));return l;}
 bool Tricks(Controls input){
  if(game.Moves==0||game.Used||input.slot<1||input.slot>3||!Knows(input.slot-1))return false;
  if(input.slot==1&&!lookUsed){lookUsed=true;glancing=1.7f;npc.suspicion=Mathf.Min(1,npc.suspicion+.12f);town.crowd.Say(player.transform,hey[draw.Next(hey.Length)]);feedback="Si è girato: adesso";flash=1.2f;Play(2);return true;}
  if(input.slot==2&&!feintUsed){feintUsed=true;feint=2;if(client==Client.InBorghese||client==Client.Attento&&draw.Next(6)==0)npc.suspicion=Mathf.Min(1,npc.suspicion+.3f);feedback="I prossimi due scambi non li segue nessuno";flash=1.4f;Play(5);return true;}
  if(input.slot==3&&Gig==0){bait=true;npc.See(game.Die);feedback="Lascialo vincere: tornerà col doppio";flash=1.6f;game.Finish();Play(7);age=0;return true;}
  return false;
 }
 /// <summary>Un amico fa la sceneggiata: chi gioca si gira dall'altra parte.</summary>
 public bool Dazzle(Vector3 from,float seconds){if(!player.seated||game==null||game.State!=Phase.FollowCups)return false;glancing=Mathf.Max(glancing,seconds);return true;}
 // ---------------------------------------------------------------- come la prende
 int mood;bool glad;float hopY;Quaternion headAdd=Quaternion.identity,spineAdd=Quaternion.identity;
 /// <summary>Toglie il gesto del fotogramma prima: la posa di base riparte pulita e niente si accumula.</summary>
 void Unfeel(){head.localRotation*=Quaternion.Inverse(headAdd);spine03.localRotation*=Quaternion.Inverse(spineAdd);headAdd=spineAdd=Quaternion.identity;}
 static readonly string[][] joy={new[]{"Ho vinto? Ho vinto!","Mai successo prima"},new[]{"Lo sapevo, era lì","Un'altra!"},new[]{"Metodo. Tutto metodo.","Visto? Basta guardare"},new[]{"Tenga pure il resto","Che spasso, questo borgo"},new[]{"Interessante","Mm."}},
  pain={new[]{"Ma era lì! Era LÌ!","Aspetti, mi ero distratto"},new[]{"Come hai fatto?","Rifallo. Piano."},new[]{"Non è possibile","Ricontrollo i miei appunti"},new[]{"Bah, spiccioli","Divertente. Ancora."},new[]{"Notevole","Lo scriverò"}};static readonly string[] rageful={"Ti ho visto! La mano!","Ladro! L'ho visto coi miei occhi!","E questo cos'era?"};
 /// <summary>Sceglie la reazione una volta sola, a mano finita.</summary>
 void React(bool lost){glad=lost&&!game.Caught;mood=draw.Next(3);if(!town)return;int k=(int)client;if(game.Caught)town.crowd.Say(milo,rageful[draw.Next(3)]);else town.crowd.Say(milo,(glad?joy:pain)[k][draw.Next(2)]);if(glad)town.Applaud();}
 /// <summary>Esultanza, disperazione o rabbia, con tutto il corpo. Si somma alla posa di base.</summary>
 void Feel(float dt,bool end){
  float e=end&&age>.55f?Mathf.SmoothStep(0,1,(age-.55f)*4)*Mathf.SmoothStep(1,0,(age-2.9f)*2):0,t=age;hopY=0;if(e<=0)return;void Head(float x,float y){headAdd=Quaternion.Euler(x,y,0);head.localRotation*=headAdd;}void Spine(float x,float y,float z){spineAdd=Quaternion.Euler(x,y,z);spine03.localRotation*=spineAdd;}
  void Arm(int i,float x,float y,float z,float bend){arms[i].localRotation=Quaternion.Slerp(arms[i].localRotation,Quaternion.Euler(x,y,z),e);elbows[i].localRotation=Quaternion.Slerp(elbows[i].localRotation,Quaternion.Euler(-bend,0,0),e);}
  if(game.Caught){for(int i=0;i<2;i++)Arm(i,i==1?-78+6*Mathf.Sin(t*17):-20,i==1?-6:14,(i*2-1)*(i==1?6:26),i==1?6:86);Spine(13*e,0,0);return;}
  if(glad){
   if(mood==0){hopY=Mathf.Abs(Mathf.Sin(t*7.5f))*.13f*e;for(int i=0;i<2;i++)Arm(i,-158,0,(i*2-1)*(14+8*Mathf.Sin(t*15)),12);}
   else if(mood==1){Arm(1,-96+34*Mathf.Abs(Mathf.Sin(t*8)),0,8,96);Arm(0,-12,0,-16,30);hopY=.03f*Mathf.Abs(Mathf.Sin(t*8))*e;}
   else{for(int i=0;i<2;i++)Arm(i,-52+26*Mathf.Sin(t*9+i*Mathf.PI),(1-i*2)*18,(i*2-1)*22,88);Spine(0,16*Mathf.Sin(t*9)*e,7*Mathf.Sin(t*4.5f)*e);hopY=.035f*Mathf.Abs(Mathf.Sin(t*9))*e;}
  }else{
   if(mood==0){for(int i=0;i<2;i++)Arm(i,-132,(1-i*2)*30,(i*2-1)*30,112);Head(16*e,12*Mathf.Sin(t*5)*e);}
   else if(mood==1){for(int i=0;i<2;i++)Arm(i,-38,0,(i*2-1)*(48+5*Mathf.Sin(t*6)),52);Head(-6*e,26*Mathf.Sin(t*6.5f)*e);Spine(-7*e,0,0);}
   else{for(int i=0;i<2;i++)Arm(i,6,0,(i*2-1)*3,4);Spine(24*e,0,0);Head(24*e,0);hopY=-.03f*e;}
  }
  body03.localPosition+=Vector3.up*hopY;
 }
}
}
