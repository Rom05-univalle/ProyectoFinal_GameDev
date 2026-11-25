using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Missions;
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
    }

    public sealed class LobbyRoom : NetworkBehaviour
    {
        public const int Capacity = 4;

        [Networked, Capacity(Capacity)] public NetworkDictionary<PlayerRef, LobbyMember> Members => default;
        [Networked] public NetworkBool Launching { get; private set; }
        [Networked] public MissionId SelectedMission { get; private set; }

        public void SetMission(MissionId mission)
        {
            if (!HasStateAuthority || Launching) return;
            SelectedMission = mission;
        }

        public bool Available(OperatorClass selection, PlayerRef player)
        {
            if ((int)selection >= Capacity) return false;
            foreach (var member in Members)
                if (member.Key != player && member.Value.Class == selection) return false;
            return true;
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
                for (int index = 0; index < Capacity; index++)
                {
                    var selection = (OperatorClass)index;
                    if (!Available(selection, player)) continue;
                    Members.Add(player, new LobbyMember { Class = selection });
                    break;
                }
            }
        }

        [Rpc(RpcSources.All, RpcTargets.StateAuthority, HostMode = RpcHostMode.SourceIsHostPlayer)]
        public void RPC_Select(OperatorClass selection, RpcInfo info = default)
        {
            if (Launching || !Members.TryGet(info.Source, out var member) ||
                member.Class == selection || !Available(selection, info.Source)) return;
            member.Class = selection;
            member.Ready = false;
            member.ClassLevel = 0;
            Members.Set(info.Source, member);
        }

        [Rpc(RpcSources.All, RpcTargets.StateAuthority, HostMode = RpcHostMode.SourceIsHostPlayer)]
        public void RPC_SetReady(bool ready, int classLevel, RpcInfo info = default)
        {
            if (Launching || !Members.TryGet(info.Source, out var member)) return;
            member.Ready = ready;
            member.ClassLevel = ready
                ? Progression.GrenadierLevels.Clamp(classLevel) : 0;
            Members.Set(info.Source, member);
        }

        public bool CanLaunch
        {
            get
            {
                if (!HasStateAuthority || Launching || Members.Count == 0) return false;
                int connected = 0;
                foreach (var player in Runner.ActivePlayers)
                {
                    connected++;
                    if (!Members.TryGet(player, out var member) || !member.Ready) return false;
                }
                return connected == Members.Count;
            }
        }

        public void Launch(bool hard, int initialSlot)
        {
            if (!CanLaunch) return;
            var definition = MissionCatalog.Get(SelectedMission);
            Launching = true;
            Runner.SessionInfo.IsOpen = false;
            LobbyTravel.Hard = hard;
            LobbyTravel.InitialSlot = initialSlot;
            LobbyTravel.Mission = SelectedMission;
            foreach (var member in Members) LobbyTravel.Members[member.Key] = member.Value;
            Runner.LoadScene(definition.ScenePath, LoadSceneMode.Single);
        }
    }

    internal static class LobbyTravel
    {
        internal static NetworkRunner Runner;
        internal static bool Hard;
        internal static int InitialSlot;
        internal static MissionId Mission;
        internal static readonly Dictionary<PlayerRef, LobbyMember> Members = new();

        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
        internal static void Clear()
        {
            Runner = null;
            Hard = false;
            InitialSlot = 0;
            Mission = MissionId.Mission01_AbrirPaso;
            Members.Clear();
        }
    }
}
