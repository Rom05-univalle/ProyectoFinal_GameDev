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
        private const float ProbeRadius = 0.26f;
        private const float PivotProbeRadius = 0.22f;
        private const float WallPadding = 0.14f;
        private const float SelfHideDistance = 0.46f;
        private const float SelfShowDistance = 0.54f;
        private static readonly Vector3 OpenDamping = new(0.05f, 0.05f, 0.05f);
        private readonly List<PlayerMotor> aliveAllies = new(4);
        private readonly Dictionary<Renderer, ShadowCastingMode> hiddenRenderers = new();
        private CinematicPresenter cinematics;
        private PlayerMotor hiddenPlayer;
        private bool localBodyHidden;
        private int spectateIndex = -1;
        private bool wasDowned;
        private bool wasDead;
        private float currentShoulderX = DefaultShoulderX;
        private float currentVerticalArm = DefaultVerticalArm;

        public bool Spectating { get; private set; }
        public string SpectatedName { get; private set; }
        public int AliveTeammateCount => aliveAllies.Count;

        private void Awake()
        {
            cinematics = FindAnyObjectByType<CinematicPresenter>();
            if (follow != null)
            {
                follow.CameraSide = 1f;
                follow.AvoidObstacles.Enabled = true;
                follow.AvoidObstacles.CollisionFilter = WorldCollisionMask;
                follow.AvoidObstacles.IgnoreTag = "Player";
                follow.AvoidObstacles.CameraRadius = 0.26f;
                follow.AvoidObstacles.DampingIntoCollision = 0f;
                follow.AvoidObstacles.DampingFromCollision = 0.25f;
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
                if (v != null && v.Alive) aliveAllies.Add(motor);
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
            var player = session.LocalPlayer;
            virtualCamera.enabled = player != null;
            if (player == null)
            {
                RestoreHiddenPlayer();
                Spectating = false;
                SpectatedName = null;
                aliveAllies.Clear();
                return;
            }
            var vitals = player.GetComponent<PlayerVitals>();
            bool alive = vitals == null || vitals.Alive;
            bool dead = vitals != null && vitals.Dead;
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

            var focusVitals = focus.GetComponent<PlayerVitals>();
            bool focusAlive = focusVitals == null || focusVitals.Alive;
            float height = !focusAlive ? 0.65f : focus.Crouching ? 0.85f : 1.55f;
            Vector3 headCenter = focus.transform.position + Vector3.up * height;
            Quaternion camRot = Quaternion.Euler(input.Pitch, input.Yaw, 0f);
            trackingTarget.position = headCenter;
            trackingTarget.rotation = camRot;

            float blend = 1f - Mathf.Exp(-10f * Time.deltaTime);
            bool aiming = alive && input.Aiming;
            float desiredDistance = Spectating ? 3.5f : aiming ? 1.5f : 3.2f;

            // Keep shoulder pivot and camera strictly clear of walls, corners, lintels and ceilings.
            // Every probe starts from headCenter (inside the player capsule = guaranteed empty air) so
            // SphereCast never starts inside a wall collider and never misses it.
            Vector3 camRight = camRot * Vector3.right;
            Vector3 camBack = -(camRot * Vector3.forward);

            float rightClear = ProbeClearance(headCenter, camRight, DefaultShoulderX + 0.22f, ProbeRadius);
            float leftClear = ProbeClearance(headCenter, -camRight, DefaultShoulderX + 0.22f, ProbeRadius);
            float desiredShoulderX = DefaultShoulderX;
            if (rightClear < DefaultShoulderX)
            {
                if (rightClear < 0.24f && leftClear > rightClear + 0.16f)
                    desiredShoulderX = -Mathf.Min(DefaultShoulderX * 0.85f, leftClear);
                else
                    desiredShoulderX = Mathf.Max(0f, rightClear);
            }

            float desiredVertical = DefaultVerticalArm;
            bool pivotClamped = ClampPivotFromHead(headCenter, camRight, ref desiredShoulderX, ref desiredVertical);

            Vector3 safePivot = headCenter + camRight * desiredShoulderX + Vector3.up * desiredVertical;
            float backClear = ProbeClearance(safePivot, camBack, desiredDistance + 0.12f, ProbeRadius);

            if (backClear < 1.15f)
            {
                float squeeze = 1f - Mathf.Clamp01((backClear - 0.28f) / 0.87f);
                float candShoulderX = desiredShoulderX;
                float extraSide = 0.16f * squeeze;
                if (candShoulderX >= 0f && rightClear >= DefaultShoulderX + extraSide)
                    candShoulderX = Mathf.Min(0.68f, candShoulderX + extraSide);
                else if (leftClear >= 0.45f && rightClear < 0.40f)
                    candShoulderX = -Mathf.Min(0.60f, leftClear);

                float ceilClear = ProbeClearance(headCenter, Vector3.up, 0.70f, PivotProbeRadius);
                // Only lift over the shoulder when squeezed by a vertical wall, not a low stairwell ceiling.
                float lift = camBack.y < 0.25f
                    ? Mathf.Min(0.30f * squeeze, Mathf.Max(0f, ceilClear - 0.14f))
                    : 0f;
                float candVertical = DefaultVerticalArm + lift;

                // Validate the exact 3D diagonal segment from headCenter to the adjusted pivot.
                bool adjustedClamped = ClampPivotFromHead(headCenter, camRight, ref candShoulderX, ref candVertical);
                pivotClamped |= adjustedClamped;
                desiredShoulderX = candShoulderX;
                desiredVertical = candVertical;

                safePivot = headCenter + camRight * desiredShoulderX + Vector3.up * desiredVertical;
                backClear = ProbeClearance(safePivot, camBack, desiredDistance + 0.12f, ProbeRadius);
            }

            // Snap inward immediately whenever walls constrain the pivot; blend smoothly only when space opens up.
            bool shrinkingX = Mathf.Abs(desiredShoulderX) < Mathf.Abs(currentShoulderX) - 0.005f ||
                Mathf.Sign(desiredShoulderX) != Mathf.Sign(currentShoulderX);
            bool shrinkingY = desiredVertical < currentVerticalArm - 0.005f;
            currentShoulderX = shrinkingX || pivotClamped
                ? desiredShoulderX
                : Mathf.Lerp(currentShoulderX, desiredShoulderX, blend);
            currentVerticalArm = shrinkingY || pivotClamped
                ? desiredVertical
                : Mathf.Lerp(currentVerticalArm, desiredVertical, blend);

            // Re-validate actual blended pivot so expanding outward never crosses a newly turned corner.
            if (ClampPivotFromHead(headCenter, camRight, ref currentShoulderX, ref currentVerticalArm))
                pivotClamped = true;

            Vector3 actualPivot = headCenter + camRight * currentShoulderX + Vector3.up * currentVerticalArm;
            float actualBackClear = ProbeClearance(actualPivot, camBack, desiredDistance + 0.12f, ProbeRadius);
            float targetDistance = Mathf.Clamp(actualBackClear, 0f, desiredDistance);

            // Hard final overlap guarantee: never let the final camera lens sit inside any world collider.
            bool nearWall = pivotClamped || targetDistance < desiredDistance - 0.15f;
            while (targetDistance > 0.02f &&
                   Physics.CheckSphere(actualPivot + camBack * targetDistance, 0.16f,
                       WorldCollisionMask, QueryTriggerInteraction.Ignore))
            {
                targetDistance = Mathf.Max(0f, targetDistance - 0.06f);
                nearWall = true;
            }
            for (int step = 0; step < 4 &&
                 Physics.CheckSphere(actualPivot + camBack * targetDistance, 0.14f,
                     WorldCollisionMask, QueryTriggerInteraction.Ignore); step++)
            {
                currentShoulderX *= 0.5f;
                currentVerticalArm = Mathf.Lerp(DefaultVerticalArm * 0.4f, currentVerticalArm, 0.5f);
                actualPivot = headCenter + camRight * currentShoulderX + Vector3.up * currentVerticalArm;
                targetDistance = Mathf.Min(targetDistance, ProbeClearance(actualPivot, camBack, targetDistance, ProbeRadius));
                nearWall = true;
            }

            // Eliminate Cinemachine position damping near walls so fast mouse turns cannot drag the pivot into a corner.
            follow.Damping = nearWall ? Vector3.zero : OpenDamping;
            float distBlend = targetDistance < follow.CameraDistance || nearWall ? 1f : blend;

            var shoulder = follow.ShoulderOffset;
            shoulder.x = currentShoulderX;
            follow.ShoulderOffset = shoulder;
            follow.VerticalArmLength = currentVerticalArm;
            follow.CameraDistance = Mathf.Lerp(follow.CameraDistance, targetDistance, distBlend);
            virtualCamera.Lens.FieldOfView = Mathf.Lerp(virtualCamera.Lens.FieldOfView,
                aiming ? (player.HasLevel(OperatorClass.Technician, 2) && player.GetComponent<PlayerCombat>().HasGun ? 43f : 48f) : 65f, blend);

            // Prevent dark self-head/torso clipping and awkward cut-off weapons when squeezed into tight 90-degree corners.
            Vector3 finalCamPos = actualPivot + camBack * follow.CameraDistance;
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

            // Final hard guard directly on the live output camera after Cinemachine solves:
            // prevents even single-frame corner/wall penetration on rapid mouse flicks or teleports.
            Transform camTf = brain.OutputCamera.transform;
            Vector3 head = trackingTarget.position;
            Vector3 camPos = camTf.position;
            Vector3 delta = camPos - head;
            float dist = delta.magnitude;
            if (dist > 0.02f)
            {
                Vector3 dir = delta / dist;
                if (Physics.SphereCast(head, 0.16f, dir, out RaycastHit hit, dist,
                        WorldCollisionMask, QueryTriggerInteraction.Ignore))
                {
                    float safe = Mathf.Max(0f, hit.distance - 0.10f);
                    if (safe < dist)
                    {
                        camPos = head + dir * safe;
                        dist = safe;
                    }
                }
                while (dist > 0.04f &&
                       Physics.CheckSphere(camPos, 0.13f, WorldCollisionMask, QueryTriggerInteraction.Ignore))
                {
                    dist = Mathf.Max(0f, dist - 0.05f);
                    camPos = head + dir * dist;
                }
                camTf.position = camPos;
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

        private static bool ClampPivotFromHead(Vector3 headCenter, Vector3 camRight, ref float shoulderX, ref float verticalArm)
        {
            Vector3 offset = camRight * shoulderX + Vector3.up * verticalArm;
            float dist = offset.magnitude;
            if (dist < 0.01f) return false;
            if (Physics.SphereCast(headCenter, PivotProbeRadius, offset / dist, out RaycastHit hit, dist + 0.08f,
                    WorldCollisionMask, QueryTriggerInteraction.Ignore))
            {
                float safeDist = Mathf.Max(0f, hit.distance - WallPadding);
                if (safeDist < dist)
                {
                    float ratio = safeDist / dist;
                    shoulderX *= ratio;
                    verticalArm *= ratio;
                    return true;
                }
            }
            return false;
        }

        private static float ProbeClearance(Vector3 origin, Vector3 direction, float maxDistance, float radius)
        {
            if (maxDistance <= 0.001f) return 0f;
            if (Physics.SphereCast(origin, radius, direction, out RaycastHit hit, maxDistance,
                    WorldCollisionMask, QueryTriggerInteraction.Ignore))
                return Mathf.Max(0f, hit.distance - WallPadding);
            return maxDistance;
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
