namespace LineaDeRuptura.Equipment
{
    public enum WeaponId
    {
        Empty = 0,
        Pistol = 1,
        Rifle = 2,
        Machete = 3,
        Bat = 4,
        Axe = 5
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

        public static LoadoutState CreateInitial(bool startWithAxe = false)
        {
            LoadoutState state = default;
            state.Slot0 = new WeaponState(WeaponId.Pistol, PistolMagazine, PistolReserve);
            state.Slot1 = new WeaponState(startWithAxe ? WeaponId.Axe : WeaponId.Machete, 0, 0);
            state.EquippedSlot = startWithAxe ? 1 : 0;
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
            if (!IsStateValid(state) || !IsPickupValid(pickup) || WouldExceedTierTwoLimit(state, pickup.Id))
                return false;

            int slot = state.EquippedSlot;
            WeaponState previous = GetSlot(state, slot);
            SetSlot(ref state, slot, pickup);
            dropped = previous;
            return true;
        }

        public static bool WouldExceedTierTwoLimit(LoadoutState state, WeaponId pickup)
        {
            return IsSlotIndex(state.EquippedSlot) && Tier(pickup) == 2 &&
                Tier(GetSlot(state, 1 - state.EquippedSlot).Id) == 2;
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

        public static bool IsFirearm(WeaponId id)
        {
            return id == WeaponId.Pistol || id == WeaponId.Rifle;
        }

        public static bool IsMelee(WeaponId id) => id == WeaponId.Machete || UsesHeavySwing(id);

        public static bool UsesHeavySwing(WeaponId id) => id == WeaponId.Bat || id == WeaponId.Axe;

        public static int Tier(WeaponId id) => id == WeaponId.Rifle ? 2 :
            IsFirearm(id) || IsMelee(id) ? 1 : 0;

        public static string Name(WeaponId id) => id switch
        {
            WeaponId.Pistol => "Pistola",
            WeaponId.Rifle => "Fusil",
            WeaponId.Machete => "Machete",
            WeaponId.Bat => "Bate",
            WeaponId.Axe => "Hacha",
            _ => "Sin arma"
        };

        public static bool TryRefillReserves(ref LoadoutState state, bool portable)
        {
            if (!IsStateValid(state)) return false;
            bool first = Refill(ref state.Slot0, portable);
            bool second = Refill(ref state.Slot1, portable);
            return first || second;
        }

        private static bool Refill(ref WeaponState weapon, bool portable)
        {
            if (!IsFirearm(weapon.Id)) return false;
            int cap = weapon.Id == WeaponId.Rifle ? 150 : 72;
            if (weapon.Reserve >= cap) return false;
            int amount = weapon.Id == WeaponId.Rifle ? (portable ? 30 : 60) : (portable ? 18 : 36);
            weapon.Reserve += System.Math.Min(amount, cap - weapon.Reserve);
            return true;
        }

        private static bool IsKnownWeapon(WeaponId id)
        {
            return id == WeaponId.Empty
                || id == WeaponId.Pistol
                || id == WeaponId.Rifle
                || IsMelee(id);
        }

        private static bool IsWeaponValid(WeaponState weapon)
        {
            if (!IsKnownWeapon(weapon.Id))
                return false;
            if (weapon.Magazine < 0 || weapon.Reserve < 0)
                return false;

            bool carriesNoAmmo = !IsFirearm(weapon.Id);
            return !carriesNoAmmo || (weapon.Magazine == 0 && weapon.Reserve == 0);
        }

        private static bool IsPickupValid(WeaponState pickup)
        {
            if (!IsKnownWeapon(pickup.Id) || pickup.Id == WeaponId.Empty)
                return false;
            if (pickup.Magazine < 0 || pickup.Reserve < 0)
                return false;

            bool carriesNoAmmo = IsMelee(pickup.Id);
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
