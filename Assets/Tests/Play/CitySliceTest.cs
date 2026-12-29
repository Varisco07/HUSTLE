using System.Collections;
using Hustle;
using Hustle.City;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

public class CitySliceTest
{
    Controls input;
    Street street;

    [UnityTest]
    public IEnumerator PlaysOneHandAndChangesAtmosphere()
    {
        yield return SceneManager.LoadSceneAsync("City_Slice");
        yield return new WaitForSeconds(0.5f);
        street = Object.FindAnyObjectByType<Street>();
        Assert.NotNull(street);
        street.player.Read = () => input;

        yield return WalkToTable();
        yield return Press(new Controls { use = true });
        yield return WaitForPhase(Phase.PlaceBet);
        yield return Press(new Controls { use = true });
        yield return WaitForPhase(Phase.FollowCups);
        yield return new WaitForSeconds(1.3f);

        input = new Controls { press = true, held = true, pointer = CupPoint(0) };
        yield return new WaitForSeconds(0.1f);
        input = new Controls { pointer = CupPoint(2) };
        yield return new WaitForSeconds(1);
        Assert.AreEqual(1, street.game.Moves);

        yield return Press(new Controls { jump = true });
        yield return WaitForPhase(Phase.ReactToResult);
        Assert.AreEqual(0, street.game.funds.Pot);
        yield return Press(new Controls { escape = true });
        yield return WaitForPhase(Phase.Idle);

        var atmosphere = Object.FindAnyObjectByType<CityAtmosphere>();
        atmosphere.Toggle();
        yield return new WaitForSeconds(atmosphere.blendSeconds + 0.3f);
        Assert.True(atmosphere.IsNight);
        Assert.AreEqual(1, atmosphere.nightVolume.weight, 0.01f);
    }

    IEnumerator WalkToTable()
    {
        input.move = Vector2.up;
        float limit = Time.time + 6;
        while (street.player.transform.position.z < -1.3f && Time.time < limit) yield return null;
        input = default;
        yield return new WaitForSeconds(0.3f);
        Assert.That(street.player.transform.position.z, Is.InRange(-1.9f, -0.5f));
    }

    IEnumerator Press(Controls controls)
    {
        input = controls;
        yield return null;
        input = default;
        yield return null;
    }

    IEnumerator WaitForPhase(Phase phase)
    {
        float limit = Time.time + 6;
        while (street.game.State != phase && Time.time < limit) yield return null;
        Assert.AreEqual(phase, street.game.State);
    }

    Vector2 CupPoint(int index) =>
        street.player.eye.WorldToScreenPoint(street.cups[index].position + Vector3.up * 0.07f);
}
