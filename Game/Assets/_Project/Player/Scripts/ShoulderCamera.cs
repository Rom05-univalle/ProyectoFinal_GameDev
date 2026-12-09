using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Progression;
using LineaDeRuptura.UI;
using Unity.Cinemachine;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;

namespace LineaDeRuptura.Player
{
    [DefaultExecutionOrder(-50)]
    public sealed class ShoulderCamera : MonoBehaviour
    {
        [SerializeField] private GameSession session;
        [SerializeField] private LocalInputReader input;
        [SerializeField] private Transform trackingTarget;
        [SerializeField] private CinemachineCamera virtualCamera;
        [SerializeField] private CinemachineThirdPersonFollow follow;
        private const int WorldCollisionMask = 1; // Default layer only (ignores Layer 2 AntiClimbVolume and player hitboxes)
        private const float DefaultShoulderX = 0.55f;
        private const float DefaultVerticalArm = 0.15f;
        private const float PivotProbeRadius = 0.15f;
        private const float PivotPadding = 0.03f;
        private const float CameraProbeRadius = 0.18f;
        private const float CameraPadding = 0.05f;
        private const float DiagonalProbeRadius = 0.14f;
        private const float SelfHideDistance = 0.46f;
        private const float SelfShowDistance = 0.54f;
        private readonly List<PlayerMotor> aliveAllies = new(4);
        private readonly Dictionary<Renderer, ShadowCastingMode> hiddenRenderers = new();
        private CinematicPresenter cinematics;
        private PlayerMotor hiddenPlayer;
        private bool localBodyHidden;
        private int spectateIndex = -1;
        private bool wasDowned;
        private bool wasDead;
        private bool rigInitialized;
        private float currentSideScale = 1f;
        private float currentVertScale = 1f;
        private float desiredBaseDistance = 3.2f;
        private float currentDistance = 3.2f;
        private PlayerCombat observedCombat;
        private int observedShot;
        private int observedMeleeContact;
        private float observedHealth;
        private float lensPulse;
        private float recoilPitch;
        private float recoilYaw;
        private float shakeTrauma;
        private float shakeSeed;
        private bool wasDodging, wasGrounded;
        public static bool ReducedEffects { get; private set; }
        private const string ReducedEffectsKey = "campaign.options.reducedEffects";

        public void BlastPulse(Vector3 position)
        {
            if (session.LocalPlayer == null) return;
            float dist = Vector3.Distance(position, session.LocalPlayer.transform.position);
            float proximity = Mathf.Clamp01(1f - dist / 24f);
            if (proximity <= 0.01f) return;
            float scale = ReducedEffects ? 0.25f : 1f;
            lensPulse = Mathf.Max(lensPulse, 6.2f * proximity * scale);
            shakeTrauma = Mathf.Clamp01(shakeTrauma + (0.45f + 0.55f * proximity) * scale);
            recoilPitch -= 3.2f * proximity * scale;
        }

        public bool Spectating { get; private set; }
        public string SpectatedName { get; private set; }
        public int AliveTeammateCount => aliveAllies.Count;

        private void Awake()
        {
            ReducedEffects = PlayerPrefs.GetInt(ReducedEffectsKey) != 0;
            cinematics = FindAnyObjectByType<CinematicPresenter>();
            if (follow != null)
            {
                follow.CameraSide = 1f;
                // ShoulderCamera owns the single unified collision solver so Cinemachine's
                // internal AvoidObstacles and Damping never fight or pop against it.
                follow.Damping = Vector3.zero;
                follow.AvoidObstacles.Enabled = false;
            }
            var mainCam = Camera.main;
            if (mainCam != null && mainCam.nearClipPlane > 0.10f)
                mainCam.nearClipPlane = 0.10f;
        }

        private void OnEnable() => CinemachineCore.CameraUpdatedEvent.AddListener(OnCameraUpdated);

        private void OnDisable()
        {
            CinemachineCore.CameraUpdatedEvent.RemoveListener(OnCameraUpdated);
            RestoreHiddenPlayer();
        }

