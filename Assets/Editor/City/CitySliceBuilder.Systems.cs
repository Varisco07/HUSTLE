using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Hustle.City.Editing
{
    // Player, table and atmosphere.
    public static partial class CitySliceBuilder
    {
        const string DuskProfilePath = "Assets/Settings/CityDusk.asset";
        const string NightProfilePath = "Assets/Settings/CityNight.asset";

        static Walker BuildGameplay()
        {
            var player = new GameObject("Player") { layer = 2 };
            player.transform.position = new Vector3(0, 0.04f, -9);
            var walker = player.AddComponent<Walker>();
            player.GetComponent<CharacterController>().radius = 0.29f;

            var eye = new GameObject("Main Camera") { tag = "MainCamera" }.AddComponent<Camera>();
            eye.transform.SetParent(player.transform, false);
            eye.transform.localPosition = Vector3.up * 1.65f;
            eye.nearClipPlane = 0.03f;
            eye.farClipPlane = 600;
            eye.fieldOfView = 60;
            eye.allowHDR = true;
            eye.gameObject.AddComponent<AudioListener>();
            var data = eye.GetUniversalAdditionalCameraData();
            data.renderPostProcessing = true;
            data.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            walker.eye = eye;

            var table = CityKit.Prefab("Table", Vector3.zero);
            var street = table.gameObject.AddComponent<Street>();
            street.player = walker;
            street.milo = CityKit.Prefab("Milo", new Vector3(2, 0, 2), 180);
            street.milo.GetComponent<Renderer>().enabled = false;
            street.die = CityKit.Prefab("Die", new Vector3(0, 0.781f, 0));
            street.cups = new Transform[3];
            for (int i = 0; i < street.cups.Length; i++)
            {
                street.cups[i] = CityKit.Prefab("Cup", new Vector3((i - 1) * 0.28f, 0.781f, 0));
                street.cups[i].name = "Cup-" + i;
                var shell = street.cups[i].GetComponent<Renderer>();
                shell.sharedMaterials = shell.sharedMaterials.Select(material => material.name == "Brass" ? Cream : CityPalette.Matte("CupRed", "D8392E", 0.4f)).ToArray();
            }
            CityKit.Prefab("Note", new Vector3(-0.535f, 0.782f, 0.116f), -19).name = "Stake";
            return walker;
        }

        static void BuildAtmosphere(Transform world, Walker player)
        {
            var root = CityKit.Group("Atmosfera");
            var atmosphere = root.gameObject.AddComponent<CityAtmosphere>();

            var sun = new GameObject("Sole").AddComponent<Light>();
            sun.transform.SetParent(root, false);
            sun.type = LightType.Directional;
            sun.shadows = LightShadows.Soft;
            atmosphere.sun = sun;
            RenderSettings.sun = sun;

            atmosphere.dusk = new CityAtmosphere.Look
            {
                skyTop = CityPalette.Hex("7B86BC"), skyHorizon = CityPalette.Hex("F4C7A6"), fog = CityPalette.Hex("BCA8BF"),
                ambientSky = CityPalette.Hex("8C97C4"), ambientEquator = CityPalette.Hex("8E84A0"), ambientGround = CityPalette.Hex("5C5568"),
                sun = CityPalette.Hex("FFC38E"), sunIntensity = 2.7f, sunAngles = new Vector3(23, 58, 0),
                fogStart = 35, fogEnd = 400, stars = 0
            };
            atmosphere.night = new CityAtmosphere.Look
            {
                skyTop = CityPalette.Hex("0C1233"), skyHorizon = CityPalette.Hex("43306B"), fog = CityPalette.Hex("2C2856"),
                ambientSky = CityPalette.Hex("3A4580"), ambientEquator = CityPalette.Hex("3A3263"), ambientGround = CityPalette.Hex("231F3C"),
                sun = CityPalette.Hex("7F92E0"), sunIntensity = 0.45f, sunAngles = new Vector3(38, 40, 0),
                fogStart = 14, fogEnd = 260, stars = 1
            };

            atmosphere.sky = CityPalette.Sky();
            atmosphere.surfaces = new[]
            {
                Surface("Asphalt", "3D414F", "15182A", 0.18f, 0.8f),
                Surface("Pavement", "8E8A97", "4C4C6C", 0.12f, 0.45f)
            };
            atmosphere.backdrops = new[]
            {
                Surface("BackdropWoods", "5C7391", "1A2049", 0, 0),
                Surface("BackdropHills", "7682AC", "242858", 0, 0),
                Surface("BackdropMountains", "7C86B4", "2E2D66", 0, 0)
            };
            atmosphere.glows = new[]
            {
                Glow(NeonMagenta, "FF2E95", 1.5f, 2.2f), Glow(NeonCyan, "2CD3EA", 1.2f, 1.8f), Glow(NeonGold, "FF8E1A", 1.35f, 1.9f),
                Glow(NeonCyanSoft, "FFF0D0", 0.9f, 2.4f), Glow(WindowWarm, "FFA24A", 0.95f, 1.5f), Glow(Lampshade, "FFD9A0", 2, 4),
                Glow(CityPalette.Glowing("CasinoViolet", "5A2C91", 0.25f), "7A35C8", 0.3f, 0.65f),
                Glow(CityPalette.Glowing("GooseGold", "FFA82E", 0.5f), "FF9A24", 0.5f, 0.85f)
            };
            atmosphere.lamps = BuildLights(root);

            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.skybox = atmosphere.sky;

            atmosphere.duskVolume = Volume(root, "Volume tramonto", DuskProfilePath, 0, 0.12f, 0.32f, 10, 14, 0.18f);
            atmosphere.nightVolume = Volume(root, "Volume notte", NightProfilePath, 1, 0.3f, 0.55f, 12, 18, 0.26f);
            atmosphere.nightVolume.weight = 0;

            var probe = new GameObject("Riflessi").AddComponent<ReflectionProbe>();
            probe.transform.SetParent(root, false);
            probe.transform.position = new Vector3(0, 2.2f, 13);
            probe.size = new Vector3(70, 40, 70);
            probe.mode = ReflectionProbeMode.Realtime;
            probe.refreshMode = ReflectionProbeRefreshMode.ViaScripting;
            probe.timeSlicingMode = ReflectionProbeTimeSlicingMode.AllFacesAtOnce;
            probe.resolution = 256;
            probe.farClipPlane = 420;
            atmosphere.reflections = probe;
        }

        static CityAtmosphere.Surface Surface(string material, string dusk, string night, float duskSmoothness, float nightSmoothness) => new()
        {
            material = AssetDatabase.LoadAssetAtPath<Material>($"Assets/Art/City/Materials/{material}.mat"),
            dusk = CityPalette.Hex(dusk), night = CityPalette.Hex(night),
            duskSmoothness = duskSmoothness, nightSmoothness = nightSmoothness
        };

        static CityAtmosphere.Glow Glow(Material material, string hex, float dusk, float night) =>
            new() { material = material, color = CityPalette.Hex(hex), dusk = dusk, night = night };

        static CityAtmosphere.Lamp[] BuildLights(Transform root)
        {
            var lamps = new List<CityAtmosphere.Lamp>();
            void Add(Light light, float dusk, float night) =>
                lamps.Add(new CityAtmosphere.Lamp { light = light, dusk = dusk, night = night });

            foreach (var light in StreetLights) Add(light, 6, 34);
            Add(CityKit.PointLight(root, "Interno lavanderia", new Vector3(5.4f, 3.7f, 0.6f), "FFD29A", 9), 20, 26);
            Add(CityKit.PointLight(root, "Interno lavanderia est", new Vector3(9.4f, 3.7f, 0.6f), "FFD29A", 9), 18, 24);
            Add(CityKit.PointLight(root, "Vetrina sul vicolo", new Vector3(0.9f, 2.7f, 2), "FFE3CC", 6), 3.5f, 5);
            Add(CityKit.PointLight(root, "Lampada sul tavolino", new Vector3(-0.9f, 2.7f, -0.7f), "FFD8A8", 4.5f, true), 6, 9);
            Add(CityKit.PointLight(root, "Porta sul retro", new Vector3(2.2f, 2.5f, -4.2f), "FF3DA2", 4), 1.4f, 4);
            Add(CityKit.PointLight(root, "Vetrina alimentari", new Vector3(-12, 2, 18.8f), "FFC97E", 8), 6, 16);
            Add(CityKit.PointLight(root, "Insegna pegni", new Vector3(12, 3.6f, 18.6f), "FFB52E", 9), 4, 16);
            Add(CityKit.PointLight(root, "Insegna lavanderia", new Vector3(7.7f, 3.2f, 6.8f), "45E0F0", 7), 1.5f, 6);
            Add(CityKit.PointLight(root, "Bagliore casino", new Vector3(8.5f, 12, 72), "FF5BB0", 34), 90, 260);
            Add(CityKit.PointLight(root, "Ingresso casino", new Vector3(8.5f, 4, 76), "FFB52E", 22), 60, 180);
            return lamps.ToArray();
        }

        static Volume Volume(Transform root, string name, string path, float priority, float exposure, float bloomAmount,
            float contrast, float saturation, float vignetteAmount)
        {
            var volume = new GameObject(name).AddComponent<Volume>();
            volume.transform.SetParent(root, false);
            volume.isGlobal = true;
            volume.priority = priority;

            if (File.Exists(path)) AssetDatabase.DeleteAsset(path);
            var profile = ScriptableObject.CreateInstance<VolumeProfile>();
            AssetDatabase.CreateAsset(profile, path);
            T Effect<T>() where T : VolumeComponent
            {
                var effect = profile.Add<T>();
                effect.name = typeof(T).Name;
                AssetDatabase.AddObjectToAsset(effect, profile);
                return effect;
            }
            Effect<Tonemapping>().mode.Override(TonemappingMode.Neutral);
            var grading = Effect<ColorAdjustments>();
            grading.postExposure.Override(exposure);
            grading.contrast.Override(contrast);
            grading.saturation.Override(saturation);
            var bloom = Effect<Bloom>();
            bloom.threshold.Override(1.15f);
            bloom.intensity.Override(bloomAmount);
            bloom.scatter.Override(0.58f);
            var vignette = Effect<Vignette>();
            vignette.intensity.Override(vignetteAmount);
            vignette.smoothness.Override(0.5f);
            EditorUtility.SetDirty(profile);
            volume.sharedProfile = profile;
            return volume;
        }
    }
}
