using UnityEngine;

namespace LineaDeRuptura.Missions
{
    public sealed class GateHardware : MonoBehaviour
    {
        [SerializeField] private Transform leftBolt;
        [SerializeField] private Transform rightBolt;
        [SerializeField] private Renderer indicator;
        [SerializeField] private Material lockedIndicator;
        [SerializeField] private Material waitingIndicator;
        [SerializeField] private Material openIndicator;
        private Vector3 leftRest;
        private Vector3 rightRest;
        private Material appliedIndicator;

        private void Awake()
        {
            if (leftBolt != null) leftRest = leftBolt.localPosition;
            if (rightBolt != null) rightRest = rightBolt.localPosition;
        }

        public void Present(float travel, bool waiting, float remaining)
        {
            // The interlock withdraws before the existing leaf begins its lift.
            float release = waiting ? Mathf.InverseLerp(0.8f, 0, remaining) :
                Mathf.InverseLerp(0, 0.18f, travel);
            release = Mathf.SmoothStep(0, 1, release);
            if (leftBolt != null) leftBolt.localPosition = leftRest - Vector3.right * (0.37f * release);
            if (rightBolt != null) rightBolt.localPosition = rightRest + Vector3.right * (0.37f * release);

            if (indicator == null) return;
            var state = travel >= 2.8f ? openIndicator :
                waiting || travel > 0.02f ? waitingIndicator : lockedIndicator;
            if (appliedIndicator == state) return;
            indicator.sharedMaterial = state;
            appliedIndicator = state;
        }
    }
}
