using Fusion;
using LineaDeRuptura.Audio;
using LineaDeRuptura.Missions;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    [RequireComponent(typeof(NetworkTransform))]
    public sealed class GrenadeProjectile : NetworkBehaviour
    {
        public const float FuseSeconds = 1.65f;
        internal const int WorldMask = 1;
        internal const float Radius = 0.065f;
        private const float BlastRadius = 3.6f;

        [SerializeField] private GameObject model;
        [SerializeField] private GameObject burst;
        [SerializeField] private TrailRenderer trail;
        [SerializeField] private Light burstLight;
        [Networked] private Vector3 Velocity { get; set; }
        [Networked] private NetworkBool Interrupts { get; set; }
        [Networked] private NetworkBool Resting { get; set; }
        [Networked] private NetworkBool Exploded { get; set; }
        [Networked] private TickTimer Timer { get; set; }
        private MissionDirector mission;
        private float burstAt = float.NegativeInfinity;

        public void Launch(Vector3 velocity, bool interrupts)
        {
            Velocity = velocity;
            Interrupts = interrupts;
        }

        public override void Spawned()
        {
            mission = FindAnyObjectByType<MissionDirector>();
            if (HasStateAuthority) Timer = TickTimer.CreateFromSeconds(Runner, FuseSeconds);
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority) return;
            if ((!Exploded && (mission == null || mission.Object == null || !mission.Object.IsValid || mission.Finished)) ||
                (Exploded && Timer.Expired(Runner)))
            {
                Runner.Despawn(Object);
                return;
            }
            if (Exploded) return;
            if (Timer.Expired(Runner))
            {
                mission.ApplyGrenadeBlast(transform.position, BlastRadius, Interrupts);
                Exploded = true;
                Timer = TickTimer.CreateFromSeconds(Runner, 1.8f);
                return;
            }
            if (Resting) return;

            var position = transform.position;
            var velocity = Velocity;
            bool hit = Advance(ref position, ref velocity, Runner.DeltaTime, out var normal);
            if (hit)
            {
                velocity = Vector3.Reflect(velocity, normal) * 0.43f;
                Resting = normal.y > 0.55f && velocity.sqrMagnitude < 2.56f;
            }
            Velocity = velocity;
            transform.SetPositionAndRotation(position, transform.rotation * Quaternion.Euler(
                390f * Runner.DeltaTime, 150f * Runner.DeltaTime, 210f * Runner.DeltaTime));
        }

        internal static bool Advance(ref Vector3 position, ref Vector3 velocity, float delta, out Vector3 normal)
        {
            var step = velocity * delta + Physics.gravity * (0.5f * delta * delta);
            velocity += Physics.gravity * delta;
            float length = step.magnitude;
            if (length > 0.0001f && Physics.SphereCast(position, Radius, step / length, out var hit,
                    length, WorldMask, QueryTriggerInteraction.Ignore))
            {
                position += step.normalized * hit.distance + hit.normal * 0.005f;
                normal = hit.normal;
                return true;
            }
            position += step;
            normal = default;
            return false;
        }

        public override void Render()
        {
            if (!Exploded) return;
            if (float.IsNegativeInfinity(burstAt))
            {
                burstAt = Time.time;
                model.SetActive(false);
                trail.emitting = false;
                burst.transform.rotation = Quaternion.identity;
                burst.SetActive(true);
                FindAnyObjectByType<Player.ShoulderCamera>()?.BlastPulse(transform.position);
                if (Physics.Raycast(transform.position + Vector3.up * .18f, Vector3.down,
                    out var ground, 2f, WorldMask, QueryTriggerInteraction.Ignore))
                {
                    var marks = ImpactMarks.Create(null);
                    ImpactMarks.Emit(marks, ground, 2.1f, 5f, new Color(.095f,.076f,.06f));
                    Destroy(marks.gameObject, 5.2f);
                }
                GameAudio.PlayWorld(AudioCue.GrenadeBurst, transform.position);
            }
            burstLight.intensity = (Player.ShoulderCamera.ReducedEffects ? 0.5f : 5.5f) * Mathf.Clamp01(1f - (Time.time - burstAt) / 0.17f);
        }
    }
}
