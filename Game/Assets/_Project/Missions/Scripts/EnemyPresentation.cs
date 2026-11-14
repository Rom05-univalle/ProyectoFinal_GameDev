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
        private string state;
        private Vector3 previousPosition;
        private float movingUntil;

        private void Awake()
        {
            enemy = GetComponent<EnemyAgent>();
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
            }
            if (enemy.AttackSerial != attackSerial)
            {
                attackSerial = enemy.AttackSerial;
                attackUntil = Time.time + 1.05f;
            }
            bool meleeImpact = enemy.ImpactSerial != impactSerial;
            bool tookDamage = enemy.Health < previousHealth;
            impactSerial = enemy.ImpactSerial;
            previousHealth = enemy.Health;
            if (meleeImpact)
                attackUntil = 0;
            // Gunfire only changes presentation. The simulation still resolves the attack.
            if (enemy.Alive && ((meleeImpact && enemy.ImpactRecent) || (tookDamage && Time.time >= attackUntil)))
            {
                impactUntil = Time.time + 0.34f;
                animator.CrossFadeInFixedTime("Impact", 0.05f, 0, 0);
                state = "Impact";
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
