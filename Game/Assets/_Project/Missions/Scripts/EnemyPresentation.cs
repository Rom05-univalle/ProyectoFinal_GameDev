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
                previousPosition = transform.position;
                previousHealth = enemy.Health;
                attackSerial = enemy.AttackSerial;
                impactSerial = enemy.ImpactSerial;
                attackUntil = impactUntil = movingUntil = 0;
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
                    bool headKill = enemy.LastHitHead;
                    freezeAt = Time.time + (blast ? 3.5f : 2.8f);
                    animator.enabled = false;
                    var velocity = enemy.ImpactVelocity;
                    float upLift = blast
                        ? Mathf.Clamp(velocity.magnitude * 0.52f + 2.8f, 3.8f, 8.2f)
                        : Mathf.Min(2.8f, velocity.magnitude * 0.42f);
                    Vector3 baseLaunch = velocity + Vector3.up * upLift;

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
                        else if (headKill && (part.transform == head || part.transform == chest))
                        {
                            // Snap upper body and head dramatically backward on lethal headshots.
                            partVel += velocity * 0.65f + Vector3.up * 1.1f;
                            part.angularVelocity = Random.insideUnitSphere * 5.5f;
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
            if ((transform.position - previousPosition).sqrMagnitude > 0.000001f)
                movingUntil = Time.time + 0.2f;
            bool moving = Time.time < movingUntil;
            previousPosition = transform.position;
            string attack = attackSerial % 2 == 0 ? "MeleeMirror" : "Melee";
            string next = !enemy.Alive ? "Down" : enemy.Stunned || Time.time < impactUntil ? "Impact" :
                Time.time < attackUntil ? attack : moving ? "Walk" : "Idle";
            if (next != state)
            {
                animator.CrossFadeInFixedTime(next, 0.15f);
                state = next;
            }
            if (chest != null && enemy.Alive && next != "Impact")
            {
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
