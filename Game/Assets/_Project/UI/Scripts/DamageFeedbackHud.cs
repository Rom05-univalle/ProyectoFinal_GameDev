using Fusion;
using LineaDeRuptura.Combat;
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

        private struct ArcEntry
        {
            public Vector3 worldDir;
            public float remaining;
            public float duration;
        }

        private ArcEntry[] arcs;
        private int nextArc;
        private float hitEdgePulse;
        private float flashTopAlpha, flashBottomAlpha, flashLeftAlpha, flashRightAlpha;
        private float previousHealth;
        private PlayerCombat observedCombat;

        private void Awake()
        {
            arcs = new ArcEntry[directionArcs != null ? directionArcs.Length : 0];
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
            ApplyEdgeFlashes();
        }

        public void Observe(PlayerCombat combat, NetworkRunner runner)
        {
            if (combat != observedCombat || combat == null)
            {
                observedCombat = combat;
                previousHealth = combat == null ? 0f : combat.GetComponent<PlayerVitals>().Health;
                ResetAll();
                return;
            }

            float dt = Time.unscaledDeltaTime;
            var vitals = combat.GetComponent<PlayerVitals>();
            var cam = Camera.main;

            // Detect incoming damage -> curved directional threat arc + subtle side-specific edge pulse
            if (vitals.Health < previousHealth - 0.1f && vitals.Alive)
            {
                Vector3 threatDir = vitals.DamageDirection;
                if (threatDir.sqrMagnitude < 0.01f && cam != null) threatDir = -cam.transform.forward;
                PushDirectionArc(threatDir);
                hitEdgePulse = ShoulderCamera.ReducedEffects ? 0.14f : 0.34f;
                PushDirectionalEdgeFlash(threatDir, cam);
            }
            previousHealth = vitals.Health;

            // Non-invasive progressive blood border (gentle from 80 HP, controlled dark arterial gamma)
            if (injuryEdges != null)
            {
                float injury = Mathf.InverseLerp(80f, 10f, vitals.Health);
                float curved = Mathf.Pow(injury, 1.25f);
                float heartbeat = vitals.Health <= 25f && !ShoulderCamera.ReducedEffects
                    ? 0.055f * (0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 5.2f)) : 0f;
                injuryEdges.alpha = vitals.Alive ? Mathf.Clamp01(curved * 0.72f + hitEdgePulse * 0.55f + heartbeat) : 0f;
            }
            hitEdgePulse = Mathf.MoveTowards(hitEdgePulse, 0f, dt * 1.45f);

            UpdateDirectionArcs(cam, vitals.Alive, dt);

            float edgeDecay = dt * 3.2f;
            flashTopAlpha = Mathf.MoveTowards(flashTopAlpha, 0f, edgeDecay);
            flashBottomAlpha = Mathf.MoveTowards(flashBottomAlpha, 0f, edgeDecay);
            flashLeftAlpha = Mathf.MoveTowards(flashLeftAlpha, 0f, edgeDecay);
            flashRightAlpha = Mathf.MoveTowards(flashRightAlpha, 0f, edgeDecay);
            ApplyEdgeFlashes();
        }

        private void PushDirectionArc(Vector3 worldToAttacker)
        {
            if (arcs == null || arcs.Length == 0) return;
            Vector3 flat = Vector3.ProjectOnPlane(worldToAttacker, Vector3.up);
            if (flat.sqrMagnitude < 0.001f) return;
            flat.Normalize();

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
                float angle = Vector3.SignedAngle(camFwd, arcs[i].worldDir, Vector3.up);
                Quaternion rot = Quaternion.Euler(0f, 0f, -angle);
                float punch = age < 0.10f ? Mathf.Lerp(1.20f, 1.0f, age / 0.10f) : 1.0f;

                img.enabled = true;
                img.rectTransform.localRotation = rot;
                img.rectTransform.anchoredPosition = rot * (Vector3.up * orbitRadius);
                img.rectTransform.localScale = Vector3.one * punch;
                float alpha = Mathf.Clamp01(norm * 1.45f);
                img.color = new Color(1f, 1f, 1f, alpha * 0.92f);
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
    }
}
