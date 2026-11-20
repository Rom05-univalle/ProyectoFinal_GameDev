using System;
using LineaDeRuptura.Networking;
using UnityEngine;

namespace LineaDeRuptura.Progression
{
    public static class ClassProfile
    {
        public const int NormalSuccessCoins = 150;
        public const int HardSuccessCoins = 225;
        public const int MedicalKitPrice = 100;
        private const string SelectedKey = "campaign.operator";
        private const string ProgressKey = "campaign.operator-progress.v1.";

        [Serializable]
        private struct Progress
        {
            public int credits;
            public bool medicalKit;
            public int grenadierLevel;
            public string lastReward;
        }

        public static OperatorClass Selected
        {
            get => (OperatorClass)Mathf.Clamp(PlayerPrefs.GetInt(SelectedKey), 0, LobbyRoom.Capacity - 1);
            set
            {
                if ((int)value >= LobbyRoom.Capacity) return;
                PlayerPrefs.SetInt(SelectedKey, (int)value);
                PlayerPrefs.Save();
            }
        }

        public static string Label(OperatorClass selection) => selection switch
        {
            OperatorClass.Medic => "Médico",
            OperatorClass.Technician => "Fusilero",
            OperatorClass.Scout => "Explorador",
            _ => "Granadero"
        };

        public static int Credits(OperatorClass selection) => Read(selection).credits;

        public static bool HasMedicalKit => Read(OperatorClass.Medic).medicalKit;

        public static int GrenadierLevel => GrenadierLevels.Clamp(Read(OperatorClass.Combatant).grenadierLevel);

        internal static int AwardSuccess(OperatorClass selection, bool hard, string receipt)
        {
            var progress = Read(selection);
            if (string.IsNullOrEmpty(receipt) || progress.lastReward == receipt) return 0;
            int reward = Math.Min(int.MaxValue - progress.credits, hard ? HardSuccessCoins : NormalSuccessCoins);
            progress.credits += reward;
            progress.lastReward = receipt;
            Write(selection, progress);
            return reward;
        }

        public static bool TryBuyGrenadierLevel()
        {
            const OperatorClass selection = OperatorClass.Combatant;
            var progress = Read(selection);
            if (!GrenadierLevels.TryPurchase(progress.grenadierLevel, progress.credits,
                    out var level, out var credits)) return false;
            progress.grenadierLevel = level;
            progress.credits = credits;
            Write(selection, progress);
            return true;
        }

        public static bool TryBuyMedicalKit(OperatorClass selection)
        {
            if (selection != OperatorClass.Medic) return false;
            var progress = Read(selection);
            if (progress.medicalKit || progress.credits < MedicalKitPrice) return false;
            progress.credits -= MedicalKitPrice;
            progress.medicalKit = true;
            Write(selection, progress);
            return true;
        }

        private static string Key(OperatorClass selection) => ProgressKey + (int)selection;

        private static Progress Read(OperatorClass selection)
        {
            string json = PlayerPrefs.GetString(Key(selection));
            if (string.IsNullOrEmpty(json)) return default;
            var progress = JsonUtility.FromJson<Progress>(json);
            progress.credits = Math.Max(0, progress.credits);
            return progress;
        }

        private static void Write(OperatorClass selection, Progress progress)
        {
            PlayerPrefs.SetString(Key(selection), JsonUtility.ToJson(progress));
            PlayerPrefs.Save();
        }
    }
}
