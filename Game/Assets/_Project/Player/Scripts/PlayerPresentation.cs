using LineaDeRuptura.Combat;
using LineaDeRuptura.Equipment;
using UnityEngine;

namespace LineaDeRuptura.Player
{
    public sealed class PlayerPresentation : MonoBehaviour
    {
        [SerializeField] private Animator animator;
        [SerializeField] private GameObject pistol;
        [SerializeField] private GameObject rifle;
        [SerializeField] private GameObject machete;
        [SerializeField] private LineRenderer tracer;
        [SerializeField] private AudioSource audioSource;
        [SerializeField] private AudioClip shotSound;
        [SerializeField] private AudioClip meleeSound;
        private PlayerMotor motor;
        private PlayerCombat combat;
        private PlayerVitals vitals;
        private int previousShot;
        private int previousMelee;
        private string animationState;
        private float actionUntil;
        private float traceUntil;

        private void Awake()
        {
            motor = GetComponent<PlayerMotor>();
            combat = GetComponent<PlayerCombat>();
            vitals = GetComponent<PlayerVitals>();
        }

        private void LateUpdate()
        {
            if (motor.Object == null || !motor.Object.IsValid) return;
            var weapon = combat.Equipped.Id;
            pistol.SetActive(weapon == WeaponId.Pistol);
            rifle.SetActive(weapon == WeaponId.Rifle);
            machete.SetActive(weapon == WeaponId.Machete);
            if (combat.ShotSerial != previousShot)
            {
                previousShot = combat.ShotSerial;
                var muzzle = (weapon == WeaponId.Rifle ? rifle : pistol).transform;
                tracer.SetPosition(0, muzzle.position);
                tracer.SetPosition(1, combat.ImpactPoint);
                traceUntil = Time.time + 0.06f;
                audioSource.PlayOneShot(shotSound, 0.5f);
            }
            if (combat.MeleeSerial != previousMelee)
            {
                previousMelee = combat.MeleeSerial;
                actionUntil = Time.time + (combat.MeleeExhausted ? 1 : 0.5f);
                audioSource.PlayOneShot(meleeSound, 0.35f);
            }
            tracer.enabled = Time.time < traceUntil;
            string next = !vitals.Alive ? "Down" : motor.Dodging ? "Dodge" : vitals.Healing ? "Heal" :
                Time.time < actionUntil ? "Melee" : combat.Reloading ? "Reload" :
                !GetComponent<Fusion.NetworkCharacterController>().Grounded ? "Jump" :
                motor.Crouching ? (motor.Velocity.sqrMagnitude > 0.3f ? "CrouchWalk" : "Crouch") : motor.Velocity.sqrMagnitude > 0.3f ? "Walk" :
                motor.Aiming ? "Aim" : "Idle";
            if (next != animationState)
            {
                animator.CrossFadeInFixedTime(next, 0.12f);
                animationState = next;
            }
            animator.speed = next == "CrouchWalk" ? Mathf.Clamp(motor.Velocity.magnitude / 1.6f, 0.5f, 1.5f) :
                next == "Walk" ? Mathf.Clamp(motor.Velocity.magnitude / 2.4f, 0.6f, 2) :
                next == "Melee" && combat.MeleeExhausted ? 0.6f : 1;
        }
    }
}
