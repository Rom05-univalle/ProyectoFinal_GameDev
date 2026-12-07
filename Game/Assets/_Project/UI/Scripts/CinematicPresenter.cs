using LineaDeRuptura.Missions;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Player;
using Unity.Cinemachine;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Playables;
using UnityEngine.Timeline;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class CinematicPresenter : MonoBehaviour
    {
        [SerializeField] private GameSession session;
        [SerializeField] private LocalInputReader input;
        [SerializeField] private CinemachineBrain brain;
        [SerializeField] private PlayableDirector intro;
        [SerializeField] private PlayableDirector outro;
        [SerializeField] private GameObject captions;
        [SerializeField] private Text caption;
        [SerializeField] private string introTitle = "ABRIR PASO";
        [SerializeField, TextArea] private string introLine1 = "Inserción abortada por tormenta. El helicóptero no puede sostener posición sobre el distrito.";
        [SerializeField, TextArea] private string introLine2 = "Crucen el complejo industrial hacia la avenida y bajen al metro.\nBusca el panel para abrir la compuerta de acceso.";
        [SerializeField] private double introCue2Time = 4.6;
        [SerializeField] private string outroTitle = "MISIÓN COMPLETADA";
        [SerializeField, TextArea] private string outroLine = "La persiana selló el corredor. Adelante se abre la avenida hacia el metro.";
        [SerializeField] private bool useMissionCatalog = true;
        [SerializeField] private float skipHoldDuration = 0.5f;

        private Fusion.NetworkRunner previousRunner;
        private bool introSeen;
        private bool outroSeen;
        private bool catalogApplied;
        private PlayableDirector active;
        private float skipHold;
        public static bool ActiveIntro { get; private set; }
        public static bool ActiveOutro { get; private set; }
        public bool Playing => active != null;
        public bool SuccessPresented => outroSeen && !Playing;

        private void Awake()
        {
            if (intro != null) intro.stopped += Finish;
            if (outro != null) outro.stopped += Finish;
            if (captions != null) captions.SetActive(false);
            SyncFromMissionCatalog();
        }

        private void SyncFromMissionCatalog()
        {
            if (!useMissionCatalog || catalogApplied) return;
            var mission = FindAnyObjectByType<MissionDirector>();
            if (mission == null) return;
            var def = MissionCatalog.Get(mission.MissionId);
            ConfigureSubtitles(def.IntroTitle, def.IntroLine1, def.IntroLine2, def.IntroCue2Time, def.OutroTitle, def.OutroLine);
            catalogApplied = true;
        }

        private void OnDestroy()
        {
            ActiveIntro = false;
            ActiveOutro = false;
            if (intro != null) intro.stopped -= Finish;
            if (outro != null) outro.stopped -= Finish;
        }

        public void ConfigureSubtitles(string title, string firstLine, string secondLine, double cue2Time, string endTitle, string endLine)
        {
            introTitle = title;
            introLine1 = firstLine;
            introLine2 = secondLine;
            introCue2Time = cue2Time;
            outroTitle = endTitle;
            outroLine = endLine;
        }

        private void Update()
        {
            if (session.Runner != previousRunner)
            {
                previousRunner = session.Runner;
                introSeen = outroSeen = false;
                skipHold = 0f;
                if (active != null) active.Stop();
            }
            if (session.LocalPlayer == null) return;
            if (!introSeen)
            {
                SyncFromMissionCatalog();
                introSeen = true;
                if (intro != null)
                {
                    Play(intro, FormatCaption(introTitle, introLine1));
                    return;
                }
            }
            if (active != null)
            {
                if (active == intro && intro.time >= introCue2Time)
                    caption.text = FormatCaption(null, introLine2);
                UpdateSkip();
            }
            var mission = FindAnyObjectByType<MissionDirector>();
            if (mission == null || mission.Object == null || !mission.Object.IsValid) return;
            if (mission.Stage != MissionStage.Success)
            {
                if (outroSeen && outro != null)
                {
                    foreach (var vcam in outro.GetComponentsInChildren<CinemachineVirtualCameraBase>(true))
                        vcam.gameObject.SetActive(false);
                }
                outroSeen = false;
            }
            if (mission.Stage == MissionStage.Success && !outroSeen && !Playing)
            {
                outroSeen = true;
                if (outro != null)
                    Play(outro, FormatCaption(outroTitle, outroLine));
            }
        }

        private string FormatCaption(string heading, string body)
        {
            string main = string.IsNullOrEmpty(heading) ? body : heading + "\n" + body;
            return CanSkip() ? main + "\n<size=14>Mantén Espacio o Enter para saltar</size>" : main;
        }

        private bool CanSkip() => true;

        private void UpdateSkip()
        {
            if (!CanSkip() || Keyboard.current == null)
            {
                skipHold = 0f;
                return;
            }
            bool held = Keyboard.current.spaceKey.isPressed || Keyboard.current.enterKey.isPressed;
            if (!held)
            {
                skipHold = 0f;
                return;
            }
            skipHold += Time.unscaledDeltaTime;
            if (skipHold >= skipHoldDuration)
            {
                skipHold = 0f;
                var director = active;
                director.time = director.duration;
                director.Evaluate();
                director.Stop();
            }
        }

        private static bool UsesCinemachine(PlayableDirector director)
        {
            if (director == null || !(director.playableAsset is TimelineAsset timeline)) return false;
            foreach (var track in timeline.GetOutputTracks())
                if (track is CinemachineTrack) return true;
            return false;
        }

        private void Play(PlayableDirector director, string text)
        {
            active = director;
            ActiveIntro = director == intro;
            ActiveOutro = director == outro;
            skipHold = 0f;
            input.Capture(false);
            // Keep CinemachineBrain active when the Timeline drives a CinemachineTrack;
            // legacy AnimationTrack camera clips on Main Camera disable the brain during playback.
            brain.enabled = UsesCinemachine(director);
            caption.text = text;
            captions.SetActive(true);
            director.time = 0;
            director.Play();
        }

        private void Finish(PlayableDirector director)
        {
            if (active != director) return;
            active = null;
            ActiveIntro = false;
            ActiveOutro = false;
            skipHold = 0f;
            var mission = FindAnyObjectByType<MissionDirector>();
            bool holdOutroBackdrop = director == outro && mission != null && mission.Object != null &&
                mission.Object.IsValid && mission.Stage == MissionStage.Success && UsesCinemachine(director);
            var vcams = director.GetComponentsInChildren<CinemachineVirtualCameraBase>(true);
            for (int i = 0; i < vcams.Length; i++)
                vcams[i].gameObject.SetActive(holdOutroBackdrop && i == vcams.Length - 1);
            if (captions != null) captions.SetActive(false);
            if (brain != null) brain.enabled = true;
            if (input != null && session != null)
            {
                if (director == intro && session.LocalPlayer != null)
                    input.SetInitialLook(session.LocalPlayer.transform.eulerAngles.y, 6f);
                input.Capture(session.LocalPlayer != null && mission != null && mission.Object != null &&
                    mission.Object.IsValid && !mission.Finished);
            }
        }
    }
}