        private void CollectAliveTeammates(PlayerMotor local)
        {
            aliveAllies.Clear();
            var runner = session != null ? session.Runner : null;
            if (runner == null || !runner.IsRunning) return;
            foreach (var p in runner.ActivePlayers)
            {
                if (!runner.TryGetPlayerObject(p, out var obj) || obj == null || !obj.IsValid) continue;
                var motor = obj.GetComponent<PlayerMotor>();
                if (motor == null || motor == local) continue;
                var v = motor.GetComponent<PlayerVitals>();
                if (v != null && (v.Alive || (local == null && !v.Dead))) aliveAllies.Add(motor);
            }
            // In single-mode editor verification, allow spectating spawned non-local players too.
            if (aliveAllies.Count == 0 && runner.GameMode == GameMode.Single)
            {
                foreach (var motor in FindObjectsByType<PlayerMotor>())
                {
                    if (motor == null || motor == local || motor.HasInputAuthority) continue;
                    var v = motor.GetComponent<PlayerVitals>();
                    if (v != null && v.Alive) aliveAllies.Add(motor);
                }
            }
        }

        private static string ResolveName(PlayerMotor target)
        {
            if (target == null) return "";
            string raw = target.DisplayName.ToString();
            return string.IsNullOrWhiteSpace(raw) ? ClassProfile.Label(target.Operator) : raw;
        }

