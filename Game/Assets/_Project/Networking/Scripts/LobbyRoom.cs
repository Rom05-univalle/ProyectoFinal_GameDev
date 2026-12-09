using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Progression;
using UnityEngine.SceneManagement;

namespace LineaDeRuptura.Networking
{
    public enum OperatorClass : byte
    {
        Combatant, Medic, Technician, Scout
    }

    public struct LobbyMember : INetworkStruct
    {
        public OperatorClass Class;
        public NetworkBool Ready;
        public int ClassLevel;
        public NetworkString<_16> Name;
    }

    public sealed class LobbyRoom : NetworkBehaviour
    {
        public const int Capacity = 4;

        [Networked, Capacity(Capacity)] public NetworkDictionary<PlayerRef, LobbyMember> Members => default;
        [Networked] public NetworkBool Launching { get; private set; }
        [Networked] public MissionId SelectedMission { get; private set; }
        [Networked] public NetworkBool HardDifficulty { get; private set; }

        public void SetMission(MissionId mission)
        {
            if (!HasStateAuthority || Launching || !MissionCatalog.IsSceneAvailable(mission)) return;
            SelectedMission = mission;
        }

        public void SetDifficulty(bool hard)
        {
            if (!HasStateAuthority || Launching) return;
            HardDifficulty = hard;
        }

        public int CountOf(OperatorClass selection, PlayerRef exclude = default)
        {
            int count = 0;
            foreach (var member in Members)
                if (member.Key != exclude && member.Value.Class == selection) count++;
            return count;
        }

        public bool Available(OperatorClass selection, PlayerRef player) =>
            (int)selection >= 0 && (int)selection < Capacity;

        public bool CanSetReady(PlayerRef player)
        {
            if (Launching || !Members.TryGet(player, out var member)) return false;
            return CountOf(member.Class, player) == 0;
        }

        public bool HasDuplicateClasses()
        {
            foreach (var member in Members)
                if (CountOf(member.Value.Class, member.Key) > 0) return true;
            return false;
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || Launching) return;
            var active = Runner.ActivePlayers;
            foreach (var member in Members)
            {
                bool connected = false;
                foreach (var player in active)
                    if (player == member.Key) { connected = true; break; }
                if (!connected) Members.Remove(member.Key);
            }
            foreach (var player in active)
            {
                if (Members.ContainsKey(player)) continue;
                var assigned = OperatorClass.Combatant;
                string name = $"Jugador {player.PlayerId}";
                int level = ClassProfile.BaseLevel;
                if (LobbyTravel.ReturningToLobby && LobbyTravel.Members.TryGetValue(player, out var saved))
                {
                    assigned = saved.Class;
                    if (!string.IsNullOrWhiteSpace(saved.Name.ToString())) name = saved.Name.ToString();
                    level = ClassProfile.ClampLevel(saved.ClassLevel);
                }
                else
                {
                    for (int index = 0; index < Capacity; index++)
                    {
                        var candidate = (OperatorClass)index;
                        if (CountOf(candidate, player) == 0 && !ReservedForReturningPlayer(candidate))
                        {
                            assigned = candidate;
                            break;
                        }
                    }
                }
                Members.Add(player, new LobbyMember { Class = assigned, Name = name, ClassLevel = level, Ready = false });
            }
        }

        private static bool ReservedForReturningPlayer(OperatorClass selection)
        {
            if (!LobbyTravel.ReturningToLobby) return false;
            foreach (var member in LobbyTravel.Members.Values)
                if (member.Class == selection) return true;
            return false;
        }

        [Rpc(RpcSources.All, RpcTargets.StateAuthority, HostMode = RpcHostMode.SourceIsHostPlayer)]
        public void RPC_Select(OperatorClass selection, int classLevel, NetworkString<_16> playerName, RpcInfo info = default)
        {
            if (Launching || !Members.TryGet(info.Source, out var member) ||
                !Available(selection, info.Source)) return;
            if (member.Class != selection)
            {
                member.Class = selection;
                member.Ready = false;
            }
            member.Name = ClassProfile.SanitizeName(playerName.ToString());
            member.ClassLevel = ClassProfile.ClampLevel(classLevel);
            Members.Set(info.Source, member);
        }

