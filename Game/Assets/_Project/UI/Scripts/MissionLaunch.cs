using System.Collections;
using Fusion;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Progression;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class MissionLaunch : MonoBehaviour
    {
        private const double MinimumLoadingSeconds = 5;

        public readonly struct Request
        {
            public readonly GameMode Mode;
            public readonly string Room;
            public readonly bool Hard;
            public readonly int InitialSlot;
            public readonly OperatorClass Operator;
            public readonly MissionId Mission;

            public Request(GameMode mode, string room, bool hard, int initialSlot = 0,
                OperatorClass selection = default, MissionId mission = MissionId.Mission01_AbrirPaso)
            {
                Mode = mode;
                Room = room;
                Hard = hard;
                InitialSlot = initialSlot;
                Operator = selection;
                Mission = mission;
            }
        }

        public static Request? Pending { get; set; }
        public static Request? ReturningToPreparation { get; set; }
        public static string Notice { get; set; }
        private static bool commandLineRead;
        [SerializeField] private Slider progress;
        [SerializeField] private Text missionSector;
        [SerializeField] private Text missionTitle;
        [SerializeField] private Text missionSummary;
        [SerializeField] private Text tacticalTip;
        [SerializeField] private RawImage missionArt;
        [SerializeField] private Texture[] missionCovers;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetLaunchState()
        {
            Pending = null;
            ReturningToPreparation = null;
            Notice = null;
            commandLineRead = false;
        }

        public static Request? FromCommandLine()
        {
            if (commandLineRead) return null;
            commandLineRead = true;
            string mode = null;
            string room = null;
            MissionId mission = MissionId.Mission01_AbrirPaso;
            foreach (var argument in System.Environment.GetCommandLineArgs())
            {
                if (argument.StartsWith("--mvp-mode=")) mode = argument.Substring(11);
                if (argument.StartsWith("--mvp-room=")) room = argument.Substring(11);
                if (argument.StartsWith("--mvp-mission=")) mission = MissionCatalog.ParseOrDefault(argument.Substring(14));
            }
            if (string.IsNullOrWhiteSpace(room)) room = MissionCatalog.Get(mission).DefaultRoomCode;
            return mode switch
            {
                "solo" => new Request(GameMode.Single, room, false, selection: ClassProfile.Selected, mission: mission),
                "host" => new Request(GameMode.Host, room, false, mission: mission),
                "client" => new Request(GameMode.Client, room, false, mission: mission),
                _ => null
            };
        }

        private IEnumerator Start()
        {
            if (!Pending.HasValue)
            {
                SceneManager.LoadScene("MainMenu");
                yield break;
            }
            var definition = MissionCatalog.Get(Pending.Value.Mission);
            ApplyLoadingPresentation(definition);
            if (!Application.CanStreamedLevelBeLoaded(definition.SceneName))
            {
                Notice = "La misión «" + definition.Title + "» aún no está incluida en Build Settings.";
                Pending = null;
                SceneManager.LoadScene("MainMenu");
                yield break;
            }
            yield return null;
            double earliestActivation = Time.realtimeSinceStartupAsDouble + MinimumLoadingSeconds;
            var operation = SceneManager.LoadSceneAsync(definition.SceneName);
            operation.allowSceneActivation = false;
            while (operation.progress < 0.9f || Time.realtimeSinceStartupAsDouble < earliestActivation)
            {
                if (progress != null) progress.value = Mathf.Clamp01(operation.progress / 0.9f);
                yield return null;
            }
            if (progress != null) progress.value = 1f;
            operation.allowSceneActivation = true;
            yield return operation;
        }

        private void ApplyLoadingPresentation(MissionDefinition definition)
        {
            if (missionSector != null) missionSector.text = definition.SectorHeader;
            if (missionTitle != null) missionTitle.text = definition.Title.ToUpperInvariant();
            if (missionSummary != null) missionSummary.text = definition.ShortSummary;
            if (tacticalTip != null) tacticalTip.text = MissionCatalog.TacticalTip(definition.Id);
            int idx = (int)definition.Id;
            if (missionArt != null && missionCovers != null && idx >= 0 && idx < missionCovers.Length && missionCovers[idx] != null)
                missionArt.texture = missionCovers[idx];
        }
    }
}
