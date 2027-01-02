#if UNITY_EDITOR||UNITY_STANDALONE
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;
using Steamworks;
using UnityEngine;
namespace Hustle {
/// <summary>Un compagno raggiunto tramite i relay di Steam: stesse righe di testo della rete locale.</summary>
public sealed class SteamLine:Link {
 public readonly CSteamID Peer;readonly Queue<string> inbox=new Queue<string>();bool closed;readonly StringBuilder half=new StringBuilder();
 public SteamLine(CSteamID peer)=>Peer=peer;
 public override bool Closed=>closed;
 public override void Send(string line){
  if(closed)return;var data=Encoding.UTF8.GetBytes(line.Replace("\n"," ")+"\n");var id=new SteamNetworkingIdentity();id.SetSteamID(Peer);var pin=GCHandle.Alloc(data,GCHandleType.Pinned);
  try{var r=SteamNetworkingMessages.SendMessageToUser(ref id,pin.AddrOfPinnedObject(),(uint)data.Length,Constants.k_nSteamNetworkingSend_Reliable|Constants.k_nSteamNetworkingSend_AutoRestartBrokenSession,0);if(r==EResult.k_EResultNoConnection||r==EResult.k_EResultConnectFailed)closed=true;}finally{pin.Free();}
 }
 public void Receive(string text){foreach(char c in text){if(c=='\n'){if(inbox.Count<512)inbox.Enqueue(half.ToString());half.Clear();}else if(half.Length<Wire.Limit)half.Append(c);else{Dispose();return;}}}
 public override string Take()=>inbox.Count>0?inbox.Dequeue():null;
 public override void Dispose(){if(closed)return;closed=true;var id=new SteamNetworkingIdentity();id.SetSteamID(Peer);SteamNetworkingMessages.CloseSessionWithUser(ref id);}
}
/// <summary>Stanza Steam: crea, invita, entra. Senza Steam aperto resta spenta e si usa la rete locale.</summary>
public sealed class Steam:IDisposable {
 public struct Friend {public ulong Id,Lobby;public string Name;public bool Playing;}
 public bool On{get;private set;}
 /// <summary>Codice da dettare a voce per entrare nella stanza da qualunque posto.</summary>
 public string Code{get;private set;}="";
 /// <summary>Inviti ricevuti mentre il gioco è aperto.</summary>
 public readonly List<(ulong lobby,string from,float at)> Invites=new List<(ulong,string,float)>();
 CallResult<LobbyMatchList_t> search,watch;/// <summary>Partita aperta da chi ospita: serve a scoprire se un amico la sta già giocando.</summary>
 public string World="";/// <summary>Esito della ricerca di una partita già aperta: stanza (0 nessuna) e chi la ospita.</summary>
 public Action<ulong,string> Seen;
 /// <summary>C'è già qualcuno dentro questa partita?</summary>
 public void Watch(string world){if(!On){Seen?.Invoke(0,"");return;}SteamMatchmaking.AddRequestLobbyListStringFilter("game",Tag,ELobbyComparison.k_ELobbyComparisonEqual);SteamMatchmaking.AddRequestLobbyListStringFilter("world",world,ELobbyComparison.k_ELobbyComparisonEqual);SteamMatchmaking.AddRequestLobbyListDistanceFilter(ELobbyDistanceFilter.k_ELobbyDistanceFilterWorldwide);watch.Set(SteamMatchmaking.RequestLobbyList());}
 static Steam shared;
 /// <summary>Steam si accende una volta sola per tutta la durata del gioco: spegnerlo e riaccenderlo fra una scena e l'altra lo fa cadere.</summary>
 public static Steam Shared{get{if(shared==null||!shared.On){shared=new Steam();if(shared.On){Application.quitting-=Close;Application.quitting+=Close;}}return shared;}}
 static void Close(){shared?.Dispose();shared=null;}
 /// <summary>Chi usciva dalla scena non deve più ricevere nulla.</summary>
 /// <summary>Finché il gioco non ha il suo numero su Steam si usa quello di prova, che non ha obiettivi.</summary>
 const string AppId="480";
 /// <summary>Accende su Steam l'obiettivo di un traguardo: il nome è T più il suo posto nell'elenco, da T01 in poi.</summary>
 public void Award(string trophy){
  if(!On||AppId=="480")return;int i=Array.FindIndex(Fate.Trophies,t=>t.Name==trophy);if(i<0)return;
  try{if(SteamUserStats.SetAchievement("T"+(i+1).ToString("00")))SteamUserStats.StoreStats();}catch(Exception e){Debug.Log("Obiettivo non inviato: "+e.Message);}
 }
 public void Detach(){Quit();Arrived=Reached=null;Failed=null;Leaving=null;Seen=null;Invites.Clear();}
 public string Problem{get;private set;}
 /// <summary>Nuovo arrivato nella stanza ospitata, oppure collegamento all'host dopo un invito accettato.</summary>
 public Action<Link> Arrived,Reached;public Action<string> Failed;public Action Leaving;
 const string Tag="HUSTLE07";CSteamID room;bool owner;ulong wanted;
 readonly Dictionary<ulong,SteamLine> lines=new Dictionary<ulong,SteamLine>();readonly IntPtr[] mail=new IntPtr[32];readonly List<IDisposable> hooks=new List<IDisposable>();readonly List<Friend> friends=new List<Friend>();float listed=-99;
 public Steam(){
  try{
   // funziona anche se l'eseguibile parte da un'altra cartella
   Environment.SetEnvironmentVariable("SteamAppId",AppId);Environment.SetEnvironmentVariable("SteamGameId",AppId);
   var r=SteamAPI.InitEx(out string why);if(r!=ESteamAPIInitResult.k_ESteamAPIInitResult_OK){Problem="Apri Steam per invitare gli amici";Debug.Log("Steam non attivo: "+why);return;}
   On=true;Private();SteamNetworkingUtils.InitRelayNetworkAccess();
   hooks.Add(Callback<LobbyCreated_t>.Create(e=>{if(e.m_eResult!=EResult.k_EResultOK){Failed?.Invoke("Steam non ha creato la stanza");return;}room=new CSteamID(e.m_ulSteamIDLobby);owner=true;SteamMatchmaking.SetLobbyData(room,"game",Tag);const string set="ABCDEFGHJKLMNPQRSTUVWXYZ23456789";var dice=new System.Random();Code="";for(int i=0;i<5;i++)Code+=set[dice.Next(set.Length)];SteamMatchmaking.SetLobbyData(room,"code",Code);SteamMatchmaking.SetLobbyData(room,"world",World);SteamMatchmaking.SetLobbyData(room,"boss",SteamFriends.GetPersonaName());SteamMatchmaking.SetLobbyJoinable(room,true);SteamFriends.SetRichPresence("connect","+connect_lobby "+room.m_SteamID);}));
   hooks.Add(Callback<LobbyInvite_t>.Create(e=>{var who=SteamFriends.GetFriendPersonaName(new CSteamID(e.m_ulSteamIDUser));Invites.RemoveAll(q=>q.lobby==e.m_ulSteamIDLobby);Invites.Add((e.m_ulSteamIDLobby,who,Time.unscaledTime));}));
   hooks.Add(Callback<GameRichPresenceJoinRequested_t>.Create(e=>{var q=e.m_rgchConnect.Split(' ');if(q.Length>1&&ulong.TryParse(q[q.Length-1],out ulong id))Join(id);}));
   search=CallResult<LobbyMatchList_t>.Create((e,fail)=>{if(fail||e.m_nLobbiesMatching==0){Failed?.Invoke("Nessuna stanza con questo codice");return;}Join(SteamMatchmaking.GetLobbyByIndex(0).m_SteamID);});
   watch=CallResult<LobbyMatchList_t>.Create((e,fail)=>{if(fail||e.m_nLobbiesMatching==0){Seen?.Invoke(0,"");return;}var id=SteamMatchmaking.GetLobbyByIndex(0);Seen?.Invoke(id.m_SteamID,SteamMatchmaking.GetLobbyData(id,"boss"));});
   hooks.Add(Callback<LobbyEnter_t>.Create(Entered));
   hooks.Add(Callback<GameLobbyJoinRequested_t>.Create(e=>Join(e.m_steamIDLobby.m_SteamID)));
   hooks.Add(Callback<LobbyChatUpdate_t>.Create(e=>{if(e.m_ulSteamIDLobby!=room.m_SteamID)return;bool gone=(e.m_rgfChatMemberStateChange&(uint)EChatMemberStateChange.k_EChatMemberStateChangeEntered)==0;if(gone&&lines.TryGetValue(e.m_ulSteamIDUserChanged,out var l)){l.Dispose();lines.Remove(e.m_ulSteamIDUserChanged);}}));
   hooks.Add(Callback<SteamNetworkingMessagesSessionRequest_t>.Create(e=>{var id=e.m_identityRemote;if(Member(id.GetSteamID()))SteamNetworkingMessages.AcceptSessionWithUser(ref id);}));
   hooks.Add(Callback<SteamNetworkingMessagesSessionFailed_t>.Create(e=>{var id=e.m_info.m_identityRemote.GetSteamID64();if(lines.TryGetValue(id,out var l)){l.Dispose();lines.Remove(id);}}));
   var args=Environment.GetCommandLineArgs();int at=Array.IndexOf(args,"+connect_lobby");if(at>=0&&at+1<args.Length&&ulong.TryParse(args[at+1],out ulong lobby))wanted=lobby;
  }catch(Exception e) when(e is DllNotFoundException||e is EntryPointNotFoundException||e is InvalidOperationException||e is BadImageFormatException){On=false;Problem="Steam non disponibile su questo computer";Debug.Log("Steam: "+e.Message);}
 }
 /// <summary>Si passa sempre dai server di Steam: nessuno riceve l'indirizzo di casa degli altri.</summary>
 static void Private(){var off=GCHandle.Alloc(0,GCHandleType.Pinned);try{SteamNetworkingUtils.SetConfigValue(ESteamNetworkingConfigValue.k_ESteamNetworkingConfig_P2P_Transport_ICE_Enable,ESteamNetworkingConfigScope.k_ESteamNetworkingConfig_Global,IntPtr.Zero,ESteamNetworkingConfigDataType.k_ESteamNetworkingConfig_Int32,off.AddrOfPinnedObject());}finally{off.Free();}}
 bool Member(CSteamID who){if(!room.IsValid())return false;for(int i=0;i<SteamMatchmaking.GetNumLobbyMembers(room);i++)if(SteamMatchmaking.GetLobbyMemberByIndex(room,i)==who)return true;return false;}
 public void Host(){if(!On)return;Quit();SteamMatchmaking.CreateLobby(ELobbyType.k_ELobbyTypePublic,4);}
 public void Find(string code){if(!On)return;SteamMatchmaking.AddRequestLobbyListStringFilter("game",Tag,ELobbyComparison.k_ELobbyComparisonEqual);SteamMatchmaking.AddRequestLobbyListStringFilter("code",code.Trim().ToUpperInvariant(),ELobbyComparison.k_ELobbyComparisonEqual);SteamMatchmaking.AddRequestLobbyListDistanceFilter(ELobbyDistanceFilter.k_ELobbyDistanceFilterWorldwide);search.Set(SteamMatchmaking.RequestLobbyList());}
 public void Join(ulong lobby){Invites.RemoveAll(q=>q.lobby==lobby);if(!On)return;Leaving?.Invoke();Quit();SteamMatchmaking.JoinLobby(new CSteamID(lobby));}
 void Entered(LobbyEnter_t e){
  var id=new CSteamID(e.m_ulSteamIDLobby);if(owner&&id==room)return;
  if(e.m_EChatRoomEnterResponse!=(uint)EChatRoomEnterResponse.k_EChatRoomEnterResponseSuccess){Failed?.Invoke("La stanza non è più aperta");return;}
  if(SteamMatchmaking.GetLobbyData(id,"game")!=Tag){SteamMatchmaking.LeaveLobby(id);Failed?.Invoke("Quella stanza è di un altro gioco o di un'altra versione");return;}
  room=id;owner=false;Code=SteamMatchmaking.GetLobbyData(id,"code");var boss=SteamMatchmaking.GetLobbyOwner(id);if(boss==SteamUser.GetSteamID()){Failed?.Invoke("Sei già tu a ospitare questa stanza");return;}var l=new SteamLine(boss);lines[boss.m_SteamID]=l;Reached?.Invoke(l);
 }
 /// <summary>Amici in linea, prima chi sta già giocando. L'elenco si aggiorna ogni pochi secondi.</summary>
 public List<Friend> Friends(){
  if(!On||Time.unscaledTime-listed<4)return friends;listed=Time.unscaledTime;friends.Clear();int n=SteamFriends.GetFriendCount(EFriendFlags.k_EFriendFlagImmediate);
  for(int i=0;i<n;i++){var f=SteamFriends.GetFriendByIndex(i,EFriendFlags.k_EFriendFlagImmediate);if(SteamFriends.GetFriendPersonaState(f)==EPersonaState.k_EPersonaStateOffline)continue;friends.Add(new Friend{Id=f.m_SteamID,Name=SteamFriends.GetFriendPersonaName(f),Playing=SteamFriends.GetFriendGamePlayed(f,out var g),Lobby=g.m_steamIDLobby.IsLobby()&&g.m_steamIDLobby!=room?g.m_steamIDLobby.m_SteamID:0});}
  friends.Sort((a,b)=>a.Playing!=b.Playing?(a.Playing?-1:1):string.Compare(a.Name,b.Name,StringComparison.OrdinalIgnoreCase));return friends;
 }
 public bool Invite(ulong id)=>On&&owner&&room.IsValid()&&SteamMatchmaking.InviteUserToLobby(room,new CSteamID(id));
 public string Persona=>On?SteamFriends.GetPersonaName():"";
 public void Tick(){
  if(!On)return;SteamAPI.RunCallbacks();Invites.RemoveAll(q=>Time.unscaledTime-q.at>60);if(wanted!=0){ulong w=wanted;wanted=0;Join(w);}
  int n;while((n=SteamNetworkingMessages.ReceiveMessagesOnChannel(0,mail,mail.Length))>0){for(int i=0;i<n;i++){
   var m=SteamNetworkingMessage_t.FromIntPtr(mail[i]);var from=m.m_identityPeer.GetSteamID();string text=null;if(m.m_cbSize>0&&m.m_cbSize<65536){var data=new byte[m.m_cbSize];Marshal.Copy(m.m_pData,data,0,data.Length);text=Encoding.UTF8.GetString(data);}SteamNetworkingMessage_t.Release(mail[i]);
   if(text==null)continue;if(!lines.TryGetValue(from.m_SteamID,out var l)||l.Closed){if(!owner||!Member(from))continue;l=new SteamLine(from);lines[from.m_SteamID]=l;Arrived?.Invoke(l);}l.Receive(text);}if(n<mail.Length)break;}
 }
 public void Quit(){foreach(var l in lines.Values)l.Dispose();lines.Clear();if(On&&room.IsValid())SteamMatchmaking.LeaveLobby(room);room=CSteamID.Nil;owner=false;Code="";if(On)SteamFriends.ClearRichPresence();}
 public void Dispose(){if(!On)return;Quit();foreach(var h in hooks)h.Dispose();On=false;SteamAPI.Shutdown();}
}
}
#endif
