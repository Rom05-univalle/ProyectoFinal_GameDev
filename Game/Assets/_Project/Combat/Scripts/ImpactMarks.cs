using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace LineaDeRuptura.Combat
{
    public sealed class ImpactMarks : MonoBehaviour
    {
        [SerializeField] private Material bulletDecalMaterial;
        [SerializeField] private Material blastDecalMaterial;
        [SerializeField] private Material bloodDecalMaterial;
        [SerializeField] private int scorchPoolSize = 64;
        [SerializeField] private int bloodPoolSize = 48;

        private struct DecalSlot
        {
            public GameObject Go;
            public Transform Transform;
            public DecalProjector Projector;
            public float SpawnTime;
            public float Lifetime;
            public bool Active;
        }

        private sealed class WorldDecalPool : MonoBehaviour
        {
            private DecalSlot[] scorchSlots;
            private DecalSlot[] bloodSlots;
            private int scorchCursor;
            private int bloodCursor;
            private Material bulletMat;
            private Material blastMat;
            private Material bloodMat;

            public void Initialize(Material bullet, Material blast, Material blood, int scorchCount, int bloodCount)
            {
                if (scorchSlots != null) return;
                bulletMat = bullet;
                blastMat = blast != null ? blast : bullet;
                bloodMat = blood;
                scorchSlots = BuildSlots("ScorchDecal", Mathf.Max(8, scorchCount), bulletMat);
                bloodSlots = BuildSlots("BloodDecal", Mathf.Max(8, bloodCount), bloodMat);
            }

            private DecalSlot[] BuildSlots(string prefix, int count, Material defaultMat)
            {
                var slots = new DecalSlot[count];
                for (int i = 0; i < count; i++)
                {
                    var go = new GameObject(prefix + "_" + i);
                    go.transform.SetParent(transform, false);
                    var proj = go.AddComponent<DecalProjector>();
                    proj.material = defaultMat;
                    proj.scaleMode = DecalScaleMode.InheritFromHierarchy;
                    proj.pivot = Vector3.zero;
                    proj.drawDistance = 85f;
                    proj.startAngleFade = 0.50f;
                    proj.endAngleFade = 0.84f;
                    proj.fadeFactor = 1f;
                    go.SetActive(false);
                    slots[i] = new DecalSlot
                    {
                        Go = go,
                        Transform = go.transform,
                        Projector = proj,
                        Active = false
                    };
                }
                return slots;
            }

            public void PlaceScorch(RaycastHit hit, float size, float life)
            {
                if (scorchSlots == null || scorchSlots.Length == 0) return;
                bool isBlast = size > 1.0f;
                var mat = isBlast ? blastMat : bulletMat;
                if (mat == null) return;
                float depth = isBlast ? 0.75f : 0.24f;
                Place(scorchSlots, ref scorchCursor, hit, size, depth, life, mat);
            }

            public void PlaceBlood(RaycastHit hit, float size, float life)
            {
                if (bloodSlots == null || bloodSlots.Length == 0 || bloodMat == null) return;
                Place(bloodSlots, ref bloodCursor, hit, size, 0.34f, life, bloodMat);
            }

            private static void Place(DecalSlot[] slots, ref int cursor, RaycastHit hit,
                float size, float depth, float life, Material mat)
            {
                int idx = cursor;
                cursor = (cursor + 1) % slots.Length;
                ref var slot = ref slots[idx];
                if (slot.Go == null || slot.Projector == null) return;

                // URP DecalProjector projects along local +Z into the rendered 3D depth surface.
                Vector3 normal = hit.normal.normalized;
                var rot = Quaternion.LookRotation(-normal) * Quaternion.AngleAxis(Random.Range(0f, 360f), Vector3.forward);
                slot.Transform.SetPositionAndRotation(hit.point, rot);
                slot.Projector.material = mat;
                slot.Projector.size = new Vector3(size, size, depth);
                slot.Projector.pivot = Vector3.zero;
                slot.Projector.fadeFactor = 1f;
                slot.SpawnTime = Time.time;
                slot.Lifetime = Mathf.Max(0.5f, life);
                slot.Active = true;
                if (!slot.Go.activeSelf) slot.Go.SetActive(true);
            }

            private void Update()
            {
                float now = Time.time;
                TickPool(scorchSlots, now);
                TickPool(bloodSlots, now);
            }

            private static void TickPool(DecalSlot[] slots, float now)
            {
                if (slots == null) return;
                for (int i = 0; i < slots.Length; i++)
                {
                    if (!slots[i].Active) continue;
                    float elapsed = now - slots[i].SpawnTime;
                    if (elapsed >= slots[i].Lifetime)
                    {
                        slots[i].Active = false;
                        if (slots[i].Go != null) slots[i].Go.SetActive(false);
                        continue;
                    }
                    float fadeStart = slots[i].Lifetime * 0.72f;
                    if (elapsed > fadeStart && slots[i].Projector != null)
                    {
                        float t = (elapsed - fadeStart) / Mathf.Max(0.01f, slots[i].Lifetime - fadeStart);
                        slots[i].Projector.fadeFactor = 1f - Mathf.Clamp01(t);
                    }
                }
            }
        }

        private static WorldDecalPool sharedPool;

        // Only reject ultra-thin poles/railings/fences where a decal volume would smear across background air.
        private static readonly string[] ThinSurfaceTokens =
        {
            "rail", "baranda", "anticlimb", "fence", "lamp", "traffic", "sign",
            "turnstile", "pole", "post", "hydrant", "cone"
        };

        public static ImpactMarks Create(Transform parent)
        {
            var prefab = Resources.Load<GameObject>("ImpactMarks");
            if (prefab == null) return null;
            var go = Instantiate(prefab, parent);
            var marks = go.GetComponent<ImpactMarks>();
            if (marks == null) marks = go.AddComponent<ImpactMarks>();
            marks.EnsurePool();
            return marks;
        }

        private void Awake() => EnsurePool();

        private WorldDecalPool EnsurePool()
        {
            if (sharedPool == null)
            {
                var poolGo = new GameObject("ImpactMarks_DecalPool");
                sharedPool = poolGo.AddComponent<WorldDecalPool>();
            }
            sharedPool.Initialize(bulletDecalMaterial, blastDecalMaterial, bloodDecalMaterial, scorchPoolSize, bloodPoolSize);
            return sharedPool;
        }

        public static void Emit(ImpactMarks marks, RaycastHit hit, float size, float life, Color color)
        {
            EmitScorch(marks, hit, size, life, color);
        }

        public static void EmitScorch(ImpactMarks marks, RaycastHit hit, float size, float life, Color color)
        {
            if (marks == null || hit.collider == null || hit.normal.sqrMagnitude < 0.25f) return;
            if (IsThinSurface(hit.collider.transform)) return;
            marks.EnsurePool()?.PlaceScorch(hit, size, life);
        }

        public static void EmitBlood(ImpactMarks marks, RaycastHit hit, float size, float life, Color color)
        {
            if (marks == null || hit.collider == null || hit.normal.sqrMagnitude < 0.25f) return;
            if (IsThinSurface(hit.collider.transform)) return;
            marks.EnsurePool()?.PlaceBlood(hit, size, life);
        }

        private static bool IsThinSurface(Transform t)
        {
            for (int depth = 0; t != null && depth < 3; depth++, t = t.parent)
            {
                string lower = t.name.ToLowerInvariant();
                for (int i = 0; i < ThinSurfaceTokens.Length; i++)
                {
                    if (lower.Contains(ThinSurfaceTokens[i])) return true;
                }
            }
            return false;
        }
    }
}
