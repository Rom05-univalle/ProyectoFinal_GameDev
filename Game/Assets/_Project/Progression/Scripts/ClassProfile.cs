using System;
using LineaDeRuptura.Networking;
using UnityEngine;

namespace LineaDeRuptura.Progression
{
    public static class ClassProfile
    {
        public const int NormalSuccessCoins = 200;
        public const int HardSuccessCoins = 200;
        public const int MedicalKitPrice = 150;
        private const string SelectedKey = "campaign.operator";
        private const string NameKey = "campaign.player-name";
        private const string ProgressKey = "campaign.operator-progress.v1.";

        public static string PlayerName
        {
            get => SanitizeName(PlayerPrefs.GetString(NameKey, ""));
            set
            {
                PlayerPrefs.SetString(NameKey, SanitizeName(value));
                PlayerPrefs.Save();
            }
        }

        public static string SanitizeName(string raw)
        {
            if (string.IsNullOrWhiteSpace(raw)) return "Operador";
            string trimmed = raw.Trim();
            return trimmed.Length > 14 ? trimmed.Substring(0, 14) : trimmed;
        }

        [Serializable]
        private struct Progress
        {
            public int credits;
            public int version;
            public int level;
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
            OperatorClass.Scout => "Bombero",
            _ => "Granadero"
        };

        public static int Credits(OperatorClass selection) => Read(selection).credits;

        public static bool HasMedicalKit => Level(OperatorClass.Medic) > 0;

        public static int Level(OperatorClass selection) => Read(selection).level;

        public static int GrenadierLevel => Level(OperatorClass.Combatant);

        internal static int AwardResult(OperatorClass selection, int points, string receipt)
        {
            var progress = Read(selection);
            if (string.IsNullOrEmpty(receipt) || progress.lastReward == receipt) return 0;
            int reward = Math.Min(int.MaxValue - progress.credits, Math.Clamp(points, 0, NormalSuccessCoins));
            progress.credits += reward;
            progress.lastReward = receipt;
            Write(selection, progress);
            return reward;
        }

        public static bool TryBuyGrenadierLevel() => TryBuy(OperatorClass.Combatant, GrenadierLevel + 1);

        public static bool TryBuy(OperatorClass selection, int requestedLevel)
        {
            var progress = Read(selection);
            if (requestedLevel != progress.level + 1 || !GrenadierLevels.TryPurchase(progress.level, progress.credits,
                    out var level, out var credits)) return false;
            progress.level = level;
            if (selection == OperatorClass.Combatant) progress.grenadierLevel = level;
            if (selection == OperatorClass.Medic) progress.medicalKit = true;
            progress.credits = credits;
            Write(selection, progress);
            return true;
        }

        public static bool TryBuyMedicalKit(OperatorClass selection)
        {
            return selection == OperatorClass.Medic && TryBuy(selection, 1);
        }

        private static string Key(OperatorClass selection) => ProgressKey + (int)selection;

        private static Progress Read(OperatorClass selection)
        {
            string json = PlayerPrefs.GetString(Key(selection));
            if (string.IsNullOrEmpty(json)) return default;
            Progress progress;
            try { progress = JsonUtility.FromJson<Progress>(json); }
            catch (ArgumentException)
            {
                string backup = PlayerPrefs.GetString(Key(selection) + ".backup");
                try { progress = string.IsNullOrEmpty(backup) ? default : JsonUtility.FromJson<Progress>(backup); }
                catch (ArgumentException) { progress = default; }
                Debug.LogWarning("Perfil de clase ilegible. Se recuperó el último saldo disponible.");
                PlayerPrefs.SetString(Key(selection) + ".invalid", json);
                Write(selection, progress, false);
            }
            if (progress.version < 2)
                progress.level = selection == OperatorClass.Combatant ? progress.grenadierLevel :
                    selection == OperatorClass.Medic && progress.medicalKit ? 1 : 0;
            progress.level = GrenadierLevels.Clamp(progress.level);
            progress.credits = Math.Max(0, progress.credits);
            return progress;
        }

        private static void Write(OperatorClass selection, Progress progress, bool backup = true)
        {
            if (backup && PlayerPrefs.HasKey(Key(selection))) PlayerPrefs.SetString(Key(selection) + ".backup", PlayerPrefs.GetString(Key(selection)));
            if (backup) progress.version = 2;
            PlayerPrefs.SetString(Key(selection), JsonUtility.ToJson(progress));
            PlayerPrefs.Save();
        }
    }
}
