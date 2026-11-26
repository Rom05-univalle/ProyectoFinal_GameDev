using LineaDeRuptura.Networking;
using Unity.Cinemachine;
using UnityEngine;

namespace LineaDeRuptura.Player
{
    public sealed class ShoulderCamera : MonoBehaviour
    {
        [SerializeField] private GameSession session;
        [SerializeField] private LocalInputReader input;
        [SerializeField] private Transform trackingTarget;
        [SerializeField] private CinemachineCamera virtualCamera;
        [SerializeField] private CinemachineThirdPersonFollow follow;

        private void LateUpdate()
        {
            var player = session.LocalPlayer;
            virtualCamera.enabled = player != null;
            if (player == null) return;
            var vitals = player.GetComponent<Combat.PlayerVitals>();
            bool downed = vitals != null && !vitals.Alive;
            float height = downed ? 0.68f : player.Crouching ? 0.85f : 1.55f;
            trackingTarget.position = player.transform.position + Vector3.up * height;
            trackingTarget.rotation = Quaternion.Euler(input.Pitch, input.Yaw, 0);
            float blend = 1f - Mathf.Exp(-12f * Time.deltaTime);
            bool aiming = !downed && input.Aiming;
            follow.CameraDistance = Mathf.Lerp(follow.CameraDistance, aiming ? 1.5f : 3.2f, blend);
            virtualCamera.Lens.FieldOfView = Mathf.Lerp(virtualCamera.Lens.FieldOfView, aiming ? (player.HasLevel(OperatorClass.Technician, 2) && player.GetComponent<Combat.PlayerCombat>().HasGun ? 43f : 48f) : 65f, blend);
        }
    }
}
