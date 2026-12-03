using Fusion;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Player;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Equipment;

namespace LineaDeRuptura.UI
{
    public sealed class SessionPresenter : MonoBehaviour
    {
        [SerializeField] private GameSession session;
        [SerializeField] private LocalInputReader input;
        [SerializeField] private GameObject menu;
        [SerializeField] private GameObject hud;
        [SerializeField] private Text status;
        [SerializeField] private Text resources;
        [SerializeField] private Text grenadeResources;
        [SerializeField] private Image slotOneIcon;
        [SerializeField] private Image slotTwoIcon;
        [SerializeField] private Sprite pistolIcon;
        [SerializeField] private Sprite rifleIcon;
        [SerializeField] private Sprite macheteIcon;
        [SerializeField] private Sprite batIcon;
        [SerializeField] private Sprite axeIcon;
        [SerializeField] private Text weaponTitle;
        [SerializeField] private Text ammoCount;
        [SerializeField] private Text slotOne;
        [SerializeField] private Text slotTwo;
        [SerializeField] private Text health;
        [SerializeField] private Text stamina;
        [SerializeField] private RectTransform healthFill;
        [SerializeField] private RectTransform staminaFill;
        [SerializeField] private GameObject connecting;
        [SerializeField] private Button resume;
        [SerializeField] private Button leave;
        [SerializeField] private Button controls;
        [SerializeField] private GameObject pauseOverview;
        [SerializeField] private GameObject pauseControls;
        [SerializeField] private Text objective;
        [SerializeField] private RectTransform objectiveMarker;
        [SerializeField] private Text interaction;
        [SerializeField] private GameObject resultPanel;
        [SerializeField] private Text result;
        [SerializeField] private Button retry;
        [SerializeField] private Button nextMission;
        [SerializeField] private Button resultLeave;
        [SerializeField] private CinematicPresenter cinematics;
        [SerializeField] private OptionsMenu options;
        [SerializeField] private Button openOptions;
        [SerializeField] private Text pauseMissionContext;
        private ShoulderCamera shoulderCamera;
        private Text retryLabel;
        private Text nextMissionLabel;
        private bool wasFinished;
        private Vector3 markerPosition;
        private bool hasMarkerTarget;

        private CanvasGroup hitMarker;
        private Image[] hitStrokes;
        private PlayerCombat observedCombat;
        private int observedShot, observedContact;
        private float hitTime, hitSize;
        private Image damageArrow;
        private CanvasGroup criticalEdges;
        private float previousHealth, damageTime;

        private void UpdateHitMarker(PlayerCombat combat)
        {
            if (combat != observedCombat || combat == null)
            {
                observedCombat = combat;
                previousHealth = combat == null ? 0 : combat.GetComponent<PlayerVitals>().Health;
                damageTime = 0;
                damageArrow.enabled = false;
                criticalEdges.alpha = 0;
                observedShot = combat == null ? 0 : combat.ShotSerial;
                observedContact = combat == null ? 0 : combat.MeleeContactSerial;
                hitMarker.alpha = hitTime = 0;
                return;
            }
            var vitals = combat.GetComponent<PlayerVitals>();
            if (vitals.Health < previousHealth && vitals.DamageDirection.sqrMagnitude > .1f)
                damageTime = .48f;
            previousHealth = vitals.Health;
            damageArrow.enabled = damageTime > 0 && vitals.Alive;
            if (damageArrow.enabled && Camera.main is Camera cam)
            {
                float angle = Vector3.SignedAngle(Vector3.ProjectOnPlane(cam.transform.forward, Vector3.up),
                    Vector3.ProjectOnPlane(vitals.DamageDirection, Vector3.up), Vector3.up);
                var direction = Quaternion.Euler(0, 0, -angle);
                damageArrow.rectTransform.localRotation = direction;
                damageArrow.rectTransform.anchoredPosition = direction * (Vector3.up * 66f);
                damageArrow.color = new Color(.9f,.12f,.19f,Mathf.Clamp01(damageTime * 4));
            }
            damageTime = Mathf.Max(0, damageTime - Time.unscaledDeltaTime);
            float injury = Mathf.InverseLerp(85f, 5f, vitals.Health);
            float heartbeat = vitals.Health <= 25f && !ShoulderCamera.ReducedEffects
                ? .06f * Mathf.Sin(Time.unscaledTime * 4.5f) : 0f;
            criticalEdges.alpha = vitals.Alive ? Mathf.Clamp01(injury * .87f + heartbeat) : 0f;
            bool shot = observedShot != combat.ShotSerial;
            bool melee = observedContact != combat.MeleeContactSerial;
            observedShot = combat.ShotSerial;
            observedContact = combat.MeleeContactSerial;
            var impact = shot ? combat.ShotImpact : combat.MeleeImpact;
            if ((shot || melee) && impact is (CombatImpact.Body or CombatImpact.Head))
            {
                bool killed = shot ? combat.ShotKilled : combat.MeleeKilled;
                hitSize = killed ? 1.65f : impact == CombatImpact.Head ? 1.3f : 1f;
                hitTime = killed ? .28f : .16f;
                foreach (var stroke in hitStrokes)
                    stroke.color = killed || impact == CombatImpact.Head ? new Color(1,.23f,.31f) : Color.white;
            }
            hitMarker.alpha = Mathf.Clamp01(hitTime * 10f);
            hitMarker.transform.localScale = Vector3.one * (hitSize + hitTime);
            hitTime = Mathf.Max(0, hitTime - Time.unscaledDeltaTime);
        }

