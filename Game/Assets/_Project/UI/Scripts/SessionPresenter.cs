using Fusion;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Player;
using UnityEngine;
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
        [SerializeField] private InputField room;
        [SerializeField] private Button solo;
        [SerializeField] private Button host;
        [SerializeField] private Button join;
        [SerializeField] private Button resume;
        [SerializeField] private Button leave;
        [SerializeField] private Text objective;
        [SerializeField] private Text interaction;
        [SerializeField] private GameObject resultPanel;
        [SerializeField] private Text result;
        [SerializeField] private Button retry;
        [SerializeField] private Button resultLeave;
        [SerializeField] private Toggle hard;
        [SerializeField] private Toggle startMachete;
        [SerializeField] private CinematicPresenter cinematics;
        [SerializeField] private GameObject characterPreview;
        private bool wasFinished;

        private void Awake()
        {
            solo.onClick.AddListener(StartSolo);
            host.onClick.AddListener(StartHost);
            join.onClick.AddListener(Join);
            resume.onClick.AddListener(Resume);
            leave.onClick.AddListener(Leave);
            retry.onClick.AddListener(Retry);
            resultLeave.onClick.AddListener(Leave);
        }

        private async void StartSolo() { session.HardDifficulty = hard.isOn; session.InitialSlot = startMachete.isOn ? 1 : 0; await session.StartSession(GameMode.Single, "Individual"); }
        private async void StartHost() { session.HardDifficulty = hard.isOn; session.InitialSlot = startMachete.isOn ? 1 : 0; await session.StartSession(GameMode.Host, room.text); }
        private async void Join() => await session.StartSession(GameMode.Client, room.text);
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
            menu.SetActive((!active || !input.Captured) && !finished && !cinematic);
            hud.SetActive(active && !cinematic && !finished);
            resultPanel.SetActive(finished && !cinematic);
            characterPreview.SetActive(!active);
            status.text = session.Status;
            solo.interactable = host.interactable = join.interactable = !session.Busy && !active;
            resume.gameObject.SetActive(active);
            leave.gameObject.SetActive(active);
            if (!active) return;
            var vitals = player.GetComponent<PlayerVitals>();
            var combat = player.GetComponent<PlayerCombat>();
            var weapon = combat.Equipped;
            resources.text = "SALUD  " + Mathf.CeilToInt(vitals.Health) + "   /   RESISTENCIA  " + Mathf.CeilToInt(player.Stamina) +
                "\n" + weapon.Id + "   " + weapon.Magazine + " / " + weapon.Reserve + "   ·   BOTIQUINES " + vitals.Medkits +
                (combat.Reloading ? "\nRecargando..." : vitals.Healing ? "\nUsando botiquín..." : "");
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
            interaction.text = "1 / 2 cambiar arma · R recargar · H botiquín · Esc menú";
            if (mission != null && mission.Object != null && mission.Object.IsValid &&
                mission.InteractionLabel != null && Vector3.Distance(player.transform.position, mission.ObjectivePosition) < 2.5f)
            {
                interaction.text = "E · " + mission.InteractionLabel;
                return;
            }
            foreach (var pickup in FindObjectsByType<WorldPickup>(FindObjectsSortMode.None))
            {
                if (!pickup.Ready) continue;
                if (Vector3.Distance(pickup.transform.position, player.transform.position) < 2.3f)
                { interaction.text = "E · Recoger " + pickup.Label + (pickup.IsMedkit ? "\nH · Usar botiquín" : "\nSe sustituye el arma equipada"); break; }
            }
        }
    }
}
