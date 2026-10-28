---
name: shader-graph-create-custom-node
description: Generates custom Shader Graph nodes from HLSL code. Use when the user wants a new Shader Graph node or to make existing HLSL work as a reflected function node.
---

## Project integration

This is a local adaptation of Unity Technologies skills; provenance and license are in Docs/SKILLS.md and .agents/UNITY_LICENSE.md. Follow AGENTS.md and the authorized checklist task. The Unity project is Game/ under the repository root. Use the existing Coplay unityMCP connection for editor inspection and persistent asset edits; do not install Unity CLI, Pipeline, or a second editor bridge because a reference mentions them. Translate editor C# inspection through available MCP tools after reading their schema. Never create disposable setup scripts or runtime UI builders. Keep existing authorization and validate actual rendered results.

Package prerequisites (verify against Game/Packages/packages-lock.json):
```yaml
required_packages:
  com.unity.shadergraph: ">=17.5.0"
```

# Generating a custom Shader Graph node

## Step 1: Generate an HLSL function definition
- The function must be preceded by the preprocessor define `UNITY_EXPORT_REFLECTION`

## Step 2: Decorate with Shader Graph hint tags
- See `resources/all_hints.hlsl` for all valid hint tags and usage patterns
- C#-style documentation tags are supported outside of `funchints` or `paramhints` blocks
- Required function hints:
  - `sg:ProviderKey`
  - `sg:SearchCategory`
  - `sg:SearchTerms`
  - `sg:DisplayName`

## Step 3: Write the code to an asset
- Search the project for a `ShaderInclude` asset (`.hlsl`) that already contains custom Shader Graph nodes
- If a matching asset exists, show the user its current contents and ask for confirmation before appending the new code
- If no matching asset exists, create a new `.hlsl` asset
- Ensure the file begins with `#include "ShaderApiReflectionSupport.hlsl"`
