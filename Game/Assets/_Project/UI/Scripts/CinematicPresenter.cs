using LineaDeRuptura.Missions;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Player;
using Unity.Cinemachine;
using UnityEngine;
using UnityEngine.Playables;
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
        private Fusion.NetworkRunner previousRunner;
        private bool introSeen;
        private bool outroSeen;
        private PlayableDirector active;
        public bool Playing => active != null;
        public bool SuccessPresented => outroSeen && !Playing;

        private void Awake()
        {
            intro.stopped += Finish;
            outro.stopped += Finish;
            captions.SetActive(false);
        }

        private void Update()
        {
            if (session.Runner != previousRunner)
            {
                previousRunner = session.Runner;
                introSeen = outroSeen = false;
                if (active != null) active.Stop();
            }
            if (session.LocalPlayer == null) return;
            if (!introSeen)
            {
                introSeen = true;
                Play(intro, "ABRIR PASO\nDespiertas en un acceso industrial.");
                return;
            }
            if (active == intro && intro.time >= 2.1)
                caption.text = "La compuerta está cerrada.\nBusca el panel al otro lado del pasillo.";
            var mission = FindFirstObjectByType<MissionDirector>();
            if (mission == null || mission.Object == null || !mission.Object.IsValid) return;
            if (mission.Stage != MissionStage.Success) outroSeen = false;
            if (mission.Stage == MissionStage.Success && !outroSeen && !Playing)
            {
                outroSeen = true;
                Play(outro, "MISIÓN COMPLETADA\nLa persiana cerró. El corredor está despejado.");
            }
        }

        private void Play(PlayableDirector director, string text)
        {
            active = director;
            input.Capture(false);
            brain.enabled = false;
            caption.text = text;
            captions.SetActive(true);
            director.time = 0;
            director.Play();
        }

        private void Finish(PlayableDirector director)
        {
            if (active != director) return;
            active = null;
            captions.SetActive(false);
            brain.enabled = true;
            var mission = FindFirstObjectByType<MissionDirector>();
            input.Capture(session.LocalPlayer != null && mission != null && mission.Object != null &&
                mission.Object.IsValid && !mission.Finished);
        }
    }
}
