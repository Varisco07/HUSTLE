using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;
using System.Text;
using UnityEngine;
namespace Hustle {
/// <summary>Le partite aperte nella stessa casa si trovano da sole: chi ospita si annuncia, chi cerca legge solo un nome. L'indirizzo non si vede mai.</summary>
public sealed class Vicini:IDisposable {
 public const int Port=27816;const string Tag="HUSTLE1";
 public sealed class Party {public string Name,Host;public int People;internal string where;internal float seen;}
 UdpClient socket;bool calling;float next;public readonly List<Party> Found=new List<Party>();
 void Open(bool call){
  if(socket!=null&&calling==call)return;Dispose();calling=call;
  try{socket=call?new UdpClient(0){EnableBroadcast=true}:new UdpClient();if(!call){socket.Client.SetSocketOption(SocketOptionLevel.Socket,SocketOptionName.ReuseAddress,true);socket.Client.Bind(new IPEndPoint(IPAddress.Any,Port));}}catch(SocketException){socket?.Close();socket=null;}
 }
 static string Clean(string s)=>(s??"").Replace(";"," ").Replace("\n"," ");
 /// <summary>Chi ospita: un annuncio ogni due secondi.</summary>
 public void Call(string name,string host,int people,float now){
  if(now<next)return;next=now+2;Open(true);if(socket==null)return;var b=Encoding.UTF8.GetBytes(Tag+";"+Clean(name)+";"+Clean(host)+";"+people);try{socket.Send(b,b.Length,new IPEndPoint(IPAddress.Broadcast,Port));}catch(SocketException){}catch(ObjectDisposedException){}
 }
 /// <summary>Chi cerca: raccoglie gli annunci e scorda chi tace da un po'.</summary>
 public void Listen(float now){
  if(socket==null&&now<next)return;next=now+3;Open(false);if(socket==null)return;
  try{while(socket.Available>0){var from=new IPEndPoint(IPAddress.Any,0);var a=Encoding.UTF8.GetString(socket.Receive(ref from)).Split(';');if(a.Length<4||a[0]!=Tag||a[1].Length>40||a[2].Length>20)continue;string at=from.Address.ToString();var p=Found.Find(q=>q.where==at);if(p==null){if(Found.Count>7)continue;Found.Add(p=new Party{where=at});}p.Name=a[1];p.Host=a[2];int.TryParse(a[3],out p.People);p.seen=now;}}catch(SocketException){}
  Found.RemoveAll(q=>now-q.seen>7);
 }
 public void Dispose(){socket?.Close();socket=null;}
}
}
