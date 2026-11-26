using Fusion;
using LineaDeRuptura.Combat;
using UnityEngine;

namespace LineaDeRuptura.Equipment
{
    public enum AmmoSupply { None, Station, Field }

    public sealed class WorldPickup : NetworkBehaviour
    {
        [Networked] public WeaponId Weapon { get; set; }
        [Networked] public int Magazine { get; set; }
        [Networked] public int Reserve { get; set; }
        [Networked] public NetworkBool IsMedkit { get; set; }
        [Networked] public AmmoSupply Ammo { get; set; }
        [Networked] public int Uses { get; set; }
        public bool Ready { get; private set; }
        public string Label => !Ready ? string.Empty : Ammo == AmmoSupply.Station ? "Estación de munición" :
            Ammo == AmmoSupply.Field ? "Caja de campaña" : IsMedkit ? "Botiquín" : LoadoutRules.Name(Weapon);

        public override void Spawned() => Ready = true;
        public override void Despawned(NetworkRunner runner, bool hasState) => Ready = false;

        public bool TryTake(PlayerCombat player, out WeaponState dropped)
        {
            dropped = default;
            if (!Ready || !HasStateAuthority || !player.GetComponent<PlayerVitals>().Alive ||
                Vector3.Distance(transform.position, player.transform.position) > 2.3f) return false;
            if (Ammo != AmmoSupply.None)
            {
                bool unlimitedStation = Ammo == AmmoSupply.Station;
                var state = player.Loadout;
                if ((!unlimitedStation && Uses <= 0) || !LoadoutRules.TryRefillReserves(ref state, Ammo == AmmoSupply.Field)) return false;
                player.RestoreLoadout(state);
                if (unlimitedStation) return true;
                Uses--;
                if (Uses > 0) return true;
            }
            else if (IsMedkit)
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
