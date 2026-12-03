using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Player;
using UnityEngine;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class DamageFeedbackHud : MonoBehaviour
    {
        [SerializeField] private CanvasGroup injuryEdges;
        [SerializeField] private Image[] directionArcs;
        [SerializeField] private Image edgeFlashTop;
        [SerializeField] private Image edgeFlashBottom;
        [SerializeField] private Image edgeFlashLeft;
        [SerializeField] private Image edgeFlashRight;
        [SerializeField] private Text[] floatingNumbers;
        [SerializeField] private RectTransform[] enemyBarRoots;
        [SerializeField] private RectTransform[] enemyBarFills;

        private struct ArcEntry
        {
            public Vector3 worldDir;
            public float remaining;
            public float duration;
        }

        private struct NumberEntry
        {
            public Vector3 worldPos;
            public float elapsed;
            public float duration;
            public float baseScale;
            public Color color;
            public Vector2 drift;
            public bool active;
        }

        private struct BarEntry
        {
            public EnemyAgent enemy;
            public float remaining;
        }

        private ArcEntry[] arcs;
        private int nextArc;
        private NumberEntry[] numbers;
        private int nextNumber;
        private BarEntry[] bars;
        private readonly Dictionary<uint, int> enemyDamageSerials = new();
        private float hitEdgePulse;
        private float flashTopAlpha, flashBottomAlpha, flashLeftAlpha, flashRightAlpha;
        private float previousHealth;
        private PlayerCombat observedCombat;
        private int observedShot, observedContact;

        private void Awake()
        {
            arcs = new ArcEntry[directionArcs != null ? directionArcs.Length : 0];
            numbers = new NumberEntry[floatingNumbers != null ? floatingNumbers.Length : 0];
            bars = new BarEntry[enemyBarRoots != null ? enemyBarRoots.Length : 0];
            ResetAll();
        }

        public static DamageFeedbackHud Create(Transform hudParent)
        {
            var prefab = Resources.Load<GameObject>("DamageFeedback");
            if (prefab == null || hudParent == null) return null;
            return Instantiate(prefab, hudParent).GetComponent<DamageFeedbackHud>();
        }

        public void ResetAll()
        {
            hitEdgePulse = 0f;
            flashTopAlpha = flashBottomAlpha = flashLeftAlpha = flashRightAlpha = 0f;
            if (injuryEdges != null) injuryEdges.alpha = 0f;
            if (directionArcs != null)
            {
                for (int i = 0; i < directionArcs.Length; i++)
                {
                    if (directionArcs[i] != null) directionArcs[i].enabled = false;
                    if (arcs != null && i < arcs.Length) arcs[i].remaining = 0f;
                }
            }
            if (floatingNumbers != null)
            {
                for (int i = 0; i < floatingNumbers.Length; i++)
                {
                    if (floatingNumbers[i] != null) floatingNumbers[i].enabled = false;
                    if (numbers != null && i < numbers.Length) numbers[i].active = false;
                }
            }
            if (enemyBarRoots != null)
            {
                for (int i = 0; i < enemyBarRoots.Length; i++)
                {
                    if (enemyBarRoots[i] != null) enemyBarRoots[i].gameObject.SetActive(false);
                    if (bars != null && i < bars.Length) bars[i] = default;
                }
            }
            ApplyEdgeFlashes();
        }

        public void Observe(PlayerCombat combat, NetworkRunner runner)
        {
            if (combat != observedCombat || combat == null)
            {
                observedCombat = combat;
                previousHealth = combat == null ? 0f : combat.GetComponent<PlayerVitals>().Health;
                observedShot = combat == null ? 0 : combat.ShotSerial;
                observedContact = combat == null ? 0 : combat.MeleeContactSerial;
                enemyDamageSerials.Clear();
                ResetAll();
                return;
            }

            float dt = Time.unscaledDeltaTime;
            var vitals = combat.GetComponent<PlayerVitals>();
            var cam = Camera.main;

            // 1. Detect incoming damage -> curved directional threat arc + subtle side-specific edge pulse
            if (vitals.Health < previousHealth - 0.1f && vitals.Alive)
            {
                Vector3 threatDir = vitals.DamageDirection;
                if (threatDir.sqrMagnitude < 0.01f && cam != null) threatDir = -cam.transform.forward;
                PushDirectionArc(threatDir);
                hitEdgePulse = ShoulderCamera.ReducedEffects ? 0.14f : 0.34f;
                PushDirectionalEdgeFlash(threatDir, cam);
            }
            previousHealth = vitals.Health;

            // 2. Refined non-invasive progressive blood border (gentle from 80 HP, controlled dark arterial gamma)
            if (injuryEdges != null)
            {
                float injury = Mathf.InverseLerp(80f, 10f, vitals.Health);
                float curved = Mathf.Pow(injury, 1.25f);
                float heartbeat = vitals.Health <= 25f && !ShoulderCamera.ReducedEffects
                    ? 0.055f * (0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 5.2f)) : 0f;
                injuryEdges.alpha = vitals.Alive ? Mathf.Clamp01(curved * 0.72f + hitEdgePulse * 0.55f + heartbeat) : 0f;
            }
            hitEdgePulse = Mathf.MoveTowards(hitEdgePulse, 0f, dt * 1.45f);

            // 3. Update curved directional threat arcs accurately relative to live camera orientation
            UpdateDirectionArcs(cam, vitals.Alive, dt);

            // 4. Decay peripheral directional hit edge flashes
            float edgeDecay = dt * 3.2f;
            flashTopAlpha = Mathf.MoveTowards(flashTopAlpha, 0f, edgeDecay);
            flashBottomAlpha = Mathf.MoveTowards(flashBottomAlpha, 0f, edgeDecay);
            flashLeftAlpha = Mathf.MoveTowards(flashLeftAlpha, 0f, edgeDecay);
            flashRightAlpha = Mathf.MoveTowards(flashRightAlpha, 0f, edgeDecay);
            ApplyEdgeFlashes();

            // 5. Observe dealt damage (guns, melee, melee headshots, AND grenade explosions) -> floating numbers + micro health bars
            bool shot = observedShot != combat.ShotSerial;
            bool melee = observedContact != combat.MeleeContactSerial;
            observedShot = combat.ShotSerial;
            observedContact = combat.MeleeContactSerial;
            if (shot && combat.ShotImpact is (CombatImpact.Body or CombatImpact.Head) && combat.LastShotDamage > 0.5f)
            {
                SpawnNumber(combat.ImpactPoint + Vector3.up * 0.16f, Mathf.RoundToInt(combat.LastShotDamage),
                    combat.ShotImpact == CombatImpact.Head, false, combat.ShotKilled);
            }
            if (melee && combat.MeleeImpact is (CombatImpact.Body or CombatImpact.Head) && combat.LastMeleeDamage > 0.5f)
            {
                SpawnNumber(combat.MeleeContactPoint + Vector3.up * 0.22f, Mathf.RoundToInt(combat.LastMeleeDamage),
                    combat.MeleeImpact == CombatImpact.Head, false, combat.MeleeKilled);
            }

            ObserveEnemyDamageEvents(combat.transform.position);
            UpdateFloatingNumbers(cam, dt);
            UpdateEnemyBars(cam, dt);
        }

        private void PushDirectionArc(Vector3 worldToAttacker)
        {
            if (arcs == null || arcs.Length == 0) return;
            Vector3 flat = Vector3.ProjectOnPlane(worldToAttacker, Vector3.up);
            if (flat.sqrMagnitude < 0.001f) return;
            flat.Normalize();

            // Refresh an existing arc pointing nearly the same direction instead of stacking duplicates
            for (int i = 0; i < arcs.Length; i++)
            {
                if (arcs[i].remaining > 0f && Vector3.Dot(arcs[i].worldDir, flat) > 0.85f)
                {
                    arcs[i].worldDir = flat;
                    arcs[i].duration = 1.25f;
                    arcs[i].remaining = 1.25f;
                    return;
                }
            }

            int idx = nextArc++ % arcs.Length;
            arcs[idx] = new ArcEntry { worldDir = flat, duration = 1.25f, remaining = 1.25f };
        }

        private void PushDirectionalEdgeFlash(Vector3 worldToAttacker, Camera cam)
        {
            if (cam == null) return;
            float peak = ShoulderCamera.ReducedEffects ? 0.16f : 0.42f;
            Vector3 flat = Vector3.ProjectOnPlane(worldToAttacker, Vector3.up);
            if (flat.sqrMagnitude < 0.001f) return;
            flat.Normalize();
            Vector3 fwd = Vector3.ProjectOnPlane(cam.transform.forward, Vector3.up).normalized;
            Vector3 right = Vector3.ProjectOnPlane(cam.transform.right, Vector3.up).normalized;
            float fDot = Vector3.Dot(fwd, flat);
            float rDot = Vector3.Dot(right, flat);
            if (fDot > 0.25f) flashTopAlpha = Mathf.Max(flashTopAlpha, peak * fDot);
            if (fDot < -0.25f) flashBottomAlpha = Mathf.Max(flashBottomAlpha, peak * -fDot);
            if (rDot > 0.25f) flashRightAlpha = Mathf.Max(flashRightAlpha, peak * rDot);
            if (rDot < -0.25f) flashLeftAlpha = Mathf.Max(flashLeftAlpha, peak * -rDot);
        }

        private void UpdateDirectionArcs(Camera cam, bool alive, float dt)
        {
            if (directionArcs == null || arcs == null) return;
            const float orbitRadius = 136f;
            Vector3 camFwd = cam != null ? Vector3.ProjectOnPlane(cam.transform.forward, Vector3.up) : Vector3.forward;
            if (camFwd.sqrMagnitude < 0.0001f) camFwd = Vector3.forward;
            camFwd.Normalize();

            for (int i = 0; i < directionArcs.Length; i++)
            {
                var img = directionArcs[i];
                if (img == null) continue;
                if (!alive || arcs[i].remaining <= 0f || cam == null)
                {
                    arcs[i].remaining = 0f;
                    img.enabled = false;
                    continue;
                }

                arcs[i].remaining = Mathf.Max(0f, arcs[i].remaining - dt);
                float norm = arcs[i].remaining / Mathf.Max(0.01f, arcs[i].duration);
                float age = arcs[i].duration - arcs[i].remaining;
                // Positive SignedAngle = attacker is clockwise (RIGHT) of camera forward -> UI rotates -angle around Z
                float angle = Vector3.SignedAngle(camFwd, arcs[i].worldDir, Vector3.up);
                Quaternion rot = Quaternion.Euler(0f, 0f, -angle);
                float punch = age < 0.10f ? Mathf.Lerp(1.24f, 1.0f, age / 0.10f) : 1.0f;

                img.enabled = true;
                img.rectTransform.localRotation = rot;
                img.rectTransform.anchoredPosition = rot * (Vector3.up * orbitRadius);
                img.rectTransform.localScale = Vector3.one * punch;
                float alpha = Mathf.Clamp01(norm * 1.45f);
                img.color = new Color(1f, 1f, 1f, alpha * 0.94f);
            }
        }

        private void ApplyEdgeFlashes()
        {
            SetFlashAlpha(edgeFlashTop, flashTopAlpha);
            SetFlashAlpha(edgeFlashBottom, flashBottomAlpha);
            SetFlashAlpha(edgeFlashLeft, flashLeftAlpha);
            SetFlashAlpha(edgeFlashRight, flashRightAlpha);
        }

        private static void SetFlashAlpha(Image img, float alpha)
        {
            if (img == null) return;
            img.enabled = alpha > 0.005f;
            if (img.enabled) img.color = new Color(0.68f, 0.04f, 0.06f, alpha);
        }

        private void ObserveEnemyDamageEvents(Vector3 playerPos)
        {
            var enemies = EnemyAgent.ActiveEnemies;
            for (int i = 0; i < enemies.Count; i++)
            {
                var enemy = enemies[i];
                if (enemy == null || enemy.Object == null || !enemy.Object.IsValid) continue;
                uint id = enemy.Object.Id.Raw;
                int serial = enemy.DamageEventSerial;
                if (!enemyDamageSerials.TryGetValue(id, out int prev))
                {
                    enemyDamageSerials[id] = serial;
                    continue;
                }
                if (prev == serial) continue;
                enemyDamageSerials[id] = serial;

                // Track enemy health micro-bar for recently damaged infected within 40 m
                if ((enemy.transform.position - playerPos).sqrMagnitude < 40f * 40f)
                {
                    TrackEnemyBar(enemy);
                    // Spawn explosion damage numbers directly from enemy event (gun/melee numbers already spawned above)
                    if (enemy.LastDamageKind == DamageSourceKind.Explosion && enemy.LastDamageAmount > 0.5f)
                    {
                        SpawnNumber(enemy.transform.position + Vector3.up * 1.45f,
                            Mathf.RoundToInt(enemy.LastDamageAmount), false, true, !enemy.Alive);
                    }
                }
            }
        }

        private void TrackEnemyBar(EnemyAgent enemy)
        {
            if (bars == null || bars.Length == 0 || enemy == null) return;
            int empty = -1;
            int oldest = 0;
            for (int i = 0; i < bars.Length; i++)
            {
                if (bars[i].enemy == enemy) { bars[i].remaining = 1.9f; return; }
                if (bars[i].remaining <= 0f && empty < 0) empty = i;
                if (bars[i].remaining < bars[oldest].remaining) oldest = i;
            }
            int slot = empty >= 0 ? empty : oldest;
            bars[slot] = new BarEntry { enemy = enemy, remaining = 1.9f };
        }

        private void SpawnNumber(Vector3 worldPos, int damage, bool headshot, bool explosion, bool killed)
        {
            if (floatingNumbers == null || floatingNumbers.Length == 0) return;
            int idx = nextNumber++ % floatingNumbers.Length;
            var txt = floatingNumbers[idx];
            if (txt == null) return;

            string suffix = headshot ? (killed ? " CRÍTICO" : "!") : explosion ? "!" : killed ? " BAJA" : "";
            txt.text = damage.ToString() + suffix;
            Color col = explosion
                ? new Color(1.0f, 0.58f, 0.14f, 1f)
                : headshot
                    ? new Color(1.0f, 0.22f, 0.28f, 1f)
                    : killed
                        ? new Color(1.0f, 0.84f, 0.42f, 1f)
                        : new Color(0.96f, 0.96f, 0.96f, 1f);

            numbers[idx] = new NumberEntry
            {
                worldPos = worldPos + new Vector3(Random.Range(-0.14f, 0.14f), Random.Range(0f, 0.10f), Random.Range(-0.14f, 0.14f)),
                elapsed = 0f,
                duration = headshot || explosion ? 0.92f : 0.72f,
                baseScale = headshot ? 1.32f : explosion ? 1.24f : killed ? 1.12f : 0.96f,
                color = col,
                drift = new Vector2(Random.Range(-22f, 22f), Random.Range(56f, 84f)),
                active = true
            };
        }

        private void UpdateFloatingNumbers(Camera cam, float dt)
        {
            if (floatingNumbers == null || numbers == null || cam == null) return;
            var canvasRect = (RectTransform)transform;
            var canvas = canvasRect.GetComponentInParent<Canvas>()?.rootCanvas;
            var uiCamera = canvas != null && canvas.renderMode != RenderMode.ScreenSpaceOverlay ? canvas.worldCamera : null;

            for (int i = 0; i < floatingNumbers.Length; i++)
            {
                var txt = floatingNumbers[i];
                if (txt == null) continue;
                if (!numbers[i].active)
                {
                    txt.enabled = false;
                    continue;
                }

                numbers[i].elapsed += dt;
                if (numbers[i].elapsed >= numbers[i].duration)
                {
                    numbers[i].active = false;
                    txt.enabled = false;
                    continue;
                }

                var vp = cam.WorldToViewportPoint(numbers[i].worldPos);
                if (vp.z <= 0.1f)
                {
                    txt.enabled = false;
                    continue;
                }

                float t = numbers[i].elapsed / numbers[i].duration;
                float pop = t < 0.14f ? Mathf.Lerp(1.45f, 1.0f, t / 0.14f) : Mathf.Lerp(1.0f, 0.88f, (t - 0.14f) / 0.86f);
                float alpha = t < 0.55f ? 1f : Mathf.Clamp01(1f - (t - 0.55f) / 0.45f);

                var screen = cam.ViewportToScreenPoint(new Vector3(vp.x, vp.y, 0f));
                if (RectTransformUtility.ScreenPointToLocalPointInRectangle(canvasRect, screen, uiCamera, out var local))
                {
                    txt.enabled = true;
                    float arcY = numbers[i].drift.y * t * (1.2f - 0.35f * t);
                    txt.rectTransform.anchoredPosition = (local - canvasRect.rect.center) + new Vector2(numbers[i].drift.x * t, arcY);
                    txt.rectTransform.localScale = Vector3.one * (numbers[i].baseScale * pop);
                    var c = numbers[i].color;
                    txt.color = new Color(c.r, c.g, c.b, alpha);
                }
            }
        }

        private void UpdateEnemyBars(Camera cam, float dt)
        {
            if (enemyBarRoots == null || bars == null || cam == null) return;
            var canvasRect = (RectTransform)transform;
            var canvas = canvasRect.GetComponentInParent<Canvas>()?.rootCanvas;
            var uiCamera = canvas != null && canvas.renderMode != RenderMode.ScreenSpaceOverlay ? canvas.worldCamera : null;

            for (int i = 0; i < bars.Length; i++)
            {
                var root = enemyBarRoots[i];
                if (root == null) continue;
                var enemy = bars[i].enemy;
                if (bars[i].remaining <= 0f || enemy == null || enemy.Object == null || !enemy.Object.IsValid || !enemy.Alive)
                {
                    bars[i].remaining = 0f;
                    root.gameObject.SetActive(false);
                    continue;
                }

                bars[i].remaining -= dt;
                var vp = cam.WorldToViewportPoint(enemy.transform.position + Vector3.up * 1.98f);
                if (vp.z <= 0.2f || vp.x < 0.02f || vp.x > 0.98f || vp.y < 0.02f || vp.y > 0.98f)
                {
                    root.gameObject.SetActive(false);
                    continue;
                }

                var screen = cam.ViewportToScreenPoint(new Vector3(vp.x, vp.y, 0f));
                if (RectTransformUtility.ScreenPointToLocalPointInRectangle(canvasRect, screen, uiCamera, out var local))
                {
                    root.gameObject.SetActive(true);
                    root.anchoredPosition = local - canvasRect.rect.center;
                    if (enemyBarFills != null && i < enemyBarFills.Length && enemyBarFills[i] != null)
                        enemyBarFills[i].localScale = new Vector3(Mathf.Clamp01(enemy.Health / 90f), 1f, 1f);
                }
            }
        }
    }
}
