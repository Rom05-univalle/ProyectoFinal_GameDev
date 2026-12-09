using UnityEngine;

namespace LineaDeRuptura.Missions
{
    public sealed class EnemyPresentation : MonoBehaviour
    {
        [SerializeField] private Animator animator;
        [SerializeField] private SkinnedMeshRenderer[] variants;
        private EnemyAgent enemy;
        private uint presentedId;
        private int attackSerial;
        private int impactSerial;
        private float previousHealth;
        private float attackUntil;
        private float impactUntil;
        private const float BallisticRecoilDuration = 0.22f;
        [SerializeField] private Rigidbody[] ragdoll = new Rigidbody[0];
        private bool falling;
        private float freezeAt;
        private Transform spine, chest, head;
        private Vector3 impactAxis;
        private float impactWeight;
        private bool impactWasHead;
        private float recoilStarted = float.NegativeInfinity;
        private string state;
        private Vector3 previousPosition;
        private float movingUntil;
        private float smoothedSpeed;
        private float hunchPitch;
        private float torsoRoll;
        private float headCant;
        private float gaitSeed;
        private int runStyle;
        private static readonly string[] AttackStates = { "Melee", "MeleeMirror", "AttackLunge" };
        private static readonly string[] RunStates = { "Walk", "RunRush", "RunRushMirror", "RunSprint" };

        private void Awake()
        {
            enemy = GetComponent<EnemyAgent>();
            spine = animator.GetBoneTransform(HumanBodyBones.Spine);
            head = animator.GetBoneTransform(HumanBodyBones.Head);
            chest = animator.GetBoneTransform(HumanBodyBones.Chest);
            previousPosition = transform.position;
        }

        private void LateUpdate()
        {
            if (enemy.Object == null || !enemy.Object.IsValid) return;
            uint id = enemy.Object.Id.Raw;
            if (presentedId != id)
            {
                presentedId = id;
                SelectVariant(id);
                // Deterministic horror personality per infected (synced across all clients via Fusion ID).
                runStyle = (int)(id % (uint)RunStates.Length);
                gaitSeed = ((id * 2654435761u) % 1000u) * 0.001f;
                hunchPitch = Mathf.Lerp(9f, 18f, ((id * 17u) % 10u) / 9f);
                torsoRoll = Mathf.Lerp(-3.5f, 3.5f, ((id * 31u) % 11u) / 10f);
                headCant = Mathf.Lerp(-14f, 14f, ((id * 53u) % 13u) / 12f);
                previousPosition = transform.position;
                previousHealth = enemy.Health;
                attackSerial = enemy.AttackSerial;
                impactSerial = enemy.ImpactSerial;
                attackUntil = impactUntil = movingUntil = 0;
                smoothedSpeed = 0f;
                state = null;
                recoilStarted = float.NegativeInfinity;
            }
            if (enemy.AttackSerial != attackSerial)
            {
                attackSerial = enemy.AttackSerial;
                attackUntil = Time.time + 1.05f;
            }
            if (!enemy.Alive && ragdoll.Length > 0)
            {
                if (!falling)
                {
                    falling = true;
                    bool blast = enemy.LastDamageKind == DamageSourceKind.Explosion;
                    bool meleeKill = enemy.LastDamageKind == DamageSourceKind.Melee;
                    freezeAt = Time.time + (blast ? 3.5f : 2.8f);
                    animator.enabled = false;
                    var velocity = enemy.ImpactVelocity;
                    float upLift = blast
                        ? Mathf.Clamp(velocity.magnitude * 0.52f + 2.8f, 3.8f, 8.2f)
                        : meleeKill ? 0.18f : 0f;
                    Vector3 flatVel = blast ? velocity : Vector3.ProjectOnPlane(velocity, Vector3.up);
                    Vector3 baseLaunch = flatVel + Vector3.up * upLift;

                    for (int i = 0; i < ragdoll.Length; i++)
                    {
                        var part = ragdoll[i];
                        if (part == null) continue;
                        part.detectCollisions = true;
                        part.isKinematic = false;
                        Vector3 partVel = baseLaunch;
                        if (blast)
                        {
                            partVel += Random.insideUnitSphere * 2.2f;
                            part.angularVelocity = Random.insideUnitSphere * 11f;
                        }
                        else if (part.transform == head || part.transform == chest)
                        {
                            // Gentle top-body sag so shot enemies collapse naturally where they stand.
                            partVel += flatVel * 0.25f;
                        }
                        part.linearVelocity = partVel;
                    }
                }
                else if (Time.time >= freezeAt && !ragdoll[0].isKinematic)
                    foreach (var part in ragdoll) part.isKinematic = true;
                return;
            }
            bool meleeImpact = enemy.ImpactSerial != impactSerial;
            bool tookDamage = enemy.Health < previousHealth;
            impactSerial = enemy.ImpactSerial;
            previousHealth = enemy.Health;
            if (meleeImpact)
                attackUntil = 0;
            if (enemy.Alive && meleeImpact && enemy.ImpactRecent)
            {
                impactUntil = Time.time + 0.34f;
                animator.CrossFadeInFixedTime("Impact", 0.05f, 0, 0);
                state = "Impact";
            }
            else if (enemy.Alive && tookDamage && !enemy.Stunned &&
                Time.time - recoilStarted >= .125f)
            {
                impactAxis = Vector3.Cross(Vector3.up, enemy.ImpactVelocity.normalized).normalized;
                impactWasHead = enemy.LastHitHead;
                impactWeight = Mathf.Clamp(enemy.ImpactVelocity.magnitude / 1.55f, .85f, impactWasHead ? 1.85f : 1.45f);
                recoilStarted = Time.time;
            }
            // Network ticks can leave several render frames at the same position.
            // Keep locomotion active between ticks instead of restarting its blend.
            var deltaPos = transform.position - previousPosition;
            float horizDisp = new Vector2(deltaPos.x, deltaPos.z).magnitude;
            if (horizDisp > 0.001f)
                movingUntil = Time.time + 0.2f;
            float dt = Mathf.Max(0.001f, Time.deltaTime);
            float instSpeed = Mathf.Clamp(horizDisp / dt, 0f, 7.5f);
            smoothedSpeed = Mathf.MoveTowards(smoothedSpeed, Time.time < movingUntil ? Mathf.Max(instSpeed, enemy.Alerted ? 3.2f : 0.85f) : 0f, 16f * dt);
            bool moving = Time.time < movingUntil;
            previousPosition = transform.position;

            int attackOffset = (int)(id % (uint)AttackStates.Length);
            string attack = AttackStates[(attackSerial + attackOffset) % AttackStates.Length];
            string loco = !enemy.Alerted && smoothedSpeed < 1.85f ? "Shamble" : RunStates[runStyle];
            string next = !enemy.Alive ? "Down" : enemy.Stunned || Time.time < impactUntil ? "Impact" :
                Time.time < attackUntil ? attack : moving ? loco : "Idle";
            if (next != state)
            {
                bool isLoco = next == "Shamble" || next == "Walk" || next == "RunRush" || next == "RunRushMirror" || next == "RunSprint";
                if (isLoco)
                    animator.CrossFadeInFixedTime(next, 0.14f, 0, gaitSeed);
                else
                    animator.CrossFadeInFixedTime(next, next == attack ? 0.08f : 0.14f);
                state = next;
            }
            float runRate = next == "Shamble"
                ? Mathf.Clamp(smoothedSpeed / 1.10f, 0.72f, 1.35f)
                : Mathf.Clamp(smoothedSpeed / 3.95f, 0.88f, 1.32f);
            animator.SetFloat("RunRate", runRate);

            if (chest != null && enemy.Alive && next != "Impact")
            {
                // Expressive feral posture & subtle erratic cordyceps head twitch (kept light so headshot hitbox stays accurate).
                float t = Time.time + gaitSeed * 19.3f;
                float twitchWindow = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(t * 1.15f)), 8f);
                float twitch = Mathf.Sin(t * 21f) * 6.5f * twitchWindow;
                float extraHunch = next == "RunSprint" ? 13f : next == "Shamble" ? 6f : 0f;
                float pitch = hunchPitch + extraHunch + Mathf.Sin(t * 2.4f) * 2.5f;
                float roll = torsoRoll + Mathf.Sin(t * 1.9f) * 1.6f;

