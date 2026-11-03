using UnityEngine;

namespace LineaDeRuptura.Missions
{
    public sealed class EnemyPresentation : MonoBehaviour
    {
        [SerializeField] private Animator animator;
        private EnemyAgent enemy;
        private int attackSerial;
        private float attackUntil;
        private string state;
        private Vector3 previousPosition;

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
                attackUntil = Time.time + 0.5f;
            }
            bool moving = (transform.position - previousPosition).sqrMagnitude > 0.000001f;
            previousPosition = transform.position;
            string next = !enemy.Alive ? "Down" : Time.time < attackUntil ? "Melee" : moving ? "Walk" : "Idle";
            if (next != state)
            {
                animator.CrossFadeInFixedTime(next, 0.15f);
                state = next;
            }
        }
    }
}
