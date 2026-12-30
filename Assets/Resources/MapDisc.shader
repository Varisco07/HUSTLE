// Minimappa: ritaglio tondo di una mappa ruotata attorno al giocatore, calcolato dalla scheda video a ogni fotogramma.
Shader "Hustle/MapDisc" {
 Properties { _MainTex ("Mappa", 2D) = "white" {} _At ("Centro", Vector) = (.5,.5,0,0) _Span ("Ampiezza", Vector) = (.1,.1,0,0) _Turn ("Seno e coseno", Vector) = (0,1,0,0) }
 SubShader {
  Tags { "Queue"="Overlay" "RenderType"="Transparent" }
  Cull Off ZWrite Off ZTest Always Blend SrcAlpha OneMinusSrcAlpha
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _MainTex; float4 _At, _Span, _Turn;
   struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
   v2f vert (appdata_img v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord * 2 - 1; return o; }
   fixed4 frag (v2f i) : SV_Target {
    float r = length(i.uv), w = fwidth(r) * 1.2;
    float2 q = float2(i.uv.x * _Turn.y + i.uv.y * _Turn.x, -i.uv.x * _Turn.x + i.uv.y * _Turn.y);
    float2 m = _At.xy + q * _Span.xy;
    fixed3 c = tex2D(_MainTex, m).rgb;
    float inside = step(0, m.x) * step(m.x, 1) * step(0, m.y) * step(m.y, 1);
    c = lerp(fixed3(.05,.08,.07), c, inside) * (1 - .28 * smoothstep(.72, 1, r));
    return fixed4(c, 1 - smoothstep(1 - w, 1, r));
   }
   ENDCG
  }
 }
}
