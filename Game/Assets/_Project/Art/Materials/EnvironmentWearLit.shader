Shader "LineaDeRuptura/EnvironmentWearLit"
{
    Properties
    {
        [MainTexture] _BaseMap("Base Map", 2D) = "white" {}
        [MainColor] _BaseColor("Base Color", Color) = (1, 1, 1, 1)
        _BumpMap("Normal Map", 2D) = "bump" {}
        _BumpScale("Normal Scale", Range(0, 2)) = 1.0
        _MetallicGlossMap("Metallic (R) Smoothness (A)", 2D) = "white" {}
        _Metallic("Metallic", Range(0, 1)) = 0.0
        _Smoothness("Smoothness", Range(0, 1)) = 0.35
        _OcclusionMap("Occlusion (G)", 2D) = "white" {}
        _OcclusionStrength("Occlusion Strength", Range(0, 1)) = 0.85
        [HDR] _EmissionColor("Emission Color", Color) = (0, 0, 0, 1)
        _EmissionMap("Emission Map", 2D) = "black" {}

        [Header(World Macro Variation)]
        _MacroScale("Macro Noise Scale", Range(0.02, 2.0)) = 0.18
        _MacroContrast("Macro Albedo Contrast", Range(0, 0.5)) = 0.22
        _MacroRoughnessVar("Macro Smoothness Variation", Range(0, 0.35)) = 0.12

        [Header(Ground Grime and Moisture)]
        _GroundY("Ground Reference Y", Float) = 0.0
        _GrimeHeight("Grime Band Height", Range(0.05, 3.0)) = 0.95
        _GrimeStrength("Grime Strength", Range(0, 1)) = 0.55
        _GrimeColor("Grime Color", Color) = (0.14, 0.15, 0.13, 1)
        _GrimeWetness("Grime Base Wetness", Range(0, 0.6)) = 0.25

        [Header(Storm Rain and Puddles)]
        _RainWetness("Global Rain Wetness", Range(0, 1)) = 0.35
        _PuddleScale("Puddle Noise Scale", Range(0.05, 2.0)) = 0.24
        _PuddleThreshold("Puddle Threshold", Range(0.1, 0.95)) = 0.62
        _PuddleSoftness("Puddle Edge Softness", Range(0.01, 0.3)) = 0.08
        _PuddleStrength("Puddle Strength", Range(0, 1)) = 0.75
        _PuddleSmoothness("Puddle Smoothness", Range(0.5, 0.98)) = 0.92
        _PuddleDarken("Wet Porous Darken", Range(0.25, 1.0)) = 0.55

        [Header(Vertex Color Layers)]
        _VertexColorStrength("Vertex Color Blend", Range(0, 1)) = 0.0
        _WearColor("R Wear and Rust Color", Color) = (0.34, 0.21, 0.14, 1)
        _MossColor("G Moss and Mold Color", Color) = (0.14, 0.20, 0.11, 1)
        _SporeColor("B Fungal Spore Grime", Color) = (0.24, 0.15, 0.11, 1)

        [HideInInspector] _Surface("Surface", Float) = 0
        [HideInInspector] _Cutoff("Cutoff", Float) = 0.5
        [HideInInspector] _Cull("Cull", Float) = 2
    }

    SubShader
    {
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Opaque"
            "Queue" = "Geometry"
        }

        Pass
        {
            Name "EnvironmentWearForward"
            Tags { "LightMode" = "UniversalForward" }

            Cull [_Cull]
            ZWrite On

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex EnvWearVertex
            #pragma fragment EnvWearFragment

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _LIGHT_COOKIES
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _BaseColor;
                half _BumpScale;
                half _Metallic;
                half _Smoothness;
                half _OcclusionStrength;
                half4 _EmissionColor;
                float _MacroScale;
                half _MacroContrast;
                half _MacroRoughnessVar;
                float _GroundY;
                float _GrimeHeight;
                half _GrimeStrength;
                half4 _GrimeColor;
                half _GrimeWetness;
                half _RainWetness;
                float _PuddleScale;
                half _PuddleThreshold;
                half _PuddleSoftness;
                half _PuddleStrength;
                half _PuddleSmoothness;
                half _PuddleDarken;
                half _VertexColorStrength;
                half4 _WearColor;
                half4 _MossColor;
                half4 _SporeColor;
                half _Surface;
                half _Cutoff;
            CBUFFER_END

            TEXTURE2D(_BaseMap);            SAMPLER(sampler_BaseMap);
            TEXTURE2D(_BumpMap);            SAMPLER(sampler_BumpMap);
            TEXTURE2D(_MetallicGlossMap);   SAMPLER(sampler_MetallicGlossMap);
            TEXTURE2D(_OcclusionMap);       SAMPLER(sampler_OcclusionMap);
            TEXTURE2D(_EmissionMap);        SAMPLER(sampler_EmissionMap);

            struct Attributes
            {
                float4 positionOS       : POSITION;
                float3 normalOS         : NORMAL;
                float4 tangentOS        : TANGENT;
                float2 uv               : TEXCOORD0;
                float2 staticLightmapUV : TEXCOORD1;
                half4 color             : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS               : SV_POSITION;
                float2 uv                       : TEXCOORD0;
                float3 positionWS               : TEXCOORD1;
                float3 normalWS                 : TEXCOORD2;
                half4 tangentWS                 : TEXCOORD3;
                half4 color                     : TEXCOORD4;
                #ifdef _ADDITIONAL_LIGHTS_VERTEX
                half4 fogFactorAndVertexLight   : TEXCOORD5;
                #else
                half fogFactor                  : TEXCOORD5;
                #endif
                #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                float4 shadowCoord              : TEXCOORD6;
                #endif
                DECLARE_LIGHTMAP_OR_SH(staticLightmapUV, vertexSH, 7);
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Hash21(float2 p)
            {
                p = frac(p * float2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return frac(p.x * p.y);
            }

            float ValueNoise2D(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                float2 u = f * f * (3.0 - 2.0 * f);
                float a = Hash21(i);
                float b = Hash21(i + float2(1.0, 0.0));
                float c = Hash21(i + float2(0.0, 1.0));
                float d = Hash21(i + float2(1.0, 1.0));
                return lerp(lerp(a, b, u.x), lerp(c, d, u.x), u.y);
            }

            float Fbm2D(float2 p)
            {
                float value = 0.0;
                value += 0.55 * ValueNoise2D(p);
                value += 0.30 * ValueNoise2D(p * 2.13 + float2(17.1, 31.7));
                value += 0.15 * ValueNoise2D(p * 4.47 + float2(53.4, 11.9));
                return value;
            }

            float TriplanarMacroNoise(float3 posWS, float3 normalWS, float scale)
            {
                float3 blend = abs(normalWS);
                blend = pow(blend, 3.0);
                blend /= max(blend.x + blend.y + blend.z, 1e-4);
                float nx = Fbm2D(posWS.zy * scale);
                float ny = Fbm2D(posWS.xz * scale);
                float nz = Fbm2D(posWS.xy * scale);
                return nx * blend.x + ny * blend.y + nz * blend.z;
            }

            Varyings EnvWearVertex(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                VertexNormalInputs normInputs = GetVertexNormalInputs(input.normalOS, input.tangentOS);

                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.normalWS = normInputs.normalWS;
                real sign = input.tangentOS.w * GetOddNegativeScale();
                output.tangentWS = half4(normInputs.tangentWS.xyz, sign);
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                output.color = input.color;

                half fogFactor = 0;
                #if !defined(_FOG_FRAGMENT)
                    fogFactor = ComputeFogFactor(posInputs.positionCS.z);
                #endif

                #ifdef _ADDITIONAL_LIGHTS_VERTEX
                    half3 vertexLight = VertexLighting(posInputs.positionWS, normInputs.normalWS);
                    output.fogFactorAndVertexLight = half4(fogFactor, vertexLight);
                #else
                    output.fogFactor = fogFactor;
                #endif

                OUTPUT_LIGHTMAP_UV(input.staticLightmapUV, unity_LightmapST, output.staticLightmapUV);
                OUTPUT_SH(output.normalWS, output.vertexSH);

                #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                    output.shadowCoord = GetShadowCoord(posInputs);
                #endif

                return output;
            }

            half4 EnvWearFragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half4 baseSample = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv) * _BaseColor;
                half3 normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, input.uv), _BumpScale);
                half4 metalSmooth = SAMPLE_TEXTURE2D(_MetallicGlossMap, sampler_MetallicGlossMap, input.uv);
                half aoSample = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, input.uv).g;
                half3 emission = SAMPLE_TEXTURE2D(_EmissionMap, sampler_EmissionMap, input.uv).rgb * _EmissionColor.rgb;

                half3 albedo = baseSample.rgb;
                half metallic = saturate(metalSmooth.r * _Metallic);
                half smoothness = saturate(metalSmooth.a * _Smoothness);
                half occlusion = lerp(1.0h, aoSample, _OcclusionStrength);

                float3 geomNormalWS = normalize(input.normalWS);

                // 1. World-space macro breakup to eliminate visible tiling on large surfaces.
                half macro = (half)TriplanarMacroNoise(input.positionWS, geomNormalWS, _MacroScale);
                half macroDelta = macro - 0.5h;
                albedo *= saturate(1.0h + macroDelta * _MacroContrast * 2.0h);
                smoothness = saturate(smoothness + macroDelta * _MacroRoughnessVar);

                // 2. Optional 4-channel Vertex Color layering (ignores unpainted default white vertices).
                half validVCol = step(input.color.r + input.color.g + input.color.b, 2.95h) * _VertexColorStrength;
                half wearMask = saturate(input.color.r * validVCol);
                half mossMask = saturate(input.color.g * validVCol);
                half sporeMask = saturate(input.color.b * validVCol);

                albedo = lerp(albedo, _WearColor.rgb * (0.75h + 0.5h * macro), wearMask);
                smoothness = lerp(smoothness, max(smoothness * 0.6h, 0.2h), wearMask);

                albedo = lerp(albedo, _MossColor.rgb * (0.75h + 0.5h * macro), mossMask);
                smoothness = lerp(smoothness, 0.22h, mossMask);

                albedo = lerp(albedo, _SporeColor.rgb * (0.7h + 0.6h * macro), sporeMask);
                smoothness = lerp(smoothness, max(smoothness, 0.42h), sporeMask);

                // 3. Base grime and damp splash band near ground reference height.
                half grimeNoise = (half)Fbm2D(input.positionWS.xz * 0.45 + float2(input.positionWS.y * 0.8, 3.1));
                float relY = max(0.0, input.positionWS.y - _GroundY);
                float modulatedHeight = max(0.05, _GrimeHeight * (0.65 + 0.7 * grimeNoise));
                half grimeMask = (1.0h - saturate((half)(relY / modulatedHeight))) * _GrimeStrength;
                // Keep ceilings unaffected while grounding vertical walls and lower plinths.
                grimeMask *= saturate((half)(geomNormalWS.y + 0.85));
                albedo = lerp(albedo, albedo * _GrimeColor.rgb * 2.2h, grimeMask * 0.75h);
                smoothness = saturate(lerp(smoothness, max(smoothness, _GrimeWetness + 0.25h), grimeMask * 0.5h));

                // 4. Storm rain wetness and puddles on upward-facing surfaces.
                half upMask = saturate((half)((geomNormalWS.y - 0.68) * 3.125));
                half puddleNoise = (half)Fbm2D(input.positionWS.xz * _PuddleScale);
                half puddleMask = smoothstep(_PuddleThreshold - _PuddleSoftness,
                                             _PuddleThreshold + _PuddleSoftness,
                                             puddleNoise) * upMask * _PuddleStrength;

                half dampMask = saturate(_RainWetness * (0.35h + 0.65h * upMask) + puddleMask);
                half porousFactor = 1.0h - metallic;
                albedo *= lerp(1.0h, _PuddleDarken, dampMask * porousFactor);
                smoothness = lerp(smoothness, max(smoothness, 0.58h), _RainWetness * upMask * 0.65h);
                smoothness = lerp(smoothness, _PuddleSmoothness, puddleMask);
                normalTS = normalize(lerp(normalTS, half3(0.0h, 0.0h, 1.0h), puddleMask * 0.92h));

                // Build tangent-to-world normal and URP lighting inputs.
                half sgn = input.tangentWS.w;
                half3 bitangentWS = sgn * cross(geomNormalWS, input.tangentWS.xyz);
                half3x3 tangentToWorld = half3x3(input.tangentWS.xyz, bitangentWS, geomNormalWS);
                half3 normalWS = NormalizeNormalPerPixel(TransformTangentToWorld(normalTS, tangentToWorld));

                InputData inputData = (InputData)0;
                inputData.positionWS = input.positionWS;
                inputData.normalWS = normalWS;
                inputData.viewDirectionWS = GetWorldSpaceNormalizeViewDir(input.positionWS);
                #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                    inputData.shadowCoord = input.shadowCoord;
                #elif defined(MAIN_LIGHT_CALCULATE_SHADOWS)
                    inputData.shadowCoord = TransformWorldToShadowCoord(input.positionWS);
                #else
                    inputData.shadowCoord = float4(0, 0, 0, 0);
                #endif

                #ifdef _ADDITIONAL_LIGHTS_VERTEX
                    inputData.fogCoord = InitializeInputDataFog(float4(input.positionWS, 1.0), input.fogFactorAndVertexLight.x);
                    inputData.vertexLighting = input.fogFactorAndVertexLight.yzw;
                #else
                    inputData.fogCoord = InitializeInputDataFog(float4(input.positionWS, 1.0), input.fogFactor);
                #endif

                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(input.positionCS);
                inputData.bakedGI = SAMPLE_GI(input.staticLightmapUV, input.vertexSH, inputData.normalWS);
                inputData.shadowMask = SAMPLE_SHADOWMASK(input.staticLightmapUV);

                SurfaceData surfaceData = (SurfaceData)0;
                surfaceData.albedo = albedo;
                surfaceData.specular = half3(0.0h, 0.0h, 0.0h);
                surfaceData.metallic = metallic;
                surfaceData.smoothness = smoothness;
                surfaceData.normalTS = normalTS;
                surfaceData.emission = emission;
                surfaceData.occlusion = occlusion;
                surfaceData.alpha = 1.0h;

                half4 color = UniversalFragmentPBR(inputData, surfaceData);
                color.rgb = MixFog(color.rgb, inputData.fogCoord);
                return half4(color.rgb, 1.0h);
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }

    FallBack "Universal Render Pipeline/Lit"
}
