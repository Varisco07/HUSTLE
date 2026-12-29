Shader "Hustle/GradientSky"
{
    Properties
    {
        _TopColor ("Top", Color) = (0.5, 0.5, 0.7, 1)
        _HorizonColor ("Horizon", Color) = (1, 0.8, 0.7, 1)
        _Falloff ("Falloff", Range(0.2, 3)) = 0.7
        _Stars ("Stars", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" }
        Cull Off
        ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
            half4 _TopColor;
            half4 _HorizonColor;
            float _Falloff;
            float _Stars;
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; };
            struct Varyings { float4 positionCS : SV_POSITION; float3 direction : TEXCOORD0; };

            Varyings Vert(Attributes input)
            {
                Varyings output;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.direction = input.positionOS.xyz;
                return output;
            }

            float Hash(float3 cell)
            {
                return frac(sin(dot(cell, float3(12.9898, 78.233, 37.719))) * 43758.5453);
            }

            half4 Frag(Varyings input) : SV_Target
            {
                float3 direction = normalize(input.direction);
                float height = pow(saturate(direction.y), _Falloff);
                half3 color = lerp(_HorizonColor.rgb, _TopColor.rgb, height);
                float3 scaled = direction * 140;
                float3 cell = floor(scaled);
                float spot = saturate(1 - 2.6 * length(frac(scaled) - 0.5));
                float star = step(0.9965, Hash(cell)) * spot * saturate(direction.y * 4);
                return half4(color + star * _Stars, 1);
            }
            ENDHLSL
        }
    }
}
