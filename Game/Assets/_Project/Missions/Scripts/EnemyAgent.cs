using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Audio;
using LineaDeRuptura.Combat;
using UnityEngine;
using UnityEngine.AI;

namespace LineaDeRuptura.Missions
{
    public enum DamageSourceKind { Bullet, Melee, Explosion }

    [RequireComponent(typeof(NavMeshAgent))]
    public sealed class EnemyAgent : NetworkBehaviour
    {
        public static readonly List<EnemyAgent> ActiveEnemies = new(32);

        private static bool blastContextActive;
        private static Vector3 blastContextOrigin;
        private static float blastContextRadius;

        public static void BeginBlastContext(Vector3 origin, float radius)
        {
            blastContextActive = true;
            blastContextOrigin = origin;
            blastContextRadius = Mathf.Max(0.5f, radius);
        }

        public static void EndBlastContext()
        {
            blastContextActive = false;
        }

        [Networked] public float Health { get; set; }
        [Networked] public Vector3 ImpactVelocity { get; private set; }
        [Networked] public int AttackSerial { get; set; }
        [Networked] public int ImpactSerial { get; set; }
        [Networked] public int DamageEventSerial { get; private set; }
        [Networked] public float LastDamageAmount { get; private set; }
        [Networked] public DamageSourceKind LastDamageKind { get; private set; }
        [Networked] public NetworkBool LastHitHead { get; private set; }
        [Networked] private TickTimer StunTimer { get; set; }
        [Networked] private TickTimer PushTimer { get; set; }
        [Networked] private Vector3 PushOffset { get; set; }
        [Networked] private int PushTicks { get; set; }
        [SerializeField] private Collider head;
        [Networked] private TickTimer AttackTimer { get; set; }
        [Networked] private TickTimer DespawnTimer { get; set; }
        [Networked] private TickTimer WindupTimer { get; set; }
        [Networked] private TickTimer PathTimer { get; set; }
        [Networked] private PlayerRef AttackTarget { get; set; }
        private readonly EnemyAudio audioPresentation = new EnemyAudio();
        private NavMeshAgent agent;
        private Collider body;
        private Vector3 pathTarget;
        public Collider HeadCollider => head;
        public bool Alive => Health > 0;
        public bool Stunned => !StunTimer.ExpiredOrNotRunning(Runner);
        public bool ImpactRecent => StunTimer.TargetTick is int end &&
            Runner.Tick.Raw <= end + Mathf.CeilToInt(0.8f / Runner.DeltaTime);
        public bool IsHeadHit(Collider collider) => collider == head;

        private void OnEnable()
        {
            if (!ActiveEnemies.Contains(this)) ActiveEnemies.Add(this);
        }

        private void OnDisable()
        {
            ActiveEnemies.Remove(this);
        }

