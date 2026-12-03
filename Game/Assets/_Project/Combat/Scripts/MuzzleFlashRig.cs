using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class MuzzleFlashRig : MonoBehaviour
    {
        [SerializeField] private GameObject rifleMeshRoot;
        [SerializeField] private GameObject pistolMeshRoot;
        [SerializeField] private Renderer[] rifleRenderers;
        [SerializeField] private Renderer[] pistolRenderers;
        [SerializeField] private Light flashLight;
        [SerializeField] private ParticleSystem sparkBurst;
        [SerializeField] private ParticleSystem gunSmoke;
        [SerializeField] private ParticleSystem shellEject;

        private static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
        private static readonly int ColorId = Shader.PropertyToID("_Color");
        private MaterialPropertyBlock mpb;
        private float flashTimer;
        private float flashDuration = 0.040f;
        private bool showingRifle;
        private float peakLightIntensity;
        private float lightTimer;
        private float lightDuration = 0.055f;
        private Vector3 baseScale = Vector3.one;

        private void Awake()
        {
            mpb = new MaterialPropertyBlock();
            HideMeshes();
            if (flashLight != null) flashLight.intensity = 0f;
        }

        public void Fire(Vector3 muzzlePos, Vector3 forward, Vector3 right, bool isRifle, bool reducedEffects)
        {
            if (forward.sqrMagnitude < 0.0001f) forward = Vector3.forward;
            forward.Normalize();
            if (right.sqrMagnitude < 0.0001f) right = Vector3.Cross(Vector3.up, forward).normalized;

            // Anchor strictly ahead of barrel tip so combustion gas never clips back into the weapon or operator arm.
            Vector3 emitterPos = muzzlePos + forward * (isRifle ? 0.065f : 0.045f);

            showingRifle = isRifle;
            flashDuration = isRifle ? 0.042f : 0.032f;
            flashTimer = flashDuration;
            lightDuration = isRifle ? 0.060f : 0.046f;
            lightTimer = lightDuration;

            var activeRoot = isRifle ? rifleMeshRoot : pistolMeshRoot;
            var inactiveRoot = isRifle ? pistolMeshRoot : rifleMeshRoot;
            if (inactiveRoot != null) inactiveRoot.SetActive(false);

            float scaleJitter = (isRifle ? Random.Range(0.76f, 0.94f) : Random.Range(0.70f, 0.86f)) * (reducedEffects ? 0.55f : 1.0f);
            baseScale = Vector3.one * scaleJitter;
            var alignedRot = Quaternion.LookRotation(forward, Vector3.up) * Quaternion.AngleAxis(Random.Range(0f, 360f), Vector3.forward);
            if (activeRoot != null)
            {
                activeRoot.transform.SetPositionAndRotation(emitterPos, alignedRot);
                activeRoot.transform.localScale = baseScale;
                activeRoot.SetActive(true);
            }

            if (flashLight != null)
            {
                flashLight.transform.position = emitterPos + forward * 0.16f;
                flashLight.range = isRifle ? 7.5f : 5.2f;
                peakLightIntensity = reducedEffects ? (isRifle ? 1.2f : 0.8f) : (isRifle ? 7.5f : 4.8f);
                flashLight.intensity = peakLightIntensity;
            }

            if (sparkBurst != null)
            {
                int sparkCount = reducedEffects ? (isRifle ? 3 : 2) : (isRifle ? 6 : 4);
                for (int i = 0; i < sparkCount; i++)
                {
                    var spread = forward + Random.insideUnitSphere * (isRifle ? 0.16f : 0.14f);
                    sparkBurst.Emit(new ParticleSystem.EmitParams
                    {
                        position = emitterPos + forward * Random.Range(0.03f, 0.10f),
                        velocity = spread.normalized * Random.Range(isRifle ? 12f : 9f, isRifle ? 20f : 15f),
                        startSize = Random.Range(0.014f, isRifle ? 0.030f : 0.022f),
                        startLifetime = Random.Range(0.045f, 0.095f),
                        startColor = Color.Lerp(new Color(1f, 0.92f, 0.68f, 0.92f), new Color(1f, 0.58f, 0.18f, 0.85f), Random.value)
                    }, 1);
                }
            }

            if (gunSmoke != null)
            {
                int smokeCount = isRifle ? 3 : 2;
                for (int i = 0; i < smokeCount; i++)
                {
                    gunSmoke.Emit(new ParticleSystem.EmitParams
                    {
                        position = emitterPos + forward * Random.Range(0.04f, 0.18f),
                        velocity = forward * Random.Range(1.0f, 2.2f) + Vector3.up * Random.Range(0.30f, 0.70f) + Random.insideUnitSphere * 0.22f,
                        startSize = Random.Range(0.08f, isRifle ? 0.16f : 0.12f),
                        startLifetime = Random.Range(0.28f, 0.50f),
                        rotation = Random.Range(0f, 360f),
                        startColor = new Color(0.42f, 0.41f, 0.39f, isRifle ? 0.28f : 0.22f)
                    }, 1);
                }
            }

            if (shellEject != null)
            {
                Vector3 breechPos = muzzlePos - forward * (isRifle ? 0.42f : 0.22f) + right * 0.05f + Vector3.up * 0.03f;
                Vector3 ejectVel = right * Random.Range(2.1f, 3.3f) + Vector3.up * Random.Range(1.4f, 2.4f) - forward * Random.Range(0.2f, 0.9f);
                shellEject.Emit(new ParticleSystem.EmitParams
                {
                    position = breechPos,
                    velocity = ejectVel,
                    angularVelocity3D = new Vector3(Random.Range(-720f, 720f), Random.Range(-720f, 720f), Random.Range(-720f, 720f)),
                    startSize = isRifle ? 1.05f : 0.88f,
                    startLifetime = Random.Range(1.2f, 1.7f),
                    startColor = Color.white
                }, 1);
            }

            ApplyFlashColor(1f, reducedEffects);
        }

        private void LateUpdate()
        {
            if (flashTimer > 0f)
            {
                flashTimer -= Time.deltaTime;
                if (flashTimer <= 0f)
                {
                    HideMeshes();
                }
                else
                {
                    float norm = Mathf.Clamp01(flashTimer / flashDuration);
                    var activeRoot = showingRifle ? rifleMeshRoot : pistolMeshRoot;
                    if (activeRoot != null)
                        activeRoot.transform.localScale = baseScale * Mathf.Lerp(0.62f, 1.02f, norm);
                    ApplyFlashColor(norm, Player.ShoulderCamera.ReducedEffects);
                }
            }

            if (lightTimer > 0f && flashLight != null)
            {
                lightTimer -= Time.deltaTime;
                float t = Mathf.Clamp01(lightTimer / lightDuration);
                flashLight.intensity = peakLightIntensity * (t * t);
            }
        }

        private void ApplyFlashColor(float norm, bool reducedEffects)
        {
            var renderers = showingRifle ? rifleRenderers : pistolRenderers;
            if (renderers == null || mpb == null) return;
            float hdr = (reducedEffects ? 0.95f : 1.95f) * Mathf.Pow(norm, 0.75f);
            var col = new Color(hdr, hdr * Mathf.Lerp(0.62f, 0.92f, norm), hdr * Mathf.Lerp(0.22f, 0.72f, norm), norm * 0.92f);
            mpb.SetColor(BaseColorId, col);
            mpb.SetColor(ColorId, col);
            for (int i = 0; i < renderers.Length; i++)
                if (renderers[i] != null) renderers[i].SetPropertyBlock(mpb);
        }

        public void HideMeshes()
        {
            flashTimer = 0f;
            if (rifleMeshRoot != null) rifleMeshRoot.SetActive(false);
            if (pistolMeshRoot != null) pistolMeshRoot.SetActive(false);
        }

        private void OnDisable()
        {
            HideMeshes();
            if (flashLight != null) flashLight.intensity = 0f;
        }
    }
}