        private void LateUpdate()
        {
            if (Keyboard.current != null && Keyboard.current.f8Key.wasPressedThisFrame)
            {
                ReducedEffects = !ReducedEffects;
                PlayerPrefs.SetInt(ReducedEffectsKey, ReducedEffects ? 1 : 0);
                PlayerPrefs.Save();
            }
            var player = session.LocalPlayer;
            bool waitingSpectator = player == null && session.IsSpectator;
            virtualCamera.enabled = player != null || waitingSpectator;
            if (player == null && !waitingSpectator)
            {
                RestoreHiddenPlayer();
                rigInitialized = false;
                Spectating = false;
                SpectatedName = null;
                aliveAllies.Clear();
                return;
            }
            var vitals = player != null ? player.GetComponent<PlayerVitals>() : null;
            bool alive = !waitingSpectator && (vitals == null || vitals.Alive);
            bool dead = waitingSpectator || (vitals != null && vitals.Dead);
            bool downed = vitals != null && vitals.Downed;
            bool beingRevived = vitals != null && vitals.BeingAssisted(out _);

            if (alive)
            {
                spectateIndex = -1;
                wasDowned = false;
                wasDead = false;
                Spectating = false;
                SpectatedName = null;
                aliveAllies.Clear();
            }
            else
            {
                CollectAliveTeammates(player);
                if (downed && !wasDowned)
                    spectateIndex = -1;
                if (dead && !wasDead && aliveAllies.Count > 0)
                    spectateIndex = 0;
                wasDowned = downed;
                wasDead = dead;

                if (beingRevived)
                    spectateIndex = -1;
                else if (aliveAllies.Count == 0)
                    spectateIndex = -1;
                else
                {
                    if (dead && spectateIndex < 0)
                        spectateIndex = 0;
                    if (spectateIndex >= aliveAllies.Count)
                        spectateIndex = aliveAllies.Count - 1;

                    bool canControl = input != null && input.Captured && (cinematics == null || !cinematics.Playing);
                    if (canControl)
                    {
                        var mouse = Mouse.current;
                        var keyboard = Keyboard.current;
                        if (mouse != null && mouse.leftButton.wasPressedThisFrame)
                            spectateIndex = spectateIndex < 0 ? 0 : (spectateIndex + 1) % aliveAllies.Count;
                        else if (mouse != null && mouse.rightButton.wasPressedThisFrame)
                            spectateIndex = spectateIndex < 0 ? aliveAllies.Count - 1 : (spectateIndex - 1 + aliveAllies.Count) % aliveAllies.Count;
                        else if (downed && keyboard != null && keyboard.spaceKey.wasPressedThisFrame)
                            spectateIndex = spectateIndex >= 0 ? -1 : 0;
                    }
                }
            }

            PlayerMotor focus = player;
            if (!alive && spectateIndex >= 0 && spectateIndex < aliveAllies.Count && aliveAllies[spectateIndex] != null)
            {
                focus = aliveAllies[spectateIndex];
                Spectating = true;
                SpectatedName = ResolveName(focus);
            }
            else
            {
                Spectating = false;
                SpectatedName = null;
            }
            if (focus == null)
            {
                virtualCamera.enabled = false;
                rigInitialized = false;
                return;
            }

            var focusVitals = focus.GetComponent<PlayerVitals>();
            bool focusAlive = focusVitals == null || focusVitals.Alive;
            float height = !focusAlive ? 0.65f : focus.Crouching ? 0.85f : 1.55f;
            Vector3 headCenter = focus.transform.position + Vector3.up * height;
            Quaternion camRot = Quaternion.Euler(input.Pitch, input.Yaw, 0f);
            trackingTarget.position = headCenter;
            trackingTarget.rotation = camRot;

            float dt = Time.deltaTime;
            float aimBlend = 1f - Mathf.Exp(-10f * dt);
            float recoverPivotBlend = 1f - Mathf.Exp(-7f * dt);
            float recoverDistBlend = 1f - Mathf.Exp(-6.5f * dt);
            bool aiming = alive && input.Aiming;
            float targetBaseDist = Spectating ? 3.5f : aiming ? 1.5f : 3.2f;
            if (!rigInitialized)
            {
                rigInitialized = true;
                currentSideScale = 1f;
                currentVertScale = 1f;
                desiredBaseDistance = targetBaseDist;
                currentDistance = targetBaseDist;
            }
            else
            {
                desiredBaseDistance = Mathf.Lerp(desiredBaseDistance, targetBaseDist, aimBlend);
            }

            // Match CinemachineThirdPersonFollow.GetRawRigPositions exactly:
            // lift vertically first (staying above waist-high crates/barriers/rails) then extend right shoulder.
            Quaternion heading = Quaternion.Euler(0f, input.Yaw, 0f);
            Vector3 vertStep = camRot * new Vector3(0f, DefaultVerticalArm, 0f);
            Vector3 sideStep = heading * new Vector3(DefaultShoulderX, 0f, 0f);
            Vector3 camBack = -(camRot * Vector3.forward);

            // Keep right-shoulder framing stable: never flip to the opposite shoulder and never lurch upward.
            float safeVertScale = ComputeSafeSegmentScale(headCenter, vertStep);
            currentVertScale = safeVertScale < currentVertScale
                ? safeVertScale
                : Mathf.Lerp(currentVertScale, safeVertScale, recoverPivotBlend);

            Vector3 pivotOrigin = headCenter + vertStep * currentVertScale;
            float safeSideScale = ComputeSafeSegmentScale(pivotOrigin, sideStep);
            currentSideScale = safeSideScale < currentSideScale
                ? safeSideScale
                : Mathf.Lerp(currentSideScale, safeSideScale, recoverPivotBlend);

            Vector3 handPos = pivotOrigin + sideStep * currentSideScale;
            float safeDistance = ComputeSafeDistance(headCenter, handPos, camBack, desiredBaseDistance);

            // Pull inward immediately on obstacle contact to guarantee zero wall clipping / black screens,
            // and always glide smoothly outward when space opens up so props/corners never cause sudden distance pops.
            float nextDistance = safeDistance < currentDistance
                ? safeDistance
                : Mathf.Lerp(currentDistance, safeDistance, recoverDistBlend);

            // Safety check: if outward recovery touches a newly rotated corner, step INWARD only (never jump outward).
            while (nextDistance > 0.02f &&
                   Physics.CheckSphere(handPos + camBack * nextDistance, 0.14f,
                       WorldCollisionMask, QueryTriggerInteraction.Ignore))
            {
                nextDistance = Mathf.Max(0f, nextDistance - 0.04f);
            }
            currentDistance = Mathf.Min(nextDistance, safeDistance);

            float currentShoulderX = DefaultShoulderX * currentSideScale;
            float currentVerticalArm = DefaultVerticalArm * currentVertScale;

            follow.Damping = Vector3.zero;
            follow.AvoidObstacles.Enabled = false;
            var shoulder = follow.ShoulderOffset;
            shoulder.x = currentShoulderX;
            shoulder.y = 0f;
            shoulder.z = 0f;
            follow.ShoulderOffset = shoulder;
            follow.VerticalArmLength = currentVerticalArm;
            follow.CameraDistance = currentDistance;
            var combat = player != null ? player.GetComponent<PlayerCombat>() : null;
            bool grounded = player != null && player.OnSlopeGround;
            float sprintBlend = player == null ? 0 : Mathf.InverseLerp(3.8f, 5.4f,
                Vector3.ProjectOnPlane(player.Velocity, Vector3.up).magnitude);
            float baseFov = aiming ? (player.HasLevel(OperatorClass.Technician, 2) && combat.HasGun ? 43f : 48f) : 65f;
            if (observedCombat == combat && alive && !Spectating)
            {
                float fxScale = ReducedEffects ? 0.22f : 1f;
                if (observedShot != combat.ShotSerial)
                {
                    bool isRifle = combat.LastShotWeapon == Equipment.WeaponId.Rifle;
                    float aimMult = aiming ? 0.65f : 1f;
                    lensPulse = Mathf.Max(lensPulse, (isRifle ? 0.55f : 0.85f) * fxScale);
                    recoilPitch -= (isRifle ? 0.35f : 0.55f) * aimMult * fxScale;
                    recoilYaw += Random.Range(-0.10f, 0.10f) * aimMult * fxScale;
                    shakeTrauma = Mathf.Clamp01(shakeTrauma + (isRifle ? 0.035f : 0.045f) * fxScale);
                }
                if (observedMeleeContact != combat.MeleeContactSerial &&
                    combat.MeleeImpact is (CombatImpact.Body or CombatImpact.Head))
                {
                    bool head = combat.MeleeImpact == CombatImpact.Head;
                    lensPulse = Mathf.Max(lensPulse, (head ? 1.5f : 0.95f) * fxScale);
                    shakeTrauma = Mathf.Clamp01(shakeTrauma + (head ? 0.22f : 0.14f) * fxScale);
                    recoilPitch -= (head ? 0.85f : 0.50f) * fxScale;
                }
                if (vitals != null && vitals.Health < observedHealth - 0.1f)
                {
                    shakeTrauma = Mathf.Clamp01(shakeTrauma + 0.24f * fxScale);
                    recoilPitch += 0.85f * fxScale;
                }
                if ((wasDodging && !player.Dodging) || (!wasGrounded && grounded))
                    lensPulse = Mathf.Max(lensPulse, 0.75f * fxScale);
            }
            else
            {
                lensPulse = 0f;
                recoilPitch = 0f;
                recoilYaw = 0f;
                shakeTrauma = 0f;
            }
            observedCombat = combat;
            observedShot = combat != null ? combat.ShotSerial : 0;
            observedMeleeContact = combat != null ? combat.MeleeContactSerial : 0;
            observedHealth = vitals != null ? vitals.Health : 100f;
            wasDodging = player != null && player.Dodging;
            wasGrounded = grounded;

            recoilPitch = Mathf.Lerp(recoilPitch, 0f, 1f - Mathf.Exp(-18f * dt));
            recoilYaw = Mathf.Lerp(recoilYaw, 0f, 1f - Mathf.Exp(-18f * dt));
            shakeTrauma = Mathf.MoveTowards(shakeTrauma, 0f, dt * 2.2f);
            float shakeAmp = shakeTrauma * shakeTrauma;
            float shakeTime = Time.time * 24f + shakeSeed;
            float shakePitch = (Mathf.PerlinNoise(shakeTime, 1.3f) - 0.5f) * 2.4f * shakeAmp;
            float shakeYaw = (Mathf.PerlinNoise(2.7f, shakeTime) - 0.5f) * 2.0f * shakeAmp;
            float shakeRoll = (Mathf.PerlinNoise(shakeTime, 5.1f) - 0.5f) * 0.9f * shakeAmp;
            trackingTarget.rotation = Quaternion.Euler(
                Mathf.Clamp(input.Pitch + recoilPitch + shakePitch, -68f, 74f),
                input.Yaw + recoilYaw + shakeYaw,
                shakeRoll);

            if (!ReducedEffects && alive && !aiming && !Spectating) baseFov += 2.5f * sprintBlend;
            virtualCamera.Lens.FieldOfView = Mathf.Lerp(virtualCamera.Lens.FieldOfView, baseFov + lensPulse, aimBlend);
            lensPulse *= Mathf.Exp(-9f * dt);

            // Prevent dark self-head/torso clipping when squeezed into tight 90-degree corners (Option A).
            Vector3 finalCamPos = handPos + camBack * currentDistance;
            ApplySelfBodyGuard(player, alive, headCenter, finalCamPos);
        }