        [Rpc(RpcSources.All, RpcTargets.StateAuthority, HostMode = RpcHostMode.SourceIsHostPlayer)]
        public void RPC_SetProfile(NetworkString<_16> playerName, int classLevel, RpcInfo info = default)
        {
            if (Launching || !Members.TryGet(info.Source, out var member)) return;
            member.Name = ClassProfile.SanitizeName(playerName.ToString());
            member.ClassLevel = ClassProfile.ClampLevel(classLevel);
            Members.Set(info.Source, member);
        }

        [Rpc(RpcSources.All, RpcTargets.StateAuthority, HostMode = RpcHostMode.SourceIsHostPlayer)]
        public void RPC_SetReady(bool ready, int classLevel, NetworkString<_16> playerName, RpcInfo info = default)
        {
            if (Launching || !Members.TryGet(info.Source, out var member)) return;
            if (ready && !CanSetReady(info.Source)) return;
            member.Ready = ready;
            member.Name = ClassProfile.SanitizeName(playerName.ToString());
            member.ClassLevel = ClassProfile.ClampLevel(classLevel);
            Members.Set(info.Source, member);
        }

        public bool CanLaunch
        {
            get
            {
                if (!HasStateAuthority || Launching || Members.Count == 0 || HasDuplicateClasses()) return false;
                int connected = 0;
                foreach (var player in Runner.ActivePlayers)
                {
                    connected++;
                    if (!Members.TryGet(player, out var member) || !member.Ready) return false;
                }
                return connected == Members.Count;
            }
        }

        public void Launch(int initialSlot = 0)
        {
            if (!CanLaunch) return;
            var definition = MissionCatalog.Get(SelectedMission);
            bool continuing = LobbyTravel.ReturningToLobby && LobbyTravel.Mission == SelectedMission &&
                LobbyTravel.Hard == (bool)HardDifficulty;
            if (continuing)
            {
                foreach (var member in Members)
                    if (!LobbyTravel.Members.TryGetValue(member.Key, out var previous) || previous.Class != member.Value.Class)
                        LobbyTravel.Carryover.Remove(member.Key);
            }
            else LobbyTravel.Carryover.Clear();
            Launching = true;
            LobbyTravel.ReturningToLobby = false;
            LobbyTravel.Hard = HardDifficulty;
            LobbyTravel.InitialSlot = initialSlot;
            LobbyTravel.Mission = SelectedMission;
            LobbyTravel.Members.Clear();
            foreach (var member in Members) LobbyTravel.Members[member.Key] = member.Value;
            Runner.LoadScene(definition.ScenePath, LoadSceneMode.Single);
        }
    }

    internal struct PlayerCarryover
    {
        public Equipment.LoadoutState Loadout;
        public float Health;
        public int Medkits;
        public int FieldCrates;
        public int Grenades;
        public float GrenadeReplenish;
        public bool HasWeapons =>
            Loadout.Slot0.Id != Equipment.WeaponId.Empty || Loadout.Slot1.Id != Equipment.WeaponId.Empty;
    }

    internal static class LobbyTravel
    {
        internal static NetworkRunner Runner;
        internal static bool ReturningToLobby;
        internal static bool Hard;
        internal static int InitialSlot;
        internal static MissionId Mission;
        internal static readonly Dictionary<PlayerRef, LobbyMember> Members = new();
        internal static readonly Dictionary<PlayerRef, PlayerCarryover> Carryover = new();

        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void Clear()
        {
            Runner = null;
            ReturningToLobby = false;
            Hard = false;
            InitialSlot = 0;
            Mission = MissionId.Mission01_AbrirPaso;
            Members.Clear();
            Carryover.Clear();
        }
    }
}
