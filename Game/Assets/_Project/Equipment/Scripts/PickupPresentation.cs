using UnityEngine;

namespace LineaDeRuptura.Equipment
{
    public sealed class PickupPresentation : MonoBehaviour
    {
        [SerializeField] private GameObject pistol;
        [SerializeField] private GameObject rifle;
        [SerializeField] private GameObject machete;
        [SerializeField] private GameObject medkit;
        [SerializeField] private GameObject bat;
        [SerializeField] private GameObject axe;
        [SerializeField] private GameObject station;
        [SerializeField] private GameObject field;
        private WorldPickup pickup;
        private void Awake() => pickup = GetComponent<WorldPickup>();
        private void LateUpdate()
        {
            if (!pickup.Ready) return;
            bool weapon = !pickup.IsMedkit && pickup.Ammo == AmmoSupply.None;
            pistol.SetActive(weapon && pickup.Weapon == WeaponId.Pistol);
            rifle.SetActive(weapon && pickup.Weapon == WeaponId.Rifle);
            machete.SetActive(weapon && pickup.Weapon == WeaponId.Machete);
            bat.SetActive(weapon && pickup.Weapon == WeaponId.Bat);
            axe.SetActive(weapon && pickup.Weapon == WeaponId.Axe);
            medkit.SetActive(pickup.IsMedkit);
            station.SetActive(pickup.Ammo == AmmoSupply.Station);
            field.SetActive(pickup.Ammo == AmmoSupply.Field);
        }
    }
}
