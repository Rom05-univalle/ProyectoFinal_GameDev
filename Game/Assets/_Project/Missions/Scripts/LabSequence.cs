using UnityEngine;

namespace LineaDeRuptura.Missions
{
    /// <summary>
    /// Presentation controller for Mission05 ("Núcleo del laboratorio").
    /// Drives the Sector 02 biocontainment purge visuals, Sector 03 extraction helicopter
    /// approach and landing synchronized with MissionDirector.Stage/Remaining, rotor spin,
    /// rooftop helipad beacons, and clean reset on RPC_Retry.
    /// </summary>
    public sealed class LabSequence : MonoBehaviour
    {
        [Header("Authority Reference")]
        [SerializeField] private MissionDirector mission;

        [Header("Sector 02 · Biocontainment Core Purge")]
        [SerializeField] private Light[] corePurgeLights;
        [SerializeField] private ParticleSystem[] coreSteamVents;
        [SerializeField] private Color coreBreachColor = new Color(0.68f, 0.24f, 1.00f);
        [SerializeField] private Color coreCleanColor = new Color(0.12f, 0.98f, 0.56f);

        [Header("Indoor Sunlight Occlusion (Sectors 01-02)")]
        [SerializeField] private Light outdoorDaylight;
        [SerializeField] private float indoorCutoffZ = 97.5f;
        [SerializeField] private float rooftopFullSunZ = 109.0f;

        [Header("Sector 03 · Extraction Helicopter & Helipad")]
        [SerializeField] private Transform helicopterRoot;
        [SerializeField] private Transform mainRotor;
        [SerializeField] private Transform tailRotor;
        [SerializeField] private Light heliSearchlight;
        [SerializeField] private Vector3 approachStartPos = new Vector3(-76f, 40f, 224f);
        [SerializeField] private Vector3 approachControlPos = new Vector3(-44f, 19f, 174f);
        [SerializeField] private Vector3 landedPos = new Vector3(-14f, 3.60f, 146.8f);
        [SerializeField] private Vector3 landedEuler = new Vector3(0f, 180f, 0f);
        [SerializeField] private float holdDurationSeconds = 95f;
        [SerializeField] private float mainRotorDegPerSec = 900f;
        [SerializeField] private float tailRotorDegPerSec = 1520f;

        [Header("Helipad Beacons & Status")]
        [SerializeField] private Light[] helipadBeacons;
        [SerializeField] private float beaconIntensity = 10.5f;
        [SerializeField] private Color beaconHoldColor = new Color(1.0f, 0.58f, 0.12f);
        [SerializeField] private Color beaconOpenColor = new Color(0.18f, 0.96f, 0.48f);
        [SerializeField] private Renderer helipadIndicator;
        [SerializeField] private Material lockedMaterial;
        [SerializeField] private Material approachMaterial;
        [SerializeField] private Material openMaterial;
        [SerializeField] private AudioSource rotorAudio;

        private bool initialized;
        private bool wasSuccess;
        private Material lastIndicatorMat;
        private float smoothedApproach;
        private float outdoorBaseIntensity = -1f;

        private void Awake()
        {
            InitializeState();
        }

        private void InitializeState()
        {
            if (initialized) return;
            initialized = true;
            smoothedApproach = 0f;
            if (outdoorDaylight == null)
            {
                foreach (var l in FindObjectsByType<Light>(FindObjectsInactive.Include))
                {
                    if (l.type == LightType.Directional) { outdoorDaylight = l; break; }
                }
            }
            if (outdoorDaylight != null && outdoorBaseIntensity < 0f)
                outdoorBaseIntensity = outdoorDaylight.intensity > 0.01f ? outdoorDaylight.intensity : 1.48f;
            if (helicopterRoot != null)
            {
                helicopterRoot.position = approachStartPos;
                helicopterRoot.rotation = Quaternion.Euler(0f, 148f, 0f);
                helicopterRoot.gameObject.SetActive(false);
            }
        }

