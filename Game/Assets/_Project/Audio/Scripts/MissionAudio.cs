using LineaDeRuptura.Missions;
using UnityEngine;

namespace LineaDeRuptura.Audio
{
    public sealed class MissionAudio : MonoBehaviour
    {
        [SerializeField] private MissionDirector mission;
        [SerializeField] private AudioSource machinery;
        private bool observing;
        private int checkpointSerial;
        private MissionStage stage;

        private void Update()
        {
            if (mission.Object == null || !mission.Object.IsValid) return;
            var next = mission.Stage;
            if (!observing)
            {
                observing = true;
                stage = next;
                checkpointSerial = mission.CheckpointSerial;
            }

            if (checkpointSerial != mission.CheckpointSerial)
            {
                checkpointSerial = mission.CheckpointSerial;
                GameAudio.PlayUi(AudioCue.Checkpoint);
            }

            if (stage != next)
            {
                stage = next;
                if (next == MissionStage.Success) GameAudio.PlayUi(AudioCue.Success);
                if (next == MissionStage.Failure) GameAudio.PlayUi(AudioCue.Failure);
                if (next is MissionStage.Hold or MissionStage.PumpHold or MissionStage.ExtractionHold or
                    MissionStage.Exit or MissionStage.Yard or MissionStage.Evacuate)
                {
                    var session = FindAnyObjectByType<Networking.GameSession>();
                    if (session != null && session.LocalPlayer != null)
                        session.LocalPlayer.GetComponent<PlayerAudio>()?.PlayRallyShout();
                }
            }

            if (machinery != null)
            {
                bool pumpsRunning = next is MissionStage.PowerB or MissionStage.PumpHold or
                    MissionStage.Yard or MissionStage.ExtractionHold or MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success;
                float target = pumpsRunning ? 0.52f : next == MissionStage.PowerA ? 0.12f : 0;
                machinery.volume = Mathf.MoveTowards(machinery.volume, target, Time.unscaledDeltaTime);
                if (target > 0 && !machinery.isPlaying) machinery.Play();
                if (target == 0 && machinery.volume == 0 && machinery.isPlaying) machinery.Stop();
            }
            GameAudio.SetDefense(next is MissionStage.Hold or MissionStage.PumpHold or MissionStage.ExtractionHold);
        }
    }
}
