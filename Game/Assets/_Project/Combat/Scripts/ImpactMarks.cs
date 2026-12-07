using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class ImpactMarks : MonoBehaviour
    {
        [SerializeField] private ParticleSystem scorchPool;
        [SerializeField] private ParticleSystem bloodPool;

        private static readonly string[] BlockedSurfaceTokens =
        {
            "car", "van", "bus", "train", "vehicle", "rail", "baranda", "parapet",
            "stair", "ramp", "anticlimb", "fence", "lamp", "traffic", "sign",
            "bench", "turnstile", "pole", "post", "barricade", "barrier",
            "crate", "box", "cart", "hydrant", "trash", "bin", "cone", "pillar"
        };

        public static ImpactMarks Create(Transform parent)
        {
            var prefab = Resources.Load<GameObject>("ImpactMarks");
            if (prefab == null) return null;
            var go = Instantiate(prefab, parent);
            var marks = go.GetComponent<ImpactMarks>();
            if (marks == null)
            {
                marks = go.AddComponent<ImpactMarks>();
                marks.scorchPool = go.GetComponent<ParticleSystem>();
            }
            return marks;
        }

        public static void Emit(ImpactMarks marks, RaycastHit hit, float size, float life, Color color)
        {
            EmitScorch(marks, hit, size, life, color);
        }

        public static void EmitScorch(ImpactMarks marks, RaycastHit hit, float size, float life, Color color)
        {
            if (marks == null) return;
            var ps = marks.scorchPool != null ? marks.scorchPool : marks.GetComponent<ParticleSystem>();
            if (ps == null) return;
            // Large ground blast craters validate their inner core footprint so wide craters stay grounded on flat decks.
            float probeSize = size > 1.5f ? Mathf.Min(size * 0.25f, 0.9f) : size;
            if (!HasSolidFlatSupport(hit, probeSize)) return;
            EmitOnSurface(ps, hit, size, life, color);
        }

        public static void EmitBlood(ImpactMarks marks, RaycastHit hit, float size, float life, Color color)
        {
            if (marks == null) return;
            var ps = marks.bloodPool != null ? marks.bloodPool : marks.scorchPool;
            if (ps == null) return;
            if (!HasSolidFlatSupport(hit, size)) return;
            EmitOnSurface(ps, hit, size, life, color);
        }

        private static bool HasSolidFlatSupport(RaycastHit hit, float size)
        {
            if (hit.collider == null || hit.normal.sqrMagnitude < 0.25f) return false;

            // Reject vehicles, thin railings, barricades, and proxy colliders where flat decals float or clip.
            if (IsBlockedSurface(hit.collider.transform)) return false;

            Vector3 n = hit.normal.normalized;
            Vector3 tangent = Vector3.Cross(n, Mathf.Abs(n.y) < 0.92f ? Vector3.up : Vector3.forward).normalized;
            Vector3 bitangent = Vector3.Cross(n, tangent).normalized;
            float r = Mathf.Max(0.08f, size * 0.42f);

            // Require solid coplanar geometry behind all 4 outer decal corners so marks never hang off edges or railings.
            for (int i = 0; i < 4; i++)
            {
                float sx = (i & 1) == 0 ? r : -r;
                float sy = (i & 2) == 0 ? r : -r;
                Vector3 corner = hit.point + tangent * sx + bitangent * sy;
                if (!Physics.Raycast(corner + n * 0.08f, -n, out var probe, 0.14f, 1, QueryTriggerInteraction.Ignore))
                    return false;
                if (Vector3.Dot(probe.normal, n) < 0.94f)
                    return false;
                if (IsBlockedSurface(probe.collider.transform))
                    return false;
            }

            return true;
        }

        private static bool IsBlockedSurface(Transform t)
        {
            for (int depth = 0; t != null && depth < 3; depth++, t = t.parent)
            {
                string lower = t.name.ToLowerInvariant();
                for (int i = 0; i < BlockedSurfaceTokens.Length; i++)
                {
                    if (lower.Contains(BlockedSurfaceTokens[i])) return true;
                }
            }
            return false;
        }

        private static void EmitOnSurface(ParticleSystem ps, RaycastHit hit, float size, float life, Color color)
        {
            // Unity's built-in Quad front face points along -Z; LookRotation(-hit.normal) aligns front face outward along +hit.normal.
            var rotation = Quaternion.LookRotation(-hit.normal) * Quaternion.AngleAxis(Random.Range(0f, 360f), Vector3.forward);
            ps.Emit(new ParticleSystem.EmitParams
            {
                position = hit.point + hit.normal * 0.008f,
                rotation3D = rotation.eulerAngles,
                startColor = color,
                startSize = size,
                startLifetime = life,
                velocity = Vector3.zero
            }, 1);
        }
    }
}