        private void Update()
        {
            InitializeState();
            float dt = Time.deltaTime;
            UpdateIndoorSunlightOcclusion(dt);
            if (mission == null || mission.Object == null || !mission.Object.IsValid)
            {
                ApplyCorePurge(MissionStage.Advance, dt);
                ApplyExtraction(MissionStage.Advance, 0f, dt);
                return;
            }

            var stage = mission.Stage;
            if (wasSuccess && stage != MissionStage.Success)
            {
                // Restore helicopter and approach progress cleanly on retry after victory.
                smoothedApproach = 0f;
                if (helicopterRoot != null)
                {
                    helicopterRoot.position = approachStartPos;
                    helicopterRoot.rotation = Quaternion.Euler(0f, 148f, 0f);
                    helicopterRoot.gameObject.SetActive(false);
                }
            }
            wasSuccess = stage == MissionStage.Success;

            float approachProgress = 0f;
            if (stage == MissionStage.ExtractionHold)
            {
                float rem = Mathf.Clamp(mission.Remaining, 0f, Mathf.Max(1f, holdDurationSeconds));
                approachProgress = 1f - (rem / Mathf.Max(1f, holdDurationSeconds));
            }
            else if (stage is MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success)
            {
                approachProgress = 1f;
            }

            ApplyCorePurge(stage, dt);
            ApplyExtraction(stage, approachProgress, dt);
        }

        private void ApplyCorePurge(MissionStage stage, float dt)
        {
            bool purging = stage == MissionStage.PumpHold;
            bool purged = stage is MissionStage.Yard or MissionStage.ExtractionHold
                or MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success;

            float pulse = 0.65f + 0.35f * Mathf.Sin(Time.time * 5.2f);
            Color targetColor = purged ? coreCleanColor : purging ? Color.Lerp(coreBreachColor, coreCleanColor, pulse) : coreBreachColor;
            float targetIntensity = purging ? 13.5f * pulse : purged ? 12.0f : 12.5f;

            if (corePurgeLights != null)
            {
                for (int i = 0; i < corePurgeLights.Length; i++)
                {
                    var l = corePurgeLights[i];
                    if (l == null) continue;
                    l.color = Color.Lerp(l.color, targetColor, Mathf.Clamp01(dt * 3.5f));
                    l.intensity = Mathf.MoveTowards(l.intensity, targetIntensity, dt * 12f);
                }
            }

            if (coreSteamVents != null)
            {
                float rate = purging ? 32f : purged ? 14f : 8f;
                for (int i = 0; i < coreSteamVents.Length; i++)
                {
                    var ps = coreSteamVents[i];
                    if (ps == null) continue;
                    var em = ps.emission;
                    em.rateOverTime = rate;
                }
            }
        }

        private void ApplyExtraction(MissionStage stage, float rawProgress, float dt)
        {
            bool heliVisible = stage is MissionStage.ExtractionHold or MissionStage.Evacuate
                or MissionStage.SealExit or MissionStage.Success;

            if (helicopterRoot != null)
            {
                if (helicopterRoot.gameObject.activeSelf != heliVisible)
                    helicopterRoot.gameObject.SetActive(heliVisible);

                // During Success, Mission05_Outro.playable takes over helicopterRoot position/rotation for liftoff.
                if (heliVisible && stage != MissionStage.Success)
                {
                    if (stage == MissionStage.ExtractionHold)
                    {
                        float targetT = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(rawProgress));
                        smoothedApproach = Mathf.MoveTowards(smoothedApproach, targetT, dt * 0.25f);
                        float t = smoothedApproach;
                        float inv = 1f - t;
                        Vector3 pos = inv * inv * approachStartPos + 2f * inv * t * approachControlPos + t * t * landedPos;
                        // Subtle realistic hover oscillation fading out smoothly on touchdown.
                        float hoverAmp = (1f - t) * 0.55f;
                        pos.y += Mathf.Sin(Time.time * 2.1f) * hoverAmp;

                        Vector3 tangent = 2f * inv * (approachControlPos - approachStartPos) + 2f * t * (landedPos - approachControlPos);
                        tangent.y = 0f;
                        Quaternion flightRot = tangent.sqrMagnitude > 0.01f
                            ? Quaternion.LookRotation(tangent.normalized, Vector3.up)
                            : Quaternion.Euler(landedEuler);
                        Quaternion targetRot = Quaternion.Slerp(flightRot, Quaternion.Euler(landedEuler), Mathf.SmoothStep(0.62f, 1.0f, t));
                        float bankRoll = Mathf.Sin(t * Mathf.PI) * 10f * (1f - t);
                        float flarePitch = Mathf.Sin(t * Mathf.PI) * 6f;
                        helicopterRoot.position = pos;
                        helicopterRoot.rotation = targetRot * Quaternion.Euler(flarePitch, 0f, bankRoll);
                    }
                    else
                    {
                        smoothedApproach = 1f;
                        helicopterRoot.position = Vector3.MoveTowards(helicopterRoot.position, landedPos, dt * 8f);
                        helicopterRoot.rotation = Quaternion.RotateTowards(helicopterRoot.rotation, Quaternion.Euler(landedEuler), dt * 60f);
                    }
                }
            }

