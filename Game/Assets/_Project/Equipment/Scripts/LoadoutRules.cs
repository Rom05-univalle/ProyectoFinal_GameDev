namespace LineaDeRuptura.Equipment
{
    public enum WeaponId
    {
        Empty = 0,
        Pistol = 1,
        Rifle = 2,
        Machete = 3
    }

    // El constructor conserva los datos recibidos: la validación se hace en las
    // operaciones, para no sanear estado en silencio.
    public struct WeaponState
    {
        public WeaponId Id;
        public int Magazine;
        public int Reserve;

        public WeaponState(WeaponId id, int magazine, int reserve)
        {
            Id = id;
            Magazine = magazine;
            Reserve = reserve;
        }
    }

    public struct LoadoutState
    {
        public WeaponState Slot0;
        public WeaponState Slot1;
        public int EquippedSlot;

        public WeaponState Equipped
        {
            // Un índice fuera de 0/1 devuelve el valor por defecto en lugar de
            // elegir un espacio o lanzar desde una propiedad de solo lectura.
            get
            {
                switch (EquippedSlot)
                {
                    case 0:
                        return Slot0;
                    case 1:
                        return Slot1;
                    default:
                        return default;
                }
            }
        }
    }

    public static class LoadoutRules
    {
        private const int PistolMagazine = 12;
        private const int PistolReserve = 48;

        public static LoadoutState CreateInitial()
        {
            LoadoutState state = default;
            state.Slot0 = new WeaponState(WeaponId.Pistol, PistolMagazine, PistolReserve);
            state.Slot1 = new WeaponState(WeaponId.Machete, 0, 0);
            state.EquippedSlot = 0;
            return state;
        }

        public static bool TryEquip(ref LoadoutState state, int slot)
        {
            if (!IsStateValid(state) || !IsSlotIndex(slot))
                return false;
            if (GetSlot(state, slot).Id == WeaponId.Empty)
                return false;

            state.EquippedSlot = slot;
            return true;
        }

        public static bool TryReplaceEquipped(ref LoadoutState state, WeaponState pickup, out WeaponState dropped)
        {
            dropped = default;
            if (!IsStateValid(state) || !IsPickupValid(pickup))
                return false;

            int slot = state.EquippedSlot;
            WeaponState previous = GetSlot(state, slot);
            SetSlot(ref state, slot, pickup);
            dropped = previous;
            return true;
        }

        public static bool TryConsumeRound(ref LoadoutState state)
        {
            if (!IsStateValid(state))
                return false;

            WeaponState equipped = state.Equipped;
            if (!IsFirearm(equipped.Id) || equipped.Magazine <= 0)
                return false;

            equipped.Magazine -= 1;
            SetSlot(ref state, state.EquippedSlot, equipped);
            return true;
        }

        public static int Reload(ref LoadoutState state, int capacity)
        {
            if (!IsStateValid(state) || capacity <= 0)
                return 0;

            int slot = state.EquippedSlot;
            WeaponState equipped = GetSlot(state, slot);
            if (!IsFirearm(equipped.Id) || equipped.Reserve <= 0 || equipped.Magazine >= capacity)
                return 0;

            int space = capacity - equipped.Magazine;
            int transferred = equipped.Reserve < space ? equipped.Reserve : space;
            equipped.Magazine += transferred;
            equipped.Reserve -= transferred;
            SetSlot(ref state, slot, equipped);
            return transferred;
        }

        private static bool IsSlotIndex(int slot)
        {
            return slot == 0 || slot == 1;
        }

        private static bool IsFirearm(WeaponId id)
        {
            return id == WeaponId.Pistol || id == WeaponId.Rifle;
        }

        private static bool IsKnownWeapon(WeaponId id)
        {
            return id == WeaponId.Empty
                || id == WeaponId.Pistol
                || id == WeaponId.Rifle
                || id == WeaponId.Machete;
        }

        private static bool IsWeaponValid(WeaponState weapon)
        {
            if (!IsKnownWeapon(weapon.Id))
                return false;
            if (weapon.Magazine < 0 || weapon.Reserve < 0)
                return false;

            bool carriesNoAmmo = weapon.Id == WeaponId.Empty || weapon.Id == WeaponId.Machete;
            return !carriesNoAmmo || (weapon.Magazine == 0 && weapon.Reserve == 0);
        }

        private static bool IsPickupValid(WeaponState pickup)
        {
            if (!IsKnownWeapon(pickup.Id) || pickup.Id == WeaponId.Empty)
                return false;
            if (pickup.Magazine < 0 || pickup.Reserve < 0)
                return false;

            bool carriesNoAmmo = pickup.Id == WeaponId.Machete;
            return !carriesNoAmmo || (pickup.Magazine == 0 && pickup.Reserve == 0);
        }

        // Se valida el estado completo: una ranura inválida no debe quedar
        // intacta en apariencia mientras otra operación avanza.
        private static bool IsStateValid(LoadoutState state)
        {
            return IsSlotIndex(state.EquippedSlot)
                && IsWeaponValid(state.Slot0)
                && IsWeaponValid(state.Slot1);
        }

        private static WeaponState GetSlot(LoadoutState state, int slot)
        {
            return slot == 1 ? state.Slot1 : state.Slot0;
        }

        private static void SetSlot(ref LoadoutState state, int slot, WeaponState weapon)
        {
            if (slot == 1)
                state.Slot1 = weapon;
            else
                state.Slot0 = weapon;
        }
    }
}
