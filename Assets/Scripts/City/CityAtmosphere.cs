using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;

namespace Hustle.City
{
    /// <summary>Blends the whole scene between sunset and night. Never edits material assets.</summary>
    public class CityAtmosphere : MonoBehaviour
    {
        [Serializable]
        public struct Look
        {
            public Color skyTop, skyHorizon, fog;
            public Color ambientSky, ambientEquator, ambientGround;
            public Color sun;
            public float sunIntensity;
            public Vector3 sunAngles;
            public float fogStart, fogEnd, stars;
        }

        [Serializable]
        public struct Surface
        {
            public Material material;
            public Color dusk, night;
            public float duskSmoothness, nightSmoothness;
        }

        [Serializable]
        public struct Glow
        {
            public Material material;
            public Color color;
            public float dusk, night;
        }

        [Serializable]
        public struct Lamp
        {
            public Light light;
            public float dusk, night;
        }

        static readonly int TopColor = Shader.PropertyToID("_TopColor");
        static readonly int HorizonColor = Shader.PropertyToID("_HorizonColor");
        static readonly int Stars = Shader.PropertyToID("_Stars");
        static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        static readonly int HazeColor = Shader.PropertyToID("_HazeColor");
        static readonly int EmissionColor = Shader.PropertyToID("_EmissionColor");
        static readonly int Smoothness = Shader.PropertyToID("_Smoothness");

        public Look dusk, night;
        public Light sun;
        public Volume duskVolume, nightVolume;
        public ReflectionProbe reflections;
        public Material sky;
        public Surface[] surfaces;
        public Surface[] backdrops;
        public Glow[] glows;
        public Lamp[] lamps;
        public float blendSeconds = 1.6f;
        public Key toggleKey = Key.N;

        readonly Dictionary<Material, Material> copies = new();
        float amount;
        bool wantsNight;

        public bool IsNight => wantsNight;

        void Start()
        {
            Apply(0);
        }

        void Update()
        {
            var keyboard = Keyboard.current;
            if (Time.timeScale > 0 && keyboard != null && keyboard[toggleKey].wasPressedThisFrame) Toggle();

            float target = wantsNight ? 1 : 0;
            if (Mathf.Approximately(amount, target)) return;
            Apply(Mathf.MoveTowards(amount, target, Time.deltaTime / blendSeconds));
        }

        public void Toggle() => wantsNight = !wantsNight;

        public void Apply(float value)
        {
            if (copies.Count == 0) CopyMaterials();
            amount = value;
            float t = Mathf.SmoothStep(0, 1, value);
            ApplyEnvironment(t);
            ApplyMaterials(t);
            foreach (var lamp in lamps) lamp.light.intensity = Mathf.Lerp(lamp.dusk, lamp.night, t);
            duskVolume.weight = 1;
            nightVolume.weight = t;
            if (reflections && (value <= 0 || value >= 1)) reflections.RenderProbe();
        }

        void ApplyEnvironment(float t)
        {
            sun.color = Color.Lerp(dusk.sun, night.sun, t);
            sun.intensity = Mathf.Lerp(dusk.sunIntensity, night.sunIntensity, t);
            sun.transform.rotation = Quaternion.Slerp(Quaternion.Euler(dusk.sunAngles), Quaternion.Euler(night.sunAngles), t);
            RenderSettings.ambientSkyColor = Color.Lerp(dusk.ambientSky, night.ambientSky, t);
            RenderSettings.ambientEquatorColor = Color.Lerp(dusk.ambientEquator, night.ambientEquator, t);
            RenderSettings.ambientGroundColor = Color.Lerp(dusk.ambientGround, night.ambientGround, t);
            RenderSettings.fogColor = Color.Lerp(dusk.fog, night.fog, t);
            RenderSettings.fogStartDistance = Mathf.Lerp(dusk.fogStart, night.fogStart, t);
            RenderSettings.fogEndDistance = Mathf.Lerp(dusk.fogEnd, night.fogEnd, t);

            var skyCopy = copies[sky];
            skyCopy.SetColor(TopColor, Color.Lerp(dusk.skyTop, night.skyTop, t));
            skyCopy.SetColor(HorizonColor, Color.Lerp(dusk.skyHorizon, night.skyHorizon, t));
            skyCopy.SetFloat(Stars, Mathf.Lerp(dusk.stars, night.stars, t));
            RenderSettings.skybox = skyCopy;
        }

        void ApplyMaterials(float t)
        {
            foreach (var surface in surfaces)
            {
                var material = copies[surface.material];
                material.SetColor(BaseColor, Color.Lerp(surface.dusk, surface.night, t));
                material.SetFloat(Smoothness, Mathf.Lerp(surface.duskSmoothness, surface.nightSmoothness, t));
            }
            foreach (var backdrop in backdrops)
            {
                var material = copies[backdrop.material];
                material.SetColor(BaseColor, Color.Lerp(backdrop.dusk, backdrop.night, t));
                material.SetColor(HazeColor, RenderSettings.fogColor);
            }
            foreach (var glow in glows)
                copies[glow.material].SetColor(EmissionColor, glow.color.linear * Mathf.Lerp(glow.dusk, glow.night, t));
        }

        void CopyMaterials()
        {
            copies[sky] = new Material(sky);
            foreach (var surface in surfaces) copies[surface.material] = new Material(surface.material);
            foreach (var backdrop in backdrops) copies[backdrop.material] = new Material(backdrop.material);
            foreach (var glow in glows) copies[glow.material] = new Material(glow.material);

            foreach (var target in FindObjectsByType<Renderer>())
            {
                var materials = target.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < materials.Length; i++)
                {
                    if (!materials[i] || !copies.TryGetValue(materials[i], out var copy)) continue;
                    materials[i] = copy;
                    changed = true;
                }
                if (changed) target.sharedMaterials = materials;
            }
        }

        void OnDestroy()
        {
            if (!Application.isPlaying) return;
            foreach (var copy in copies.Values) Destroy(copy);
        }
    }
}
