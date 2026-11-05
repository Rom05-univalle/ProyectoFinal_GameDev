using Fusion;
using LineaDeRuptura.Combat;
using UnityEngine;

namespace LineaDeRuptura.Equipment
{
    public sealed class WorldPickup : NetworkBehaviour
    {
        [Networked] public WeaponId Weapon { get; set; }
        [Networked] public int Magazine { get; set; }
        [Networked] public int Reserve { get; set; }
        [Networked] public NetworkBool IsMedkit { get; set; }
        public bool Ready { get; private set; }
        public string Label => !Ready ? string.Empty : IsMedkit ? "Botiquín" : Weapon == WeaponId.Rifle ? "Fusil" : Weapon == WeaponId.Pistol ? "Pistola" : "Machete";

        public override void Spawned() => Ready = true;
        public override void Despawned(NetworkRunner runner, bool hasState) => Ready = false;

        public bool TryTake(PlayerCombat player, out WeaponState dropped)
        {
            dropped = default;
            if (!Ready || !HasStateAuthority || !player.GetComponent<PlayerVitals>().Alive ||
                Vector3.Distance(transform.position, player.transform.position) > 2.3f) return false;
            if (IsMedkit)
            {
                if (!player.GetComponent<PlayerVitals>().TryAddMedkit()) return false;
            }
            else
            {
                var state = player.Loadout;
                if (!LoadoutRules.TryReplaceEquipped(ref state, new WeaponState(Weapon, Magazine, Reserve), out dropped)) return false;
                player.RestoreLoadout(state);
            }
            Ready = false;
            Runner.Despawn(Object);
            return true;
        }
    }
}
