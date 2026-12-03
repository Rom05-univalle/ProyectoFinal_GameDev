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
        private const float BlastRadius = 6.4f;

        [SerializeField] private GameObject model;
        [SerializeField] private GameObject burst;
        [SerializeField] private TrailRenderer trail;
        [SerializeField] private Light burstLight;
        [Networked] private Vector3 Velocity { get; set; }
        [Networked] private NetworkBool Interrupts { get; set; }
        [Networked] private NetworkBool Resting { get; set; }
        [Networked] private NetworkBool Exploded { get; set; }
        [Networked] private int BounceSerial { get; set; }
        [Networked] private TickTimer Timer { get; set; }
        private MissionDirector mission;
        private float burstAt = float.NegativeInfinity;
        private int observedBounce;

        public void Launch(Vector3 velocity, bool interrupts)
        {
            Velocity = velocity;
            Interrupts = interrupts;
        }

        public override void Spawned()
        {
            mission = FindAnyObjectByType<MissionDirector>();
            observedBounce = BounceSerial;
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
                EnemyAgent.BeginBlastContext(transform.position, BlastRadius);
                try
                {
                    mission.ApplyGrenadeBlast(transform.position, BlastRadius, Interrupts);
                }
                finally
                {
                    EnemyAgent.EndBlastContext();
                }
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
                if (velocity.sqrMagnitude > 2.2f) BounceSerial++;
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
            if (!Exploded && BounceSerial != observedBounce)
            {
                observedBounce = BounceSerial;
                GameAudio.PlayWorld(AudioCue.GrenadeBounce, transform.position);
            }
            if (!Exploded) return;
            if (float.IsNegativeInfinity(burstAt))
            {
                burstAt = Time.time;
                if (model != null) model.SetActive(false);
                if (trail != null) trail.emitting = false;
                if (burst != null) burst.SetActive(false);
                if (burstLight != null) burstLight.intensity = 0f;
                MegaExplosionFx.Spawn(transform.position, Player.ShoulderCamera.ReducedEffects);
                FindAnyObjectByType<Player.ShoulderCamera>()?.BlastPulse(transform.position);
                GameAudio.PlayWorld(AudioCue.GrenadeBurst, transform.position);
            }
        }
    }
}