        public override void Spawned()
        {
            audioPresentation.Reset();
            agent = GetComponent<NavMeshAgent>();
            body = GetComponent<Collider>();
            var spawnPosition = transform.position;
            agent.enabled = false;
            // Let navigation advance independently. Fusion publishes the root once per tick.
            agent.updatePosition = false;
            agent.updateRotation = false;
            if (!HasStateAuthority) return;
            agent.enabled = true;
            // A pooled runner object can still be bound to its old NavMesh position.
            agent.Warp(spawnPosition);
            transform.position = spawnPosition;
            Health = 90;
            LastDamageAmount = 0;
            LastHitHead = false;
            LastDamageKind = DamageSourceKind.Bullet;
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority) return;
            if (!Alive)
            {
                if (DespawnTimer.Expired(Runner)) Runner.Despawn(Object);
                return;
            }
            if (!agent.isOnNavMesh) return;
            transform.position = agent.nextPosition;
            if (Stunned)
            {
                if (PushTimer.RemainingTicks(Runner) is int remaining && remaining > 0 && remaining <= PushTicks)
                {
                    // Integrate the decreasing speed per tick so the total push stays fixed.
                    float start = (float)remaining / PushTicks;
                    float end = (float)(remaining - 1) / PushTicks;
                    var step = PushOffset * (start * start - end * end);
                    var targetPosition = transform.position + step;
                    if (!agent.Raycast(targetPosition, out _) &&
                        !Physics.SphereCast(transform.position + Vector3.up * 0.8f, agent.radius,
                            step.normalized, out _, step.magnitude, 1, QueryTriggerInteraction.Ignore))
                    {
                        agent.Move(step);
                        transform.position = agent.nextPosition;
                    }
                }
                return;
            }
            PlayerVitals target = null;
            PlayerRef targetRef = PlayerRef.None;
            float closest = float.MaxValue;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                var candidate = obj.GetComponent<PlayerVitals>();
                float distance = (candidate.transform.position - transform.position).sqrMagnitude;
                if (candidate.Alive && distance < closest) { target = candidate; targetRef = player; closest = distance; }
            }
            if (target == null) { agent.isStopped = true; return; }
            var deltaToTarget = target.transform.position - transform.position;
            float horizDistSq = deltaToTarget.x * deltaToTarget.x + deltaToTarget.z * deltaToTarget.z;
            float vertOffset = Mathf.Abs(deltaToTarget.y);
            agent.isStopped = (horizDistSq < 1.35f * 1.35f && vertOffset <= 1.55f) || WindupTimer.IsRunning;
            var heading = agent.isStopped ? deltaToTarget : agent.desiredVelocity;
            heading.y = 0;
            if (heading.sqrMagnitude > 0.01f)
                transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(heading),
                    agent.angularSpeed * Runner.DeltaTime);
            if (!agent.isStopped && PathTimer.ExpiredOrNotRunning(Runner))
            {
                // Project slightly elevated targets (low crates/barriers) onto nearby NavMesh so infected never stall.
                var destination = NavMesh.SamplePosition(target.transform.position, out var navTarget, 2.6f, NavMesh.AllAreas)
                    ? navTarget.position : target.transform.position;
                if (!agent.pathPending && (!agent.hasPath || (destination - pathTarget).sqrMagnitude >= 0.36f) &&
                    agent.SetDestination(destination))
                    pathTarget = destination;
                PathTimer = TickTimer.CreateFromSeconds(Runner, 0.25f);
            }
            if (WindupTimer.IsRunning && WindupTimer.Expired(Runner))
            {
                WindupTimer = default;
                if (Runner.TryGetPlayerObject(AttackTarget, out var victim))
                {
                    var vd = victim.transform.position - transform.position;
                    float vh = vd.x * vd.x + vd.z * vd.z;
                    if (vh < 1.70f * 1.70f && Mathf.Abs(vd.y) <= 1.55f &&
                        !Physics.Linecast(transform.position + Vector3.up * 1.15f, victim.transform.position + Vector3.up * 0.85f, 1, QueryTriggerInteraction.Ignore))
                        victim.GetComponent<PlayerVitals>().TakeDamage(12, transform.position - victim.transform.position);
                }
            }
            if (horizDistSq < 1.70f * 1.70f && vertOffset <= 1.55f && AttackTimer.ExpiredOrNotRunning(Runner) &&
                !Physics.Linecast(transform.position + Vector3.up * 1.15f, target.transform.position + Vector3.up * 0.85f, 1, QueryTriggerInteraction.Ignore))
            {
                AttackTimer = TickTimer.CreateFromSeconds(Runner, 1.5f);
                WindupTimer = TickTimer.CreateFromSeconds(Runner, 0.55f);
                AttackTarget = targetRef;
                AttackSerial++;
            }
        }

        public void TakeDamage(float amount, Vector3 pushDirection = default, float stun = 0,
            float distance = 0, float pushDuration = 0.22f, bool headHit = false, DamageSourceKind sourceKind = DamageSourceKind.Bullet)
        {
            if (!HasStateAuthority || !Alive || amount <= 0) return;

            bool isBlast = blastContextActive || sourceKind == DamageSourceKind.Explosion;
            DamageSourceKind resolvedKind = isBlast ? DamageSourceKind.Explosion : sourceKind;
            Vector3 resolvedDir = pushDirection;
            float impulseSpeed;
            if (isBlast && blastContextActive)
            {
                Vector3 fromBlast = (transform.position + Vector3.up * 0.9f) - blastContextOrigin;
                float dist = fromBlast.magnitude;
                float closeness = 1f - Mathf.Clamp01(dist / blastContextRadius);
                resolvedDir = fromBlast.sqrMagnitude > 0.001f ? fromBlast.normalized : Vector3.up;
                impulseSpeed = Mathf.Lerp(8.5f, 16.5f, closeness);
            }
            else if (resolvedKind == DamageSourceKind.Melee)
            {
                impulseSpeed = headHit ? 2.6f : 2.1f;
            }
            else
            {
                // Keep bullet kills grounded so infected slump inertly instead of flying backward.
                impulseSpeed = headHit ? 1.55f : 1.15f;
            }

            ImpactVelocity = (resolvedDir.sqrMagnitude > 0.001f ? resolvedDir.normalized : -transform.forward) * impulseSpeed;
            LastDamageAmount = amount;
            LastDamageKind = resolvedKind;
            LastHitHead = headHit;
            DamageEventSerial++;
            Health = Mathf.Max(0, Health - amount);

            if (Alive && stun > 0)
            {
                WindupTimer = default;
                if ((AttackTimer.RemainingTime(Runner) ?? 0f) < stun + 0.2f)
                    AttackTimer = TickTimer.CreateFromSeconds(Runner, stun + 0.2f);
                if ((StunTimer.RemainingTime(Runner) ?? 0f) < stun)
                    StunTimer = TickTimer.CreateFromSeconds(Runner, stun);
                PushTicks = Mathf.Max(1, Mathf.CeilToInt(pushDuration / Runner.DeltaTime));
                // The first movement step happens on the tick after contact.
                PushTimer = TickTimer.CreateFromTicks(Runner, PushTicks + 1);
                PushOffset = pushDirection * distance;
                PathTimer = default;
                if (agent.isOnNavMesh)
                {
                    agent.ResetPath();
                    agent.isStopped = true;
                }
                ImpactSerial++;
            }
            if (!Alive)
            {
                if (agent.isOnNavMesh) agent.isStopped = true;
                body.enabled = false;
                head.enabled = false;
                DespawnTimer = TickTimer.CreateFromSeconds(Runner, 5.2f);
            }
        }

        public override void Render()
        {
            if (body != null) body.enabled = Alive;
            head.enabled = Alive;
            audioPresentation.Observe(this);
        }
    }
}
