using Fusion;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Player;
using UnityEngine;
using UnityEngine.EventSystems;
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
        [SerializeField] private Image weaponIcon;
        [SerializeField] private Sprite pistolIcon;
        [SerializeField] private Sprite rifleIcon;
        [SerializeField] private Sprite macheteIcon;
        [SerializeField] private Sprite batIcon;
        [SerializeField] private Text weaponTitle;
        [SerializeField] private Text ammoCount;
        [SerializeField] private Text slots;
        [SerializeField] private Text health;
        [SerializeField] private Text stamina;
        [SerializeField] private RectTransform healthFill;
        [SerializeField] private RectTransform staminaFill;
        [SerializeField] private GameObject connecting;
        [SerializeField] private Button resume;
        [SerializeField] private Button leave;
        [SerializeField] private Text objective;
        [SerializeField] private Text interaction;
        [SerializeField] private GameObject resultPanel;
        [SerializeField] private Text result;
        [SerializeField] private Button retry;
        [SerializeField] private Button resultLeave;
        [SerializeField] private CinematicPresenter cinematics;
        private bool wasFinished;

        private void Awake()
        {
            resume.onClick.AddListener(Resume);
            leave.onClick.AddListener(Leave);
            retry.onClick.AddListener(Retry);
            resultLeave.onClick.AddListener(Leave);
        }

        private void Resume() => input.Capture(true);
        private async void Leave() => await session.Leave();
        private void Retry()
        {
            var mission = FindFirstObjectByType<MissionDirector>();
            if (mission != null && session.Runner != null && session.Runner.IsServer) mission.RPC_Retry();
        }

        private void Update()
        {
            var player = session.LocalPlayer;
            bool active = player != null;
            var mission = FindFirstObjectByType<MissionDirector>();
            bool finished = active && mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished;
            if (finished && !wasFinished) input.Capture(false);
            if (!finished && wasFinished && active) input.Capture(true);
            wasFinished = finished;
            bool cinematic = cinematics != null && cinematics.Playing;
            bool showMenu = active && !input.Captured && !finished && !cinematic;
            bool openingMenu = showMenu && !menu.activeSelf;
            menu.SetActive(showMenu);
            connecting.SetActive(!active && session.Busy);
            hud.SetActive(active && !cinematic && !finished && !showMenu);
            resultPanel.SetActive(finished && !cinematic);
            status.text = session.Status;
            resume.gameObject.SetActive(active);
            leave.gameObject.SetActive(active);
            if (openingMenu) EventSystem.current?.SetSelectedGameObject(resume.gameObject);
            if (!active) return;
            var vitals = player.GetComponent<PlayerVitals>();
            var combat = player.GetComponent<PlayerCombat>();
            var weapon = combat.Equipped;
            weaponTitle.text = LoadoutRules.Name(weapon.Id).ToUpperInvariant() + "   /   TIER " + LoadoutRules.Tier(weapon.Id);
            var icon = weapon.Id switch
            {
                WeaponId.Pistol => pistolIcon,
                WeaponId.Rifle => rifleIcon,
                WeaponId.Machete => macheteIcon,
                WeaponId.Bat => batIcon,
                _ => null
            };
            weaponIcon.sprite = icon;
            weaponIcon.enabled = icon != null;
            ammoCount.text = combat.HasGun ? "<size=37>" + weapon.Magazine + "</size> / " + weapon.Reserve : "CUERPO A CUERPO";
            var loadout = combat.Loadout;
            slots.text = SlotLabel(1, loadout.Slot0.Id, loadout.EquippedSlot == 0) + "    " +
                SlotLabel(2, loadout.Slot1.Id, loadout.EquippedSlot == 1);
            health.text = "SALUD  " + Mathf.CeilToInt(vitals.Health);
            stamina.text = "RESISTENCIA  " + Mathf.CeilToInt(player.Stamina);
            healthFill.localScale = new Vector3(Mathf.Clamp01(vitals.Health / 100f), 1, 1);
            staminaFill.localScale = new Vector3(Mathf.Clamp01(player.Stamina / 100f), 1, 1);
            string action = combat.Reloading ? "   ·   RECARGANDO" : vitals.Healing ? "   ·   CURANDO" : "";
            resources.text = "H  BOTIQUÍN " + vitals.Medkits + "   ·   G  CAJA " + combat.FieldCrates + action;
            if (mission != null && mission.Object != null && mission.Object.IsValid)
            {
                string countdown = "  ·  " + Mathf.CeilToInt(mission.Remaining) + " s";
                objective.text = mission.Stage switch
                {
                    MissionStage.Hold => "01 / ACCESO · Resiste mientras abre la compuerta" + countdown,
                    MissionStage.Exit => "01 / ACCESO · Cruza al corredor de servicio",
                    MissionStage.PowerA => "02 / GALERÍA · Restablece la bomba A",
                    MissionStage.PowerB => "02 / GALERÍA · Arranca la bomba B",
                    MissionStage.PumpHold => "02 / GALERÍA · Defiende la sala de bombas" + countdown,
                    MissionStage.Yard => "03 / PATIO · Llega al control de salida",
                    MissionStage.ExtractionHold => "03 / PATIO · Resiste hasta abrir la salida" + countdown,
                    MissionStage.Evacuate => "03 / PATIO · Cruza al punto de evacuación",
                    MissionStage.Success => "Evacuación completada",
                    MissionStage.Failure => "Misión fallida",
                    _ => "01 / ACCESO · Avanza y activa el mecanismo"
                };
                if (!mission.Finished && mission.Remaining <= 0)
                    objective.text += "  ·  " + Mathf.CeilToInt(Vector3.Distance(player.transform.position, mission.ObjectivePosition)) + " m";
                if (mission.CheckpointActive) objective.text += "\nCheckpoint alcanzado";
                result.text = mission.Stage == MissionStage.Success ? "MISIÓN COMPLETADA\nHas alcanzado el punto seguro." : "EL EQUIPO HA CAÍDO\nRepite la etapa o vuelve al inicio.";
                retry.interactable = session.Runner.IsServer;
            }
            interaction.text = "1 / 2 cambiar arma · R recargar · Esc menú";
            if (mission != null && mission.Object != null && mission.Object.IsValid &&
                mission.InteractionLabel != null && Vector3.Distance(player.transform.position, mission.ObjectivePosition) < 2.5f)
            {
                interaction.text = "E · " + mission.InteractionLabel;
                return;
            }
            var pickup = MissionDirector.FindNearbyPickup(player.transform.position);
            if (pickup == null) return;
            if (pickup.Ammo != AmmoSupply.None)
                interaction.text = pickup.Uses > 0 ? "E · Reponer reserva  /  " + pickup.Label + "\nCargas: " + pickup.Uses :
                    pickup.Label + " · Agotada";
            else if (pickup.IsMedkit)
                interaction.text = "E · Recoger botiquín";
            else
                interaction.text = "E · Recoger " + pickup.Label + "  /  Tier " + LoadoutRules.Tier(pickup.Weapon) +
                    "\nSustituye " + LoadoutRules.Name(weapon.Id).ToLowerInvariant() + " · 1 / 2 para elegir";
        }

        private static string SlotLabel(int slot, WeaponId weapon, bool equipped) =>
            (equipped ? "<color=#FFC16B>[" : "") + slot + "  " + LoadoutRules.Name(weapon).ToUpperInvariant() +
            (equipped ? "]</color>" : "");
    }
}
