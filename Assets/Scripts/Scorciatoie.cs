using System;
using System.IO;
using System.Linq;
using UnityEngine;
namespace Hustle {
/// <summary>Tasti e pannello della modalità sviluppatore.</summary>
public partial class Town {
 bool devRich=true,devSafe;int devRate=1;float devIn;string devSaid;float devSaidAge=9;
 static readonly string[] skies={"Cielo vero","Sereno","Nuvoloso","Pioggia","Temporale","Nebbia"};
 void DevGo(Vector3 p,float yaw){if(panel!=null)Close();if(map){map=false;player.busy=driving;}if(driving)Leave();player.Teleport(p+Vector3.up*.3f,yaw);}
 void DevTick(Controls c,float dt){
  if(!Dev.On||Lobbying)return;devSaidAge+=Time.unscaledDeltaTime;
  if(c.dev==1){if(panel=="dev")Close();else if(panel==null&&!map&&!phone.Open&&!player.seated&&!player.busy)Show("dev");}
  if(c.dev==2&&!driving&&!player.busy){player.Fly(!player.flying);devSaid=player.flying?"Si vola: Spazio sale, Ctrl scende, Maiusc accelera, rotella cambia velocità":"A terra";devSaidAge=0;}
  if(c.dev==3){if(way.HasValue){var w=way.Value;DevGo(new Vector3(w.x,City.Ground(w.x,w.z),w.z),player.transform.eulerAngles.y);way=null;}else{devSaid="Prima metti un segnaposto sulla mappa";devSaidAge=0;}}
  if(c.dev==4)street.hideHud=!street.hideHud;
  if(c.dev==5)DevNote();
  if((devIn-=dt)<0){devIn=.5f;if(devRich&&(sim.Cash<Sim.DevMoney/2||sim.Shared&&sim.Bank<Sim.DevMoney/2))Send("dev soldi");if(devSafe){health=100;if(sim.Heat>.02f||sim.Raid!=null)Send("dev calma");}}
  if(devRate>1&&!coop.Guest&&!player.paused)for(float left=Mathf.Min(6,dt*(devRate-1));left>0;left-=.5f)sim.Tick(Mathf.Min(.5f,left));
 }
 /// <summary>Foto più il punto esatto: si mandano così, e si sa subito dove guardare.</summary>
 void DevNote(){
  try{string dir=Path.Combine(Application.persistentDataPath,"segnalazioni");Directory.CreateDirectory(dir);string id=DateTime.Now.ToString("MMdd_HHmmss");ScreenCapture.CaptureScreenshot(Path.Combine(dir,id+".png"));File.AppendAllText(Path.Combine(dir,"note.txt"),id+".png  "+Place1()+"  sguardo "+Mathf.RoundToInt(player.transform.eulerAngles.y)+"\r\n");devSaid="Foto salvata con la posizione: "+id+".png";}
  catch(Exception e) when(e is IOException||e is UnauthorizedAccessException){devSaid="Foto non salvata: "+e.Message;}devSaidAge=0;
 }
 void DevHud(){
  if(!Dev.On||panel=="dev")return;var p=Here;string s="SVILUPPATORE   F1 pannello   F2 "+(player.flying?"atterra":"vola")+"   F3 al segnaposto   F4 nascondi scritte   F5 foto      x "+Mathf.RoundToInt(p.x)+"  z "+Mathf.RoundToInt(p.z);
  float w=Ui.Measure(s,12,true)+28;Ui.Panel((Ui.W-w)/2,Ui.H-24,w,22,Ui.A(Ui.Night,.72f),8);Ui.Text((Ui.W-w)/2,Ui.H-25,s,12,Ui.Soft,true,TextAnchor.MiddleCenter,w,false);
  if(devSaidAge<4&&devSaid!=null){float q=Ui.Measure(devSaid,15,true)+36;Ui.Panel((Ui.W-q)/2,150,q,30,Ui.A(Ui.Night,.9f),10);Ui.Text((Ui.W-q)/2,150,devSaid,15,Ui.Gold,true,TextAnchor.MiddleCenter,q,false);}
 }
 void DevPage(){
  Window("Sviluppatore","Scorciatoie di prova  ·  le partite di qui non toccano quelle normali",1240,690,1);float x=px+34,y=py;int i=0;
  void Place(string name,Vector3 at,float yaw){if(Ui.Button(x+i%4*205,y+28+i/4*38,197,33,name,true,null,13)){DevGo(at,yaw);}i++;}
  Ui.Text(x,y,"Vai a",16,Ui.Gold,true);Place("Porta del molo",BlueDoor+new Vector3(-1.6f,0,0),90);Place("Vecchio magazzino",D1(new Vector3(0,0,-4)),238);
  foreach(var q in city.plan.places){string n=Venues.Find(q.id)?.Name??(string.IsNullOrWhiteSpace(q.title)?q.id:q.title.Replace("\n"," "));var b=Before(q.id,0,2.6f);Place(Ui.Limit1(char.ToUpperInvariant(n[0])+n.Substring(1).ToLowerInvariant(),22),b,q.r);}
  foreach(var f in city.plan.finds)Place(f.id,new Vector3(f.x,City.Ground(f.x,f.z-f.reach),f.z-f.reach),0);
  float r=px+870,c=336;y=py;void Row(string title){Ui.Text(r,y,title,16,Ui.Gold,true);y+=28;}
  bool B(int k,int of,string s,bool on=false,bool can=true){float w=(c-(of-1)*8f)/of;bool hit=Ui.Button(r+k*(w+8),y,w,34,s,can,on?Ui.Gold:(Color?)null,13);if(k==of-1)y+=42;return hit;}
  Row("Soldi e partita");
  if(B(0,2,devRich?"Soldi infiniti: sì":"Soldi infiniti: no",devRich))devRich=!devRich;if(B(1,2,"Azzera i soldi")){devRich=false;Send("dev zero");}
  if(B(0,2,"Prossimo locale"))Send("dev locale");if(B(1,2,"Tutti i locali"))Send("dev locali");
  if(B(0,2,"Salta la missione",false,sim.Current!=null))Send("dev missione");if(B(1,2,"Riempi i tavoli di fiches"))Send("dev fiches");
  if(B(0,3,"Livello 10"))Send("dev livello 10");if(B(1,3,"Livello 30"))Send("dev livello 30");if(B(2,3,"Livello 50"))Send("dev livello 50");
  if(B(0,1,devSafe?"Niente botte né polizia: sì":"Niente botte né polizia: no",devSafe))devSafe=!devSafe;
  y+=6;Row("Tempo  ·  giorno "+sim.Day+", "+(int)(sim.Minute/60)+":"+((int)sim.Minute%60).ToString("00"));
  var hours=new[]{("Alba",6),("Mezzogiorno",12),("Tramonto",19),("Notte",23)};for(int k=0;k<4;k++)if(B(k,4,hours[k].Item1))Send("dev ora "+hours[k].Item2);
  var rates=new[]{1,10,60};for(int k=0;k<3;k++)if(B(k,3,"Tempo x"+rates[k],devRate==rates[k],!coop.Guest))devRate=rates[k];
  for(int k=0;k<6;k++)if(B(k%3,3,skies[k],Weather.Force==k-1))Weather.Force=k-1;
  if(B(0,2,"Giorno dopo"))Send("dev giorno");if(B(1,2,"Riapri i locali"))Send("dev riapri");
 }
}
}
