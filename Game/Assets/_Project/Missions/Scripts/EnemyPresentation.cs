using UnityEngine;

namespace LineaDeRuptura.Missions
{
    public sealed class EnemyPresentation : MonoBehaviour
    {
        [SerializeField] private Animator animator;
        private EnemyAgent enemy;
        private int attackSerial;
        private int impactSerial;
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
            if (enemy.AttackSerial != attackSerial)
            {
                attackSerial = enemy.AttackSerial;
                attackUntil = Time.time + 1.05f;
            }
            if (enemy.ImpactSerial != impactSerial)
            {
                impactSerial = enemy.ImpactSerial;
                attackUntil = 0;
                if (enemy.Alive && enemy.ImpactRecent)
                {
                    // Several simulation ticks can arrive before one animation frame.
                    impactUntil = Time.time + 0.34f;
                    animator.CrossFadeInFixedTime("Impact", 0.05f, 0, 0);
                    state = "Impact";
                }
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
    }
}
