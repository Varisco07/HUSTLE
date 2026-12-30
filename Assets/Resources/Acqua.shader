// Acqua della baia: bassi chiari, fondo scuro, riflessi a rete, schiuma che lambisce la riva. Un solo passaggio, senza varianti.
Shader "Hustle/Acqua" {
 Properties { _Shore ("Distanza dalla riva", 2D) = "white" {} _Area ("Area coperta", Vector) = (55,-64,90,128) }
 SubShader {
  Tags { "Queue"="Transparent-60" "RenderType"="Transparent" }
  Pass {
   Cull Back ZWrite On ZTest LEqual
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   sampler2D _Shore; float4 _Area; float4 _MainLightPosition; float4 _MainLightColor;
   struct v2f { float4 pos : SV_POSITION; float3 world : TEXCOORD0; };
   v2f vert (float4 vertex : POSITION) { v2f o; o.pos = UnityObjectToClipPos(vertex); o.world = mul(unity_ObjectToWorld, float4(vertex.xyz, 1)).xyz; return o; }
   float hash (float2 p) { float3 q = frac(float3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
   float noise (float2 p) {
    float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    return lerp(lerp(hash(i), hash(i + float2(1,0)), f.x), lerp(hash(i + float2(0,1)), hash(i + float2(1,1)), f.x), f.y);
   }
   float swell (float2 p, float t) { return noise(p * .55 + float2(t * .5, t * .22)) * .6 + noise(p * 1.45 - float2(t * .42, -t * .6)) * .28 + noise(p * 3.6 + float2(-t * .8, t * .5)) * .12; }
   float4 frag (v2f i) : SV_Target {
    float t = _Time.y; float2 p = i.world.xz; float3 view = _WorldSpaceCameraPos - i.world; float dist = length(view); view /= dist;
    float e = .12, h = swell(p, t), fade = saturate(1 - dist / 140);
    float3 n = normalize(float3((h - swell(p + float2(e, 0), t)) * 1.5 * fade, e * 2.2, (h - swell(p + float2(0, e), t)) * 1.5 * fade));
    float d = tex2D(_Shore, (p - _Area.xy) / _Area.zw).r * 14;
    float wob = noise(p * .8 + t * .15) * 1.3;
    float3 col = lerp(float3(.20,.62,.60), float3(.055,.36,.46), smoothstep(.2, 4.2, d + wob * .8));
    col = lerp(col, float3(.018,.17,.30), smoothstep(3.6, 12, d + wob));
    // rete di luce: due disegni che scorrono in senso opposto
    float a = noise(p * .62 + float2(t * .13, t * .06)), b = noise(p * .62 - float2(t * .10, -t * .09) + 17.3);
    float web = smoothstep(.055, 0, abs(a - b)) * smoothstep(9, 1, d) * fade;
    col += web * float3(.16,.26,.25);
    float3 L = normalize(_MainLightPosition.xyz); float up = saturate(L.y * 1.6);
    float3 light = unity_AmbientSky.rgb * .85 + _MainLightColor.rgb * up * .55;
    col *= light;
    float fres = pow(1 - saturate(dot(n, view)), 4);
    float3 sky = lerp(unity_FogColor.rgb, unity_AmbientSky.rgb, .45);
    col = lerp(col, sky * 1.05, saturate(.05 + fres * .72));
    float spec = pow(saturate(dot(n, normalize(L + view))), 260);
    col += _MainLightColor.rgb * spec * 1.7;
    // schiuma: un orlo fermo e due onde che arrivano e si sciolgono
    float w = noise(p * 1.9 + t * .2), wave = frac(d * .42 + t * .11 + w * .16);
    float foam = smoothstep(.55, .28, d + (w - .5) * .7) + smoothstep(.80, .93, wave) * smoothstep(1.0, .95, wave) * smoothstep(3.6, .5, d) * step(.36, w);
    col = lerp(col, float3(.93,.97,.97) * light * 1.15, saturate(foam) * .86);
    float z = -UnityWorldToViewPos(i.world).z; float fog = saturate(z * unity_FogParams.z + unity_FogParams.w);
    return float4(lerp(unity_FogColor.rgb, col, fog), 1);
   }
   ENDCG
  }
 }
}
