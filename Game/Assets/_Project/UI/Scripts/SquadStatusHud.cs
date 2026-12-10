using Fusion;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Player;
using LineaDeRuptura.Progression;
using UnityEngine;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class SquadStatusHud : MonoBehaviour
    {
        [System.Serializable]
        private sealed class Slot
        {
            public GameObject row;
            public Text identity;
            public Text status;
            public Image fill;
            public RectTransform marker;
            public Text markerLabel;
        }

        [SerializeField] private GameObject panel;
        [SerializeField] private Slot[] slots;

        private RectTransform area;
        private Canvas canvas;
        private static readonly Color Neutral = new Color32(219, 226, 230, 255);
        private static readonly Color Crimson = new Color32(255, 103, 117, 255);

        private void Awake()
        {
            area = (RectTransform)transform;
            canvas = GetComponentInParent<Canvas>().rootCanvas;
        }

        public void Show(PlayerMotor local, NetworkRunner runner)
        {
            int used = 0;
            if (local != null && runner != null && runner.IsRunning && runner.GameMode != GameMode.Single)
            {
                var camera = Camera.main;
                var markerBounds = area.rect;
                markerBounds.xMin += 378f;
                markerBounds.xMax -= 148f;
                markerBounds.yMin += 160f;
                markerBounds.yMax -= 145f;

                foreach (var id in runner.ActivePlayers)
                {
                    if (used >= slots.Length) break;
                    if (id == runner.LocalPlayer || !runner.TryGetPlayerObject(id, out var obj) ||
                        obj == null || !obj.IsValid) continue;
                    var member = obj.GetComponent<PlayerMotor>();
                    var vitals = obj.GetComponent<PlayerVitals>();
                    if (member == null || vitals == null) continue;
                    Render(slots[used], member, vitals, local.transform.position, camera, markerBounds, used);
                    used++;
                }
            }
            panel.SetActive(used > 0);
            for (int i = used; i < slots.Length; i++)
            {
                slots[i].row.SetActive(false);
                slots[i].marker.gameObject.SetActive(false);
            }
        }

        private void Render(Slot slot, PlayerMotor member, PlayerVitals vitals, Vector3 origin, Camera camera,
            Rect markerBounds, int index)
        {
            bool down = vitals.Downed;
            int bleed = Mathf.CeilToInt(vitals.BleedoutRemaining);
            string name = member.DisplayName.ToString();
            if (string.IsNullOrWhiteSpace(name)) name = "Operador";
            slot.row.SetActive(true);
            slot.identity.text = $"{name} · {ClassProfile.Label(member.Operator)}";
            slot.status.text = down ? $"CAÍDO · {bleed} s" : vitals.Dead ? "ELIMINADO" : $"{Mathf.CeilToInt(vitals.Health)} %";
            var pulse = .78f + .22f * Mathf.Sin(Time.unscaledTime * 7f);
            slot.status.color = down ? Color.Lerp(Neutral, Crimson, pulse) : Neutral;
            slot.fill.color = down ? Crimson : Neutral;
            slot.fill.fillAmount = down ? Mathf.Clamp01(vitals.BleedoutRemaining / 60f) : Mathf.Clamp01(vitals.Health / 100f);
            slot.marker.gameObject.SetActive(down && camera != null);
            if (!down || camera == null) return;
            var world = member.transform.position + Vector3.up * 0.8f;
            var viewport = camera.WorldToViewportPoint(world);
            var offset = new Vector2(viewport.x - .5f, viewport.y - .5f);
            if (viewport.z <= 0f)
                offset = offset.sqrMagnitude > .0001f ? -offset.normalized : Vector2.down;
            var edge = Mathf.Max(Mathf.Abs(offset.x) / .49f, Mathf.Abs(offset.y) / .49f);
            if (edge > 1f) offset /= edge;
            var screen = camera.ViewportToScreenPoint(new Vector3(.5f + offset.x, .5f + offset.y));
            var uiCamera = canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera;
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(area, screen, uiCamera, out var point)) return;

            point.x = Mathf.Clamp(point.x, markerBounds.xMin, markerBounds.xMax);
            point.y = Mathf.Clamp(point.y, markerBounds.yMin, markerBounds.yMax);
            if (point.x > area.rect.xMax - 500f)
                markerBounds.yMin = Mathf.Max(markerBounds.yMin, area.rect.yMin + 337f);
            point.y = Mathf.Max(point.y, markerBounds.yMin);
            // Nearby casualties often project to the same point. Keep their marker labels separate.
            if (!ClearOfMarkers(point, index))
            {
                Vector2 candidate = point;
                for (int step = 1; step <= slots.Length; step++)
                {
                    candidate.y = point.y - 35f * step;
                    if (candidate.y >= markerBounds.yMin && ClearOfMarkers(candidate, index)) break;
                    candidate.y = point.y + 35f * step;
                    if (candidate.y <= markerBounds.yMax && ClearOfMarkers(candidate, index)) break;
                }
                point = candidate;
            }
            slot.marker.anchoredPosition = point;
            slot.markerLabel.text = $"REANIMAR · {name} · {Mathf.CeilToInt(Vector3.Distance(origin, member.transform.position))} m · {bleed} s";
            slot.markerLabel.color = Color.Lerp(Neutral, Crimson, pulse);
        }

        private bool ClearOfMarkers(Vector2 point, int count)
        {
            for (int i = 0; i < count; i++)
            {
                var other = slots[i].marker;
                if (other.gameObject.activeSelf && Mathf.Abs(other.anchoredPosition.x - point.x) < 246f &&
                    Mathf.Abs(other.anchoredPosition.y - point.y) < 34f) return false;
            }
            return true;
        }
    }
}
