Shader "LineaDeRuptura/PickupAuraOutline"
{
    Properties
    {
        [HDR] _AuraColor("Aura Color", Color) = (0.94, 0.97, 1.0, 1.0)
        _OutlineWidth("Outline Width (m)", Range(0.001, 0.03)) = 0.0085
        _OutlineAlpha("Outline Alpha", Range(0.0, 1.0)) = 0.40
        _RimPower("Fresnel Rim Power", Range(1.5, 6.0)) = 3.2
        _RimAlpha("Fresnel Rim Alpha", Range(0.0, 1.0)) = 0.24
        _PulseSpeed("Pulse Speed", Range(0.0, 6.0)) = 2.0
        _PulseAmount("Pulse Amount", Range(0.0, 0.5)) = 0.16
        _FadeStart("Distance Fade Start", Float) = 26.0
        _FadeEnd("Distance Fade End", Float) = 42.0
    }

    SubShader
    {
        Tags
        {
            "RenderType" = "Transparent"
            "Queue" = "Transparent+10"
            "RenderPipeline" = "UniversalPipeline"
            "IgnoreProjector" = "True"
        }

        // Pass 1: subtle inverted-hull white silhouette outline around grab-able pickups
        Pass
        {
            Name "PickupOutlineHull"
            Tags { "LightMode" = "UniversalForward" }
            Cull Front
            ZWrite Off
            ZTest LEqual
            Blend SrcAlpha OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _AuraColor;
                float _OutlineWidth;
                half _OutlineAlpha;
                half _RimPower;
                half _RimAlpha;
                float _PulseSpeed;
                half _PulseAmount;
                float _FadeStart;
                float _FadeEnd;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
            };

            struct Varyings
            {
                float4 positionHCS : SV_POSITION;
                float camDist : TEXCOORD0;
            };

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                float3 posWS = TransformObjectToWorld(IN.positionOS.xyz);
                float3 normWS = normalize(TransformObjectToWorldNormal(IN.normalOS));
                float dist = distance(_WorldSpaceCameraPos, posWS);
                // Keep outline subtle up close and gently legible at mid-range without bloating
                float width = _OutlineWidth * clamp(0.75 + dist * 0.045, 0.75, 1.65);
                posWS += normWS * width;
                OUT.positionHCS = TransformWorldToHClip(posWS);
                OUT.camDist = dist;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                half fade = 1.0 - saturate((IN.camDist - _FadeStart) / max(0.01, _FadeEnd - _FadeStart));
                half pulse = 1.0 + _PulseAmount * sin(_Time.y * _PulseSpeed);
                half alpha = saturate(_OutlineAlpha * pulse * fade);
                return half4(_AuraColor.rgb, alpha);
            }
            ENDHLSL
        }

        // Pass 2: delicate additive Fresnel rim-sheen sealing hard corners (ammo crates, medkits, rifles)
        Pass
        {
            Name "PickupFresnelRim"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            Cull Back
            ZWrite Off
            ZTest LEqual
            Offset -1, -1
            Blend SrcAlpha One

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _AuraColor;
                float _OutlineWidth;
                half _OutlineAlpha;
                half _RimPower;
                half _RimAlpha;
                float _PulseSpeed;
                half _PulseAmount;
                float _FadeStart;
                float _FadeEnd;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
            };

            struct Varyings
            {
                float4 positionHCS : SV_POSITION;
                float3 normalWS : TEXCOORD0;
                float3 viewDirWS : TEXCOORD1;
                float camDist : TEXCOORD2;
            };

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                float3 posWS = TransformObjectToWorld(IN.positionOS.xyz);
                OUT.positionHCS = TransformWorldToHClip(posWS);
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                float3 toCam = _WorldSpaceCameraPos - posWS;
                OUT.camDist = length(toCam);
                OUT.viewDirWS = toCam / max(OUT.camDist, 1e-4);
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 n = normalize(IN.normalWS);
                float3 v = normalize(IN.viewDirWS);
                half fresnel = pow(1.0 - saturate(dot(n, v)), _RimPower);
                half fade = 1.0 - saturate((IN.camDist - _FadeStart) / max(0.01, _FadeEnd - _FadeStart));
                half pulse = 1.0 + _PulseAmount * sin(_Time.y * _PulseSpeed);
                half alpha = saturate(fresnel * _RimAlpha * pulse * fade);
                return half4(_AuraColor.rgb, alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
