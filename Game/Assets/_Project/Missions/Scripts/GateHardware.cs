using UnityEngine;

namespace LineaDeRuptura.Missions
{
    public enum GateOpenMode
    {
        VerticalLift,
        SlideWorldPosX,
        SlideWorldNegX,
        SlideWorldPosZ,
        SlideWorldNegZ
    }

    public sealed class GateHardware : MonoBehaviour
    {
        [SerializeField] private Transform leftBolt;
        [SerializeField] private Transform rightBolt;
        [SerializeField] private Renderer indicator;
        [SerializeField] private Renderer[] extraIndicators;
        [SerializeField] private Light[] statusLights;
        [SerializeField] private Material lockedIndicator;
        [SerializeField] private Material waitingIndicator;
        [SerializeField] private Material openIndicator;
        [SerializeField] private GateOpenMode openMode = GateOpenMode.VerticalLift;
        [SerializeField] private float openDistance = 4.6f;
        [SerializeField] private float openSpeed = 2.0f;
        private Vector3 leftRest;
        private Vector3 rightRest;
        private Material appliedIndicator;

        private static readonly Color LockedLightColor = new Color(0.95f, 0.22f, 0.16f, 1f);
        private static readonly Color WaitingLightColor = new Color(1.00f, 0.66f, 0.16f, 1f);
        private static readonly Color OpenLightColor = new Color(0.18f, 0.92f, 0.56f, 1f);

        private void Awake()
        {
            if (leftBolt != null) leftRest = leftBolt.localPosition;
            if (rightBolt != null) rightRest = rightBolt.localPosition;
        }

        public Vector3 OpenOffset
        {
            get
            {
                float d = openDistance > 0.1f ? openDistance : 4.6f;
                return openMode switch
                {
                    GateOpenMode.SlideWorldPosX => Vector3.right * d,
                    GateOpenMode.SlideWorldNegX => Vector3.left * d,
                    GateOpenMode.SlideWorldPosZ => Vector3.forward * d,
                    GateOpenMode.SlideWorldNegZ => Vector3.back * d,
                    _ => Vector3.up * d
                };
            }
        }

        public float MoveLeaf(Transform leaf, Vector3 closedPosition, bool open, float deltaTime)
        {
            if (leaf == null) return 0f;
            float speed = openSpeed > 0.1f ? openSpeed : 2.0f;
            Vector3 target = closedPosition + (open ? OpenOffset : Vector3.zero);
            leaf.position = Vector3.MoveTowards(leaf.position, target, deltaTime * speed);
            return Vector3.Distance(leaf.position, closedPosition);
        }

        public void Present(float travel, bool waiting, float remaining)
        {
            // The interlock withdraws before the existing leaf begins its movement.
            float release = waiting ? Mathf.InverseLerp(0.8f, 0, remaining) :
                Mathf.InverseLerp(0, 0.18f, travel);
            release = Mathf.SmoothStep(0, 1, release);
            if (leftBolt != null) leftBolt.localPosition = leftRest - Vector3.right * (0.37f * release);
            if (rightBolt != null) rightBolt.localPosition = rightRest + Vector3.right * (0.37f * release);

            float openThreshold = Mathf.Min(2.8f, (openDistance > 0.1f ? openDistance : 4.6f) * 0.65f);
            bool isOpen = travel >= openThreshold;
            bool isWaiting = !isOpen && (waiting || travel > 0.02f);
            var state = isOpen ? openIndicator : isWaiting ? waitingIndicator : lockedIndicator;
            if (appliedIndicator == state) return;

            if (indicator != null && state != null) indicator.sharedMaterial = state;
            if (extraIndicators != null && state != null)
            {
                for (int i = 0; i < extraIndicators.Length; i++)
                    if (extraIndicators[i] != null) extraIndicators[i].sharedMaterial = state;
            }
            if (statusLights != null)
            {
                var col = isOpen ? OpenLightColor : isWaiting ? WaitingLightColor : LockedLightColor;
                for (int i = 0; i < statusLights.Length; i++)
                    if (statusLights[i] != null) statusLights[i].color = col;
            }
            appliedIndicator = state;
        }
    }
}
