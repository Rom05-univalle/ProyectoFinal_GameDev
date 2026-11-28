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
        private readonly List<PlayerMotor> aliveAllies = new(4);
        private CinematicPresenter cinematics;
        private int spectateIndex = -1;
        private bool wasDowned;
        private bool wasDead;

        public bool Spectating { get; private set; }
        public string SpectatedName { get; private set; }
        public int AliveTeammateCount => aliveAllies.Count;

        private void Awake()
        {
            cinematics = FindAnyObjectByType<CinematicPresenter>();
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
            trackingTarget.position = focus.transform.position + Vector3.up * height;
            trackingTarget.rotation = Quaternion.Euler(input.Pitch, input.Yaw, 0);
            float blend = 1f - Mathf.Exp(-12f * Time.deltaTime);
            bool aiming = alive && input.Aiming;
            float targetDistance = Spectating ? 3.5f : aiming ? 1.5f : 3.2f;
            follow.CameraDistance = Mathf.Lerp(follow.CameraDistance, targetDistance, blend);
            virtualCamera.Lens.FieldOfView = Mathf.Lerp(virtualCamera.Lens.FieldOfView,
                aiming ? (player.HasLevel(OperatorClass.Technician, 2) && player.GetComponent<PlayerCombat>().HasGun ? 43f : 48f) : 65f, blend);
        }
    }
}
