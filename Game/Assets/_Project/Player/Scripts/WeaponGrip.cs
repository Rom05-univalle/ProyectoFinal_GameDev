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
        [SerializeField] private Transform pistolMuzzle;
        [SerializeField] private Transform rifleMuzzle;
        private Arm right;
        private Arm left;
        private Transform head;
        private Quaternion neutralHead;
        private float shotTime = float.NegativeInfinity;

        private void Awake()
        {
            var animator = GetComponent<Animator>();
            right = new Arm(animator, HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand);
            left = new Arm(animator, HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand);
            head = animator.GetBoneTransform(HumanBodyBones.Head);
            neutralHead = Quaternion.Inverse(motor.transform.rotation) * head.rotation;
        }

        public Transform GetMuzzle(WeaponId weapon) => weapon == WeaponId.Rifle ? rifleMuzzle : pistolMuzzle;

        // Run after the animator has evaluated the weapon and locomotion layers.
        public void ApplyPose(WeaponId weapon, bool fired)
        {
            if (fired) shotTime = Time.time;
            if (!vitals.Alive || combat.Reloading || vitals.Healing || motor.Dodging || combat.MeleeRecovering)
                return;

            bool aim = combat.HasGun && motor.WeaponFacing;
            var body = motor.transform;
            if (aim)
            {
                var muzzle = GetMuzzle(weapon);
                var origin = combat.MuzzleOrigin;
                var direction = combat.AimPoint == Vector3.zero ? body.forward : (combat.AimPoint - origin).normalized;
                var turn = Quaternion.LookRotation(direction, Vector3.up) * Quaternion.Inverse(muzzle.rotation);
                float yawError = Mathf.Abs(Mathf.DeltaAngle(body.eulerAngles.y, motor.ViewYaw));
                float weight = Mathf.InverseLerp(70f, 12f, yawError);
                float recoil = 0.035f * Mathf.Clamp01(1 - (Time.time - shotTime) / 0.11f);
                var handGoal = origin - direction * recoil - turn * (muzzle.position - right.Hand.position);
                var wrist = Quaternion.Slerp(right.Hand.rotation, turn * right.Hand.rotation, weight);
                right.Reach(Vector3.Lerp(right.Hand.position, handGoal, weight),
                    body.right * 0.65f - Vector3.up, wrist);
            }

            if (weapon == WeaponId.Rifle)
                left.Reach(rifleForegrip.position, -body.right * 0.65f - Vector3.up, left.Hand.rotation);

            if (motor.Crouching || aim)
            {
                float pitch = aim ? Mathf.Clamp(motor.ViewPitch, -25, 25) * 0.45f : 0;
                var look = body.rotation * Quaternion.Euler(pitch, 0, 0) * neutralHead;
                head.rotation = Quaternion.Slerp(head.rotation, look, motor.Crouching ? 0.9f : 0.65f);
            }
        }

        private readonly struct Arm
        {
            private readonly Transform upper;
            private readonly Transform lower;
            public readonly Transform Hand;

            public Arm(Animator animator, HumanBodyBones shoulder, HumanBodyBones elbow, HumanBodyBones wrist)
            {
                upper = animator.GetBoneTransform(shoulder);
                lower = animator.GetBoneTransform(elbow);
                Hand = animator.GetBoneTransform(wrist);
            }

            public void Reach(Vector3 target, Vector3 elbowHint, Quaternion wrist)
            {
                var root = upper.position;
                var span = target - root;
                if (span.sqrMagnitude < 0.0001f) return;
                float upperLength = Vector3.Distance(root, lower.position);
                float lowerLength = Vector3.Distance(lower.position, Hand.position);
                float distance = Mathf.Clamp(span.magnitude, Mathf.Abs(upperLength - lowerLength) + 0.002f,
                    upperLength + lowerLength - 0.002f);
                var axis = span.normalized;
                var bend = Vector3.ProjectOnPlane(elbowHint, axis);
                if (bend.sqrMagnitude < 0.001f) bend = Vector3.ProjectOnPlane(upper.right, axis);
                bend.Normalize();
                float along = (upperLength * upperLength + distance * distance - lowerLength * lowerLength) / (2 * distance);
                float height = Mathf.Sqrt(Mathf.Max(0, upperLength * upperLength - along * along));
                var elbow = root + axis * along + bend * height;
                upper.rotation = Quaternion.FromToRotation(lower.position - root, elbow - root) * upper.rotation;
                lower.rotation = Quaternion.FromToRotation(Hand.position - lower.position,
                    root + axis * distance - lower.position) * lower.rotation;
                Hand.rotation = wrist;
            }
        }
    }
}
