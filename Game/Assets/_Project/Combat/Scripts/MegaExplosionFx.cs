using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class MegaExplosionFx : MonoBehaviour
    {
        [SerializeField] private Transform coreFlashSphere;
        [SerializeField] private Renderer coreFlashRenderer;
        [SerializeField] private Transform shockwaveRing;
        [SerializeField] private Renderer shockwaveRenderer;
        [SerializeField] private Light blastLight;
        [SerializeField] private ParticleSystem[] particleLayers;
        [SerializeField] private float totalLifetime = 6.5f;

        private static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
        private static readonly int ColorId = Shader.PropertyToID("_Color");
        private MaterialPropertyBlock flashMpb;
        private MaterialPropertyBlock ringMpb;
        private float elapsed;
        private bool reducedEffects;
        private float peakLightIntensity;

        public static void Spawn(Vector3 position, bool reduced)
        {
            var prefab = Resources.Load<GameObject>("GrenadeMegaBurst");
            if (prefab == null) return;
            var instance = Instantiate(prefab, position, Quaternion.identity);
            var fx = instance.GetComponent<MegaExplosionFx>();
            if (fx != null) fx.Play(position, reduced);
            else Destroy(instance, 6.5f);
        }

        public void Play(Vector3 position, bool reduced)
        {
            transform.SetPositionAndRotation(position, Quaternion.identity);
            reducedEffects = reduced;
            elapsed = 0f;
            flashMpb = new MaterialPropertyBlock();
            ringMpb = new MaterialPropertyBlock();
            peakLightIntensity = reduced ? 6f : 56f;

            if (blastLight != null)
            {
                blastLight.range = reduced ? 12f : 26f;
                blastLight.intensity = peakLightIntensity;
            }

            if (coreFlashSphere != null)
            {
                coreFlashSphere.localScale = Vector3.one * 0.6f;
                coreFlashSphere.gameObject.SetActive(true);
            }

            if (shockwaveRing != null)
            {
                shockwaveRing.localScale = new Vector3(0.6f, 0.7f, 0.6f);
                shockwaveRing.gameObject.SetActive(true);
            }

            if (particleLayers != null)
            {
                for (int i = 0; i < particleLayers.Length; i++)
                {
                    if (particleLayers[i] == null) continue;
                    particleLayers[i].Clear(true);
                    particleLayers[i].Play(true);
                }
            }

            if (Physics.Raycast(position + Vector3.up * 0.6f, Vector3.down, out var ground, 4f,
                    GrenadeProjectile.WorldMask, QueryTriggerInteraction.Ignore))
            {
                var marks = ImpactMarks.Create(null);
                if (marks != null)
                {
                    ImpactMarks.EmitScorch(marks, ground, 5.4f, 18f, new Color(0.95f, 0.90f, 0.85f, 0.95f));
                    Destroy(marks.gameObject, 18.5f);
                }
            }

            Destroy(gameObject, totalLifetime);
        }

        private void Update()
        {
            elapsed += Time.deltaTime;

            if (coreFlashSphere != null && coreFlashSphere.gameObject.activeSelf)
            {
                const float flashDuration = 0.095f;
                if (elapsed >= flashDuration)
                {
                    coreFlashSphere.gameObject.SetActive(false);
                }
                else
                {
                    float t = elapsed / flashDuration;
                    float ease = 1f - (1f - t) * (1f - t) * (1f - t);
                    float maxScale = reducedEffects ? 1.4f : 2.15f;
                    coreFlashSphere.localScale = Vector3.one * Mathf.Lerp(0.45f, maxScale, ease);
                    float alpha = Mathf.Pow(1f - t, 1.7f);
                    float hdr = (reducedEffects ? 1.5f : 5.6f) * alpha;
                    if (coreFlashRenderer != null)
                    {
                        var col = new Color(hdr, hdr * Mathf.Lerp(0.55f, 0.96f, 1f - t), hdr * Mathf.Lerp(0.14f, 0.80f, 1f - t), alpha);
                        flashMpb.SetColor(BaseColorId, col);
                        flashMpb.SetColor(ColorId, col);
                        coreFlashRenderer.SetPropertyBlock(flashMpb);
                    }
                }
            }

            if (shockwaveRing != null && shockwaveRing.gameObject.activeSelf)
            {
                const float ringDuration = 0.40f;
                if (elapsed >= ringDuration)
                {
                    shockwaveRing.gameObject.SetActive(false);
                }
                else
                {
                    float t = elapsed / ringDuration;
                    float ease = 1f - Mathf.Pow(1f - t, 2.8f);
                    float rad = Mathf.Lerp(0.75f, reducedEffects ? 6.5f : 11.8f, ease);
                    float h = Mathf.Lerp(0.85f, 0.14f, t);
                    shockwaveRing.localScale = new Vector3(rad, h, rad);
                    float alpha = Mathf.Pow(1f - t, 1.35f) * 0.72f;
                    float hdr = (reducedEffects ? 1.0f : 2.05f) * alpha;
                    if (shockwaveRenderer != null)
                    {
                        var col = new Color(hdr, hdr * 0.68f, hdr * 0.28f, alpha);
                        ringMpb.SetColor(BaseColorId, col);
                        ringMpb.SetColor(ColorId, col);
                        shockwaveRenderer.SetPropertyBlock(ringMpb);
                    }
                }
            }

            if (blastLight != null && blastLight.intensity > 0.01f)
            {
                const float lightDuration = 0.62f;
                float t = Mathf.Clamp01(elapsed / lightDuration);
                float flicker = 0.85f + 0.15f * Mathf.Sin(elapsed * 58f);
                blastLight.intensity = peakLightIntensity * Mathf.Pow(1f - t, 2.2f) * flicker;
            }
        }
    }
}
