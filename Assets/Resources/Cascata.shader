// Cascata: strisce d'acqua a due velocità, bordi sfrangiati e schiuma dove salta.
Shader "Hustle/Cascata" {
 Properties { _BaseMap ("Riserva", 2D) = "white" {} }
 SubShader {
  Tags { "Queue"="Transparent-50" "RenderType"="Transparent" }
  Pass {
   Cull Back ZWrite On ZTest LEqual Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   sampler2D _BaseMap; float4 _MainLightPosition; float4 _MainLightColor;
   struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; };
   struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 world : TEXCOORD1; float3 n : TEXCOORD2; };
   v2f vert (appdata v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.uv; o.world = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz; o.n = UnityObjectToWorldNormal(v.normal); return o; }
   float hash (float2 p) { float3 q = frac(float3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
   float noise (float2 p) {
    float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    return lerp(lerp(hash(i), hash(i + float2(1,0)), f.x), lerp(hash(i + float2(0,1)), hash(i + float2(1,1)), f.x), f.y);
   }
   float4 frag (v2f i) : SV_Target {
    float t = _Time.y; float2 u = float2(i.uv.x, i.uv.y / .12); float steep = saturate(1 - i.n.y * 1.15);
    float speed = lerp(1.3, 4.2, steep);
    float s = noise(float2(u.x * 26, u.y * .55 + t * speed)) * .6 + noise(float2(u.x * 58 + 9, u.y * 1.1 + t * speed * 1.35)) * .4;
    float body = smoothstep(.34, .72, s), white = saturate(body * lerp(.55, 1, steep) + (1 - steep) * smoothstep(.62, .8, noise(float2(u.x * 9, u.y * 1.6 + t * speed))) * .8);
    float foot = smoothstep(1.4, -1.2, i.world.y);
    white = saturate(white + foot * .55);
    float3 col = lerp(float3(.13,.44,.55), float3(.94,.98,1), white);
    float3 L = normalize(_MainLightPosition.xyz); float3 light = unity_AmbientSky.rgb * .9 + _MainLightColor.rgb * (.22 + .4 * saturate(dot(normalize(i.n), L)));
    col *= light;
    float edge = abs(i.uv.x) * 4.5; float a = saturate(1.35 - smoothstep(.62, 1.12, edge / lerp(2.2, 5.6, saturate((21 - i.world.y) / 22)) + (noise(float2(u.x * 14, u.y * 1.3 + t * speed)) - .5) * .42));
    clip(a - .08);
    float z = -UnityWorldToViewPos(i.world).z; float fog = saturate(z * unity_FogParams.z + unity_FogParams.w);
    return float4(lerp(unity_FogColor.rgb, col, fog), a * lerp(.86, 1, white));
   }
   ENDCG
  }
 }
}
