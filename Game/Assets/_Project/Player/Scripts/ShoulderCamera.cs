using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Progression;
using LineaDeRuptura.UI;
using Unity.Cinemachine;
using UnityEngine;
using UnityEngine.InputSystem;

namespace LineaDeRuptura.Player
{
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
        private const float WallPadding = 0.14f;
        private readonly List<PlayerMotor> aliveAllies = new(4);
        private CinematicPresenter cinematics;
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
                follow.AvoidObstacles.CameraRadius = 0.28f;
                follow.AvoidObstacles.DampingIntoCollision = 0f;
                follow.AvoidObstacles.DampingFromCollision = 0.25f;
            }
            var mainCam = Camera.main;
            if (mainCam != null && mainCam.nearClipPlane > 0.10f)
                mainCam.nearClipPlane = 0.10f;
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

            float blend = 1f - Mathf.Exp(-12f * Time.deltaTime);
            float fastBlend = 1f - Mathf.Exp(-20f * Time.deltaTime);
            bool aiming = alive && input.Aiming;
            float desiredDistance = Spectating ? 3.5f : aiming ? 1.5f : 3.2f;

            // Keep shoulder pivot and camera strictly clear of side/rear walls and outside the player's head/body.
            Vector3 camRight = camRot * Vector3.right;
            Vector3 camBack = -(camRot * Vector3.forward);

            float rightClear = ProbeClearance(headCenter, camRight, DefaultShoulderX + 0.22f);
            float leftClear = ProbeClearance(headCenter, -camRight, DefaultShoulderX + 0.22f);
            float desiredShoulderX = DefaultShoulderX;
            if (rightClear < DefaultShoulderX)
            {
                if (rightClear < 0.28f && leftClear > rightClear + 0.14f)
                    desiredShoulderX = -Mathf.Min(DefaultShoulderX * 0.85f, leftClear);
                else
                    desiredShoulderX = Mathf.Max(0f, rightClear);
            }

            Vector3 testPivot = headCenter + camRight * desiredShoulderX + Vector3.up * DefaultVerticalArm;
            float backClear = ProbeClearance(testPivot, camBack, desiredDistance + 0.12f);
            float desiredVertical = DefaultVerticalArm;

            if (backClear < 1.15f)
            {
                // Wall directly behind the player: slide laterally into open space and slightly higher so
                // the camera never collapses into the operator's head (broken first-person) or behind the wall.
                float squeeze = 1f - Mathf.Clamp01((backClear - 0.30f) / 0.85f);
                float extraSide = 0.18f * squeeze;
                if (desiredShoulderX >= 0f && rightClear >= DefaultShoulderX + extraSide)
                    desiredShoulderX = Mathf.Min(0.72f, desiredShoulderX + extraSide);
                else if (leftClear >= 0.45f && rightClear < 0.42f)
                    desiredShoulderX = -Mathf.Min(0.62f, leftClear);

                float ceilClear = ProbeClearance(headCenter, Vector3.up, 0.72f);
                // Only lift over the shoulder when squeezed by a vertical wall, not a low stairwell ceiling.
                float lift = camBack.y < 0.25f
                    ? Mathf.Min(0.36f * squeeze, Mathf.Max(0f, ceilClear - 0.14f))
                    : 0f;
                desiredVertical = DefaultVerticalArm + lift;

                // Re-probe rear clearance from the adjusted shoulder pivot.
                testPivot = headCenter + camRight * desiredShoulderX + Vector3.up * desiredVertical;
                backClear = ProbeClearance(testPivot, camBack, desiredDistance + 0.12f);
            }

            // Snap inward immediately when a wall closes in; blend smoothly when space opens up.
            float shoulderBlend = Mathf.Abs(desiredShoulderX - currentShoulderX) > 0.01f &&
                (Mathf.Abs(desiredShoulderX) < Mathf.Abs(currentShoulderX) || backClear < 1.15f)
                ? fastBlend : blend;
            currentShoulderX = Mathf.Lerp(currentShoulderX, desiredShoulderX, shoulderBlend);
            currentVerticalArm = Mathf.Lerp(currentVerticalArm, desiredVertical, fastBlend);

            float minDistOutsideHead = Mathf.Abs(currentShoulderX) >= 0.38f || currentVerticalArm >= 0.38f ? 0.36f : 0.62f;
            float targetDistance = Mathf.Clamp(backClear, Mathf.Min(minDistOutsideHead, backClear), desiredDistance);
            float distBlend = targetDistance < follow.CameraDistance ? 1f : blend;

            var shoulder = follow.ShoulderOffset;
            shoulder.x = currentShoulderX;
            follow.ShoulderOffset = shoulder;
            follow.VerticalArmLength = currentVerticalArm;
            follow.CameraDistance = Mathf.Lerp(follow.CameraDistance, targetDistance, distBlend);
            virtualCamera.Lens.FieldOfView = Mathf.Lerp(virtualCamera.Lens.FieldOfView,
                aiming ? (player.HasLevel(OperatorClass.Technician, 2) && player.GetComponent<PlayerCombat>().HasGun ? 43f : 48f) : 65f, blend);
        }

        private static float ProbeClearance(Vector3 origin, Vector3 direction, float maxDistance)
        {
            if (Physics.SphereCast(origin, ProbeRadius, direction, out RaycastHit hit, maxDistance,
                    WorldCollisionMask, QueryTriggerInteraction.Ignore))
                return Mathf.Max(0.05f, hit.distance - WallPadding);
            return maxDistance;
        }
    }
}
