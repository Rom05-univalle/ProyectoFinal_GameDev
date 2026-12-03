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
        private float flashDuration = 0.055f;
        private bool showingRifle;
        private float peakLightIntensity;
        private float lightTimer;
        private float lightDuration = 0.075f;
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

            showingRifle = isRifle;
            flashDuration = isRifle ? 0.064f : 0.048f;
            flashTimer = flashDuration;
            lightDuration = isRifle ? 0.085f : 0.062f;
            lightTimer = lightDuration;

            var activeRoot = isRifle ? rifleMeshRoot : pistolMeshRoot;
            var inactiveRoot = isRifle ? pistolMeshRoot : rifleMeshRoot;
            if (inactiveRoot != null) inactiveRoot.SetActive(false);

            float scaleJitter = (isRifle ? Random.Range(1.06f, 1.34f) : Random.Range(0.98f, 1.22f)) * (reducedEffects ? 0.55f : 1.0f);
            baseScale = Vector3.one * scaleJitter;
            // Random roll around barrel axis makes every rapid-fire frame look distinct and organic.
            var alignedRot = Quaternion.LookRotation(forward, Vector3.up) * Quaternion.AngleAxis(Random.Range(0f, 360f), Vector3.forward);
            if (activeRoot != null)
            {
                activeRoot.transform.SetPositionAndRotation(muzzlePos, alignedRot);
                activeRoot.transform.localScale = baseScale;
                activeRoot.SetActive(true);
            }

            if (flashLight != null)
            {
                flashLight.transform.position = muzzlePos + forward * 0.14f;
                flashLight.range = isRifle ? 10.5f : 7.0f;
                peakLightIntensity = reducedEffects ? (isRifle ? 1.8f : 1.0f) : (isRifle ? 14.0f : 8.5f);
                flashLight.intensity = peakLightIntensity;
            }

            if (sparkBurst != null)
            {
                int sparkCount = reducedEffects ? (isRifle ? 5 : 3) : (isRifle ? 15 : 9);
                for (int i = 0; i < sparkCount; i++)
                {
                    var spread = forward + Random.insideUnitSphere * (isRifle ? 0.34f : 0.28f);
                    sparkBurst.Emit(new ParticleSystem.EmitParams
                    {
                        position = muzzlePos + forward * Random.Range(0.02f, 0.12f),
                        velocity = spread.normalized * Random.Range(isRifle ? 14f : 10f, isRifle ? 28f : 20f),
                        startSize = Random.Range(0.032f, isRifle ? 0.072f : 0.055f),
                        startLifetime = Random.Range(0.06f, 0.15f),
                        startColor = Color.Lerp(new Color(1f, 0.94f, 0.65f, 1f), new Color(1f, 0.45f, 0.10f, 1f), Random.value)
                    }, 1);
                }
            }

            if (gunSmoke != null)
            {
                int smokeCount = isRifle ? 4 : 2;
                for (int i = 0; i < smokeCount; i++)
                {
                    gunSmoke.Emit(new ParticleSystem.EmitParams
                    {
                        position = muzzlePos + forward * Random.Range(0.04f, 0.22f),
                        velocity = forward * Random.Range(0.9f, 2.2f) + Vector3.up * Random.Range(0.35f, 0.85f) + Random.insideUnitSphere * 0.35f,
                        startSize = Random.Range(0.10f, isRifle ? 0.20f : 0.15f),
                        startLifetime = Random.Range(0.32f, 0.58f),
                        rotation = Random.Range(0f, 360f),
                        startColor = new Color(0.45f, 0.43f, 0.40f, isRifle ? 0.34f : 0.25f)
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
                    startSize = isRifle ? 1.15f : 0.95f,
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
                        activeRoot.transform.localScale = baseScale * Mathf.Lerp(0.55f, 1.08f, norm);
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
            float hdr = (reducedEffects ? 1.2f : 3.8f) * Mathf.Pow(norm, 0.62f);
            var col = new Color(hdr, hdr * Mathf.Lerp(0.55f, 0.95f, norm), hdr * Mathf.Lerp(0.12f, 0.72f, norm), norm);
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
