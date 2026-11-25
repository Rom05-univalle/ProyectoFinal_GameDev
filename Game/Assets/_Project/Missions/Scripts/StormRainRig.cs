using UnityEngine;

namespace LineaDeRuptura.Missions
{
    // Follows the active camera horizontally and mutes rain emission beneath roofs.
    public sealed class StormRainRig : MonoBehaviour
    {
        [SerializeField] private ParticleSystem rainSystem;
        [SerializeField] private float heightOffset = 9.0f;
        [SerializeField] private float forwardOffset = 4.5f;
        [SerializeField] private float outdoorRate = 240f;
        [SerializeField] private float roofCheckDistance = 18f;
        [SerializeField] private float fadeSpeed = 8f;
        [SerializeField] private LayerMask roofMask = 1;

        private float currentRate;
        private bool initialized;

        private void Awake()
        {
            if (rainSystem == null) rainSystem = GetComponent<ParticleSystem>();
            currentRate = outdoorRate;
        }

        private void LateUpdate()
        {
            if (rainSystem == null) return;
            var cam = Camera.main;
            if (cam == null) return;

            var camPos = cam.transform.position;
            var flatForward = cam.transform.forward;
            flatForward.y = 0f;
            if (flatForward.sqrMagnitude > 0.001f) flatForward.Normalize();
            else flatForward = Vector3.forward;

            transform.position = new Vector3(
                camPos.x + flatForward.x * forwardOffset,
                camPos.y + heightOffset,
                camPos.z + flatForward.z * forwardOffset);

            bool covered = Physics.Raycast(
                camPos + Vector3.up * 0.55f,
                Vector3.up,
                roofCheckDistance,
                roofMask,
                QueryTriggerInteraction.Ignore);

            float targetRate = covered ? 0f : outdoorRate;
            if (!initialized)
            {
                initialized = true;
                currentRate = targetRate;
                ApplyRate(currentRate);
                if (!covered)
                {
                    rainSystem.Simulate(1.0f, true, true);
                    rainSystem.Play();
                }
                return;
            }

            currentRate = Mathf.MoveTowards(currentRate, targetRate, outdoorRate * fadeSpeed * Time.unscaledDeltaTime);
            ApplyRate(currentRate);
        }

        private void ApplyRate(float rate)
        {
            var emission = rainSystem.emission;
            emission.rateOverTimeMultiplier = rate;
        }
    }
}
