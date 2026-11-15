using System;
using LineaDeRuptura.Networking;
using UnityEngine;

namespace LineaDeRuptura.Progression
{
    public static class ClassProfile
    {
        public const int SuccessCredits = 100;
        public const int MedicalKitPrice = 100;
        private const string SelectedKey = "campaign.operator";
        private const string ProgressKey = "campaign.operator-progress.v1.";

        [Serializable]
        private struct Progress
        {
            public int credits;
            public bool medicalKit;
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
            OperatorClass.Technician => "Técnica",
            OperatorClass.Scout => "Explorador",
            _ => "Combatiente"
        };

        public static int Credits(OperatorClass selection) => Read(selection).credits;

        public static bool HasMedicalKit => Read(OperatorClass.Medic).medicalKit;

        internal static void AwardSuccess(OperatorClass selection)
        {
            var progress = Read(selection);
            progress.credits = Math.Min(progress.credits, int.MaxValue - SuccessCredits) + SuccessCredits;
            Write(selection, progress);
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
            return string.IsNullOrEmpty(json) ? default : JsonUtility.FromJson<Progress>(json);
        }

        private static void Write(OperatorClass selection, Progress progress)
        {
            PlayerPrefs.SetString(Key(selection), JsonUtility.ToJson(progress));
            PlayerPrefs.Save();
        }
    }
}
