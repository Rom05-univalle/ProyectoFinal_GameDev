using Fusion;
using LineaDeRuptura.Audio;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Progression;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class FrontEnd : MonoBehaviour
    {
        [SerializeField] private GameObject home;
        [SerializeField] private GameObject preparation;
        [SerializeField] private GameObject levelSelection;
        [SerializeField] private Button availableLevel;
        [SerializeField] private Button secondLevel;
        [SerializeField] private Button thirdLevel;
        [SerializeField] private Button fourthLevel;
        [SerializeField] private Button fifthLevel;
        [SerializeField] private Button levelBack;
        [SerializeField] private GameObject roomFields;
        [SerializeField] private Text mode;
        [SerializeField] private Text status;
        [SerializeField] private InputField room;
        [SerializeField] private Toggle hard;
        [SerializeField] private Toggle startMachete;
        [SerializeField] private Button solo;
        [SerializeField] private Button cooperative;
        [SerializeField] private Button back;
        [SerializeField] private Button launch;
        [SerializeField] private Button join;
        [SerializeField] private Button quit;
        [SerializeField] private LobbyMenu lobby;
        [SerializeField] private GameObject cover;
        [SerializeField] private ClassMenu classes;
        [SerializeField] private Button homeClasses;
        [SerializeField] private Button operationClasses;
        [SerializeField] private Button preparationClasses;
        [SerializeField] private Text activeClass;
        [SerializeField] private Text startingEquipment;
        [SerializeField] private Text operationMode;
        [SerializeField] private OptionsMenu options;
        [SerializeField] private Button openOptions;
        [Header("Player Profile & Difficulty Selector")]
        [SerializeField] private InputField playerNameInput;
        [SerializeField] private GameObject difficultySelectorGroup;
        [SerializeField] private Button normalDifficultyButton;
        [SerializeField] private Button hardDifficultyButton;
        [SerializeField] private Text difficultyExplanation;
        [Header("Multimission Presentation")]
        [SerializeField] private Texture[] missionCovers;
        [SerializeField] private RawImage levelPreviewArt;
        [SerializeField] private Text levelPreviewSector;
        [SerializeField] private Text levelPreviewTitle;
        [SerializeField] private Text levelPreviewRoute;
        [SerializeField] private RawImage[] preparationArts;
        [SerializeField] private Text[] preparationSectors;
        [SerializeField] private Text[] preparationTitles;
        [SerializeField] private Text[] preparationSummaries;

        private static readonly Color ActiveChoiceBg = new Color(0.62f, 0.16f, 0.22f, 0.96f);
        private static readonly Color InactiveChoiceBg = new Color32(43, 44, 46, 235);
        private bool online;
        private bool hardSelected;
        private bool launching;
        private Button homeSelection;
        private GameObject classReturn;
        private MissionId selectedMission = MissionId.Mission01_AbrirPaso;
        private MissionId previewedMission = MissionId.Mission01_AbrirPaso;

        private void Awake()
        {
            solo.onClick.AddListener(() => SelectCampaign(false));
            cooperative.onClick.AddListener(() => SelectCampaign(true));
            availableLevel.onClick.AddListener(() => SelectMission(MissionId.Mission01_AbrirPaso));
            BindLevelPreview(availableLevel, MissionId.Mission01_AbrirPaso);
            if (secondLevel != null)
            {
                secondLevel.onClick.AddListener(() => SelectMission(MissionId.Mission02_AvenidaCortada));
                BindLevelPreview(secondLevel, MissionId.Mission02_AvenidaCortada);
            }
            if (thirdLevel != null)
            {
                thirdLevel.onClick.AddListener(() => SelectMission(MissionId.Mission03_LineaSubterranea));
                BindLevelPreview(thirdLevel, MissionId.Mission03_LineaSubterranea);
            }
            if (fourthLevel != null)
            {
                fourthLevel.onClick.AddListener(() => SelectMission(MissionId.Mission04_ViaductoRoto));
                BindLevelPreview(fourthLevel, MissionId.Mission04_ViaductoRoto);
            }
            if (fifthLevel != null)
            {
                fifthLevel.onClick.AddListener(() => SelectMission(MissionId.Mission05_NucleoLaboratorio));
                BindLevelPreview(fifthLevel, MissionId.Mission05_NucleoLaboratorio);
            }
            levelBack.onClick.AddListener(ShowHome);
            back.onClick.AddListener(() => { if (online) ShowHome(); else ShowLevels(); });
            launch.onClick.AddListener(() => Launch(online ? GameMode.Host : GameMode.Single));
            join.onClick.AddListener(() => Launch(GameMode.Client));
            openOptions.onClick.AddListener(options.Open);
            quit.onClick.AddListener(Quit);
            homeClasses.onClick.AddListener(() => OpenClasses(home));
            operationClasses.onClick.AddListener(() => OpenClasses(levelSelection));
            preparationClasses.onClick.AddListener(() => OpenClasses(preparation));
            if (lobby != null) lobby.OpenClassesRequested += () => OpenClasses(lobby.gameObject);
            classes.Back += CloseClasses;
            if (startingEquipment == null && preparation != null)
            {
                var found = preparation.transform.Find("Starting equipment");
                if (found != null) startingEquipment = found.GetComponent<Text>();
            }
            if (normalDifficultyButton != null)
                normalDifficultyButton.onClick.AddListener(() => SetDifficulty(false));
            if (hardDifficultyButton != null)
                hardDifficultyButton.onClick.AddListener(() => SetDifficulty(true));
            if (hard != null) hard.gameObject.SetActive(false);
            if (startMachete != null) startMachete.gameObject.SetActive(false);
            if (playerNameInput != null)
            {
                playerNameInput.characterLimit = 14;
                playerNameInput.SetTextWithoutNotify(ClassProfile.PlayerName);
                playerNameInput.onEndEdit.AddListener(SavePlayerName);
            }
            room.onValueChanged.AddListener(UpdateJoin);
            status.text = MissionLaunch.Notice;
            if (!string.IsNullOrWhiteSpace(MissionLaunch.Notice)) GameAudio.PlayUi(AudioCue.Error);
            MissionLaunch.Notice = null;
            homeSelection = solo;
            RefreshLevelButtons();
        }

        private void SavePlayerName(string raw)
        {
            ClassProfile.PlayerName = raw;
            if (playerNameInput != null)
                playerNameInput.SetTextWithoutNotify(ClassProfile.PlayerName);
        }

        private void BindLevelPreview(Button button, MissionId id)
        {
            if (button == null) return;
            var trigger = button.GetComponent<EventTrigger>();
            if (trigger == null) trigger = button.gameObject.AddComponent<EventTrigger>();
            AddTriggerEntry(trigger, EventTriggerType.PointerEnter, () => UpdateLevelPreview(id));
            AddTriggerEntry(trigger, EventTriggerType.Select, () => UpdateLevelPreview(id));
        }

        private static void AddTriggerEntry(EventTrigger trigger, EventTriggerType type, UnityEngine.Events.UnityAction action)
        {
            var entry = new EventTrigger.Entry { eventID = type };
            entry.callback.AddListener(_ => action());
            trigger.triggers.Add(entry);
        }

        private void RefreshLevelButtons()
        {
            ConfigureLevelButton(availableLevel, MissionId.Mission01_AbrirPaso);
            ConfigureLevelButton(secondLevel, MissionId.Mission02_AvenidaCortada);
            ConfigureLevelButton(thirdLevel, MissionId.Mission03_LineaSubterranea);
            ConfigureLevelButton(fourthLevel, MissionId.Mission04_ViaductoRoto);
            ConfigureLevelButton(fifthLevel, MissionId.Mission05_NucleoLaboratorio);
        }

        private static void ConfigureLevelButton(Button button, MissionId id)
        {
            if (button == null) return;
            var def = MissionCatalog.Get(id);
            bool available = MissionCatalog.IsSceneAvailable(id);
            button.interactable = available;
            var label = button.GetComponentInChildren<Text>();
            if (label != null)
                label.text = available
                    ? def.Code + "   " + def.Title.ToUpperInvariant()
                    : def.Code + "   EN DESARROLLO";
        }

        private void Start()
        {
            var liveRunner = Networking.LobbyTravel.Runner != null && Networking.LobbyTravel.Runner.IsRunning
                ? Networking.LobbyTravel.Runner
                : FindAnyObjectByType<NetworkRunner>();
            if (liveRunner != null && liveRunner.IsRunning && liveRunner.GameMode != GameMode.Single && lobby != null)
            {
                cover.SetActive(false);
                home.SetActive(false);
                preparation.SetActive(false);
                levelSelection.SetActive(false);
                online = true;
                selectedMission = Networking.LobbyTravel.Mission;
                hardSelected = Networking.LobbyTravel.Hard;
                lobby.ResumeFromMission(liveRunner);
                EventSystem.current?.SetSelectedGameObject(null);
                return;
            }
            if (MissionLaunch.ReturningToPreparation is { } previous)
            {
                MissionLaunch.ReturningToPreparation = null;
                online = true;
                selectedMission = previous.Mission;
                room.text = previous.Room;
                hardSelected = previous.Hard;
                Prepare();
                return;
            }
            if (MissionLaunch.FromCommandLine() is { } request)
            {
                if (request.Mode == GameMode.Single) BeginLoading(request);
                else OpenLobby(request);
                return;
            }
            ShowHome();
        }

        private void ShowHome()
        {
            cover.SetActive(true);
            home.SetActive(true);
            preparation.SetActive(false);
            levelSelection.SetActive(false);
            if (playerNameInput != null)
                playerNameInput.SetTextWithoutNotify(ClassProfile.PlayerName);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void SelectCampaign(bool network)
        {
            online = network;
            homeSelection = network ? cooperative : solo;
            status.text = "";
            // Cooperative goes directly to room creation / join; only the host chooses the mission inside the lobby.
            if (online) Prepare();
            else ShowLevels();
        }

        private void ShowLevels()
        {
            cover.SetActive(false);
            home.SetActive(false);
            preparation.SetActive(false);
            levelSelection.SetActive(true);
            operationMode.text = "INDIVIDUAL";
            RefreshLevelButtons();
            UpdateLevelPreview(selectedMission);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void SelectMission(MissionId id)
        {
            if (!MissionCatalog.IsSceneAvailable(id)) return;
            selectedMission = id;
            UpdateLevelPreview(id);
            Prepare();
        }

        private void UpdateLevelPreview(MissionId id)
        {
            previewedMission = id;
            var def = MissionCatalog.Get(id);
            if (levelPreviewSector != null) levelPreviewSector.text = def.SectorHeader;
            if (levelPreviewTitle != null) levelPreviewTitle.text = def.Title;
            if (levelPreviewRoute != null) levelPreviewRoute.text = def.RouteDescription;
            var tex = CoverFor(id);
            if (levelPreviewArt != null && tex != null) levelPreviewArt.texture = tex;
        }

        private Texture CoverFor(MissionId id)
        {
            if (missionCovers == null || missionCovers.Length == 0) return null;
            int idx = (int)id;
            if (idx >= 0 && idx < missionCovers.Length && missionCovers[idx] != null) return missionCovers[idx];
            return missionCovers[0];
        }

        private void Prepare()
        {
            cover.SetActive(false);
            home.SetActive(false);
            levelSelection.SetActive(false);
            preparation.SetActive(true);
            roomFields.SetActive(online);
            if (difficultySelectorGroup != null) difficultySelectorGroup.SetActive(!online);
            if (online) ApplyCoopPreparationCard();
            else ApplyPreparationMission(MissionCatalog.Get(selectedMission));
            UpdateDifficulty();
            launch.GetComponentInChildren<Text>().text = online ? "CREAR SALA" : "INICIAR MISIÓN";
            mode.text = online ? "COOPERATIVO  ·  SALA EN LÍNEA" : "INDIVIDUAL";
            activeClass.text = online
                ? "Operador: " + ClassProfile.PlayerName + "  ·  Clase y misión en sala"
                : "Operador: " + ClassProfile.PlayerName + "  ·  " + ClassProfile.Label(ClassProfile.Selected);
            if (startingEquipment != null)
            {
                if (online)
                {
                    startingEquipment.text = "Equipo inicial  ·  Según clase elegida en sala";
                }
                else
                {
                    var op = ClassProfile.Selected;
                    string gear = op == Networking.OperatorClass.Scout ? "Pistola y hacha de rescate"
                        : (op == Networking.OperatorClass.Technician && ClassProfile.Level(op) >= 4) ? "Fusil Tier 2 y machete"
                        : "Pistola y machete";
                    startingEquipment.text = "Equipo inicial  ·  " + gear;
                }
            }
            UpdateJoin(room.text);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void ApplyCoopPreparationCard()
        {
            if (preparationSectors != null)
                foreach (var label in preparationSectors)
                    if (label != null) label.text = "COOPERATIVO  /  HASTA 4 JUGADORES";
            if (preparationTitles != null)
                foreach (var label in preparationTitles)
                    if (label != null) label.text = "Sala de escuadrón";
            if (preparationSummaries != null)
                foreach (var label in preparationSummaries)
                    if (label != null) label.text = "Crea una sala con código o únete a un amigo. El anfitrión elige misión y dificultad en sala.";
            var tex = CoverFor(selectedMission);
            if (preparationArts != null && tex != null)
                foreach (var art in preparationArts)
                    if (art != null) art.texture = tex;
            if (room != null && room.placeholder is Text placeholder)
                placeholder.text = "Ej. ESCUADRON01";
        }

        private void ApplyPreparationMission(MissionDefinition def)
        {
            if (preparationSectors != null)
                foreach (var label in preparationSectors)
                    if (label != null) label.text = def.SectorHeader;
            if (preparationTitles != null)
                for (int i = 0; i < preparationTitles.Length; i++)
                    if (preparationTitles[i] != null)
                        preparationTitles[i].text = i == 0 ? def.Title.ToUpperInvariant() : def.Title;
            if (preparationSummaries != null)
                for (int i = 0; i < preparationSummaries.Length; i++)
                    if (preparationSummaries[i] != null)
                        preparationSummaries[i].text = i == 0 ? def.RouteDescription : def.ShortSummary;
            var tex = CoverFor(def.Id);
            if (preparationArts != null && tex != null)
                foreach (var art in preparationArts)
                    if (art != null) art.texture = tex;
            if (room != null && room.placeholder is Text placeholder)
                placeholder.text = "Ej. " + def.DefaultRoomCode;
        }

        private void SetDifficulty(bool isHard)
        {
            hardSelected = isHard;
            if (hard != null) hard.SetIsOnWithoutNotify(isHard);
            UpdateDifficulty();
        }

        private void UpdateDifficulty()
        {
            StyleDiffButton(normalDifficultyButton, !hardSelected);
            StyleDiffButton(hardDifficultyButton, hardSelected);
            if (difficultyExplanation != null)
            {
                difficultyExplanation.text = hardSelected
                    ? "DIFÍCIL: Sin checkpoints. Si todo el equipo cae, la misión se reinicia desde el comienzo."
                    : "NORMAL: Checkpoints activos por sector. Si el equipo cae, reaparecen en el último punto guardado conservando su equipo.";
            }
        }

        private static void StyleDiffButton(Button button, bool active)
        {
            if (button == null) return;
            if (!QuarantineChoice.Apply(button, active) && button.image != null)
                button.image.color = active ? ActiveChoiceBg : InactiveChoiceBg;
            var txt = button.GetComponentInChildren<Text>(true);
            if (txt != null)
                txt.color = active ? new Color(0.98f, 0.98f, 0.98f, 1f) : new Color(0.75f, 0.77f, 0.80f, 0.88f);
        }

        private void UpdateJoin(string code)
        {
            bool hasCode = !string.IsNullOrWhiteSpace(code);
            join.interactable = online && hasCode;
            launch.interactable = !online || hasCode;
        }

        private void Update()
        {
            if (options.gameObject.activeSelf)
            {
                if (Keyboard.current?.escapeKey.wasPressedThisFrame == true) options.Close();
                return;
            }
            if (classes.gameObject.activeSelf && Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                classes.GoBack();
                return;
            }
            if (lobby.gameObject.activeSelf && Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                lobby.Leave();
                return;
            }
            if ((preparation.activeSelf || levelSelection.activeSelf) &&
                Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                GameAudio.PlayUi(AudioCue.Back);
                if (preparation.activeSelf && !online) ShowLevels();
                else ShowHome();
                return;
            }
            var events = EventSystem.current;
            if (launching || events == null || events.currentSelectedGameObject != null ||
                !(events.currentInputModule is InputSystemUIInputModule inputModule)) return;
            var move = inputModule.move?.action;
            if (move == null || !move.WasPerformedThisFrame() || move.ReadValue<Vector2>().sqrMagnitude < 0.16f)
                return;

            var first = classes.gameObject.activeSelf ? classes.FirstAction :
                lobby.gameObject.activeSelf ? lobby.FirstAction :
                preparation.activeSelf ? (launch.interactable ? launch : back) :
                levelSelection.activeSelf ? availableLevel : homeSelection;
            events.SetSelectedGameObject(first.gameObject);
        }

        private void OpenClasses(GameObject from)
        {
            classReturn = from;
            from.SetActive(false);
            cover.SetActive(false);
            if (lobby != null && from == lobby.gameObject)
                classes.OpenForLobby(lobby.LocalClass, op => lobby.SelectClassFromMenu(op));
            else
                classes.OpenForSolo();
            classes.gameObject.SetActive(true);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void CloseClasses()
        {
            classes.gameObject.SetActive(false);
            if (lobby != null && classReturn == lobby.gameObject)
            {
                lobby.gameObject.SetActive(true);
                lobby.SyncLocalProfile();
                EventSystem.current?.SetSelectedGameObject(null);
                return;
            }
            if (classReturn == preparation) Prepare();
            else if (classReturn == levelSelection) ShowLevels();
            else ShowHome();
        }

        private void Launch(GameMode gameMode)
        {
            if (gameMode != GameMode.Single && string.IsNullOrWhiteSpace(room.text)) return;
            if (playerNameInput != null) SavePlayerName(playerNameInput.text);
            var request = new MissionLaunch.Request(gameMode, room.text.Trim(), hardSelected,
                0, ClassProfile.Selected, selectedMission);
            if (gameMode == GameMode.Single) BeginLoading(request);
            else OpenLobby(request);
        }

        private async void OpenLobby(MissionLaunch.Request request)
        {
            online = true;
            cover.SetActive(false);
            home.SetActive(false);
            levelSelection.SetActive(false);
            preparation.SetActive(false);
            EventSystem.current?.SetSelectedGameObject(null);
            await lobby.Open(request);
        }

        private void BeginLoading(MissionLaunch.Request request)
        {
            if (launching) return;
            launching = true;
            MissionLaunch.Pending = request;
            SceneManager.LoadScene("MissionLoading");
        }

        private static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
