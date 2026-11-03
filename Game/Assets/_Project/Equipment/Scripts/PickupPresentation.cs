using UnityEngine;

namespace LineaDeRuptura.Equipment
{
    public sealed class PickupPresentation : MonoBehaviour
    {
        [SerializeField] private GameObject pistol;
        [SerializeField] private GameObject rifle;
        [SerializeField] private GameObject machete;
        [SerializeField] private GameObject medkit;
        private WorldPickup pickup;
        private void Awake() => pickup = GetComponent<WorldPickup>();
        private void LateUpdate()
        {
            if (pickup.Object == null || !pickup.Object.IsValid) return;
            pistol.SetActive(!pickup.IsMedkit && pickup.Weapon == WeaponId.Pistol);
            rifle.SetActive(!pickup.IsMedkit && pickup.Weapon == WeaponId.Rifle);
            machete.SetActive(!pickup.IsMedkit && pickup.Weapon == WeaponId.Machete);
            medkit.SetActive(pickup.IsMedkit);
        }
    }
}