                if (spine != null)
                {
                    spine.rotation = Quaternion.AngleAxis(pitch * 0.45f, transform.right)
                        * Quaternion.AngleAxis(roll * 0.45f, transform.forward)
                        * spine.rotation;
                }
                chest.rotation = Quaternion.AngleAxis(pitch * 0.55f, transform.right)
                    * Quaternion.AngleAxis(roll * 0.55f, transform.forward)
                    * chest.rotation;
                if (head != null)
                {
                    head.rotation = Quaternion.AngleAxis(-pitch * 0.35f, transform.right)
                        * Quaternion.AngleAxis(headCant + twitch, transform.forward)
                        * Quaternion.AngleAxis(twitch * 0.65f, transform.up)
                        * head.rotation;
                }

                float phase = Mathf.Clamp01((Time.time - recoilStarted) / BallisticRecoilDuration);
                float bend = Mathf.Sin(Mathf.Min(1f, phase * 6f) * Mathf.PI * .5f) *
                    (1f - Mathf.SmoothStep(0f, 1f, phase)) * impactWeight;
                if (bend > .001f && impactAxis.sqrMagnitude > .1f)
                {
                    if (spine != null) spine.rotation = Quaternion.AngleAxis(9f * bend, impactAxis) * spine.rotation;
                    chest.rotation = Quaternion.AngleAxis((impactWasHead ? 19f : 16f) * bend, impactAxis) * chest.rotation;
                    if (head != null) head.rotation = Quaternion.AngleAxis((impactWasHead ? 28f : 12f) * bend, impactAxis) * head.rotation;
                }
            }
        }

        private void OnDisable()
        {
            foreach (var part in ragdoll)
            {
                part.isKinematic = true;
                part.detectCollisions = false;
            }
            if (falling)
            {
                animator.enabled = true;
                animator.Rebind();
            }
            falling = false;
            presentedId = 0;
        }

        private void Start()
        {
            foreach (var part in ragdoll) part.detectCollisions = false;
        }

        private void SelectVariant(uint id)
        {
            if (variants == null || variants.Length == 0) return;
            // Clients share the Fusion ID, so appearance needs no additional replicated state.
            int selected = (int)(id % (uint)variants.Length);
            for (int i = 0; i < variants.Length; i++)
                variants[i].enabled = i == selected;
        }
    }
}