        private void OnCameraUpdated(CinemachineBrain brain)
        {
            if (brain == null || brain.OutputCamera == null || trackingTarget == null ||
                virtualCamera == null || !virtualCamera.enabled)
                return;
            if (cinematics != null && cinematics.Playing) return;
            var player = session != null ? session.LocalPlayer : null;
            if (player == null) return;

            // Backstop directly on the live output camera after Cinemachine solves:
            // prevents single-frame corner penetration on teleports or rapid flicks, and syncs
            // currentDistance if clamped so the next frame eases back smoothly instead of snapping.
            Transform camTf = brain.OutputCamera.transform;
            Vector3 head = trackingTarget.position;
            Vector3 camPos = camTf.position;
            Vector3 delta = camPos - head;
            float dist = delta.magnitude;
            bool clamped = false;
            if (dist > 0.02f)
            {
                Vector3 dir = delta / dist;
                if (Physics.SphereCast(head, DiagonalProbeRadius, dir, out RaycastHit hit, dist,
                        WorldCollisionMask, QueryTriggerInteraction.Ignore))
                {
                    float safe = Mathf.Max(0f, hit.distance - 0.06f);
                    if (safe < dist)
                    {
                        camPos = head + dir * safe;
                        dist = safe;
                        clamped = true;
                    }
                }
                while (dist > 0.04f &&
                       Physics.CheckSphere(camPos, 0.13f, WorldCollisionMask, QueryTriggerInteraction.Ignore))
                {
                    dist = Mathf.Max(0f, dist - 0.04f);
                    camPos = head + dir * dist;
                    clamped = true;
                }
                if (clamped)
                {
                    camTf.position = camPos;
                    Vector3 camBack = -(trackingTarget.rotation * Vector3.forward);
                    float projectedBack = Mathf.Max(0f, Vector3.Dot(camPos - head, camBack));
                    if (projectedBack < currentDistance)
                        currentDistance = projectedBack;
                }
            }

            var vitals = player.GetComponent<PlayerVitals>();
            bool alive = vitals == null || vitals.Alive;
            ApplySelfBodyGuard(player, alive, head, camPos);
        }

