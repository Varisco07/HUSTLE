Shader "Hustle/Backdrop"
{
    // Distant silhouettes: the haze is painted from the base upwards, so scene fog never erases them.
    Properties
    {
        _BaseColor ("Color", Color) = (0.5, 0.5, 0.7, 1)
        _HazeColor ("Haze", Color) = (0.8, 0.7, 0.8, 1)
        _HazeHeight ("Haze height", Float) = 40
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        Cull Off
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor;
            half4 _HazeColor;
            float _HazeHeight;
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; };
            struct Varyings { float4 positionCS : SV_POSITION; float height : TEXCOORD0; };

            Varyings Vert(Attributes input)
            {
                Varyings output;
                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.height = positionWS.y;
                return output;
            }

            half4 Frag(Varyings input) : SV_Target
            {
                float amount = smoothstep(0, 1, saturate(input.height / _HazeHeight));
                return half4(lerp(_HazeColor.rgb, _BaseColor.rgb, amount), 1);
            }
            ENDHLSL
        }
    }
}
