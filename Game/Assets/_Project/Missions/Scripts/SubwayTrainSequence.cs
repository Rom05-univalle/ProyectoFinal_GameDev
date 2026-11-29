using UnityEngine;

namespace LineaDeRuptura.Missions
{
    /// <summary>
    /// Presentation controller for the evacuation metro train in Mission03.
    /// Synchronizes sliding doors, headlights, interior power-up lights, departure beacons,
    /// and station reset on retry strictly from the authoritative MissionDirector.Stage.
    /// </summary>
    public sealed class SubwayTrainSequence : MonoBehaviour
    {
        [SerializeField] private MissionDirector mission;
        [SerializeField] private Transform trainRoot;
        [SerializeField] private Transform leftDoor;
        [SerializeField] private Transform rightDoor;
        [SerializeField] private float doorSlideDistance = 1.24f;
        [SerializeField] private float doorSpeed = 2.4f;
        [SerializeField] private Light[] headlights;
        [SerializeField] private float headlightIntensity = 18f;
        [SerializeField] private Light[] interiorLights;
        [SerializeField] private float interiorIntensity = 6.5f;
        [SerializeField] private Light[] beacons;
        [SerializeField] private float beaconIntensity = 8.5f;
        [SerializeField] private Renderer boardingIndicator;
        [SerializeField] private Material lockedMaterial;
        [SerializeField] private Material chargingMaterial;
        [SerializeField] private Material openMaterial;
        [SerializeField] private AudioSource trainHum;

        private Vector3 dockedLocalPos;
        private Quaternion dockedLocalRot;
        private Vector3 leftClosedLocalPos;
        private Vector3 rightClosedLocalPos;
        private bool initialized;
        private bool wasSuccess;
        private Material lastIndicatorMat;

        private void Awake()
        {
            CacheRestTransforms();
        }

        private void CacheRestTransforms()
        {
            if (initialized) return;
            initialized = true;
            if (trainRoot != null)
            {
                dockedLocalPos = trainRoot.localPosition;
                dockedLocalRot = trainRoot.localRotation;
            }
            if (leftDoor != null) leftClosedLocalPos = leftDoor.localPosition;
            if (rightDoor != null) rightClosedLocalPos = rightDoor.localPosition;
        }

        private void Update()
        {
            CacheRestTransforms();
            if (mission == null || mission.Object == null || !mission.Object.IsValid)
            {
                ApplyVisualState(MissionStage.Advance, Time.deltaTime);
                return;
            }

            var stage = mission.Stage;
            if (wasSuccess && stage != MissionStage.Success && trainRoot != null)
            {
                // Restore train back at platform when the squad chooses "Jugar de nuevo".
                trainRoot.localPosition = dockedLocalPos;
                trainRoot.localRotation = dockedLocalRot;
            }
            wasSuccess = stage == MissionStage.Success;
            ApplyVisualState(stage, Time.deltaTime);
        }

        private void ApplyVisualState(MissionStage stage, float dt)
        {
            bool doorsOpen = stage == MissionStage.Evacuate;
            if (leftDoor != null)
            {
                var targetL = leftClosedLocalPos + Vector3.forward * (doorsOpen ? doorSlideDistance : 0f);
                leftDoor.localPosition = Vector3.MoveTowards(leftDoor.localPosition, targetL, dt * doorSpeed);
            }
            if (rightDoor != null)
            {
                var targetR = rightClosedLocalPos - Vector3.forward * (doorsOpen ? doorSlideDistance : 0f);
                rightDoor.localPosition = Vector3.MoveTowards(rightDoor.localPosition, targetR, dt * doorSpeed);
            }

            bool powered = stage is MissionStage.Yard or MissionStage.ExtractionHold or
                MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success;
            bool energizing = stage is MissionStage.ExtractionHold or MissionStage.Evacuate or
                MissionStage.SealExit or MissionStage.Success;

            float headTarget = energizing ? headlightIntensity : powered ? headlightIntensity * 0.12f : 0f;
            SetLightArray(headlights, headTarget, dt * 10f);

            float intTarget = energizing ? interiorIntensity : powered ? interiorIntensity * 0.55f : interiorIntensity * 0.18f;
            SetLightArray(interiorLights, intTarget, dt * 5f);

            float pulse = 0.55f + 0.45f * Mathf.Sin(Time.time * 6.5f);
            float beaconTarget = stage == MissionStage.ExtractionHold ? beaconIntensity * pulse
                : stage is MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success ? beaconIntensity
                : 0f;
            SetLightArray(beacons, beaconTarget, dt * 18f);

            if (boardingIndicator != null)
            {
                var nextMat = stage == MissionStage.Evacuate ? openMaterial
                    : stage is MissionStage.ExtractionHold or MissionStage.SealExit ? chargingMaterial
                    : lockedMaterial;
                if (nextMat != null && nextMat != lastIndicatorMat)
                {
                    boardingIndicator.sharedMaterial = nextMat;
                    lastIndicatorMat = nextMat;
                }
            }

            if (trainHum != null)
            {
                float volTarget = energizing ? 0.46f : powered ? 0.14f : 0f;
                trainHum.volume = Mathf.MoveTowards(trainHum.volume, volTarget, dt * 0.7f);
                if (volTarget > 0.01f && !trainHum.isPlaying) trainHum.Play();
                else if (volTarget <= 0.01f && trainHum.volume <= 0.01f && trainHum.isPlaying) trainHum.Stop();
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