        private void Awake()
        {
            hitMarker = Instantiate(Resources.Load<GameObject>("HitMarker"), hud.transform).GetComponent<CanvasGroup>();
            hitStrokes = hitMarker.GetComponentsInChildren<Image>();
            var warning = Instantiate(Resources.Load<GameObject>("DamageFeedback"), hud.transform);
            damageArrow = warning.transform.Find("Direction").GetComponent<Image>();
            criticalEdges = warning.transform.Find("Edges").GetComponent<CanvasGroup>();
            openOptions.onClick.AddListener(options.Open);
            resume.onClick.AddListener(Resume);
            leave.onClick.AddListener(Leave);
            controls.onClick.AddListener(ToggleControls);
            retry.onClick.AddListener(Retry);
            retryLabel = retry.GetComponentInChildren<Text>();
            if (nextMission != null)
            {
                nextMission.onClick.AddListener(ContinueNextMission);
                nextMissionLabel = nextMission.GetComponentInChildren<Text>();
            }
            resultLeave.onClick.AddListener(Leave);
            shoulderCamera = FindAnyObjectByType<ShoulderCamera>();
            if (pauseMissionContext == null && menu != null)
            {
                foreach (var label in menu.GetComponentsInChildren<Text>(true))
                    if (label.name == "Mission context") { pauseMissionContext = label; break; }
            }
        }

        private void Resume()
        {
            if (!session.Busy) input.Capture(true);
        }

        private void ToggleControls()
        {
            bool show = !pauseControls.activeSelf;
            pauseOverview.SetActive(!show);
            pauseControls.SetActive(show);
            controls.GetComponentInChildren<Text>().text = show ? "Volver al resumen" : "Controles";
        }
        private async void Leave() => await session.Leave();
        private void Retry()
        {
            var mission = FindAnyObjectByType<MissionDirector>();
            if (retry.interactable && mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished)
                mission.RPC_Retry();
        }

        private void ContinueNextMission()
        {
            var mission = FindAnyObjectByType<MissionDirector>();
            if (nextMission != null && nextMission.interactable && mission != null && mission.Object != null &&
                mission.Object.IsValid && mission.Stage == MissionStage.Success)
                mission.RPC_NextMission();
        }

