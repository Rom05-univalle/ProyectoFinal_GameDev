using UnityEngine;

namespace LineaDeRuptura.Combat
{
    internal static class ImpactMarks
    {
        public static ParticleSystem Create(Transform parent)
        {
            return Object.Instantiate(Resources.Load<GameObject>("ImpactMarks"), parent)
                .GetComponent<ParticleSystem>();
        }

        public static void Emit(ParticleSystem marks, RaycastHit hit, float size, float life, Color color)
        {
            var rotation = Quaternion.LookRotation(hit.normal) * Quaternion.AngleAxis(Random.Range(0f, 360f), Vector3.forward);
            marks.Emit(new ParticleSystem.EmitParams
            {
                position = hit.point + hit.normal * .012f,
                rotation3D = rotation.eulerAngles, startColor = color,
                startSize = size, startLifetime = life, velocity = Vector3.zero
            }, 1);
        }
    }
}
