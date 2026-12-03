using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class ImpactMarks : MonoBehaviour
    {
        [SerializeField] private ParticleSystem scorchPool;
        [SerializeField] private ParticleSystem bloodPool;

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
            EmitOnSurface(ps, hit, size, life, color);
        }

        public static void EmitBlood(ImpactMarks marks, RaycastHit hit, float size, float life, Color color)
        {
            if (marks == null) return;
            var ps = marks.bloodPool != null ? marks.bloodPool : marks.scorchPool;
            if (ps == null) return;
            EmitOnSurface(ps, hit, size, life, color);
        }

        private static void EmitOnSurface(ParticleSystem ps, RaycastHit hit, float size, float life, Color color)
        {
            var rotation = Quaternion.LookRotation(hit.normal) * Quaternion.AngleAxis(Random.Range(0f, 360f), Vector3.forward);
            ps.Emit(new ParticleSystem.EmitParams
            {
                position = hit.point + hit.normal * 0.015f,
                rotation3D = rotation.eulerAngles,
                startColor = color,
                startSize = size,
                startLifetime = life,
                velocity = Vector3.zero
            }, 1);
        }
    }
}