            if (heliVisible)
            {
                if (mainRotor != null) mainRotor.Rotate(Vector3.up, mainRotorDegPerSec * dt, Space.Self);
                if (tailRotor != null) tailRotor.Rotate(Vector3.right, tailRotorDegPerSec * dt, Space.Self);
            }

            if (heliSearchlight != null)
            {
                bool activeLight = stage is MissionStage.ExtractionHold or MissionStage.Evacuate or MissionStage.SealExit;
                heliSearchlight.enabled = activeLight;
                if (activeLight)
                {
                    float sweep = stage == MissionStage.ExtractionHold ? Mathf.Sin(Time.time * 1.4f) * 20f : 0f;
                    heliSearchlight.transform.localRotation = Quaternion.Euler(28f, sweep, 0f);
                }
            }

            bool padOpen = stage is MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success;
            bool approaching = stage == MissionStage.ExtractionHold;
            float bPulse = 0.45f + 0.55f * Mathf.Sin(Time.time * 6.8f);
            float bTarget = approaching ? beaconIntensity * bPulse : padOpen ? beaconIntensity * 0.9f : 2.2f;
            Color bColor = padOpen ? beaconOpenColor : beaconHoldColor;
            if (helipadBeacons != null)
            {
                for (int i = 0; i < helipadBeacons.Length; i++)
                {
                    var l = helipadBeacons[i];
                    if (l == null) continue;
                    l.color = Color.Lerp(l.color, bColor, Mathf.Clamp01(dt * 5f));
                    l.intensity = Mathf.MoveTowards(l.intensity, bTarget, dt * 20f);
                    l.enabled = l.intensity > 0.05f;
                }
            }

            if (helipadIndicator != null)
            {
                var nextMat = padOpen ? openMaterial : approaching ? approachMaterial : lockedMaterial;
                if (nextMat != null && nextMat != lastIndicatorMat)
                {
                    helipadIndicator.sharedMaterial = nextMat;
                    lastIndicatorMat = nextMat;
                }
            }

            if (rotorAudio != null)
            {
                float volTarget = !heliVisible ? 0f
                    : stage == MissionStage.ExtractionHold ? Mathf.Lerp(0.08f, 0.44f, smoothedApproach)
                    : 0.46f;
                rotorAudio.volume = Mathf.MoveTowards(rotorAudio.volume, volTarget, dt * 0.7f);
                if (volTarget > 0.01f && !rotorAudio.isPlaying) rotorAudio.Play();
                else if (volTarget <= 0.01f && rotorAudio.volume <= 0.01f && rotorAudio.isPlaying) rotorAudio.Stop();
            }
        }
        private void UpdateIndoorSunlightOcclusion(float dt)
        {
            if (outdoorDaylight == null || outdoorBaseIntensity <= 0f) return;
            var cam = Camera.main;
            float z = cam != null ? cam.transform.position.z : 0f;
            // Sectors 01 and 02 are fully sealed indoor bunker chambers: completely suppress outdoor directional sun
            // so zero shadow-cascade leaks can ever touch interior walls or floors, then smoothly blend in on the rooftop ramp.
            float t = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(indoorCutoffZ, rooftopFullSunZ, z));
            float target = outdoorBaseIntensity * t;
            outdoorDaylight.intensity = Mathf.MoveTowards(outdoorDaylight.intensity, target, dt * 4.5f);
            outdoorDaylight.enabled = outdoorDaylight.intensity > 0.01f;
        }
    }
}
