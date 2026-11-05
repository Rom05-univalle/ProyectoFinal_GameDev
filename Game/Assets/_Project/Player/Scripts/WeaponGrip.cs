using LineaDeRuptura.Combat;
using LineaDeRuptura.Equipment;
using UnityEngine;

namespace LineaDeRuptura.Player
{
    [RequireComponent(typeof(Animator))]
    public sealed class WeaponGrip : MonoBehaviour
    {
        [SerializeField] private PlayerCombat combat;
        [SerializeField] private PlayerMotor motor;
        [SerializeField] private PlayerVitals vitals;
        [SerializeField] private Transform rifleForegrip;
        private Animator animator;
        private void Awake() => animator = GetComponent<Animator>();

        private void OnAnimatorIK(int layer)
        {
            if (layer != 1 || combat.Object == null || !combat.Object.IsValid) return;
            bool holding = vitals.Alive && !combat.Reloading && !vitals.Healing &&
                !motor.Dodging && !combat.MeleeRecovering && motor.Velocity.magnitude < 4;
            bool rifle = holding && combat.Equipped.Id == WeaponId.Rifle;
            animator.SetIKPositionWeight(AvatarIKGoal.LeftHand, rifle ? 1 : 0);
            // Preserve the retargeted wrist orientation; the foregrip only places the palm.
            animator.SetIKRotationWeight(AvatarIKGoal.LeftHand, 0);
            if (rifle)
            {
                animator.SetIKPosition(AvatarIKGoal.LeftHand, rifleForegrip.position);
                animator.SetIKRotation(AvatarIKGoal.LeftHand, rifleForegrip.rotation);
            }
            bool aim = holding && motor.Aiming;
            animator.SetLookAtWeight(aim ? 0.5f : 0, 0.35f, 0.4f, 0, 0.6f);
            if (aim) animator.SetLookAtPosition(motor.transform.position + Vector3.up * 1.45f +
                Quaternion.Euler(motor.ViewPitch, motor.ViewYaw, 0) * Vector3.forward * 12);
        }
    }
}
