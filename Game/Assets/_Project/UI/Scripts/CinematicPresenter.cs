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
                Play(intro, "El acceso está bloqueado.\nActiva el mecanismo y cruza hacia el punto seguro.");
                return;
            }
            var mission = FindFirstObjectByType<MissionDirector>();
            if (mission == null || mission.Object == null || !mission.Object.IsValid) return;
            if (mission.Stage != MissionStage.Success) outroSeen = false;
            if (mission.Stage == MissionStage.Success && !outroSeen && !Playing)
            {
                outroSeen = true;
                Play(outro, "Ruta despejada.\nEl equipo alcanza el punto seguro.");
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
