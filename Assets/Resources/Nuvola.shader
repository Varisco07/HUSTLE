// Nuvola: luce che avvolge, pancia in ombra, contorno che si scioglie nel cielo.
Shader "Hustle/Nuvola" {
 Properties { _BaseColor ("Tinta", Color) = (1,1,1,1) _EmissionColor ("Alone", Color) = (0,0,0,1) }
 SubShader {
  Tags { "Queue"="Transparent-80" "RenderType"="Transparent" }
  Pass {
   Cull Back ZWrite On ZTest LEqual Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   float4 _BaseColor, _EmissionColor, _MainLightPosition, _MainLightColor;
   struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; };
   struct v2f { float4 pos : SV_POSITION; float3 world : TEXCOORD0; float3 n : TEXCOORD1; float high : TEXCOORD2; };
   v2f vert (appdata v) {
    v2f o; float3 w = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz; float3 n = UnityObjectToWorldNormal(v.normal);
    // respiro lento, come vapore
    w += n * sin(w.x * .22 + w.z * .17 + _Time.y * .35) * .55;
    o.pos = mul(UNITY_MATRIX_VP, float4(w, 1)); o.world = w; o.n = n; o.high = v.vertex.y; return o;
   }
   float4 frag (v2f i) : SV_Target {
    float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.world), L = normalize(_MainLightPosition.xyz);
    float wrap = saturate(dot(n, L) * .5 + .5), top = saturate(n.y * .5 + .5);
    float3 shade = lerp(unity_AmbientSky.rgb * .9 + .06, float3(1,1,1), wrap * wrap);
    float3 col = _BaseColor.rgb * (shade * .72 + top * .24) + _EmissionColor.rgb + _MainLightColor.rgb * pow(1 - saturate(dot(n, v)), 3) * saturate(dot(-v, L)) * .35;
    float a = smoothstep(.02, .5, dot(n, v));
    return float4(col, a * .96);
   }
   ENDCG
  }
 }
}
