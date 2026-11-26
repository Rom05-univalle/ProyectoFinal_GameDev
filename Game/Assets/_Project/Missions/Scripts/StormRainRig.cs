using LineaDeRuptura.Networking;
using UnityEngine;

namespace LineaDeRuptura.Missions
{
    // Follows the active camera horizontally, kills raindrops hitting roof colliders,
    // and mutes emission whenever the camera or local player is beneath a roof.
    public sealed class StormRainRig : MonoBehaviour
    {
        [SerializeField] private ParticleSystem rainSystem;
        [SerializeField] private float heightOffset = 8.0f;
        [SerializeField] private float forwardOffset = 4.0f;
        [SerializeField] private float outdoorRate = 240f;
        [SerializeField] private float roofCheckDistance = 24f;
        [SerializeField] private float fadeSpeed = 18f;
        [SerializeField] private LayerMask roofMask = 1;

        private GameSession session;
        private float currentRate;
        private bool initialized;

        private void Awake()
        {
            if (rainSystem == null) rainSystem = GetComponent<ParticleSystem>();
            session = FindAnyObjectByType<GameSession>();
            ConfigureRoofCollision();
            currentRate = outdoorRate;
        }

        private void ConfigureRoofCollision()
        {
            if (rainSystem == null) return;
            var col = rainSystem.collision;
            col.enabled = true;
            col.type = ParticleSystemCollisionType.World;
            col.mode = ParticleSystemCollisionMode.Collision3D;
            col.collidesWith = roofMask;
            col.bounce = 0f;
            col.dampen = 1f;
            col.lifetimeLoss = 1f;
            col.radiusScale = 0.25f;
            col.quality = ParticleSystemCollisionQuality.High;
        }

        private bool IsUnderRoof(Vector3 point)
        {
            return Physics.Raycast(point, Vector3.up, roofCheckDistance, roofMask, QueryTriggerInteraction.Ignore) ||
                   Physics.SphereCast(point, 0.35f, Vector3.up, out _, roofCheckDistance, roofMask, QueryTriggerInteraction.Ignore);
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

            bool covered = IsUnderRoof(camPos + Vector3.up * 0.25f);
            if (!covered && session != null && session.LocalPlayer != null)
            {
                var pPos = session.LocalPlayer.transform.position + Vector3.up * 0.9f;
                covered = IsUnderRoof(pPos);
            }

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
