Shader "Hustle/Cielo" {
 // Cielo dipinto: sfumature larghe, sole con tre aloni ocra, arancio e vino al tramonto, luna e stelle di notte
 Properties {
  _Top ("Alto", Color) = (.36,.55,.78,1)
  _Mid ("Mezzo", Color) = (.66,.78,.86,1)
  _Low ("Orizzonte", Color) = (.93,.88,.76,1)
  _SunColor ("Sole", Color) = (1,.9,.66,1)
  _SunDir ("Direzione del sole", Vector) = (0,1,0,0)
  _Dusk ("Tramonto", Range(0,1)) = 0
  _Night ("Notte", Range(0,1)) = 0
  _Cover ("Nuvole", Range(0,1)) = 0
 }
 SubShader {
  Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
  Cull Off ZWrite Off
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   float4 _Top, _Mid, _Low, _SunColor, _SunDir;
   float _Dusk, _Night, _Cover;
   struct appdata { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct v2f { float4 pos : SV_POSITION; float3 dir : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
   v2f vert (appdata v) {
    v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    o.pos = UnityObjectToClipPos(v.vertex); o.dir = v.vertex.xyz; return o;
   }
   float hash (float3 p) { p = frac(p * .3183099 + .1); p *= 17.0; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
   float blot (float3 p) {
    float3 i = floor(p), f = frac(p); f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(lerp(hash(i), hash(i + float3(1,0,0)), f.x), lerp(hash(i + float3(0,1,0)), hash(i + float3(1,1,0)), f.x), f.y),
                lerp(lerp(hash(i + float3(0,0,1)), hash(i + float3(1,0,1)), f.x), lerp(hash(i + float3(0,1,1)), hash(i + float3(1,1,1)), f.x), f.y), f.z);
   }
   float4 frag (v2f i) : SV_Target {
    float3 d = normalize(i.dir);
    float n = blot(d * 5.0) * .65 + blot(d * 13.0) * .35;
    float h = d.y + (n - .5) * .05;
    float3 c = lerp(_Mid.rgb, _Top.rgb, smoothstep(.04, .62, h));
    c = lerp(_Low.rgb, c, smoothstep(-.03, .24, h));
    // sole e aloni a strisce, come sulla locandina
    float3 s = normalize(_SunDir.xyz);
    float a = acos(clamp(dot(d, s), -1.0, 1.0)) + (n - .5) * .006;
    float clear = 1.0 - _Cover;
    float e = .004;
    float3 gold = float3(.925, .69, .227), orange = float3(.84, .41, .165), wine = float3(.59, .157, .15);
    float rings = _Dusk * clear;
    c = lerp(c, wine, (1.0 - smoothstep(.40 - e, .40 + e, a)) * .34 * rings);
    c = lerp(c, orange, (1.0 - smoothstep(.29 - e, .29 + e, a)) * .46 * rings);
    c = lerp(c, gold, (1.0 - smoothstep(.185 - e, .185 + e, a)) * .64 * rings);
    c += _SunColor.rgb * exp(-a * 7.0) * .22 * clear * (1.0 - _Night);
    float disc = lerp(.036, .075, _Dusk);
    c = lerp(c, _SunColor.rgb * lerp(1.7, 1.15, _Dusk), (1.0 - smoothstep(disc - .003, disc + .003, a)) * clear * (1.0 - _Night));
    // luna piena e crateri, dalla parte opposta
    float3 m = normalize(float3(-.42, .52, .74));
    float b = acos(clamp(dot(d, m), -1.0, 1.0));
    float moon = 1.0 - smoothstep(.062, .066, b);
    float3 face = float3(.95, .91, .78) * (.86 + .2 * blot(d * 26.0));
    c = lerp(c, face, moon * smoothstep(.55, .95, _Night) * clear);
    c += float3(.5, .55, .75) * exp(-b * 9.0) * .16 * _Night * clear;
    // stelle rade, tonde, che tremolano piano
    float3 g = d * 46.0, q = floor(g), f = frac(g) - .5;
    float r = hash(q);
    float star = step(.965, r) * (1.0 - smoothstep(.05, .13, length(f + (r - .98) * 6.0))) * (.6 + .4 * sin(_Time.y * 1.7 + r * 90.0));
    c += star * _Night * clear * smoothstep(.02, .22, d.y) * (1.0 - moon) * float3(1.0, .95, .84);
    c *= .965 + .07 * n;
    return float4(c, 1.0);
   }
   ENDCG
  }
 }
 Fallback Off
}
