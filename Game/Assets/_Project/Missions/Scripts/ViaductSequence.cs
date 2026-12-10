using UnityEngine;
using UnityEngine.AI;

namespace LineaDeRuptura.Missions
{
    /// <summary>
    /// Presentation controller for Mission04 ("Viaducto roto").
    /// Drives the 26 m bascule drawbridge lowering in sync with MissionDirector.Stage/Remaining,
    /// controls the near safety barrier and NavMeshObstacle while raised, pulses hydraulic beacons,
    /// switches Laboratory airlock lights to clean decontamination white on SealExit/Success,
    /// and restores state cleanly on RPC_Retry.
    /// </summary>
    public sealed class ViaductSequence : MonoBehaviour
    {
        [SerializeField] private MissionDirector mission;
        [SerializeField] private Transform drawbridgePivot;
        [SerializeField] private float raisedPitchDeg = -64f;
        [SerializeField] private float holdDurationSeconds = 95f;
        [SerializeField] private float bridgeLerpSpeed = 28f;
        [SerializeField] private Transform barrierArm;
        [SerializeField] private float barrierOpenAngleDeg = -82f;
        [SerializeField] private Collider barrierCollider;
        [SerializeField] private NavMeshObstacle barrierObstacle;
        [SerializeField] private Light[] beacons;
        [SerializeField] private float beaconIntensity = 9.5f;
        [SerializeField] private Renderer crossingIndicator;
        [SerializeField] private Material lockedMaterial;
        [SerializeField] private Material loweringMaterial;
        [SerializeField] private Material openMaterial;
        [SerializeField] private Light[] airlockDeconLights;
        [SerializeField] private Color airlockAlertColor = new Color(1.0f, 0.62f, 0.20f);
        [SerializeField] private Color airlockCleanColor = new Color(0.86f, 0.96f, 1.0f);
        [SerializeField] private AudioSource hydraulicHum;
        [SerializeField] private Transform introTrainRoot;

        private float currentBridgePitch;
        private float currentBarrierAngle;
        private Vector3 dockedTrainLocalPos;
        private Quaternion dockedTrainLocalRot;
        private bool initialized;
        private bool wasSuccess;
        private Material lastIndicatorMat;
        internal bool CrossingReady => Mathf.Abs(currentBridgePitch) < 1f && barrierCollider != null && !barrierCollider.enabled;

        private void Awake()
        {
            CacheRestState();
        }

        private void CacheRestState()
        {
            if (initialized) return;
            initialized = true;
            currentBridgePitch = raisedPitchDeg;
            currentBarrierAngle = 0f;
            if (drawbridgePivot != null)
                drawbridgePivot.localRotation = Quaternion.Euler(currentBridgePitch, 0f, 0f);
            if (introTrainRoot != null)
            {
                dockedTrainLocalPos = introTrainRoot.localPosition;
                dockedTrainLocalRot = introTrainRoot.localRotation;
            }
        }

        private void Update()
        {
            CacheRestState();
            if (mission == null || mission.Object == null || !mission.Object.IsValid)
            {
                ApplyVisualState(MissionStage.Advance, 0f, Time.deltaTime);
                return;
            }

            var stage = mission.Stage;
            if (wasSuccess && stage != MissionStage.Success && introTrainRoot != null)
            {
                // Restore docked train position cleanly when retrying after victory.
                introTrainRoot.localPosition = dockedTrainLocalPos;
                introTrainRoot.localRotation = dockedTrainLocalRot;
            }
            wasSuccess = stage == MissionStage.Success;

            float progress = 0f;
            if (stage == MissionStage.ExtractionHold)
            {
                float rem = Mathf.Clamp(mission.Remaining, 0f, Mathf.Max(1f, holdDurationSeconds));
                progress = 1f - (rem / Mathf.Max(1f, holdDurationSeconds));
                progress = Mathf.SmoothStep(0f, 1f, progress);
            }
            else if (stage is MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success)
            {
                progress = 1f;
            }

            ApplyVisualState(stage, progress, Time.deltaTime);
        }

        private void ApplyVisualState(MissionStage stage, float lowerProgress, float dt)
        {
            float targetPitch = Mathf.Lerp(raisedPitchDeg, 0f, lowerProgress);
            currentBridgePitch = Mathf.MoveTowards(currentBridgePitch, targetPitch, dt * bridgeLerpSpeed);
            if (drawbridgePivot != null)
                drawbridgePivot.localRotation = Quaternion.Euler(currentBridgePitch, 0f, 0f);

            bool bridgeOpen = stage is MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success;
            float targetBarrier = bridgeOpen ? barrierOpenAngleDeg : 0f;
            currentBarrierAngle = Mathf.MoveTowards(currentBarrierAngle, targetBarrier, dt * 110f);
            if (barrierArm != null)
                barrierArm.localRotation = Quaternion.Euler(0f, 0f, currentBarrierAngle);
            if (barrierCollider != null && barrierCollider.enabled == bridgeOpen)
                barrierCollider.enabled = !bridgeOpen;
            if (barrierObstacle != null && barrierObstacle.enabled == bridgeOpen)
                barrierObstacle.enabled = !bridgeOpen;

            bool lowering = stage == MissionStage.ExtractionHold;
            float pulse = 0.45f + 0.55f * Mathf.Sin(Time.time * 7.0f);
            float beaconTarget = lowering ? beaconIntensity * pulse : bridgeOpen ? beaconIntensity * 0.6f : 0f;
            SetLightArray(beacons, beaconTarget, dt * 20f);

            if (crossingIndicator != null)
            {
                var nextMat = bridgeOpen ? openMaterial : lowering ? loweringMaterial : lockedMaterial;
                if (nextMat != null && nextMat != lastIndicatorMat)
                {
                    crossingIndicator.sharedMaterial = nextMat;
                    lastIndicatorMat = nextMat;
                }
            }

            bool sealedClean = stage is MissionStage.SealExit or MissionStage.Success;
            if (airlockDeconLights != null)
            {
                var targetColor = sealedClean ? airlockCleanColor : airlockAlertColor;
                float targetInt = sealedClean ? 8.0f : bridgeOpen ? 5.5f : 3.2f;
                for (int i = 0; i < airlockDeconLights.Length; i++)
                {
                    var l = airlockDeconLights[i];
                    if (l == null) continue;
                    l.color = Color.Lerp(l.color, targetColor, Mathf.Clamp01(dt * 4f));
                    l.intensity = Mathf.MoveTowards(l.intensity, targetInt, dt * 8f);
                }
            }

            if (hydraulicHum != null)
            {
                float volTarget = lowering ? 0.42f : 0f;
                hydraulicHum.volume = Mathf.MoveTowards(hydraulicHum.volume, volTarget, dt * 0.8f);
                if (volTarget > 0.01f && !hydraulicHum.isPlaying) hydraulicHum.Play();
                else if (volTarget <= 0.01f && hydraulicHum.volume <= 0.01f && hydraulicHum.isPlaying) hydraulicHum.Stop();
            }
        }

        private static void SetLightArray(Light[] lights, float target, float maxDelta)
        {
            if (lights == null) return;
            for (int i = 0; i < lights.Length; i++)
            {
                var l = lights[i];
                if (l == null) continue;
                l.intensity = Mathf.MoveTowards(l.intensity, target, maxDelta);
                l.enabled = l.intensity > 0.02f;
            }
        }
    }
}
