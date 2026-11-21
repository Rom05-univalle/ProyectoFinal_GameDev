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
        [SerializeField] private bool balanceUpperBody;
        [SerializeField] private float bindHeadYawCorrection;
        private Arm right;
        private Arm left;
        private Animator animator;
        private Fusion.NetworkCharacterController controller;
        private Transform head;
        private Transform hips;
        private Transform spine;
        private Quaternion neutralHead;
        private Quaternion leftPalmBasis;
        private Vector3 leftPalmContact;
        private Quaternion rightPalmBasis;
        private Vector3 rightPalmContact;
        private bool hasPalmBasis;
        private float meleeBalance;
        private static readonly int CrouchCentered = Animator.StringToHash("CrouchCentered");
        private float shotTime = float.NegativeInfinity;

        private void Awake()
        {
            animator = GetComponent<Animator>();
            controller = motor.GetComponent<Fusion.NetworkCharacterController>();
            right = new Arm(animator, HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand);
            left = new Arm(animator, HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand);
            head = animator.GetBoneTransform(HumanBodyBones.Head);
            hips = animator.GetBoneTransform(HumanBodyBones.Hips);
            spine = animator.GetBoneTransform(HumanBodyBones.Spine);
            neutralHead = Quaternion.AngleAxis(bindHeadYawCorrection, Vector3.up) *
                Quaternion.Inverse(motor.transform.rotation) * head.rotation;
            var rightIndex = animator.GetBoneTransform(HumanBodyBones.RightIndexProximal);
            var rightMiddle = animator.GetBoneTransform(HumanBodyBones.RightMiddleProximal);
            var rightLittle = animator.GetBoneTransform(HumanBodyBones.RightLittleProximal);
            if (rightIndex != null && rightMiddle != null && rightLittle != null)
            {
                var fingers = rightMiddle.position - right.Hand.position;
                var palm = Vector3.Cross(fingers, rightIndex.position - rightLittle.position).normalized;
                rightPalmBasis = Quaternion.Inverse(right.Hand.rotation) * Quaternion.LookRotation(fingers, palm);
                rightPalmContact = right.Hand.InverseTransformVector(fingers * 0.76f + palm * 0.011f);
            }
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

        public void ApplyGrenadePose(GrenadeAbility grenade, Transform prop)
        {
            var body = motor.transform;
            BalanceTorso(body);
            var ready = new Vector3(0.18f, -0.05f, 0.28f);
            var backswing = new Vector3(0.14f, 0.24f, -0.19f);
            var release = new Vector3(0.10f, -0.01f, 0.40f);
            var target = ready;
            float weight = 1f;
            if (grenade.WindingUp)
            {
                float phase = grenade.WindupProgress;
                target = phase < 0.48f ? Vector3.Lerp(ready, backswing, Mathf.SmoothStep(0, 1, phase / 0.48f)) :
                    Vector3.Lerp(backswing, release, Mathf.SmoothStep(0, 1, (phase - 0.48f) / 0.52f));
            }
            else if (grenade.Recovering)
            {
                float phase = grenade.RecoveryProgress;
                target = Vector3.Lerp(release, new Vector3(-0.12f, -0.30f, 0.23f), Mathf.SmoothStep(0, 1, phase));
                weight = 1f - Mathf.SmoothStep(0, 1, phase);
            }
            var handTarget = right.Shoulder + body.TransformDirection(target);
            var palmBasis = Quaternion.LookRotation((body.forward + body.up * 0.6f).normalized, -body.right);
            var wrist = palmBasis * Quaternion.Inverse(rightPalmBasis);
            right.Reach(Vector3.Lerp(right.Hand.position, handTarget, weight),
                body.right - body.up * 0.4f, Quaternion.Slerp(right.Hand.rotation, wrist, weight));
            var palmCenter = right.Hand.TransformPoint(rightPalmContact) - body.right * 0.032f;
            prop.SetPositionAndRotation(palmCenter - body.up * 0.061f, body.rotation);
        }

        public void ApplyAxePose(Transform axe, Transform primaryGrip, Transform supportGrip)
        {
            if (!vitals.Alive || motor.Dodging || axe == null || primaryGrip == null) return;
            var body = motor.transform;
            if (balanceUpperBody) BalanceTorso(body);
            if (motor.Crouching) FaceView(body, false);
            var palm = right.Hand.rotation * rightPalmBasis;
            var center = right.Hand.TransformPoint(rightPalmContact) + palm * (Vector3.up * 0.017f);
            var readyShaft = body.TransformDirection(new Vector3(-0.40f, 0.78f, 0.47f)).normalized;
            var swingShaft = (palm * Vector3.right).normalized;
            var shaft = Vector3.Slerp(readyShaft, swingShaft, meleeBalance).normalized;
            var blade = Vector3.ProjectOnPlane(Vector3.Slerp(body.forward, palm * Vector3.forward,
                meleeBalance), shaft);
            if (blade.sqrMagnitude < 0.001f) blade = Vector3.Cross(body.right, shaft);
            var rotation = Quaternion.LookRotation(blade, shaft);
            var ready = right.Shoulder + body.TransformDirection(new Vector3(-0.08f, -0.30f, 0.23f));
            center = Vector3.Lerp(ready, center, meleeBalance);
            axe.SetPositionAndRotation(center - rotation * primaryGrip.localPosition, rotation);
            FitAxeHand(right, primaryGrip.position, shaft, rotation * Vector3.right,
                rightPalmBasis, rightPalmContact, body.right - body.up, .017f, 1f);
            // The animation can reach its limit during the swing. Keep the rubber grip attached.
            axe.position += right.Hand.TransformPoint(rightPalmContact) +
                rotation * (Vector3.right * .017f) - primaryGrip.position;
            float supportWeight = 1f - meleeBalance;
            if (hasPalmBasis && supportGrip != null && supportWeight > 0.001f)
                FitAxeHand(left, supportGrip.position, shaft, rotation * Vector3.left,
                    leftPalmBasis, leftPalmContact, -body.right - body.up, .015f, supportWeight);
        }

        private static void FitAxeHand(Arm arm, Vector3 grip, Vector3 shaft, Vector3 inward,
            Quaternion basis, Vector3 contact, Vector3 elbowHint, float radius, float weight)
        {
            var alongFingers = Vector3.Cross(shaft, inward);
            var wrist = Quaternion.LookRotation(alongFingers, inward) * Quaternion.Inverse(basis);
            var target = grip - inward * radius - wrist * contact;
            arm.Reach(Vector3.Lerp(arm.Hand.position, target, weight), elbowHint,
                Quaternion.Slerp(arm.Hand.rotation, wrist, weight));
        }

        private void OnAnimatorIK(int layerIndex)
        {
            if (layerIndex != 0 || !balanceUpperBody || !motor.Crouching || !controller.Grounded ||
                motor.Dodging || !vitals.Alive || animator.GetCurrentAnimatorStateInfo(0).shortNameHash != CrouchCentered)
                return;

            float weight = 1 - Mathf.InverseLerp(0.02f, 0.3f, motor.Velocity.sqrMagnitude);
            if (weight <= 0) return;
            PlantFoot(AvatarIKGoal.LeftFoot, animator.leftFeetBottomHeight, weight);
            PlantFoot(AvatarIKGoal.RightFoot, animator.rightFeetBottomHeight, weight);
        }

        private void PlantFoot(AvatarIKGoal foot, float soleHeight, float weight)
        {
            var ankle = animator.GetIKPosition(foot);
            if (!Physics.Raycast(ankle + Vector3.up * 0.32f, Vector3.down, out var floor, 0.65f, 1,
                QueryTriggerInteraction.Ignore) || floor.normal.y < 0.65f) return;

            var forward = Vector3.ProjectOnPlane(animator.GetIKRotation(foot) * Vector3.forward, floor.normal);
            if (forward.sqrMagnitude < 0.001f) return;
            animator.SetIKPositionWeight(foot, weight);
            animator.SetIKRotationWeight(foot, weight);
            animator.SetIKPosition(foot, floor.point + floor.normal * soleHeight);
            animator.SetIKRotation(foot, Quaternion.LookRotation(forward, floor.normal));
        }

        // Run after the animator has evaluated the weapon and locomotion layers.
        public void ApplyPose(WeaponId weapon, bool fired)
        {
            if (fired) shotTime = Time.time;
            if (!vitals.Alive || motor.Dodging)
            {
                meleeBalance = 0;
                return;
            }
            var body = motor.transform;
            if (balanceUpperBody)
                BalanceTorso(body);
            if (vitals.Healing || combat.MeleeRecovering)
                return;

            bool aim = combat.HasGun && motor.WeaponFacing;
            bool fittedRifle = fitRifleToBothHands && rifleStock != null;
            if (fittedRifle && weapon == WeaponId.Rifle)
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

            if (weapon == WeaponId.Rifle && !fittedRifle)
                left.Reach(rifleForegrip.position, -body.right * 0.65f - Vector3.up, left.Hand.rotation);

            if (motor.Crouching || aim)
                FaceView(body, aim);
        }

        private void FaceView(Transform body, bool aim)
        {
            float pitch = aim ? Mathf.Clamp(motor.ViewPitch, -25, 25) * 0.45f : 0;
            var look = body.rotation * Quaternion.Euler(pitch, 0, 0) * neutralHead;
            head.rotation = Quaternion.Slerp(head.rotation, look, motor.Crouching ? 0.9f : 0.65f);
        }

        private void BalanceTorso(Transform body)
        {
            meleeBalance = Mathf.MoveTowards(meleeBalance, combat.MeleeRecovering ? 1 : 0, 14f * Time.deltaTime);
            if (!motor.Crouching && meleeBalance <= 0) return;

            var shoulders = (right.Shoulder + left.Shoulder) * 0.5f;
            var torso = body.InverseTransformDirection(shoulders - hips.position);
            if (torso.y <= 0.05f) return;
            float pitch = Mathf.Atan2(torso.z, torso.y) * Mathf.Rad2Deg;
            float roll = Mathf.Atan2(torso.x, torso.y) * Mathf.Rad2Deg;
            float pitchLimit = motor.Crouching ? 17f : Mathf.Lerp(45f, 13f, meleeBalance);
            float rollLimit = motor.Crouching ? 4f : Mathf.Lerp(30f, 8f, meleeBalance);
            float minimumPitch = motor.Crouching ? 5f : -18f;
            torso.x = torso.y * Mathf.Tan(Mathf.Clamp(roll, -rollLimit, rollLimit) * Mathf.Deg2Rad);
            torso.z = torso.y * Mathf.Tan(Mathf.Clamp(pitch, minimumPitch, pitchLimit) * Mathf.Deg2Rad);
            var desired = hips.position + body.TransformDirection(torso);
            // Keep the pelvis and legs on the animation. Correct the lean above the waist.
            spine.rotation = Quaternion.FromToRotation(shoulders - spine.position, desired - spine.position) * spine.rotation;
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
            float yawError = Mathf.Abs(Mathf.DeltaAngle(body.eulerAngles.y, motor.ViewYaw));
            float aimWeight = aiming && !reloading ? Mathf.InverseLerp(70f, 12f, yawError) : 0;
            var across = body.InverseTransformDirection(right.Shoulder - left.Shoulder);
            float shoulderAngle = Mathf.Atan2(-across.z, across.x) * Mathf.Rad2Deg;
            spine.rotation = Quaternion.AngleAxis(Mathf.Clamp(33f - shoulderAngle, 0, 26f), body.up) * spine.rotation;
            float recoil = 0.035f * Mathf.Clamp01(1 - (Time.time - shotTime) / 0.11f);
            var stock = right.Shoulder + body.forward * (0.17f - 0.055f * lower - recoil)
                + body.right * 0.025f - body.up * (0.06f + 0.105f * lower);
            var direction = (body.forward - body.up * (0.30f * lower)).normalized;
            if (aimWeight > 0 && combat.AimPoint != Vector3.zero)
            {
                var aim = combat.AimPoint - stock;
                if (Vector3.Dot(aim, body.forward) > 0.10f)
                    direction = Vector3.Slerp(direction, aim.normalized, aimWeight);
            }
            var stockOffset = rifleStock.position - rifleMuzzle.position;
            var rightOffset = right.Hand.position - rifleMuzzle.position;
            // Travel limits apply to the wrist after placing the palm against the foregrip surface.
            var leftOffset = rifleForegrip.position - LeftGripRotation(rifleForegrip) * leftPalmContact - rifleMuzzle.position;
            var muzzleInverse = Quaternion.Inverse(rifleMuzzle.rotation);
            var turn = Quaternion.LookRotation(direction, body.up) * muzzleInverse;
            var barrel = stock - turn * stockOffset;
            var offset = FitRifleOffset(barrel + turn * rightOffset, barrel + turn * leftOffset,
                turn * rifleMuzzle.forward, !reloading);
            if (aimWeight > 0 && combat.AimPoint != Vector3.zero)
            {
                var sight = combat.AimPoint - barrel - offset;
                if (Vector3.Dot(sight, direction) > 0.05f)
                {
                    var aligned = Vector3.Slerp(direction, sight.normalized, aimWeight);
                    turn = Quaternion.LookRotation(aligned, body.up) * muzzleInverse;
                    barrel = stock - turn * stockOffset;
                    offset = FitRifleOffset(barrel + turn * rightOffset, barrel + turn * leftOffset,
                        turn * rifleMuzzle.forward, true);
                }
            }
            right.Reach(barrel + turn * rightOffset + offset, body.right * 0.25f - body.up, turn * right.Hand.rotation);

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
            left.Reach(grip - support * leftPalmContact, -body.right * 0.18f - body.up, support);
        }

        private Quaternion LeftGripRotation(Transform grip) =>
            hasPalmBasis ? grip.rotation * Quaternion.Inverse(leftPalmBasis) : left.Hand.rotation;

        private Vector3 FitRifleOffset(Vector3 rightGoal, Vector3 leftGoal, Vector3 axis, bool supporting)
        {
            float near = -0.08f;
            float far = 0.03f;
            // Prefer sliding along the barrel. Translation off the line is only needed when the two reach volumes miss.
            right.LimitTravel(rightGoal, axis, ref near, ref far);
            if (supporting)
                left.LimitTravel(leftGoal, axis, ref near, ref far);
            if (near <= far) return axis * Mathf.Clamp(0, near, far);

            var offset = axis * Mathf.Clamp(far, -0.08f, 0.03f);
            for (int i = 0; i < 4; i++)
            {
                if (supporting) offset += left.ReachCorrection(leftGoal + offset);
                offset += right.ReachCorrection(rightGoal + offset);
            }
            return Vector3.ClampMagnitude(offset, 0.085f);
        }

        private readonly struct Arm
        {
            private readonly Transform upper;
            private readonly Transform lower;
            public readonly Transform Hand;
            public Vector3 Shoulder => upper.position;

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
