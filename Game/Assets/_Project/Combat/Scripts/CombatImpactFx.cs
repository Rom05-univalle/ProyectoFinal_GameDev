using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class CombatImpactFx : MonoBehaviour
    {
        [SerializeField] private ParticleSystem bloodSplatter;
        [SerializeField] private ParticleSystem bloodMist;
        [SerializeField] private ParticleSystem metalSparks;

        public static CombatImpactFx Create(Transform parent)
        {
            var prefab = Resources.Load<GameObject>("CombatParticles");
            if (prefab == null) return null;
            var go = Instantiate(prefab, parent);
            return go.GetComponent<CombatImpactFx>();
        }

        public void EmitImpact(CombatImpact impact, Vector3 point, Vector3 forward, ImpactMarks marks, bool melee = false, bool killed = false)
        {
            if (impact == CombatImpact.None) return;
            if (forward.sqrMagnitude < 0.0001f) forward = Vector3.forward;
            forward.Normalize();

            bool flesh = impact == CombatImpact.Body || impact == CombatImpact.Head;
            bool head = impact == CombatImpact.Head;

            if (!flesh)
            {
                if (marks != null && Physics.Raycast(point - forward * 0.14f, forward, out var wall, 0.34f, 1, QueryTriggerInteraction.Ignore))
                    ImpactMarks.EmitScorch(marks, wall, 0.13f, 10f, new Color(0.18f, 0.16f, 0.14f, 0.90f));

                if (metalSparks != null)
                {
                    int count = melee ? 12 : 16;
                    for (int i = 0; i < count; i++)
                    {
                        Vector3 dir = (-forward + Random.insideUnitSphere * 0.72f + Vector3.up * 0.25f).normalized;
                        metalSparks.Emit(new ParticleSystem.EmitParams
                        {
                            position = point - forward * 0.02f,
                            velocity = dir * Random.Range(4.5f, 12.5f),
                            startSize = Random.Range(0.032f, 0.068f),
                            startLifetime = Random.Range(0.10f, 0.26f),
                            startColor = Color.Lerp(new Color(1f, 0.92f, 0.58f, 1f), new Color(1f, 0.45f, 0.10f, 1f), Random.value)
                        }, 1);
                    }
                }
                if (bloodMist != null)
                {
                    for (int i = 0; i < 6; i++)
                    {
                        bloodMist.Emit(new ParticleSystem.EmitParams
                        {
                            position = point - forward * 0.03f,
                            velocity = (-forward * 1.4f + Vector3.up * 0.5f + Random.insideUnitSphere * 0.9f),
                            startSize = Random.Range(0.12f, 0.24f),
                            startLifetime = Random.Range(0.28f, 0.52f),
                            rotation = Random.Range(0f, 360f),
                            startColor = new Color(0.62f, 0.58f, 0.52f, 0.55f)
                        }, 1);
                    }
                }
                return;
            }

            // Blood pool on floor + behind-target wall splatter decal (validated flat surface support only)
            if (marks != null)
            {
                if (Physics.Raycast(point + forward * 0.18f, Vector3.down, out var ground, 2.5f, 1, QueryTriggerInteraction.Ignore))
                {
                    float poolSize = head ? (killed ? 0.85f : 0.68f) : melee ? 0.62f : 0.42f;
                    ImpactMarks.EmitBlood(marks, ground, poolSize, 12f, Color.white);
                }
                if (Physics.Raycast(point, forward, out var backWall, head || melee ? 2.0f : 1.35f, 1, QueryTriggerInteraction.Ignore))
                {
                    float wallSize = head ? 0.62f : melee ? 0.52f : 0.38f;
                    ImpactMarks.EmitBlood(marks, backWall, wallSize, 12f, Color.white);
                }
            }

            // Visceral directional arterial blood splatter + near-side back-spatter + headshot fountain
            if (bloodSplatter != null)
            {
                int exitCount = head ? (killed ? 34 : 26) : melee ? 22 : 13;
                int backCount = head ? 22 : melee ? 16 : 10;
                Vector3 slashSide = Vector3.Cross(Vector3.up, forward).normalized;

                for (int i = 0; i < exitCount; i++)
                {
                    Vector3 burstDir = melee
                        ? (forward * 1.4f + slashSide * Random.Range(-1.8f, 1.8f) + Vector3.up * Random.Range(0.3f, 1.5f))
                        : (forward * Random.Range(2.4f, head ? 5.6f : 3.8f) + Vector3.up * Random.Range(0.2f, head ? 2.2f : 1.1f) + Random.insideUnitSphere * (head ? 1.8f : 1.1f));
                    bloodSplatter.Emit(new ParticleSystem.EmitParams
                    {
                        position = point + Random.insideUnitSphere * 0.06f,
                        velocity = burstDir,
                        startSize = Random.Range(head ? 0.14f : 0.09f, head ? 0.34f : (melee ? 0.28f : 0.21f)),
                        startLifetime = Random.Range(0.28f, head ? 0.68f : 0.52f),
                        rotation = Random.Range(0f, 360f),
                        startColor = Color.Lerp(new Color(0.55f, 0.015f, 0.025f, 0.96f), new Color(0.26f, 0.008f, 0.016f, 0.96f), Random.value)
                    }, 1);
                }

                for (int i = 0; i < backCount; i++)
                {
                    Vector3 backDir = -forward * Random.Range(1.4f, head ? 3.4f : 2.3f) + Vector3.up * Random.Range(0.4f, head ? 2.4f : 1.2f) + Random.insideUnitSphere * 1.15f;
                    bloodSplatter.Emit(new ParticleSystem.EmitParams
                    {
                        position = point - forward * 0.09f + Random.insideUnitSphere * 0.05f,
                        velocity = backDir,
                        startSize = Random.Range(0.11f, head ? 0.30f : 0.22f),
                        startLifetime = Random.Range(0.26f, 0.56f),
                        rotation = Random.Range(0f, 360f),
                        startColor = Color.Lerp(new Color(0.72f, 0.020f, 0.032f, 0.96f), new Color(0.40f, 0.012f, 0.022f, 0.96f), Random.value)
                    }, 1);
                }
            }

            // Hanging crimson mist + fungal spore puff (amplified dramatically on headshots and lethal cuts)
            if (bloodMist != null)
            {
                int mistCount = head ? 14 : melee ? 9 : 5;
                for (int i = 0; i < mistCount; i++)
                {
                    bloodMist.Emit(new ParticleSystem.EmitParams
                    {
                        position = point + Random.insideUnitSphere * 0.08f,
                        velocity = (head ? Vector3.up * 1.4f : forward * 0.9f) + Random.insideUnitSphere * 1.15f,
                        startSize = Random.Range(head ? 0.24f : 0.16f, head ? 0.56f : 0.36f),
                        startLifetime = Random.Range(0.35f, head ? 0.78f : 0.55f),
                        rotation = Random.Range(0f, 360f),
                        startColor = new Color(0.56f, 0.018f, 0.032f, head ? 0.72f : 0.52f)
                    }, 1);
                }

                int sporeCount = head ? 10 : 4;
                for (int i = 0; i < sporeCount; i++)
                {
                    bloodMist.Emit(new ParticleSystem.EmitParams
                    {
                        position = point + Random.insideUnitSphere * 0.10f,
                        velocity = Vector3.up * Random.Range(0.6f, 1.5f) + Random.insideUnitSphere * 0.95f,
                        startSize = Random.Range(0.09f, head ? 0.24f : 0.16f),
                        startLifetime = Random.Range(0.48f, 0.92f),
                        rotation = Random.Range(0f, 360f),
                        startColor = new Color(0.64f, 0.58f, 0.26f, head ? 0.65f : 0.45f)
                    }, 1);
                }
            }
        }
    }
}