        private void Update()
        {
            hasMarkerTarget = false;
            var player = session.LocalPlayer;
            bool active = player != null;
            UpdateHitMarker(active ? player.GetComponent<PlayerCombat>() : null);
            var mission = FindAnyObjectByType<MissionDirector>();
            bool finished = active && mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished;
            bool showResult = finished && (cinematics == null || (mission.Stage == MissionStage.Success
                ? cinematics.SuccessPresented : !cinematics.Playing));
            if (showResult)
            {
                var condition = player.GetComponent<PlayerVitals>();
                int points = mission.Stage == MissionStage.Success && condition.Alive ? Progression.ClassProfile.NormalSuccessCoins :
                    Mathf.Max(0, (condition.Alive ? mission.FailurePoints : condition.DownPoints) - condition.PreviousCheckpointAward);
                session.RecordResult(player.Operator, points, mission.RewardReceipt.ToString());
            }
            if (finished && !wasFinished) input.Capture(false);
            if (!finished && wasFinished && active) input.Capture(true);
            wasFinished = finished;
            bool cinematic = cinematics != null && cinematics.Playing;
            bool showMenu = active && !input.Captured && !finished && !cinematic;
            bool openingMenu = showMenu && !menu.activeSelf;
            menu.SetActive(showMenu);
            connecting.SetActive(!active && session.Busy);
            hud.SetActive(active && !cinematic && !finished && !showMenu);
            bool openingResult = showResult && !resultPanel.activeSelf;
            resultPanel.SetActive(showResult);
            status.text = session.Status;
            resume.interactable = leave.interactable = resultLeave.interactable = !session.Busy;
            retry.interactable = showResult && !session.Busy && session.Runner != null && session.Runner.IsServer;
            if (options.gameObject.activeSelf)
            {
                if (!showMenu || Keyboard.current?.escapeKey.wasPressedThisFrame == true) options.Close();
                if (showMenu) return;
            }
            if (openingMenu)
            {
                if (pauseMissionContext != null && mission != null)
                {
                    var def = MissionCatalog.Get(mission.MissionId);
                    string sector = mission.MissionId switch
                    {
                        MissionId.Mission02_AvenidaCortada => "DISTRITO URBANO",
                        MissionId.Mission03_LineaSubterranea => "RED DE METRO",
                        MissionId.Mission04_ViaductoRoto => "VIADUCTO NORTE",
                        _ => "SECTOR INDUSTRIAL"
                    };
                    pauseMissionContext.text = def.Title.ToUpperInvariant() + "  /  " + sector;
                }
                if (pauseControls.activeSelf) ToggleControls();
                EventSystem.current?.SetSelectedGameObject(resume.gameObject);
            }
            else if (showMenu && Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                if (pauseControls.activeSelf)
                {
                    ToggleControls();
                    EventSystem.current?.SetSelectedGameObject(controls.gameObject);
                }
                else Resume();
            }
            if (showResult)
            {
                bool success = mission.Stage == MissionStage.Success;
                MissionId nextId = default;
                bool hasNext = success && MissionCatalog.TryGetNextPlayable(mission.MissionId, out nextId);
                bool canCommand = !session.Busy && session.Runner != null && session.Runner.IsServer;
                if (nextMission != null)
                {
                    nextMission.gameObject.SetActive(hasNext);
                    nextMission.interactable = hasNext && canCommand;
                    if (hasNext && nextMissionLabel != null)
                        nextMissionLabel.text = "Siguiente misión · " + MissionCatalog.Get(nextId).Title;
                }
                LayoutResultButtons(hasNext);
                string title = success ? "MISIÓN COMPLETADA" : "EL EQUIPO HA CAÍDO";
                string detail = success ? MissionCatalog.Get(mission.MissionId).SuccessDetail : "Repite la etapa o vuelve al inicio.";
                if (session.Runner != null && !session.Runner.IsServer)
                    detail += hasNext
                        ? "\nEl anfitrión puede continuar a la siguiente misión o repetir esta."
                        : "\nEl anfitrión puede reiniciar la misión.";
                detail += $"\n+{session.MissionReward} puntos · {Progression.ClassProfile.Label(player.Operator)} · Saldo {session.ResultBalance}";
                result.text = title + "\n" + detail;
                retryLabel.text = success ? "Jugar de nuevo" : "Reintentar";
                UpdateResultSelection(openingResult);
            }
            if (!hud.activeSelf) return;
            var vitals = player.GetComponent<PlayerVitals>();
            var combat = player.GetComponent<PlayerCombat>();
            var weapon = combat.Equipped;
            weaponTitle.text = LoadoutRules.Name(weapon.Id).ToUpperInvariant() + "   /   TIER " + LoadoutRules.Tier(weapon.Id);
            ammoCount.text = combat.HasGun ? "<size=34>" + weapon.Magazine + "</size> / " + weapon.Reserve : "CUERPO A CUERPO";
            var loadout = combat.Loadout;
            UpdateSlot(slotOne, slotOneIcon, 1, loadout.Slot0.Id, loadout.EquippedSlot == 0);
            UpdateSlot(slotTwo, slotTwoIcon, 2, loadout.Slot1.Id, loadout.EquippedSlot == 1);
            health.text = "SALUD  " + Mathf.CeilToInt(vitals.Health);
            stamina.text = "RESISTENCIA  " + Mathf.CeilToInt(player.Stamina);
            healthFill.localScale = new Vector3(Mathf.Clamp01(vitals.Health / 100f), 1, 1);
            staminaFill.localScale = new Vector3(Mathf.Clamp01(player.Stamina / 100f), 1, 1);
            bool showCrates = player.Operator == OperatorClass.Technician || combat.FieldCrates > 0;
            resources.text = showCrates
                ? "H  BOTIQUINES " + vitals.Medkits + "    ·    G  CAJAS " + combat.FieldCrates
                : "H  BOTIQUINES " + vitals.Medkits;
            var grenade = player.GetComponent<GrenadeAbility>();
            grenadeResources.transform.parent.gameObject.SetActive(grenade.Level > 0);
            if (grenade.Level > 0)
            {
                int seconds = Mathf.CeilToInt(grenade.ReplenishRemaining);
                grenadeResources.text = seconds > 0
                    ? $"Q  GRANADAS {grenade.Charges}    ·    {seconds / 60}:{seconds % 60:00}"
                    : $"Q  GRANADAS {grenade.Charges}";
            }
            if (combat.Reloading) ammoCount.text = "RECARGANDO";
            if (vitals.Healing) resources.text += "  ·  CURANDO";
            if (mission != null && mission.Object != null && mission.Object.IsValid)
            {
                markerPosition = mission.WaypointPosition + Vector3.up * 0.65f;
                hasMarkerTarget = true;
                string countdown = "  ·  " + Mathf.CeilToInt(mission.Remaining) + " s";
                objective.text = MissionCatalog.ObjectiveText(mission.MissionId, mission.Stage, countdown);
                if (!mission.Finished && mission.Remaining <= 0)
                    objective.text += "  ·  " + Mathf.CeilToInt(Vector3.Distance(player.transform.position, mission.WaypointPosition)) + " m";
                if (mission.CheckpointActive) objective.text += "\nCheckpoint alcanzado";
            }
            interaction.text = "1 / 2 cambiar arma · R recargar · Esc menú";
            if (!vitals.Alive)
            {
                if (vitals.Dead)
                {
                    interaction.text = shoulderCamera != null && shoulderCamera.Spectating
                        ? $"ESPECTADOR · {shoulderCamera.SpectatedName} · Clic: cambiar"
                        : "ELIMINADO · Esperando al equipo";
                }
                else if (vitals.BeingAssisted(out float assistRem))
                {
                    interaction.text = $"Te están reanimando · {assistRem:F1} s";
                }
                else
                {
                    int bleed = Mathf.CeilToInt(vitals.BleedoutRemaining);
                    if (shoulderCamera != null && shoulderCamera.Spectating)
                        interaction.text = $"CAÍDO ({bleed} s) · {shoulderCamera.SpectatedName} · Espacio: volver";
                    else if (shoulderCamera != null && shoulderCamera.AliveTeammateCount > 0)
                        interaction.text = $"CAÍDO · {bleed} s · Clic: ver compañeros";
                    else
                        interaction.text = $"CAÍDO · {bleed} s · Espera ayuda";
                }
                return;
            }
            if (vitals.BeingHealedByAlly(out var healerName, out float healRem))
            {
                interaction.text = $"{healerName} te está curando · {healRem:F1} s";
                return;
            }
            if (vitals.HealingAlly)
            {
                interaction.text = $"Curando compañero · {vitals.HealRemaining:F1} s";
                return;
            }
            if (vitals.Alive && vitals.NearbyCasualty() != null)
            {
                interaction.text = vitals.Assisting ? $"Reanimando · {vitals.AssistRemaining:F1} s" :
                    $"Mantén E · Reanimar compañero ({vitals.AssistDuration:0.#} s)";
                return;
            }
            if (mission != null && mission.Object != null && mission.Object.IsValid &&
                mission.InteractionLabel != null && Vector3.Distance(player.transform.position, mission.ObjectivePosition) < 2.5f)
            {
                interaction.text = "E · " + mission.InteractionLabel;
                return;
            }
            if (vitals.Medkits > 0 && vitals.NearbyInjuredAlly() is var injuredAlly && injuredAlly != null)
            {
                var allyMotor = injuredAlly.GetComponent<PlayerMotor>();
                string allyName = allyMotor != null && !string.IsNullOrWhiteSpace(allyMotor.DisplayName.ToString())
                    ? allyMotor.DisplayName.ToString() : "compañero";
                interaction.text = $"F · Curar a {allyName} (botiquín)";
                return;
            }
            var pickup = MissionDirector.FindNearbyPickup(player.transform.position);
            if (pickup == null) return;
            if (pickup.Ammo == AmmoSupply.Station)
                interaction.text = "E · Reponer reserva  /  " + pickup.Label + "\nMunición ilimitada";
            else if (pickup.Ammo == AmmoSupply.Field)
                interaction.text = pickup.Uses > 0 ? "E · Reponer reserva  /  " + pickup.Label + "\nCargas: " + pickup.Uses :
                    pickup.Label + " · Agotada";
            else if (pickup.IsMedkit)
                interaction.text = "E · Recoger botiquín";
            else if (LoadoutRules.WouldExceedTierTwoLimit(combat.Loadout, pickup.Weapon))
                interaction.text = "Solo un arma Tier 2\nPulsa " + (2 - combat.EquippedSlot) + " para sustituir la actual";
            else
                interaction.text = "E · Recoger " + pickup.Label + "  /  Tier " + LoadoutRules.Tier(pickup.Weapon) +
                    "\nSustituye " + LoadoutRules.Name(weapon.Id).ToLowerInvariant() + " · 1 / 2 para elegir";
        }

