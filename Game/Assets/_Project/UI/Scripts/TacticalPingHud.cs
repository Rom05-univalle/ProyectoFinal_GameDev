using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Missions;
using UnityEngine;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class TacticalPingHud : MonoBehaviour
    {
        [System.Serializable]
        public sealed class PingSlot
        {
            public RectTransform root;
            public Image diamond;
            public Image ring;
            public Text label;
        }

        [SerializeField] private PingSlot[] slots;
        private readonly Dictionary<NetworkId, int> seenSerials = new();

        public static TacticalPingHud Create(Transform hudParent)
        {
            var prefab = Resources.Load<GameObject>("TacticalPingOverlay");
            if (prefab == null || hudParent == null) return null;
            return Instantiate(prefab, hudParent).GetComponent<TacticalPingHud>();
        }

        public void RenderPings(NetworkRunner runner, Transform localPlayer)
        {
            if (slots == null || slots.Length == 0) return;
            var cam = Camera.main;
            if (runner == null || !runner.IsRunning || cam == null || localPlayer == null)
            {
                HideAll();
                return;
            }

            var canvasRect = (RectTransform)transform;
            var canvas = canvasRect.GetComponentInParent<Canvas>()?.rootCanvas;
            var uiCamera = canvas != null && canvas.renderMode != RenderMode.ScreenSpaceOverlay ? canvas.worldCamera : null;

            int used = 0;
            foreach (var player in runner.ActivePlayers)
            {
                if (used >= slots.Length) break;
                if (!runner.TryGetPlayerObject(player, out var obj) || obj == null || !obj.IsValid) continue;
                var combat = obj.GetComponent<PlayerCombat>();
                if (combat == null || !combat.PingActive) continue;

                Vector3 worldPos = combat.PingPosition;
                bool isEnemy = combat.PingKind == PingKind.Enemy;
                if (isEnemy)
                {
                    if (!runner.TryFindObject(combat.PingTargetId, out var targetObj) || targetObj == null || !targetObj.IsValid)
                        continue;
                    var enemy = targetObj.GetComponent<EnemyAgent>();
                    if (enemy == null || !enemy.Alive) continue;
                    worldPos = enemy.transform.position + Vector3.up * 2.15f;
                }
                else
                {
                    worldPos += Vector3.up * 0.45f;
                }

                // Trigger ping sound once per player ping serial across all clients
                var ownerId = obj.Id;
                if (!seenSerials.TryGetValue(ownerId, out int last) || last != combat.PingSerial)
                {
                    seenSerials[ownerId] = combat.PingSerial;
                    Audio.GameAudio.PlayUi(isEnemy ? Audio.AudioCue.PingEnemy : Audio.AudioCue.PingLocation);
                }

                var slot = slots[used++];
                if (slot.root == null) continue;
                slot.root.gameObject.SetActive(true);

                var viewport = cam.WorldToViewportPoint(worldPos);
                var offset = new Vector2(viewport.x - 0.5f, viewport.y - 0.5f);
                if (viewport.z <= 0f)
                {
                    offset = -offset;
                    if (offset.sqrMagnitude < 0.0001f) offset = Vector2.down;
                    offset = offset.normalized * 0.5f;
                }
                float edge = Mathf.Max(Mathf.Abs(offset.x) / 0.45f, Mathf.Abs(offset.y) / 0.40f);
                if (edge > 1f) offset /= edge;

                var screen = cam.ViewportToScreenPoint(new Vector3(0.5f + offset.x, 0.5f + offset.y));
                if (RectTransformUtility.ScreenPointToLocalPointInRectangle(canvasRect, screen, uiCamera, out var local))
                    slot.root.anchoredPosition = local - canvasRect.rect.center;

                Color accent = combat.PingKind switch
                {
                    PingKind.Enemy => new Color(0.95f, 0.16f, 0.22f, 0.96f),
                    PingKind.Pickup => new Color(0.98f, 0.76f, 0.24f, 0.96f),
                    _ => new Color(0.94f, 0.95f, 0.98f, 0.95f)
                };

                float pulse = 1f + 0.14f * Mathf.Sin(Time.unscaledTime * (isEnemy ? 9f : 5f));
                if (slot.diamond != null)
                {
                    slot.diamond.color = accent;
                    slot.diamond.rectTransform.localScale = Vector3.one * pulse;
                }
                if (slot.ring != null)
                {
                    float ringPhase = (Time.unscaledTime * (isEnemy ? 1.8f : 1.1f)) % 1f;
                    slot.ring.rectTransform.localScale = Vector3.one * Mathf.Lerp(0.9f, 2.2f, ringPhase);
                    slot.ring.color = new Color(accent.r, accent.g, accent.b, (1f - ringPhase) * 0.65f);
                }
                if (slot.label != null)
                {
                    int dist = Mathf.CeilToInt(Vector3.Distance(localPlayer.position, worldPos));
                    string raw = combat.PingLabel.ToString();
                    if (string.IsNullOrWhiteSpace(raw)) raw = isEnemy ? "INFECTADO" : "AQUÍ";
                    slot.label.text = raw + " · " + dist + " m";
                    slot.label.color = accent;
                }
            }

            for (int i = used; i < slots.Length; i++)
                if (slots[i].root != null) slots[i].root.gameObject.SetActive(false);
        }

        public void HideAll()
        {
            if (slots == null) return;
            for (int i = 0; i < slots.Length; i++)
                if (slots[i].root != null) slots[i].root.gameObject.SetActive(false);
        }
    }
}