        private void ApplySelfBodyGuard(PlayerMotor player, bool alive, Vector3 headCenter, Vector3 camPos)
        {
            float camToHead = Vector3.Distance(camPos, headCenter);
            bool cinematicActive = cinematics != null && cinematics.Playing;
            bool shouldHideLocal = !Spectating && alive && !cinematicActive &&
                (localBodyHidden ? camToHead < SelfShowDistance : camToHead < SelfHideDistance);
            UpdateLocalBodyVisibility(shouldHideLocal ? player : null);
        }

        private static float ComputeSafeSegmentScale(Vector3 origin, Vector3 offset)
        {
            float len = offset.magnitude;
            if (len < 0.001f) return 1f;
            Vector3 dir = offset / len;
            float scale = 1f;
            if (Physics.SphereCast(origin, PivotProbeRadius, dir, out RaycastHit hit, len + PivotPadding,
                    WorldCollisionMask, QueryTriggerInteraction.Ignore))
            {
                scale = Mathf.Clamp01((hit.distance - PivotPadding) / len);
            }
            for (int i = 0; i < 16 && scale > 0.02f &&
                 Physics.CheckSphere(origin + offset * scale, 0.14f,
                     WorldCollisionMask, QueryTriggerInteraction.Ignore); i++)
            {
                scale = Mathf.Max(0f, scale - 0.06f);
            }
            return scale;
        }

