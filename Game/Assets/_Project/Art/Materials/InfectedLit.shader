Shader "LineaDeRuptura/Infected Lit"
{
    Properties
    {
        [MainTexture] _BaseMap("Base Color", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1,1,1,1)
        _BumpMap("Tangent Normal", 2D) = "bump" {}
        _BumpScale("Normal Strength", Range(0,2)) = 1
        _DetailNormalMap("Detail Normal", 2D) = "bump" {}
        _DetailNormalMapScale("Detail Strength", Range(0,2)) = 0.25
        _DetailAlbedoMap("Neutral Detail Albedo", 2D) = "linearGrey" {}
        _DetailMask("Detail Mask", 2D) = "white" {}
        _MetallicGlossMap("Surface (R Metallic, G AO, A Smoothness)", 2D) = "white" {}
        _OcclusionMap("Occlusion (G)", 2D) = "white" {}
        _OcclusionStrength("Occlusion Strength", Range(0,1)) = 0.85
        _Smoothness("Smoothness Scale", Range(0,1)) = 0.85
        [HideInInspector] _Surface("Surface", Float) = 0
        [HideInInspector] _Cutoff("Cutoff", Float) = 0.5
        [HideInInspector] _Cull("Cull", Float) = 2
    }

    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" }
        Pass
        {
            Name "InfectedForward"
            Tags { "LightMode" = "UniversalForwardOnly" }
            Cull [_Cull]
            ZWrite On

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex LitPassVertex
            #pragma fragment InfectedFragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _LIGHT_COOKIES
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #define _NORMALMAP
            #define _DETAIL_MULX2
            #define _METALLICSPECGLOSSMAP
            #define _OCCLUSIONMAP
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitForwardPass.hlsl"

            half4 InfectedFragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                SurfaceData surface;
                InitializeStandardLitSurfaceData(input.uv, surface);
                InputData lighting;
                InitializeInputData(input, surface.normalTS, lighting);
                InitializeBakedGIData(input, lighting);

                // Limit light wrap to smoother areas such as skin and fungal tissue.
                // Keeping it tied to incident light prevents emissive silhouettes in darkness.
                Light mainLight = GetMainLight(lighting.shadowCoord);
                half wet = smoothstep(0.18h, 0.42h, surface.smoothness);
                half edge = 1.0h - saturate(dot(lighting.normalWS, lighting.viewDirectionWS));
                half wrap = saturate((dot(lighting.normalWS, mainLight.direction) + 0.40h) * 0.71h);
                surface.emission += surface.albedo * mainLight.color * mainLight.shadowAttenuation
                    * wet * edge * edge * wrap * half3(0.21h, 0.135h, 0.09h);
                half4 color = UniversalFragmentPBR(lighting, surface);
                return half4(MixFog(color.rgb, lighting.fogCoord), 1.0h);
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
    FallBack "Universal Render Pipeline/Lit"
}