        private void LayoutResultButtons(bool hasNext)
        {
            if (retry == null || resultLeave == null) return;
            var retryRect = (RectTransform)retry.transform;
            var leaveRect = (RectTransform)resultLeave.transform;
            retryRect.sizeDelta = new Vector2(500f, 48f);
            leaveRect.sizeDelta = new Vector2(500f, 48f);
            if (hasNext && nextMission != null)
            {
                var nextRect = (RectTransform)nextMission.transform;
                nextRect.sizeDelta = new Vector2(500f, 48f);
                nextRect.anchoredPosition = new Vector2(0f, -14f);
                retryRect.anchoredPosition = new Vector2(0f, -78f);
                leaveRect.anchoredPosition = new Vector2(0f, -142f);
            }
            else
            {
                retryRect.anchoredPosition = new Vector2(0f, -44f);
                leaveRect.anchoredPosition = new Vector2(0f, -108f);
            }
        }

        private void UpdateResultSelection(bool opening)
        {
            var events = EventSystem.current;
            if (events == null) return;
            if (opening)
            {
                events.SetSelectedGameObject(null);
                return;
            }

            if (events.currentSelectedGameObject != null ||
                !(events.currentInputModule is InputSystemUIInputModule inputModule)) return;

            var move = inputModule.move?.action;
            if (move != null && move.WasPerformedThisFrame() && move.ReadValue<Vector2>().sqrMagnitude >= 0.16f)
                events.SetSelectedGameObject((retry.interactable ? retry : resultLeave).gameObject);
        }