        private static float ComputeSafeDistance(Vector3 headCenter, Vector3 handPos, Vector3 camBack, float maxDistance)
        {
            float safe = maxDistance;
            if (safe > 0.001f &&
                Physics.SphereCast(handPos, CameraProbeRadius, camBack, out RaycastHit rearHit, safe + CameraPadding,
                    WorldCollisionMask, QueryTriggerInteraction.Ignore))
            {
                safe = Mathf.Clamp(rearHit.distance - CameraPadding, 0f, safe);
            }

            // Ensure thin corners cutting across the head -> camera diagonal cannot trap the camera behind geometry.
            Vector3 candPos = handPos + camBack * safe;
            Vector3 diag = candPos - headCenter;
            float diagLen = diag.magnitude;
            if (diagLen > 0.05f &&
                Physics.SphereCast(headCenter, DiagonalProbeRadius, diag / diagLen, out RaycastHit diagHit,
                    diagLen - 0.02f, WorldCollisionMask, QueryTriggerInteraction.Ignore))
            {
                float lo = 0f;
                float hi = safe;
                for (int iter = 0; iter < 6; iter++)
                {
                    float mid = 0.5f * (lo + hi);
                    Vector3 testPos = handPos + camBack * mid;
                    Vector3 testDiag = testPos - headCenter;
                    float testLen = testDiag.magnitude;
                    bool blocked = testLen > 0.05f &&
                        Physics.SphereCast(headCenter, DiagonalProbeRadius, testDiag / testLen, out _,
                            testLen - 0.02f, WorldCollisionMask, QueryTriggerInteraction.Ignore);
                    if (blocked) hi = mid;
                    else lo = mid;
                }
                safe = Mathf.Max(0f, lo - 0.03f);
            }

            while (safe > 0.02f &&
                   Physics.CheckSphere(handPos + camBack * safe, 0.15f,
                       WorldCollisionMask, QueryTriggerInteraction.Ignore))
            {
                safe = Mathf.Max(0f, safe - 0.04f);
            }
            return safe;
        }

        private void UpdateLocalBodyVisibility(PlayerMotor targetToHide)
        {
            if (targetToHide == null)
            {
                if (localBodyHidden || hiddenRenderers.Count > 0)
                    RestoreHiddenPlayer();
                return;
            }
            if (hiddenPlayer != targetToHide)
                RestoreHiddenPlayer();
            hiddenPlayer = targetToHide;
            localBodyHidden = true;

            var renderers = targetToHide.GetComponentsInChildren<Renderer>(true);
            for (int i = 0; i < renderers.Length; i++)
            {
                var r = renderers[i];
                if (r == null || r is LineRenderer) continue;
                if (r.name.IndexOf("Flash", System.StringComparison.OrdinalIgnoreCase) >= 0) continue;
                if (!hiddenRenderers.ContainsKey(r))
                    hiddenRenderers[r] = r.shadowCastingMode;
                if (r.shadowCastingMode != ShadowCastingMode.ShadowsOnly)
                    r.shadowCastingMode = ShadowCastingMode.ShadowsOnly;
            }
        }

        private void RestoreHiddenPlayer()
        {
            foreach (var kv in hiddenRenderers)
            {
                if (kv.Key != null)
                    kv.Key.shadowCastingMode = kv.Value;
            }
            hiddenRenderers.Clear();
            hiddenPlayer = null;
            localBodyHidden = false;
        }
    }
}
