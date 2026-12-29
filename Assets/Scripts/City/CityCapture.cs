using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Hustle.City
{
    /// <summary>Windows player check started with -cityQA: fixed views, one real hand, frame times, then quits.</summary>
    public class CityCapture : MonoBehaviour
    {
        const float MeasureSeconds = 12;

        string folder;
        Street street;
        Walker player;
        CityAtmosphere atmosphere;
        Controls input;

        [RuntimeInitializeOnLoadMethod]
        static void Boot()
        {
            if (Application.isEditor || Array.IndexOf(Environment.GetCommandLineArgs(), "-cityQA") < 0) return;
            new GameObject("City capture").AddComponent<CityCapture>();
        }

        IEnumerator Start()
        {
            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;
            folder = Path.GetFullPath(Path.Combine(Application.dataPath, "../../../Logs/v04/player"));
            Directory.CreateDirectory(folder);
            yield return null;
            street = FindAnyObjectByType<Street>();
            atmosphere = FindAnyObjectByType<CityAtmosphere>();
            player = street.player;
            player.Read = () => input;
            yield return new WaitForSeconds(1.5f);

            yield return FixedViews("");
            yield return ToggleAtmosphere();
            yield return FixedViews("-notte");
            yield return ToggleAtmosphere();
            yield return PlayHand();
            yield return Measure("tramonto");
            yield return ToggleAtmosphere();
            yield return Measure("notte");
            Application.Quit();
        }

        IEnumerator ToggleAtmosphere()
        {
            atmosphere.Toggle();
            yield return new WaitForSeconds(atmosphere.blendSeconds + 0.8f);
        }

        IEnumerator FixedViews(string suffix)
        {
            var eye = player.eye;
            float fov = eye.fieldOfView;
            street.hideHud = true;
            player.enabled = false;
            yield return View("1-vicolo-casino", new Vector3(0, 1.69f, -9), new Vector3(1.4f, 3.4f, 10), 60);
            yield return View("3-lavanderia", new Vector3(2.2f, 1.75f, 13.6f), new Vector3(7.6f, 2, 4.5f), 60);
            yield return View("4-dall-alto", new Vector3(-13, 19, 1), new Vector3(4, 9, 40), 60);
            eye.transform.localPosition = Vector3.up * 1.65f;
            eye.transform.localRotation = Quaternion.identity;
            eye.fieldOfView = fov;
            player.enabled = true;
            street.hideHud = false;

            IEnumerator View(string name, Vector3 position, Vector3 target, float angle)
            {
                eye.transform.SetPositionAndRotation(position, Quaternion.LookRotation(target - position));
                eye.fieldOfView = angle;
                yield return Shot(name + suffix);
            }
        }

        IEnumerator Shot(string name)
        {
            yield return new WaitForSeconds(0.25f);
            ScreenCapture.CaptureScreenshot(Path.Combine(folder, name + ".png"));
            yield return new WaitForSeconds(0.3f);
        }

        IEnumerator Press(Controls controls)
        {
            input = controls;
            yield return null;
            input = default;
        }

        IEnumerator PlayHand()
        {
            yield return Shot("0-partenza-hud");
            input.move = Vector2.up;
            float limit = Time.time + 6;
            while (player.transform.position.z < -1.3f && Time.time < limit) yield return null;
            input = default;
            yield return new WaitForSeconds(0.3f);
            yield return Press(new Controls { use = true });
            yield return new WaitForSeconds(2.2f);
            yield return Shot("2-tavolino");
            yield return Press(new Controls { use = true });
            yield return new WaitForSeconds(1.4f);

            Vector2 CupPoint(int index) => player.eye.WorldToScreenPoint(street.cups[index].position + Vector3.up * 0.07f);
            input = new Controls { press = true, held = true, pointer = CupPoint(0) };
            yield return null;
            input = new Controls { held = true, pointer = CupPoint(2) };
            yield return Shot("5-mano-in-gioco");
            input.held = false;
            yield return new WaitForSeconds(1);
            yield return Press(new Controls { jump = true });
            yield return new WaitForSeconds(1.8f);
            yield return Shot("6-risultato");
            Debug.Log($"CITY HAND {street.game.State} moves {street.game.Moves} pot {street.game.funds.Pot}");
            yield return Press(new Controls { use = true });
            yield return new WaitForSeconds(2);
        }

        IEnumerator Measure(string label)
        {
            var frames = new List<float>();
            float start = Time.realtimeSinceStartup;
            while (Time.realtimeSinceStartup - start < MeasureSeconds)
            {
                float t = Time.realtimeSinceStartup - start;
                input.look.x = Mathf.Sin(t * 1.2f) * 130 * Time.deltaTime / player.sensitivity;
                input.move.y = Mathf.Sin(t * 1.6f) * 0.5f;
                yield return null;
                frames.Add(Time.unscaledDeltaTime);
            }
            input = default;
            frames.Sort();
            float total = 0;
            foreach (float frame in frames) total += frame;
            float onePercent = frames[Mathf.FloorToInt(frames.Count * 0.99f)];
            Debug.Log($"CITY FPS {label} | {SystemInfo.graphicsDeviceName} {Screen.width}x{Screen.height} | average {frames.Count / total:F0} | 1% low {1 / onePercent:F0} | minimum {1 / frames[^1]:F0}");
        }
    }
}