        private void LateUpdate()
        {
            if (objectiveMarker == null || !hud.activeSelf) return;
            var camera = Camera.main;
            bool show = hasMarkerTarget && camera != null;
            objectiveMarker.gameObject.SetActive(show);
            if (!show) return;

            var canvasRect = (RectTransform)objectiveMarker.parent;
            var canvas = canvasRect.GetComponentInParent<Canvas>().rootCanvas;
            var viewport = camera.WorldToViewportPoint(markerPosition);
            var offset = new Vector2(viewport.x - 0.5f, viewport.y - 0.5f);
            if (viewport.z <= 0)
            {
                offset = -offset;
                if (offset.sqrMagnitude < 0.0001f) offset = Vector2.down;
                offset = offset.normalized;
            }
            float edge = Mathf.Max(Mathf.Abs(offset.x) / 0.46f, Mathf.Abs(offset.y) / 0.39f);
            if (edge > 1) offset /= edge;
            var screen = camera.ViewportToScreenPoint(new Vector3(0.5f + offset.x, 0.5f + offset.y));
            var uiCamera = canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera;
            if (RectTransformUtility.ScreenPointToLocalPointInRectangle(canvasRect, screen, uiCamera, out var local))
                objectiveMarker.anchoredPosition = local - canvasRect.rect.center;
        }

        private void UpdateSlot(Text label, Image icon, int slot, WeaponId weapon, bool equipped)
        {
            string caption = slot + "  " + LoadoutRules.Name(weapon).ToUpperInvariant();
            if (weapon != WeaponId.Empty) caption += "  ·  T" + LoadoutRules.Tier(weapon);
            label.text = equipped ? "[" + caption + "]" : caption;
            label.color = equipped ? new Color32(245, 245, 245, 255) : new Color32(184, 184, 184, 255);
            icon.sprite = weapon switch
            {
                WeaponId.Pistol => pistolIcon,
                WeaponId.Rifle => rifleIcon,
                WeaponId.Machete => macheteIcon,
                WeaponId.Bat => batIcon,
                WeaponId.Axe => axeIcon,
                _ => null
            };
            icon.enabled = icon.sprite != null;
        }
    }
}
