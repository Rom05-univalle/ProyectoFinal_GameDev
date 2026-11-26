using LineaDeRuptura.Combat;
using LineaDeRuptura.Progression;
using LineaDeRuptura.UI;
using UnityEngine;
using UnityEngine.UI;

namespace LineaDeRuptura.Player
{
    public sealed class PlayerNameplate : MonoBehaviour
    {
        [SerializeField] private PlayerMotor motor;
        [SerializeField] private PlayerVitals vitals;
        [SerializeField] private Canvas worldCanvas;
        [SerializeField] private Text nameLabel;
        [SerializeField] private Text statusLabel;
        [SerializeField] private Image accentBar;
        [SerializeField] private RectTransform healthFill;
        [SerializeField] private Image healthFillImage;
        [SerializeField] private bool showOnLocalPlayer;
        private CinematicPresenter cinematics;
        private static readonly Color AccentNormal = new Color(0.84f, 0.24f, 0.30f, 1f);
        private static readonly Color AccentDowned = new Color(0.95f, 0.22f, 0.22f, 1f);
        private static readonly Color HealthNormal = new Color(0.92f, 0.94f, 0.96f, 0.95f);
        private static readonly Color HealthLow = new Color(0.94f, 0.28f, 0.32f, 1f);

        private void Awake()
        {
            if (motor == null) motor = GetComponentInParent<PlayerMotor>();
            if (vitals == null) vitals = GetComponentInParent<PlayerVitals>();
            cinematics = FindAnyObjectByType<CinematicPresenter>();
        }

        private void LateUpdate()
        {
            if (worldCanvas == null || motor == null || motor.Object == null || !motor.Object.IsValid)
            {
                if (worldCanvas != null) worldCanvas.enabled = false;
                return;
            }
            var cam = Camera.main;
            bool cinematic = cinematics != null && cinematics.Playing;
            bool visible = cam != null && !cinematic && (showOnLocalPlayer || !motor.HasInputAuthority);
            worldCanvas.enabled = visible;
            if (!visible) return;

            bool alive = vitals == null || vitals.Alive;
            float height = !alive ? 1.15f : motor.Crouching ? 1.56f : 2.12f;
            var root = worldCanvas.transform;
            root.position = motor.transform.position + Vector3.up * height;
            root.rotation = Quaternion.LookRotation(root.position - cam.transform.position, Vector3.up);

            float dist = Vector3.Distance(cam.transform.position, root.position);
            float scale = Mathf.Clamp(dist * 0.00145f, 0.0048f, 0.0135f);
            root.localScale = Vector3.one * scale;

            string rawName = motor.DisplayName.ToString();
            if (string.IsNullOrWhiteSpace(rawName))
                rawName = ClassProfile.Label(motor.Operator);
            if (nameLabel != null)
                nameLabel.text = rawName;
            if (statusLabel != null)
            {
                statusLabel.text = !alive
                    ? "CAÍDO · NECESITA REANIMACIÓN"
                    : ClassProfile.Label(motor.Operator).ToUpperInvariant();
                statusLabel.color = !alive ? AccentDowned : new Color(0.76f, 0.78f, 0.82f, 0.92f);
            }
            if (accentBar != null)
                accentBar.color = !alive ? AccentDowned : AccentNormal;
            if (healthFill != null && vitals != null)
            {
                float ratio = Mathf.Clamp01(vitals.Health / 100f);
                healthFill.localScale = new Vector3(ratio, 1f, 1f);
                if (healthFillImage != null)
                    healthFillImage.color = ratio <= 0.35f ? HealthLow : HealthNormal;
            }
        }
    }
}
