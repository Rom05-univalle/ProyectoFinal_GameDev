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
        [SerializeField] private Transform pistolSupportGrip;
        [SerializeField] private Transform rifleStock;
        [SerializeField] private bool fitRifleToBothHands;
        [SerializeField] private float bindHeadYawCorrection;
        private Arm right;
        private Arm left;
        private Transform head;
        private Quaternion neutralHead;
        private Quaternion leftPalmBasis;
        private Vector3 leftPalmContact;
        private bool hasPalmBasis;
        private float shotTime = float.NegativeInfinity;

        private void Awake()
        {
            var animator = GetComponent<Animator>();
            right = new Arm(animator, HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand);
            left = new Arm(animator, HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand);
            head = animator.GetBoneTransform(HumanBodyBones.Head);
            neutralHead = Quaternion.AngleAxis(bindHeadYawCorrection, Vector3.up) *
                Quaternion.Inverse(motor.transform.rotation) * head.rotation;
            if (fitRifleToBothHands || pistolSupportGrip != null)
            {
                var index = animator.GetBoneTransform(HumanBodyBones.LeftIndexProximal);
                var middle = animator.GetBoneTransform(HumanBodyBones.LeftMiddleProximal);
                var little = animator.GetBoneTransform(HumanBodyBones.LeftLittleProximal);
                hasPalmBasis = index != null && middle != null && little != null;
                if (hasPalmBasis)
                {
                    var across = index.position - little.position;
                    var fingers = middle.position - left.Hand.position;
                    var palm = Vector3.Cross(across, fingers).normalized;
                    leftPalmBasis = Quaternion.Inverse(left.Hand.rotation) *
                        Quaternion.LookRotation(fingers, palm);
                    leftPalmContact = left.Hand.InverseTransformVector(fingers * 0.76f + palm * 0.010f);
                }
            }
        }

        public Transform GetMuzzle(WeaponId weapon) => weapon == WeaponId.Rifle ? rifleMuzzle : pistolMuzzle;

        // Run after the animator has evaluated the weapon and locomotion layers.
        public void ApplyPose(WeaponId weapon, bool fired)
        {
            if (fired) shotTime = Time.time;
            if (!vitals.Alive || vitals.Healing || motor.Dodging || combat.MeleeRecovering)
                return;

            bool aim = combat.HasGun && motor.WeaponFacing;
            var body = motor.transform;
            if (fitRifleToBothHands && weapon == WeaponId.Rifle)
                FitRifle(body, aim);
            else if (combat.Reloading)
                return;
            else if (aim)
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
                if (weapon == WeaponId.Pistol)
                    FitPistolSupport(body, weight);
            }
            else if (weapon == WeaponId.Pistol && pistolSupportGrip != null && motor.Velocity.sqrMagnitude < 16f)
            {
                var turn = Quaternion.LookRotation(pistolMuzzle.forward, body.up) * Quaternion.Inverse(pistolMuzzle.rotation);
                var target = pistolMuzzle.position - turn * (pistolMuzzle.position - right.Hand.position);
                right.Reach(target, body.right * 0.65f - Vector3.up, turn * right.Hand.rotation);
                FitPistolSupport(body, 1);
            }

            if (weapon == WeaponId.Rifle && !fitRifleToBothHands)
                left.Reach(rifleForegrip.position, -body.right * 0.65f - Vector3.up, left.Hand.rotation);

            if (motor.Crouching || aim)
            {
                float pitch = aim ? Mathf.Clamp(motor.ViewPitch, -25, 25) * 0.45f : 0;
                var look = body.rotation * Quaternion.Euler(pitch, 0, 0) * neutralHead;
                head.rotation = Quaternion.Slerp(head.rotation, look, motor.Crouching ? 0.9f : 0.65f);
            }
        }

        private void FitPistolSupport(Transform body, float weight)
        {
            if (pistolSupportGrip == null || !hasPalmBasis) return;
            var support = LeftGripRotation(pistolSupportGrip);
            var target = pistolSupportGrip.position - support * leftPalmContact;
            left.Reach(Vector3.Lerp(left.Hand.position, target, weight),
                -body.right * 0.65f - body.up, Quaternion.Slerp(left.Hand.rotation, support, weight));
        }

        private void FitRifle(Transform body, bool aiming)
        {
            bool reloading = combat.Reloading;
            float phase = reloading ? 1 - Mathf.Clamp01(combat.ReloadRemaining / PlayerCombat.ReloadDuration(WeaponId.Rifle)) : 0;
            float lower = reloading ? Mathf.SmoothStep(0, 1, phase / 0.20f) *
                Mathf.SmoothStep(1, 0, (phase - 0.80f) / 0.20f) : aiming ? 0 : 1;
            var direction = combat.AimPoint == Vector3.zero ? body.forward :
                (combat.AimPoint - combat.MuzzleOrigin).normalized;
            direction = Vector3.Slerp(direction, (body.forward - Vector3.up * 0.38f).normalized, lower);
            float yawError = Mathf.Abs(Mathf.DeltaAngle(body.eulerAngles.y, motor.ViewYaw));
            float weight = aiming && !reloading ? Mathf.InverseLerp(70f, 12f, yawError) : 1;
            float recoil = 0.035f * Mathf.Clamp01(1 - (Time.time - shotTime) / 0.11f);
            var visualOrigin = combat.MuzzleOrigin;
            if (motor.Crouching)
                visualOrigin += body.right * 0.065f - Vector3.up * 0.09f;
            var barrel = Vector3.Lerp(rifleMuzzle.position,
                visualOrigin - body.forward * (0.08f * lower) - Vector3.up * (0.14f * lower) - direction * recoil, weight);
            var rightOffset = right.Hand.position - rifleMuzzle.position;
            // Travel limits apply to the wrist after placing the palm against the foregrip surface.
            var leftOffset = rifleForegrip.position - LeftGripRotation(rifleForegrip) * leftPalmContact - rifleMuzzle.position;
            var muzzleInverse = Quaternion.Inverse(rifleMuzzle.rotation);
            var turn = Quaternion.Slerp(Quaternion.identity, Quaternion.LookRotation(direction, Vector3.up) * muzzleInverse, weight);
            var offset = FitRifleOffset(barrel + turn * rightOffset, barrel + turn * leftOffset,
                turn * rifleMuzzle.forward, !reloading);
            offset = ClearRifleStock(body, barrel, turn, offset);
            if (aiming && !reloading && combat.AimPoint != Vector3.zero && weight > 0)
            {
                var sight = combat.AimPoint - barrel - offset;
                if (Vector3.Dot(sight, direction) > 0.05f)
                {
                    // Large reach corrections in crouch can move the barrel off the original aim line.
                    turn = Quaternion.Slerp(Quaternion.identity, Quaternion.LookRotation(sight, Vector3.up) * muzzleInverse, weight);
                    offset = FitRifleOffset(barrel + turn * rightOffset, barrel + turn * leftOffset,
                        turn * rifleMuzzle.forward, true);
                    offset = ClearRifleStock(body, barrel, turn, offset);
                }
            }
            right.Reach(barrel + turn * rightOffset + offset, body.right * 0.65f - Vector3.up, turn * right.Hand.rotation);

            var support = LeftGripRotation(rifleForegrip);
            var grip = rifleForegrip.position;
            if (reloading)
            {
                float exchange = Mathf.SmoothStep(0, 1, (phase - 0.15f) / 0.20f) *
                    Mathf.SmoothStep(1, 0, (phase - 0.76f) / 0.20f);
                float reachForPouch = Mathf.SmoothStep(0, 1, (phase - 0.35f) / 0.13f) *
                    Mathf.SmoothStep(1, 0, (phase - 0.53f) / 0.15f);
                var magazine = rifleForegrip.parent.TransformPoint(new Vector3(-0.02f, -0.14f, 0.10f));
                var pouch = body.TransformPoint(new Vector3(-0.21f, motor.Crouching ? 0.67f : 0.95f, 0.12f));
                grip = Vector3.Lerp(grip, Vector3.Lerp(magazine, pouch, reachForPouch), exchange);
                support = Quaternion.Slerp(support, left.Hand.rotation, exchange * 0.5f);
            }
            left.Reach(grip - support * leftPalmContact, -body.right * 0.65f - Vector3.up, support);
        }

        private Quaternion LeftGripRotation(Transform grip) =>
            hasPalmBasis ? grip.rotation * Quaternion.Inverse(leftPalmBasis) : left.Hand.rotation;

        private Vector3 ClearRifleStock(Transform body, Vector3 barrel, Quaternion turn, Vector3 offset)
        {
            if (rifleStock == null || !motor.Crouching) return offset;
            var stock = barrel + turn * (rifleStock.position - rifleMuzzle.position) + offset;
            var relative = stock - head.position;
            float height = Vector3.Dot(relative, body.up);
            float clearance = 0.15f * Mathf.SmoothStep(0, 1, (height + 0.17f) / 0.14f);
            float shift = Mathf.Max(0, clearance - Vector3.Dot(relative, body.right));
            float drop = Mathf.Max(0, height - 0.075f);
            // Keep the stock at cheek height and outside the headset in a low crouched aim.
            return offset + body.right * shift - body.up * drop;
        }

        private Vector3 FitRifleOffset(Vector3 rightGoal, Vector3 leftGoal, Vector3 axis, bool supporting)
        {
            float near = -0.20f;
            float far = 0.03f;
            // Prefer sliding along the barrel. Translation off the line is only needed when the two reach volumes miss.
            right.LimitTravel(rightGoal, axis, ref near, ref far);
            if (supporting)
                left.LimitTravel(leftGoal, axis, ref near, ref far);
            if (near <= far) return axis * Mathf.Clamp(0, near, far);

            var offset = axis * Mathf.Clamp(far, -0.20f, 0.03f);
            for (int i = 0; i < 4; i++)
            {
                if (supporting) offset += left.ReachCorrection(leftGoal + offset);
                offset += right.ReachCorrection(rightGoal + offset);
            }
            return offset;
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

            public void LimitTravel(Vector3 target, Vector3 axis, ref float near, ref float far)
            {
                var span = target - upper.position;
                float along = Vector3.Dot(span, axis);
                float reach = MaxReach;
                float radialSquared = reach * reach - (span - axis * along).sqrMagnitude;
                float radial = Mathf.Sqrt(Mathf.Max(0, radialSquared));
                near = Mathf.Max(near, -along - radial);
                far = Mathf.Min(far, -along + radial);
                if (radialSquared < 0) near = Mathf.Max(near, far + 0.001f);
            }

            public Vector3 ReachCorrection(Vector3 target)
            {
                var span = target - upper.position;
                return Vector3.ClampMagnitude(span, MaxReach) - span;
            }

            private float MaxReach => Vector3.Distance(upper.position, lower.position) +
                Vector3.Distance(lower.position, Hand.position) - 0.002f;
        }
    }
}
