using LineaDeRuptura.Equipment;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class SlashArcFx : MonoBehaviour
    {
        [SerializeField] private MeshRenderer arcRenderer;

        private static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
        private static readonly int ColorId = Shader.PropertyToID("_Color");
        private MaterialPropertyBlock mpb;
        private float elapsed;
        private float duration;
        private bool active;
        private bool bloodied;
        private Vector3 baseScale = Vector3.one;
        private float startSpin;
        private float endSpin;
        private Quaternion tiltRot = Quaternion.identity;
        private Transform followRoot;
        private float heightOffset = 1.12f;

        private void Awake()
        {
            mpb = new MaterialPropertyBlock();
            if (arcRenderer != null) arcRenderer.enabled = false;
        }

        public void Trigger(Transform owner, WeaponId weapon)
        {
            followRoot = owner;
            active = true;
            bloodied = false;
            elapsed = 0f;

            if (weapon == WeaponId.Axe)
            {
                duration = 0.24f;
                baseScale = new Vector3(1.30f, 1.30f, 1.25f);
                // Brutal overhead-left to lower-right diagonal rescue-axe cleave
                tiltRot = Quaternion.Euler(14f, 0f, -38f);
                startSpin = -55f;
                endSpin = 65f;
                heightOffset = 1.22f;
            }
            else if (weapon == WeaponId.Bat)
            {
                duration = 0.22f;
                baseScale = new Vector3(1.12f, 1.12f, 1.12f);
                tiltRot = Quaternion.Euler(6f, 0f, -12f);
                startSpin = -62f;
                endSpin = 58f;
                heightOffset = 1.14f;
            }
            else
            {
                duration = 0.18f;
                baseScale = new Vector3(1.04f, 1.04f, 1.08f);
                tiltRot = Quaternion.Euler(8f, 0f, -24f);
                startSpin = -50f;
                endSpin = 60f;
                heightOffset = 1.16f;
            }

            if (arcRenderer != null) arcRenderer.enabled = true;
            UpdatePose(0f);
        }

        public void MarkBloodHit()
        {
            bloodied = true;
        }

        private void LateUpdate()
        {
            if (!active) return;
            elapsed += Time.deltaTime;
            if (elapsed >= duration || followRoot == null)
            {
                active = false;
                if (arcRenderer != null) arcRenderer.enabled = false;
                return;
            }
            UpdatePose(elapsed / duration);
        }

        private void UpdatePose(float t)
        {
            if (followRoot == null || arcRenderer == null) return;
            float ease = 1f - (1f - t) * (1f - t);
            float spin = Mathf.Lerp(startSpin, endSpin, ease);
            transform.position = followRoot.position + Vector3.up * heightOffset + followRoot.forward * 0.18f;
            transform.rotation = followRoot.rotation * tiltRot * Quaternion.Euler(0f, spin, 0f);
            transform.localScale = baseScale * Mathf.Lerp(0.84f, 1.14f, ease);

            float alpha = Mathf.Sin(Mathf.Clamp01(t) * Mathf.PI) * (bloodied ? 0.98f : 0.72f);
            var tint = bloodied
                ? new Color(1.9f, 0.12f, 0.14f, alpha)
                : new Color(1.15f, 1.12f, 1.08f, alpha * 0.85f);
            mpb.SetColor(BaseColorId, tint);
            mpb.SetColor(ColorId, tint);
            arcRenderer.SetPropertyBlock(mpb);
        }

        private void OnDisable()
        {
            active = false;
            if (arcRenderer != null) arcRenderer.enabled = false;
        }
    }
}
