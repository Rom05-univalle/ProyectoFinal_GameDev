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
        [SerializeField, Range(0f, 60f)] private float macheteGuardLift;
        [SerializeField] private float bindHeadYawCorrection;
        private Arm right;
        private Arm left;
        private Animator animator;
        private Fusion.NetworkCharacterController controller;
        private Transform head;
        private Transform neck;
        private Transform hips;
        private Transform spine;
        private Transform chest;
        private Transform leftUpperLeg;
        private Transform rightUpperLeg;
        private Transform batProp;
        private Transform macheteProp;
        private Quaternion neutralHead;
        private Quaternion neutralNeck;
        private Quaternion leftPalmBasis;
        private Vector3 leftPalmContact;
        private Quaternion rightPalmBasis;
        private Vector3 rightPalmContact;
        private bool hasPalmBasis;
        private Transform[] rightFingers;
        private Transform[] leftFingers;
        private Transform[] rightThumb;
        private Transform[] leftThumb;
        private float meleeBalance;
        private float axeCarryBlend = 1f;
        private static readonly int CrouchState = Animator.StringToHash("Crouch");
        private static readonly int DodgeState = Animator.StringToHash("Dodge");
        private float shotTime = float.NegativeInfinity;

        private void Awake()
        {
            animator = GetComponent<Animator>();
            controller = motor.GetComponent<Fusion.NetworkCharacterController>();
            right = new Arm(animator, HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand);
            left = new Arm(animator, HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand);
            head = animator.GetBoneTransform(HumanBodyBones.Head);
            neck = animator.GetBoneTransform(HumanBodyBones.Neck);
            hips = animator.GetBoneTransform(HumanBodyBones.Hips);
            spine = animator.GetBoneTransform(HumanBodyBones.Spine);
            chest = animator.GetBoneTransform(HumanBodyBones.Chest);
            leftUpperLeg = animator.GetBoneTransform(HumanBodyBones.LeftUpperLeg);
            rightUpperLeg = animator.GetBoneTransform(HumanBodyBones.RightUpperLeg);
            var socket = right.Hand != null ? right.Hand.Find("WeaponSocket") : null;
            if (socket != null)
            {
                batProp = socket.Find("Bat");
                macheteProp = socket.Find("Machete");
            }
            var headCorrection = Quaternion.AngleAxis(bindHeadYawCorrection, Vector3.up) *
                Quaternion.Inverse(motor.transform.rotation);
            if (head != null)
                neutralHead = headCorrection * head.rotation;
            if (neck != null)
                neutralNeck = headCorrection * neck.rotation;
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
            rightFingers = CollectFingers(animator, true);
            leftFingers = CollectFingers(animator, false);
            rightThumb = new[] { animator.GetBoneTransform(HumanBodyBones.RightThumbProximal), animator.GetBoneTransform(HumanBodyBones.RightThumbIntermediate) };
            leftThumb = new[] { animator.GetBoneTransform(HumanBodyBones.LeftThumbProximal), animator.GetBoneTransform(HumanBodyBones.LeftThumbIntermediate) };
        }

        private static Transform[] CollectFingers(Animator a, bool rightHand) => rightHand ? new[]
        {
            a.GetBoneTransform(HumanBodyBones.RightIndexProximal), a.GetBoneTransform(HumanBodyBones.RightIndexIntermediate), a.GetBoneTransform(HumanBodyBones.RightIndexDistal),
            a.GetBoneTransform(HumanBodyBones.RightMiddleProximal), a.GetBoneTransform(HumanBodyBones.RightMiddleIntermediate), a.GetBoneTransform(HumanBodyBones.RightMiddleDistal),
            a.GetBoneTransform(HumanBodyBones.RightRingProximal), a.GetBoneTransform(HumanBodyBones.RightRingIntermediate), a.GetBoneTransform(HumanBodyBones.RightRingDistal),
            a.GetBoneTransform(HumanBodyBones.RightLittleProximal), a.GetBoneTransform(HumanBodyBones.RightLittleIntermediate), a.GetBoneTransform(HumanBodyBones.RightLittleDistal)
        } : new[]
        {
            a.GetBoneTransform(HumanBodyBones.LeftIndexProximal), a.GetBoneTransform(HumanBodyBones.LeftIndexIntermediate), a.GetBoneTransform(HumanBodyBones.LeftIndexDistal),
            a.GetBoneTransform(HumanBodyBones.LeftMiddleProximal), a.GetBoneTransform(HumanBodyBones.LeftMiddleIntermediate), a.GetBoneTransform(HumanBodyBones.LeftMiddleDistal),
            a.GetBoneTransform(HumanBodyBones.LeftRingProximal), a.GetBoneTransform(HumanBodyBones.LeftRingIntermediate), a.GetBoneTransform(HumanBodyBones.LeftRingDistal),
            a.GetBoneTransform(HumanBodyBones.LeftLittleProximal), a.GetBoneTransform(HumanBodyBones.LeftLittleIntermediate), a.GetBoneTransform(HumanBodyBones.LeftLittleDistal)
        };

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
            StabilizeHead(body, false);
        }

        private bool IsRolling()
        {
            if (animator == null) return false;
            var cur = animator.GetCurrentAnimatorStateInfo(0);
            // Roll clip pins both arms behind the hips while standing up (>48% of Roll); release early as the body rises so weapons sweep cleanly forward around the right side instead of looking handcuffed behind the back.
            if (cur.shortNameHash == DodgeState) return cur.normalizedTime < 0.46f;
            if (animator.IsInTransition(0) && animator.GetNextAnimatorStateInfo(0).shortNameHash == DodgeState) return true;
            return motor.Dodging;
        }

        private float RollStandupWeight()
        {
            if (animator == null) return motor.Dodging ? 0f : 1f;
            var cur = animator.GetCurrentAnimatorStateInfo(0);
            if (cur.shortNameHash == DodgeState)
                return Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.46f, 0.72f, cur.normalizedTime));
            if (animator.IsInTransition(0) && animator.GetNextAnimatorStateInfo(0).shortNameHash == DodgeState)
                return 0f;
            return motor.Dodging ? 0f : 1f;
        }

        private void ComputeHandAxePose(Transform primaryGrip, out Vector3 pos, out Quaternion rot, out Vector3 shaft)
        {
            var palmRot = right.Hand.rotation * rightPalmBasis;
            shaft = palmRot * Vector3.right;
            var handBlade = palmRot * Vector3.forward;
            rot = Quaternion.LookRotation(handBlade, shaft);
            var handInward = rot * Vector3.left;
            var handGrip = right.Hand.TransformPoint(rightPalmContact) + handInward * 0.017f;
            pos = handGrip - rot * primaryGrip.localPosition;
        }

        public void ApplyAxePose(Transform axe, Transform primaryGrip, Transform supportGrip, float swingPhase = -1f)
        {
            if (axe == null || primaryGrip == null) return;
            var rawShoulders = (right.Shoulder + left.Shoulder) * 0.5f;
            bool torsoNotUpright = hips != null && (rawShoulders - hips.position).y < 0.14f;
            // Stay in single-hand right-fist carry while diving/tumbling upside-down; once rising onto feet, sweep cleanly forward around the right hip.
            if (!vitals.Alive || IsRolling() || torsoNotUpright)
            {
                axeCarryBlend = 0f;
                ComputeHandAxePose(primaryGrip, out var handPos, out var handRot, out var handShaft);
                axe.SetPositionAndRotation(handPos, handRot);
                CurlAxeFingers(rightFingers, rightThumb, handShaft, true);
                return;
            }
            axeCarryBlend = swingPhase >= 0f ? 1f : Mathf.MoveTowards(axeCarryBlend, 1f, Time.deltaTime / 0.14f);
            float carryT = Mathf.SmoothStep(0f, 1f, axeCarryBlend);
            var body = motor.transform;
            if (balanceUpperBody) BalanceTorso(body);

            bool running = swingPhase < 0f && !motor.Crouching && motor.Velocity.magnitude > 4f;
            // Ready pose: compact athletic two-handed guard kept closer to the torso with a natural bend in the left elbow.
            var readyOffset = running ? new Vector3(0.09f, -0.28f, 0.23f) : new Vector3(0.10f, -0.24f, 0.24f);
            var readyShaft = running ? new Vector3(-0.52f, 0.81f, 0.27f).normalized : new Vector3(-0.48f, 0.87f, 0.14f).normalized;
            var readyBlade = new Vector3(0.22f, 0.05f, 0.97f).normalized;

            // Natural-grip two-handed cleave: HIGH-LEFT -> WIDE-LEFT WHIP -> FRONT-RIGHT CLEAVE -> WIDE LOW-RIGHT FOLLOW-THROUGH.
            // Matches ready stance (left hand high, right hand low) with full-body hip/torso weight transfer for real impact feel.
            var windupOffset = new Vector3(-0.05f, 0.18f, 0.25f);
            var windupShaft = new Vector3(-0.50f, 0.78f, -0.38f).normalized;
            var windupBlade = new Vector3(0.36f, 0.48f, 0.80f).normalized;

            var apexOffset = new Vector3(-0.14f, 0.12f, 0.28f);
            var apexShaft = new Vector3(-0.74f, 0.42f, 0.52f).normalized;
            var apexBlade = new Vector3(0.48f, -0.46f, 0.75f).normalized;

            var slashOffset = new Vector3(0.08f, -0.05f, 0.32f);
            var slashShaft = new Vector3(0.62f, -0.08f, 0.78f).normalized;
            var slashBlade = new Vector3(0.74f, -0.38f, -0.55f).normalized;

            var followOffset = new Vector3(0.18f, -0.22f, 0.24f);
            var followShaft = new Vector3(0.88f, -0.40f, 0.25f).normalized;
            var followBlade = new Vector3(0.36f, -0.40f, -0.84f).normalized;

            Vector3 localOffset = readyOffset;
            Vector3 localShaft = readyShaft;
            Vector3 localBlade = readyBlade;
            Vector3 hipsShift = Vector3.zero;
            float hipsYaw = 0f;
            float torsoYaw = 0f;
            float torsoPitch = 0f;
            float torsoRoll = 0f;
            float gripSlide = 0f;

            if (swingPhase >= 0f && swingPhase < 0.68f)
            {
                if (swingPhase < 0.13f)
                {
                    float t = swingPhase / 0.13f;
                    // Load weight back-left and coil hips + shoulders high over left shoulder
                    t = 1f - (1f - t) * (1f - t);
                    localOffset = Vector3.Lerp(readyOffset, windupOffset, t);
                    localShaft = Vector3.Slerp(readyShaft, windupShaft, t).normalized;
                    localBlade = Vector3.Slerp(readyBlade, windupBlade, t).normalized;
                    hipsShift = Vector3.Lerp(Vector3.zero, new Vector3(-0.04f, -0.02f, -0.05f), t);
                    hipsYaw = Mathf.Lerp(0f, -18f, t);
                    torsoYaw = Mathf.Lerp(0f, -46f, t);
                    torsoPitch = Mathf.Lerp(0f, -12f, t);
                    torsoRoll = Mathf.Lerp(0f, 9f, t);
                    gripSlide = t;
                }
                else if (swingPhase < 0.20f)
                {
                    float t = (swingPhase - 0.13f) / 0.07f;
                    // Hips snap forward-right first (kinetic chain whip) while axe explodes wide-left
                    t = t * t;
                    localOffset = Vector3.Lerp(windupOffset, apexOffset, t);
                    localShaft = Vector3.Slerp(windupShaft, apexShaft, t).normalized;
                    localBlade = Vector3.Slerp(windupBlade, apexBlade, t).normalized;
                    hipsShift = Vector3.Lerp(new Vector3(-0.04f, -0.02f, -0.05f), new Vector3(0.01f, -0.045f, 0.06f), t);
                    hipsYaw = Mathf.Lerp(-18f, 4f, t);
                    torsoYaw = Mathf.Lerp(-46f, -20f, t);
                    torsoPitch = Mathf.Lerp(-12f, 6f, t);
                    torsoRoll = Mathf.Lerp(9f, -2f, t);
                    gripSlide = 1f;
                }
                else if (swingPhase < 0.27f)
                {
                    float t = (swingPhase - 0.20f) / 0.07f;
                    // Full-body forward lunge driving the heavy blade across front-right
                    localOffset = Vector3.Lerp(apexOffset, slashOffset, t);
                    localShaft = Vector3.Slerp(apexShaft, slashShaft, t).normalized;
                    localBlade = Vector3.Slerp(apexBlade, slashBlade, t).normalized;
                    hipsShift = Vector3.Lerp(new Vector3(0.01f, -0.045f, 0.06f), new Vector3(0.05f, -0.055f, 0.10f), t);
                    hipsYaw = Mathf.Lerp(4f, 16f, t);
                    torsoYaw = Mathf.Lerp(-20f, 34f, t);
                    torsoPitch = Mathf.Lerp(6f, 20f, t);
                    torsoRoll = Mathf.Lerp(-2f, -11f, t);
                    gripSlide = 1f;
                }
                else if (swingPhase < 0.35f)
                {
                    float t = (swingPhase - 0.27f) / 0.08f;
                    t = 1f - (1f - t) * (1f - t);
                    // Weight carries wide low-right outside right hip (clearly readable over right shoulder)
                    localOffset = Vector3.Lerp(slashOffset, followOffset, t);
                    localShaft = Vector3.Slerp(slashShaft, followShaft, t).normalized;
                    localBlade = Vector3.Slerp(slashBlade, followBlade, t).normalized;
                    hipsShift = Vector3.Lerp(new Vector3(0.05f, -0.055f, 0.10f), new Vector3(0.06f, -0.045f, 0.07f), t);
                    hipsYaw = Mathf.Lerp(16f, 20f, t);
                    torsoYaw = Mathf.Lerp(34f, 48f, t);
                    torsoPitch = Mathf.Lerp(20f, 14f, t);
                    torsoRoll = Mathf.Lerp(-11f, -9f, t);
                    gripSlide = 1f;
                }
                else if (swingPhase < 0.43f)
                {
                    // Crisp heavy-steel inertia settle at low-right
                    float t = Mathf.Sin((swingPhase - 0.35f) / 0.08f * Mathf.PI);
                    localOffset = followOffset + new Vector3(0.02f, -0.02f, -0.02f) * t;
                    localShaft = followShaft;
                    localBlade = followBlade;
                    hipsShift = new Vector3(0.06f, -0.045f, 0.07f) + new Vector3(0.01f, -0.015f, 0.01f) * t;
                    hipsYaw = 20f + 2f * t;
                    torsoYaw = 48f + 3f * t;
                    torsoPitch = 14f + 2f * t;
                    torsoRoll = -9f - 1.5f * t;
                    gripSlide = 1f;
                }
                else
                {
                    float t = Mathf.SmoothStep(0f, 1f, (swingPhase - 0.43f) / 0.25f);
                    localOffset = Vector3.Lerp(followOffset, readyOffset, t);
                    localShaft = Vector3.Slerp(followShaft, readyShaft, t).normalized;
                    localBlade = Vector3.Slerp(followBlade, readyBlade, t).normalized;
                    hipsShift = Vector3.Lerp(new Vector3(0.06f, -0.045f, 0.07f), Vector3.zero, t);
                    hipsYaw = Mathf.Lerp(20f, 0f, t);
                    torsoYaw = Mathf.Lerp(48f, 0f, t);
                    torsoPitch = Mathf.Lerp(14f, 0f, t);
                    torsoRoll = Mathf.Lerp(-9f, 0f, t);
                    gripSlide = 1f - t;
                }
            }

            // Full-body weight shift & hip coil (scaled down while crouching to keep kneeling knee clean).
            float crouchScale = motor.Crouching ? 0.35f : 1f;
            if (hips != null && (hipsShift.sqrMagnitude > 0.00001f || Mathf.Abs(hipsYaw) > 0.01f))
            {
                hips.position += body.TransformDirection(hipsShift * crouchScale);
                float appliedHipsYaw = hipsYaw * crouchScale;
                if (Mathf.Abs(appliedHipsYaw) > 0.01f)
                {
                    hips.rotation = Quaternion.AngleAxis(appliedHipsYaw, body.up) * hips.rotation;
                    // Counter-rotate thighs partially so boots stay planted on the ground during the hip drive.
                    var legCounter = Quaternion.AngleAxis(-appliedHipsYaw * 0.65f, body.up);
                    if (leftUpperLeg != null) leftUpperLeg.rotation = legCounter * leftUpperLeg.rotation;
                    if (rightUpperLeg != null) rightUpperLeg.rotation = legCounter * rightUpperLeg.rotation;
                }
            }

            if (Mathf.Abs(torsoYaw) > 0.01f || Mathf.Abs(torsoPitch) > 0.01f || Mathf.Abs(torsoRoll) > 0.01f)
            {
                if (chest != null)
                {
                    spine.rotation = Quaternion.AngleAxis(torsoYaw * 0.45f, body.up) *
                        Quaternion.AngleAxis(torsoPitch * 0.45f, body.right) *
                        Quaternion.AngleAxis(torsoRoll * 0.45f, body.forward) * spine.rotation;
                    chest.rotation = Quaternion.AngleAxis(torsoYaw * 0.55f, body.up) *
                        Quaternion.AngleAxis(torsoPitch * 0.55f, body.right) *
                        Quaternion.AngleAxis(torsoRoll * 0.55f, body.forward) * chest.rotation;
                }
                else
                {
                    spine.rotation = Quaternion.AngleAxis(torsoYaw, body.up) *
                        Quaternion.AngleAxis(torsoPitch, body.right) *
                        Quaternion.AngleAxis(torsoRoll, body.forward) * spine.rotation;
                }
            }
            StabilizeHead(body, false);

            var shoulders = (right.Shoulder + left.Shoulder) * 0.5f;
            var shaft = body.TransformDirection(localShaft).normalized;
            var blade = Vector3.ProjectOnPlane(body.TransformDirection(localBlade), shaft);
            if (blade.sqrMagnitude < 0.001f) blade = Vector3.Cross(body.right, shaft);
            blade.Normalize();
            var rotation = Quaternion.LookRotation(blade, shaft);
            var center = shoulders + body.TransformDirection(localOffset);
            var targetAxePos = center - rotation * primaryGrip.localPosition;
            if (carryT < 0.999f)
            {
                ComputeHandAxePose(primaryGrip, out var handPos, out var handRot, out _);
                // Arc slightly outside the right hip while sweeping forward so the axe clears the torso cleanly instead of cutting through the back.
                var arcClearance = body.right * (0.14f * Mathf.Sin(carryT * Mathf.PI));
                targetAxePos = Vector3.Lerp(handPos, targetAxePos, carryT) + arcClearance;
                rotation = Quaternion.Slerp(handRot, rotation, carryT);
                shaft = rotation * Vector3.up;
            }
            axe.SetPositionAndRotation(targetAxePos, rotation);

            // Right hand grips from +right side (palm inward = -right, knuckles outward = +right, thumb up along shaft).
            var rightInward = rotation * Vector3.left;
            FitAxeHand(right, primaryGrip.position, shaft, rightInward, true,
                rightPalmBasis, rightPalmContact, body.right * 0.75f + body.forward * 0.45f - body.up * 0.65f, carryT);
            axe.position += right.Hand.TransformPoint(rightPalmContact) +
                rightInward * 0.017f - primaryGrip.position;
            CurlAxeFingers(rightFingers, rightThumb, shaft, true);

            // Left hand grips from -right side (palm inward = +right, knuckles outward = -right, thumb up along shaft).
            // During a power swing, slide left hand closer to right hand (12.5 cm); when rising from a roll, wait until axe is back in front of chest before re-gripping.
            if (hasPalmBasis && supportGrip != null)
            {
                float leftT = carryT >= 0.999f ? 1f : Mathf.InverseLerp(0.25f, 1f, carryT);
                if (leftT > 0.001f)
                {
                    var leftTarget = gripSlide > 0.001f
                        ? Vector3.Lerp(supportGrip.position, primaryGrip.position + shaft * 0.125f, gripSlide)
                        : supportGrip.position;
                    var leftInward = rotation * Vector3.right;
                    FitAxeHand(left, leftTarget, shaft, leftInward, false,
                        leftPalmBasis, leftPalmContact, -body.right * 0.75f + body.forward * 0.45f - body.up * 0.65f, leftT);
                    if (leftT > 0.5f)
                        CurlAxeFingers(leftFingers, leftThumb, shaft, false);
                }
            }
        }

        private static void CurlAxeFingers(Transform[] fingers, Transform[] thumb, Vector3 shaft, bool isRightHand)
        {
            if (fingers == null) return;
            float sign = isRightHand ? -1f : 1f;
            for (int i = 0; i < fingers.Length; i++)
            {
                var bone = fingers[i];
                if (bone == null) continue;
                int seg = i % 3;
                float angle = seg == 0 ? 54f : seg == 1 ? 66f : 44f;
                bone.rotation = Quaternion.AngleAxis(sign * angle, shaft) * bone.rotation;
            }
            if (thumb == null) return;
            for (int i = 0; i < thumb.Length; i++)
                if (thumb[i] != null)
                    thumb[i].rotation = Quaternion.AngleAxis(-sign * (i == 0 ? 22f : 32f), shaft) * thumb[i].rotation;
        }

        private static void FitAxeHand(Arm arm, Vector3 grip, Vector3 shaft, Vector3 inward, bool isRightHand,
            Quaternion basis, Vector3 contact, Vector3 elbowHint, float weight = 1f)
        {
            if (weight <= 0.001f) return;
            // Right palm basis has +right = thumb; left palm basis has -right = thumb.
            var alongFingers = isRightHand ? Vector3.Cross(shaft, inward) : Vector3.Cross(inward, shaft);
            var wrist = Quaternion.LookRotation(alongFingers, inward) * Quaternion.Inverse(basis);
            float radius = isRightHand ? 0.017f : 0.015f;
            var goalPos = grip - inward * radius - wrist * contact;
            if (weight < 0.999f)
            {
                goalPos = Vector3.Lerp(arm.Hand.position, goalPos, weight);
                wrist = Quaternion.Slerp(arm.Hand.rotation, wrist, weight);
            }
            arm.Reach(goalPos, elbowHint, wrist);
        }

        private void OnAnimatorIK(int layerIndex)
        {
            if (layerIndex != 0 || !balanceUpperBody || !motor.Crouching || !controller.Grounded ||
                motor.Dodging || !vitals.Alive || animator.GetCurrentAnimatorStateInfo(0).shortNameHash != CrouchState)
                return;

            float weight = 1 - Mathf.InverseLerp(0.02f, 0.3f, motor.Velocity.sqrMagnitude);
            if (weight <= 0) return;
            // In tactical one-knee Crouch, plant the flat forward boot while keeping the kneeling rear leg/toe natural.
            PlantFoot(AvatarIKGoal.LeftFoot, animator.leftFeetBottomHeight, weight);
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
            if (!vitals.Alive)
            {
                meleeBalance = 0;
                return;
            }
            var body = motor.transform;
            if (motor.Dodging)
            {
                meleeBalance = 0;
                // During the stand-up half of Roll, bring Bat/Machete cleanly forward around the right side so Roll does not pin the weapon behind the back.
                float rollW = RollStandupWeight();
                if (rollW > 0.001f && (weapon == WeaponId.Bat || weapon == WeaponId.Machete))
                    FitOneHandMelee(body, weapon, rollW);
                return;
            }
            if (balanceUpperBody)
                BalanceTorso(body);
            if (vitals.Healing)
                return;
            if (combat.MeleeRecovering)
            {
                StabilizeHead(body, false);
                return;
            }

            bool aim = combat.HasGun && motor.WeaponFacing;
            bool fittedRifle = fitRifleToBothHands && rifleStock != null;
            if (fittedRifle && weapon == WeaponId.Rifle)
                FitRifle(body, aim);
            else if (combat.Reloading)
            {
                if (weapon == WeaponId.Pistol && pistolMuzzle != null)
                    FitPistolReload(body);
                StabilizeHead(body, false);
                return;
            }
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
            else if (weapon == WeaponId.Pistol && pistolMuzzle != null)
            {
                // Keep pistol straight and naturally seated in the right hand while sprinting.
                var carryDir = (body.forward - body.up * 0.32f + body.right * 0.08f).normalized;
                var turn = Quaternion.LookRotation(carryDir, body.up) * Quaternion.Inverse(pistolMuzzle.rotation);
                var target = right.Shoulder + body.TransformDirection(new Vector3(0.06f, -0.20f, 0.30f));
                right.Reach(target, body.right * 0.7f - body.up, turn * right.Hand.rotation);
            }
            else if (weapon == WeaponId.Bat || weapon == WeaponId.Machete)
            {
                FitOneHandMelee(body, weapon);
            }

            if (weapon == WeaponId.Rifle && !fittedRifle)
                left.Reach(rifleForegrip.position, -body.right * 0.65f - Vector3.up, left.Hand.rotation);

            StabilizeHead(body, aim);
        }

        private void FitOneHandMelee(Transform body, WeaponId weapon, float weight = 1f)
        {
            var prop = weapon == WeaponId.Bat ? batProp : macheteProp;
            if (prop == null || weight <= 0.001f) return;
            bool running = !motor.Crouching && motor.Velocity.sqrMagnitude > 16f;
            Vector3 handOffset;
            Vector3 tipDir;
            Vector3 propUp;
            if (weapon == WeaponId.Bat)
            {
                // Natural right-side ready carry: elbow lightly bent, bat angled up-forward-outward completely clear of torso & waist.
                handOffset = running ? new Vector3(0.14f, -0.30f, 0.20f) : new Vector3(0.11f, -0.26f, 0.24f);
                tipDir = body.TransformDirection(running
                    ? new Vector3(0.32f, 0.68f, 0.66f)
                    : new Vector3(0.22f, 0.86f, 0.46f)).normalized;
                propUp = (body.right * 0.8f - body.up * 0.4f).normalized;
            }
            else
            {
                // Machete ready carry at right side: blade aimed forward-outward clear of hip and thigh.
                handOffset = running ? new Vector3(0.14f, -0.32f, 0.18f) : new Vector3(0.11f, -0.30f, 0.22f);
                tipDir = body.TransformDirection(running
                    ? new Vector3(0.34f, -0.24f, 0.91f)
                    : new Vector3(0.22f, -0.14f, 0.96f)).normalized;
                if (macheteGuardLift > 0f && !motor.Dodging)
                    tipDir = Vector3.RotateTowards(tipDir, body.up, macheteGuardLift * Mathf.Deg2Rad, 0f);
                propUp = (body.right * 0.35f - body.up * 0.94f).normalized;
            }
            var turn = Quaternion.LookRotation(tipDir, propUp) * Quaternion.Inverse(prop.rotation);
            var goalPos = right.Shoulder + body.TransformDirection(handOffset);
            var goalRot = turn * right.Hand.rotation;
            if (weight < 0.999f)
            {
                goalPos = Vector3.Lerp(right.Hand.position, goalPos, weight) + body.right * (0.12f * Mathf.Sin(weight * Mathf.PI));
                goalRot = Quaternion.Slerp(right.Hand.rotation, goalRot, weight);
            }
            right.Reach(goalPos, body.right * 0.85f - body.up * 0.7f, goalRot);
        }

        private static float NormalizeAngle(float deg)
        {
            deg %= 360f;
            if (deg > 180f) deg -= 360f;
            else if (deg < -180f) deg += 360f;
            return deg;
        }

        private void StabilizeHead(Transform body, bool aim)
        {
            if (head == null) return;
            if (neck != null)
            {
                // Preserve locomotion's natural forward lean pitch while damping side-to-side yaw/roll sway.
                var neckDelta = (Quaternion.Inverse(body.rotation) * neck.rotation * Quaternion.Inverse(neutralNeck)).eulerAngles;
                float neckPitch = Mathf.Clamp(NormalizeAngle(neckDelta.x), -10f, 22f);
                float neckYaw = NormalizeAngle(neckDelta.y) * 0.10f;
                float neckRoll = NormalizeAngle(neckDelta.z) * 0.08f;
                var steadyNeck = body.rotation * Quaternion.Euler(neckPitch, neckYaw, neckRoll) * neutralNeck;
                neck.rotation = Quaternion.Slerp(neck.rotation, steadyNeck, motor.Crouching ? 0.90f : 0.90f);
            }
            float pitch = aim ? Mathf.Clamp(motor.ViewPitch, -25f, 25f) * 0.45f : 0f;
            var look = body.rotation * Quaternion.Euler(pitch, 0f, 0f) * neutralHead;
            float weight = motor.Crouching ? 0.94f : aim ? 0.90f : 0.96f;
            head.rotation = Quaternion.Slerp(head.rotation, look, weight);
        }

        private void BalanceTorso(Transform body)
        {
            // Never fight Idle/Walk/Run posture; only balance Crouch pitch and active one-handed melee swings.
            bool swingingOneHandMelee = combat.MeleeRecovering && combat.Equipped.Id != WeaponId.Axe;
            meleeBalance = Mathf.MoveTowards(meleeBalance, swingingOneHandMelee ? 1 : 0, 14f * Time.deltaTime);
            if (!motor.Crouching && meleeBalance <= 0) return;

            var shoulders = (right.Shoulder + left.Shoulder) * 0.5f;
            var torso = body.InverseTransformDirection(shoulders - hips.position);
            if (torso.y <= 0.05f) return;
            float pitch = Mathf.Atan2(torso.z, torso.y) * Mathf.Rad2Deg;
            float roll = Mathf.Atan2(torso.x, torso.y) * Mathf.Rad2Deg;
            // In Crouch, keep a light natural tactical forward lean (~16 deg) instead of deep hunching so the abdomen stays smooth without looking stiff.
            float clampedPitch = motor.Crouching ? Mathf.Clamp(pitch, 8f, 16f) :
                Mathf.Clamp(pitch, -14f, Mathf.Lerp(45f, 18f, meleeBalance));
            float rollLimit = motor.Crouching ? 6f : Mathf.Lerp(30f, 8f, meleeBalance);
            float clampedRoll = Mathf.Clamp(roll, -rollLimit, rollLimit);
            if (Mathf.Abs(clampedPitch - pitch) < 0.25f && Mathf.Abs(clampedRoll - roll) < 0.25f) return;

            torso.x = torso.y * Mathf.Tan(clampedRoll * Mathf.Deg2Rad);
            torso.z = torso.y * Mathf.Tan(clampedPitch * Mathf.Deg2Rad);
            var desired = hips.position + body.TransformDirection(torso);
            var correction = Quaternion.FromToRotation(shoulders - spine.position, desired - spine.position);
            if (chest != null)
            {
                spine.rotation = Quaternion.Slerp(Quaternion.identity, correction, 0.45f) * spine.rotation;
                shoulders = (right.Shoulder + left.Shoulder) * 0.5f;
                var rem = Quaternion.FromToRotation(shoulders - chest.position, desired - chest.position);
                chest.rotation = Quaternion.Slerp(Quaternion.identity, rem, 0.85f) * chest.rotation;
            }
            else
            {
                spine.rotation = correction * spine.rotation;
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

        private void FitPistolReload(Transform body)
        {
            float phase = 1f - Mathf.Clamp01(combat.ReloadRemaining / PlayerCombat.ReloadDuration(WeaponId.Pistol));
            float tilt = Mathf.SmoothStep(0f, 1f, phase / 0.18f) * Mathf.SmoothStep(1f, 0f, (phase - 0.84f) / 0.16f);
            // Hold pistol steady in front of right chest, tilted slightly inward and upward (no wild wrist twist).
            var holdDir = body.TransformDirection(new Vector3(-0.24f * tilt, 0.34f * tilt, 0.92f)).normalized;
            var holdUp = (body.up + body.right * (0.28f * tilt)).normalized;
            var turn = Quaternion.LookRotation(holdDir, holdUp) * Quaternion.Inverse(pistolMuzzle.rotation);
            var handGoal = right.Shoulder + body.TransformDirection(new Vector3(-0.04f * tilt, -0.10f + 0.04f * tilt, 0.34f - 0.04f * tilt));
            right.Reach(handGoal, body.right * 0.7f - body.up, turn * right.Hand.rotation);

            if (!hasPalmBasis || pistolSupportGrip == null) return;
            var magWell = pistolSupportGrip.position - body.up * 0.04f;
            var pouch = body.TransformPoint(new Vector3(-0.20f, motor.Crouching ? 0.68f : 0.96f, 0.14f));
            float reachPouch = Mathf.SmoothStep(0f, 1f, (phase - 0.12f) / 0.22f) *
                Mathf.SmoothStep(1f, 0f, (phase - 0.56f) / 0.22f);
            float insertBump = Mathf.Sin(Mathf.Clamp01((phase - 0.68f) / 0.14f) * Mathf.PI) * 0.025f;
            var support = LeftGripRotation(pistolSupportGrip);
            var gripGoal = Vector3.Lerp(magWell + body.up * insertBump, pouch, reachPouch);
            left.Reach(gripGoal - support * leftPalmContact, -body.right * 0.65f - body.up,
                Quaternion.Slerp(support, left.Hand.rotation, reachPouch * 0.5f));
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
