using System.Collections;
using Fusion;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Progression;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class MissionLaunch : MonoBehaviour
    {
        public readonly struct Request
        {
            public readonly GameMode Mode;
            public readonly string Room;
            public readonly bool Hard;
            public readonly int InitialSlot;
            public readonly OperatorClass Operator;

            public Request(GameMode mode, string room, bool hard, int initialSlot = 0, OperatorClass selection = default)
            {
                Mode = mode;
                Room = room;
                Hard = hard;
                InitialSlot = initialSlot;
                Operator = selection;
            }
        }

        public static Request? Pending { get; set; }
        public static Request? ReturningToPreparation { get; set; }
        public static string Notice { get; set; }
        private static bool commandLineRead;
        [SerializeField] private Slider progress;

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
            string room = "AbrirPaso";
            foreach (var argument in System.Environment.GetCommandLineArgs())
            {
                if (argument.StartsWith("--mvp-mode=")) mode = argument.Substring(11);
                if (argument.StartsWith("--mvp-room=")) room = argument.Substring(11);
            }
            return mode switch
            {
                "solo" => new Request(GameMode.Single, room, false, selection: ClassProfile.Selected),
                "host" => new Request(GameMode.Host, room, false),
                "client" => new Request(GameMode.Client, room, false),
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
            yield return null;
            var operation = SceneManager.LoadSceneAsync("Mission01");
            while (!operation.isDone)
            {
                progress.value = Mathf.Clamp01(operation.progress / 0.9f);
                yield return null;
            }
        }
    }
}
