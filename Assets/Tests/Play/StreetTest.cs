using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using NUnit.Framework;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using Hustle;
public class StreetTest {
 [UnityTest] public IEnumerator StreetLoop(){
  Controls c=default; {
   yield return SceneManager.LoadSceneAsync("Prototype_Street");
   yield return new WaitForSeconds(.4f);
   var s=Object.FindAnyObjectByType<Street>();Assert.NotNull(s);
   Assert.AreEqual(3,s.cups.Length);var body=s.player.GetComponent<CharacterController>();
   for(int i=0;i<120&&!body.isGrounded;i++)yield return null;
   Assert.True(body.isGrounded,body.transform.position.ToString());
   int reads=0;s.player.Read=()=>{reads++;return c;};s.player.transform.rotation=Quaternion.identity;c.move=Vector2.up;yield return null;yield return null;
   yield return new WaitForSeconds(1.2f);
   c=default;yield return null;
   Assert.That(s.player.transform.position.z,Is.InRange(-1.9f,-.5f),body.transform.position+" reads "+reads+" dt "+Time.deltaTime);
   c=new Controls{use=true};yield return null;c=default;yield return new WaitForSeconds(2);
   Assert.AreEqual(Phase.PlaceBet,s.game.State);
   c=default;yield return null;
   c=new Controls{use=true};yield return null;c=default;yield return new WaitForSeconds(1.4f);
   Assert.AreEqual(Phase.FollowCups,s.game.State);
   Vector2 Point(int i)=>s.player.eye.WorldToScreenPoint(s.cups[i].position+Vector3.up*.07f);
   c=new Controls{press=true,held=true,pointer=Point(0)};yield return new WaitForSeconds(.1f);
   c=new Controls{pointer=Point(2)};yield return new WaitForSeconds(1);
   Assert.AreEqual(1,s.game.Moves);Assert.Greater(s.cups[0].position.x,0);
   c=new Controls{pulse=true};yield return null;c=default;yield return null;
   c=new Controls{pulse=true};yield return null;c=default;yield return null;
   Assert.False(s.game.Used);Assert.AreEqual(Phase.FollowCups,s.game.State);
   c=new Controls{jump=true};yield return null;c=default;yield return new WaitForSeconds(1.6f);
   Assert.AreEqual(Phase.ReactToResult,s.game.State);Assert.AreEqual(0,s.game.funds.Pot);
   c=new Controls{escape=true};yield return null;c=default;yield return new WaitForSeconds(1.5f);
   Assert.AreEqual(Phase.Idle,s.game.State);
   foreach(Street.Outfit outfit in System.Enum.GetValues(typeof(Street.Outfit))){
    s.Dress(outfit);yield return null;Assert.AreEqual(outfit.ToString(),s.GuestName);
   }
   c=new Controls{escape=true};yield return null;c=default;yield return null;
   Assert.True(s.player.paused);Assert.AreEqual(0,Time.timeScale);
   s.menuPage=1;c=new Controls{escape=true};yield return null;c=default;yield return null;
   Assert.AreEqual(0,s.menuPage);Assert.True(s.player.paused);
   c=new Controls{escape=true};yield return null;c=default;yield return null;
   Assert.False(s.player.paused);Assert.AreEqual(1,Time.timeScale);
  }
 }
}
