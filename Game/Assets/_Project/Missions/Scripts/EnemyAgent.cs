using Fusion;
using LineaDeRuptura.Combat;
using UnityEngine;
using UnityEngine.AI;

namespace LineaDeRuptura.Missions
{
    [RequireComponent(typeof(NavMeshAgent))]
    public sealed class EnemyAgent : NetworkBehaviour
    {
        [Networked] public float Health { get; set; }
        [Networked] public int AttackSerial { get; set; }
        [Networked] private TickTimer AttackTimer { get; set; }
        [Networked] private TickTimer DespawnTimer { get; set; }
        [Networked] private TickTimer WindupTimer { get; set; }
        [Networked] private TickTimer PathTimer { get; set; }
        [Networked] private PlayerRef AttackTarget { get; set; }
        private NavMeshAgent agent;
        private Collider body;
        private Vector3 pathTarget;
        public bool Alive => Health > 0;

        public override void Spawned()
        {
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
            agent.isStopped = closest < 1.35f * 1.35f || WindupTimer.IsRunning;
            var heading = agent.isStopped ? target.transform.position - transform.position : agent.desiredVelocity;
            heading.y = 0;
            if (heading.sqrMagnitude > 0.01f)
                transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(heading),
                    agent.angularSpeed * Runner.DeltaTime);
            if (!agent.isStopped && PathTimer.ExpiredOrNotRunning(Runner))
            {
                var destination = target.transform.position;
                if (!agent.pathPending && (!agent.hasPath || (destination - pathTarget).sqrMagnitude >= 0.36f) &&
                    agent.SetDestination(destination))
                    pathTarget = destination;
                PathTimer = TickTimer.CreateFromSeconds(Runner, 0.25f);
            }
            if (WindupTimer.IsRunning && WindupTimer.Expired(Runner))
            {
                WindupTimer = default;
                if (Runner.TryGetPlayerObject(AttackTarget, out var victim) &&
                    Vector3.Distance(transform.position, victim.transform.position) < 1.65f &&
                    !Physics.Linecast(transform.position + Vector3.up, victim.transform.position + Vector3.up, 1, QueryTriggerInteraction.Ignore))
                    victim.GetComponent<PlayerVitals>().TakeDamage(12);
            }
            if (closest < 1.65f * 1.65f && AttackTimer.ExpiredOrNotRunning(Runner) &&
                !Physics.Linecast(transform.position + Vector3.up, target.transform.position + Vector3.up, 1, QueryTriggerInteraction.Ignore))
            {
                AttackTimer = TickTimer.CreateFromSeconds(Runner, 1.5f);
                WindupTimer = TickTimer.CreateFromSeconds(Runner, 0.55f);
                AttackTarget = targetRef;
                AttackSerial++;
            }
        }

        public void TakeDamage(float amount, bool interruptAttack = false)
        {
            if (!HasStateAuthority || !Alive || amount <= 0) return;
            Health = Mathf.Max(0, Health - amount);
            if (interruptAttack)
            {
                WindupTimer = default;
                if ((AttackTimer.RemainingTime(Runner) ?? 0f) < 0.65f)
                    AttackTimer = TickTimer.CreateFromSeconds(Runner, 0.65f);
            }
            if (!Alive)
            {
                if (agent.isOnNavMesh) agent.isStopped = true;
                body.enabled = false;
                DespawnTimer = TickTimer.CreateFromSeconds(Runner, 4);
            }
        }

        public override void Render()
        {
            if (body != null) body.enabled = Alive;
        }
    }
}
