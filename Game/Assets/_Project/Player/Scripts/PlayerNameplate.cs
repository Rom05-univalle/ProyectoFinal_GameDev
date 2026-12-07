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
        private Missions.MissionDirector mission;
        private RectTransform canvasRect;
        private static readonly Color DownedColor = new Color(0.95f, 0.36f, 0.40f, 0.96f);

        private void Awake()
        {
            if (motor == null) motor = GetComponentInParent<PlayerMotor>();
            if (vitals == null) vitals = GetComponentInParent<PlayerVitals>();
            cinematics = FindAnyObjectByType<CinematicPresenter>();
            mission = FindAnyObjectByType<Missions.MissionDirector>();
            if (worldCanvas != null) canvasRect = worldCanvas.GetComponent<RectTransform>();
            if (accentBar != null) accentBar.gameObject.SetActive(false);
            if (healthFill != null && healthFill.parent != null) healthFill.parent.gameObject.SetActive(false);
        }

        private void LateUpdate()
        {
            if (worldCanvas == null || motor == null || motor.Object == null || !motor.Object.IsValid)
            {
                if (worldCanvas != null) worldCanvas.enabled = false;
                return;
            }
            var cam = Camera.main;
            if (mission == null) mission = FindAnyObjectByType<Missions.MissionDirector>();
            bool missionSuccess = mission != null && mission.Object != null && mission.Object.IsValid &&
                mission.Stage == Missions.MissionStage.Success;
            bool cinematic = (cinematics != null && cinematics.Playing) || CinematicPresenter.ActiveIntro || missionSuccess;
            bool dead = vitals != null && vitals.Dead;
            bool visible = cam != null && !cinematic && !dead && (showOnLocalPlayer || !motor.HasInputAuthority);
            worldCanvas.enabled = visible;
            if (!visible) return;

            bool alive = vitals == null || vitals.Alive;
            float height = !alive ? 0.78f : motor.Crouching ? 1.48f : 2.04f;
            var root = worldCanvas.transform;
            root.position = motor.transform.position + Vector3.up * height;
            root.rotation = Quaternion.LookRotation(root.position - cam.transform.position, Vector3.up);

            float dist = Vector3.Distance(cam.transform.position, root.position);
            float scale = Mathf.Clamp(dist * 0.00095f, 0.0030f, 0.0074f);
            root.localScale = Vector3.one * scale;

            if (canvasRect != null)
                canvasRect.sizeDelta = alive ? new Vector2(152f, 26f) : new Vector2(152f, 44f);

            string rawName = motor.DisplayName.ToString();
            if (string.IsNullOrWhiteSpace(rawName))
                rawName = ClassProfile.Label(motor.Operator);
            if (nameLabel != null)
            {
                nameLabel.text = rawName;
                var nr = nameLabel.rectTransform;
                nr.anchorMin = alive ? new Vector2(0f, 0f) : new Vector2(0f, 0.44f);
                nr.anchorMax = new Vector2(1f, 1f);
                nr.offsetMin = new Vector2(6f, 0f);
                nr.offsetMax = new Vector2(-6f, 0f);
            }
            if (statusLabel != null)
            {
                statusLabel.gameObject.SetActive(!alive);
                if (!alive)
                {
                    int secs = Mathf.CeilToInt(vitals.BleedoutRemaining);
                    statusLabel.text = secs > 0 ? $"CAÍDO · {secs} s" : "CAÍDO";
                    statusLabel.color = DownedColor;
                }
            }
        }
    }
}
