using System;
using System.Collections.Generic;
using LineaDeRuptura.Equipment;

namespace LineaDeRuptura.Equipment.Tests
{
    internal static class Program
    {
        private static readonly List<string> Failures = new List<string>();
        private static int _caseCount;
        private static int _checkCount;

        private static int Main()
        {
            Run("estado inicial", CreateInitialState);
            Run("bombero empieza con hacha equipable y recuperable", FirefighterAxeLoadout);
            Run("equipar ambos espacios", EquipBothSlots);
            Run("indice de espacio invalido", RejectInvalidEquipIndex);
            Run("equipar espacio vacio", RejectEquipOnEmptySlot);
            Run("sustituir conserva municion y otro espacio", ReplacePreservesAmmoAndOtherSlot);
            Run("recoger arma del mismo tipo", SameTypePickupAllowed);
            Run("solo un arma Tier 2", RejectSecondTierTwo);
            Run("recoger con espacio equipado vacio", ReplaceOnEmptyEquippedSlot);
            Run("pickup invalido", RejectInvalidPickup);
            Run("pickup machete valido", AcceptValidMachetePickup);
            Run("bate ocupa una ranura y no lleva municion", BatUsesMeleeSlot);
            Run("cajas reponen ambas reservas sin llenar cargadores", RefillUsesReserveCaps);
            Run("disparo consume una bala", FireConsumesOneRound);
            Run("disparo con cargador agotado", RejectFireWhenDepleted);
            Run("machete no dispara ni recarga", MacheteCannotFireOrReload);
            Run("recarga parcial", ReloadPartial);
            Run("recarga completa", ReloadComplete);
            Run("recarga sin reserva", ReloadWithoutReserve);
            Run("recarga con capacidad invalida", ReloadWithInvalidCapacity);
            Run("estado invalido sin mutacion", InvalidStateIsNotMutated);
            Run("constructor conserva datos", ConstructorKeepsReceivedData);
            Run("Equipped con indice invalido", EquippedWithInvalidIndex);

            if (Failures.Count == 0)
            {
                Console.WriteLine("OK: " + _caseCount + " casos, " + _checkCount + " comprobaciones.");
                return 0;
            }

            Console.Error.WriteLine("FALLOS: " + Failures.Count + " de " + _caseCount + " casos.");
            foreach (string failure in Failures)
                Console.Error.WriteLine("- " + failure);

            return 1;
        }

        private static void RejectSecondTierTwo()
        {
            var rifle = W(WeaponId.Rifle, 9, 31);
            var pickup = W(WeaponId.Rifle, 30, 90);
            for (int slot = 0; slot < 2; slot++)
            {
                var state = LoadoutRules.CreateInitial();
                state.EquippedSlot = slot;
                AssertTrue(LoadoutRules.TryReplaceEquipped(ref state, rifle, out _), "primer fusil");
                state.EquippedSlot = 1 - slot;
                var before = state;
                AssertFalse(LoadoutRules.TryReplaceEquipped(ref state, pickup, out var dropped), "segundo fusil rechazado");
                AssertWeapon(before.Slot0, state.Slot0, "espacio 0 conservado");
                AssertWeapon(before.Slot1, state.Slot1, "espacio 1 conservado");
                AssertWeapon(default, dropped, "sin arma soltada");
                AssertEqual(before.EquippedSlot, state.EquippedSlot, "selección conservada");
                state.EquippedSlot = slot;
                AssertTrue(LoadoutRules.TryReplaceEquipped(ref state, pickup, out dropped), "cambio en el espacio del fusil");
                AssertWeapon(rifle, dropped, "fusil anterior con su munición");
            }
        }

        private static void FirefighterAxeLoadout()
        {
            var firefighter = LoadoutRules.CreateInitial(startWithAxe: true);
            AssertWeapon(W(WeaponId.Pistol, 12, 48), firefighter.Slot0, "pistola en primera ranura");
            AssertWeapon(W(WeaponId.Axe, 0, 0), firefighter.Equipped, "hacha inicial equipada");
            AssertTrue(LoadoutRules.IsMelee(WeaponId.Axe), "hacha cuerpo a cuerpo");
            AssertEqual(1, LoadoutRules.Tier(WeaponId.Axe), "tier del hacha");
            AssertFalse(LoadoutRules.TryConsumeRound(ref firefighter), "el hacha no consume balas");
            AssertTrue(LoadoutRules.TryReplaceEquipped(ref firefighter, W(WeaponId.Machete, 0, 0), out var dropped), "puede soltar el hacha");
            AssertTrue(LoadoutRules.TryReplaceEquipped(ref firefighter, dropped, out _), "puede recoger el hacha");
        }

        private static void CreateInitialState()
        {
            LoadoutState state = LoadoutRules.CreateInitial();

            AssertWeapon(W(WeaponId.Pistol, 12, 48), state.Slot0, "inicial espacio 0");
            AssertWeapon(W(WeaponId.Machete, 0, 0), state.Slot1, "inicial espacio 1");
            AssertEqual(0, state.EquippedSlot, "inicial equipado");
            AssertWeapon(W(WeaponId.Pistol, 12, 48), state.Equipped, "inicial Equipped");
        }

        private static void BatUsesMeleeSlot()
        {
            var state = LoadoutRules.CreateInitial();
            AssertTrue(LoadoutRules.TryEquip(ref state, 1), "equipar machete");
            AssertTrue(LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Bat, 0, 0), out var dropped), "recoger bate");
            AssertWeapon(W(WeaponId.Machete, 0, 0), dropped, "machete soltado");
            AssertFalse(LoadoutRules.TryConsumeRound(ref state), "el bate no dispara");
            AssertFalse(LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Bat, 0, 1), out _), "el bate no lleva reserva");
            AssertEqual(1, LoadoutRules.Tier(WeaponId.Bat), "tier bate");
            AssertEqual(2, LoadoutRules.Tier(WeaponId.Rifle), "tier fusil");
        }

        private static void RefillUsesReserveCaps()
        {
            var state = LoadoutRules.CreateInitial();
            state.Slot0 = W(WeaponId.Pistol, 3, 70);
            state.Slot1 = W(WeaponId.Rifle, 7, 120);
            AssertTrue(LoadoutRules.TryRefillReserves(ref state, portable: true), "usar caja desplegada");
            AssertWeapon(W(WeaponId.Pistol, 3, 72), state.Slot0, "limite de pistola");
            AssertWeapon(W(WeaponId.Rifle, 7, 150), state.Slot1, "limite de fusil");
            AssertFalse(LoadoutRules.TryRefillReserves(ref state, portable: false), "no consumir carga con reservas llenas");
        }

        private static void EquipBothSlots()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            LoadoutState before = state;

            AssertTrue(LoadoutRules.TryEquip(ref state, 1), "equipar espacio 1");
            AssertEqual(1, state.EquippedSlot, "equipado tras espacio 1");
            AssertWeapon(W(WeaponId.Machete, 0, 0), state.Equipped, "Equipped machete");
            AssertWeapon(before.Slot0, state.Slot0, "espacio 0 intacto al equipar 1");
            AssertWeapon(before.Slot1, state.Slot1, "espacio 1 intacto al equipar 1");

            AssertTrue(LoadoutRules.TryEquip(ref state, 0), "equipar espacio 0");
            AssertEqual(0, state.EquippedSlot, "equipado tras espacio 0");
            AssertWeapon(W(WeaponId.Pistol, 12, 48), state.Equipped, "Equipped pistola");
            AssertWeapon(before.Slot0, state.Slot0, "espacio 0 intacto al equipar 0");
            AssertWeapon(before.Slot1, state.Slot1, "espacio 1 intacto al equipar 0");
        }

        private static void RejectInvalidEquipIndex()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            LoadoutState before = state;

            AssertFalse(LoadoutRules.TryEquip(ref state, -1), "equipar -1");
            AssertUnchanged(before, state, "equipar -1");
            AssertFalse(LoadoutRules.TryEquip(ref state, 2), "equipar 2");
            AssertUnchanged(before, state, "equipar 2");
        }

        private static void RejectEquipOnEmptySlot()
        {
            LoadoutState state = StateWith(W(WeaponId.Empty, 0, 0), W(WeaponId.Machete, 0, 0), 0);
            LoadoutState before = state;

            AssertFalse(LoadoutRules.TryEquip(ref state, 0), "equipar espacio vacio");
            AssertUnchanged(before, state, "equipar espacio vacio");

            state = StateWith(W(WeaponId.Pistol, 12, 48), W(WeaponId.Empty, 0, 0), 0);
            before = state;
            AssertFalse(LoadoutRules.TryEquip(ref state, 1), "equipar espacio 1 vacio");
            AssertUnchanged(before, state, "equipar espacio 1 vacio");
            AssertWeapon(W(WeaponId.Pistol, 12, 48), state.Equipped, "Equipped pistola sin cambios");
        }

        private static void ReplacePreservesAmmoAndOtherSlot()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            WeaponState dropped;

            AssertTrue(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Rifle, 30, 90), out dropped),
                "recoger fusil en espacio 0");
            AssertWeapon(W(WeaponId.Pistol, 12, 48), dropped, "arma anterior entregada");
            AssertWeapon(W(WeaponId.Rifle, 30, 90), state.Slot0, "espacio 0 con fusil");
            AssertWeapon(W(WeaponId.Machete, 0, 0), state.Slot1, "espacio 1 intacto");
            AssertEqual(0, state.EquippedSlot, "equipado sigue en 0");
            AssertWeapon(W(WeaponId.Rifle, 30, 90), state.Equipped, "Equipped fusil");

            state = LoadoutRules.CreateInitial();
            AssertTrue(LoadoutRules.TryEquip(ref state, 1), "equipar machete antes de sustituir 1");
            AssertTrue(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Pistol, 5, 7), out dropped),
                "recoger pistola en espacio 1");
            AssertWeapon(W(WeaponId.Machete, 0, 0), dropped, "machete entregado");
            AssertWeapon(W(WeaponId.Pistol, 5, 7), state.Slot1, "espacio 1 con pistola");
            AssertWeapon(W(WeaponId.Pistol, 12, 48), state.Slot0, "espacio 0 intacto al sustituir 1");
            AssertEqual(1, state.EquippedSlot, "equipado sigue en 1");
        }

        private static void SameTypePickupAllowed()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            WeaponState dropped;

            AssertTrue(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Pistol, 3, 1), out dropped),
                "recoger pistola del mismo tipo");
            AssertWeapon(W(WeaponId.Pistol, 12, 48), dropped, "pistola anterior entregada");
            AssertWeapon(W(WeaponId.Pistol, 3, 1), state.Slot0, "espacio 0 con pistola recogida");
            AssertWeapon(W(WeaponId.Machete, 0, 0), state.Slot1, "espacio 1 intacto");
        }

        private static void ReplaceOnEmptyEquippedSlot()
        {
            LoadoutState state = StateWith(W(WeaponId.Empty, 0, 0), W(WeaponId.Machete, 0, 0), 0);
            WeaponState dropped;

            AssertTrue(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Rifle, 10, 10), out dropped),
                "recoger fusil con espacio equipado vacio");
            AssertWeapon(W(WeaponId.Empty, 0, 0), dropped, "espacio vacio entregado");
            AssertWeapon(W(WeaponId.Rifle, 10, 10), state.Slot0, "espacio 0 con fusil");
            AssertWeapon(W(WeaponId.Machete, 0, 0), state.Slot1, "espacio 1 intacto");
        }

        private static void RejectInvalidPickup()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            LoadoutState before = state;
            WeaponState dropped;

            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Empty, 0, 0), out dropped),
                "pickup Empty");
            AssertWeapon(default(WeaponState), dropped, "dropped default con pickup Empty");
            AssertUnchanged(before, state, "pickup Empty");

            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W((WeaponId)99, 1, 1), out dropped),
                "pickup enum desconocido");
            AssertWeapon(default(WeaponState), dropped, "dropped default con enum desconocido");
            AssertUnchanged(before, state, "pickup enum desconocido");

            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Pistol, -1, 5), out dropped),
                "pickup con cargador negativo");
            AssertWeapon(default(WeaponState), dropped, "dropped default con cargador negativo");
            AssertUnchanged(before, state, "pickup con cargador negativo");

            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Rifle, 5, -1), out dropped),
                "pickup con reserva negativa");
            AssertWeapon(default(WeaponState), dropped, "dropped default con reserva negativa");
            AssertUnchanged(before, state, "pickup con reserva negativa");

            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Machete, 1, 0), out dropped),
                "pickup machete con cargador");
            AssertWeapon(default(WeaponState), dropped, "dropped default con machete cargado");
            AssertUnchanged(before, state, "pickup machete con cargador");

            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Machete, 0, 1), out dropped),
                "pickup machete con reserva");
            AssertWeapon(default(WeaponState), dropped, "dropped default con machete con reserva");
            AssertUnchanged(before, state, "pickup machete con reserva");
        }

        private static void AcceptValidMachetePickup()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            WeaponState dropped;

            AssertTrue(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Machete, 0, 0), out dropped),
                "recoger machete sin municion");
            AssertWeapon(W(WeaponId.Pistol, 12, 48), dropped, "pistola entregada por machete");
            AssertWeapon(W(WeaponId.Machete, 0, 0), state.Slot0, "espacio 0 con machete");
            AssertWeapon(W(WeaponId.Machete, 0, 0), state.Slot1, "espacio 1 intacto");
        }

        private static void FireConsumesOneRound()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            WeaponState slot1Before = state.Slot1;

            AssertTrue(LoadoutRules.TryConsumeRound(ref state), "disparo con pistola");
            AssertWeapon(W(WeaponId.Pistol, 11, 48), state.Slot0, "pistola tras un disparo");
            AssertEqual(48, state.Slot0.Reserve, "reserva intacta tras disparo");
            AssertWeapon(slot1Before, state.Slot1, "espacio 1 intacto tras disparo");
            AssertEqual(0, state.EquippedSlot, "equipado intacto tras disparo");

            state = StateWith(W(WeaponId.Rifle, 2, 0), W(WeaponId.Machete, 0, 0), 0);
            AssertTrue(LoadoutRules.TryConsumeRound(ref state), "disparo con fusil");
            AssertWeapon(W(WeaponId.Rifle, 1, 0), state.Slot0, "fusil tras un disparo");
        }

        private static void RejectFireWhenDepleted()
        {
            LoadoutState state = StateWith(W(WeaponId.Pistol, 0, 48), W(WeaponId.Machete, 0, 0), 0);
            LoadoutState before = state;

            AssertFalse(LoadoutRules.TryConsumeRound(ref state), "disparo con cargador vacio");
            AssertUnchanged(before, state, "disparo con cargador vacio");
            AssertEqual(48, state.Slot0.Reserve, "reserva no se consume al fallar");
        }

        private static void MacheteCannotFireOrReload()
        {
            LoadoutState state = LoadoutRules.CreateInitial();
            AssertTrue(LoadoutRules.TryEquip(ref state, 1), "equipar machete");
            LoadoutState before = state;

            AssertFalse(LoadoutRules.TryConsumeRound(ref state), "disparo con machete");
            AssertUnchanged(before, state, "disparo con machete");
            AssertEqual(0, LoadoutRules.Reload(ref state, 12), "recarga de machete");
            AssertUnchanged(before, state, "recarga de machete");
        }

        private static void ReloadPartial()
        {
            LoadoutState state = StateWith(W(WeaponId.Pistol, 5, 48), W(WeaponId.Machete, 0, 0), 0);
            WeaponState slot1Before = state.Slot1;

            AssertEqual(7, LoadoutRules.Reload(ref state, 12), "balas transferidas parcial");
            AssertWeapon(W(WeaponId.Pistol, 12, 41), state.Slot0, "pistola tras recarga parcial");
            AssertWeapon(slot1Before, state.Slot1, "espacio 1 intacto tras recarga");

            state = StateWith(W(WeaponId.Pistol, 10, 1), W(WeaponId.Machete, 0, 0), 0);
            AssertEqual(1, LoadoutRules.Reload(ref state, 12), "balas limitadas por reserva");
            AssertWeapon(W(WeaponId.Pistol, 11, 0), state.Slot0, "pistola con reserva agotada");
        }

        private static void ReloadComplete()
        {
            LoadoutState state = StateWith(W(WeaponId.Pistol, 12, 48), W(WeaponId.Machete, 0, 0), 0);
            LoadoutState before = state;

            AssertEqual(0, LoadoutRules.Reload(ref state, 12), "recarga con cargador lleno");
            AssertUnchanged(before, state, "recarga con cargador lleno");

            state = StateWith(W(WeaponId.Rifle, 0, 10), W(WeaponId.Machete, 0, 0), 0);
            AssertEqual(10, LoadoutRules.Reload(ref state, 30), "recarga completa de fusil");
            AssertWeapon(W(WeaponId.Rifle, 10, 0), state.Slot0, "fusil tras recarga completa");
        }

        private static void ReloadWithoutReserve()
        {
            LoadoutState state = StateWith(W(WeaponId.Pistol, 5, 0), W(WeaponId.Machete, 0, 0), 0);
            LoadoutState before = state;

            AssertEqual(0, LoadoutRules.Reload(ref state, 12), "recarga sin reserva");
            AssertUnchanged(before, state, "recarga sin reserva");
            AssertEqual(5, state.Slot0.Magazine, "cargador no aumenta sin reserva");
        }

        private static void ReloadWithInvalidCapacity()
        {
            LoadoutState state = StateWith(W(WeaponId.Pistol, 5, 48), W(WeaponId.Machete, 0, 0), 0);
            LoadoutState before = state;

            AssertEqual(0, LoadoutRules.Reload(ref state, 0), "capacidad 0");
            AssertUnchanged(before, state, "capacidad 0");
            AssertEqual(0, LoadoutRules.Reload(ref state, -3), "capacidad negativa");
            AssertUnchanged(before, state, "capacidad negativa");
            AssertEqual(0, LoadoutRules.Reload(ref state, 3), "capacidad menor que cargador");
            AssertUnchanged(before, state, "capacidad menor que cargador");
        }

        private static void InvalidStateIsNotMutated()
        {
            LoadoutState state = StateWith(W(WeaponId.Pistol, 12, 48), W(WeaponId.Machete, 0, 0), 2);
            LoadoutState before = state;
            WeaponState dropped;

            AssertFalse(LoadoutRules.TryEquip(ref state, 0), "equipar con indice equipado invalido");
            AssertUnchanged(before, state, "equipar con indice equipado invalido");
            AssertFalse(LoadoutRules.TryConsumeRound(ref state), "disparo con indice equipado invalido");
            AssertUnchanged(before, state, "disparo con indice equipado invalido");
            AssertEqual(0, LoadoutRules.Reload(ref state, 12), "recarga con indice equipado invalido");
            AssertUnchanged(before, state, "recarga con indice equipado invalido");
            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Rifle, 1, 1), out dropped),
                "sustituir con indice equipado invalido");
            AssertWeapon(default(WeaponState), dropped, "dropped default con indice invalido");
            AssertUnchanged(before, state, "sustituir con indice equipado invalido");

            state = StateWith(W(WeaponId.Pistol, -1, 48), W(WeaponId.Machete, 0, 0), 0);
            before = state;
            AssertFalse(LoadoutRules.TryConsumeRound(ref state), "disparo con cargador negativo");
            AssertUnchanged(before, state, "disparo con cargador negativo");
            AssertEqual(0, LoadoutRules.Reload(ref state, 12), "recarga con cargador negativo");
            AssertUnchanged(before, state, "recarga con cargador negativo");

            state = StateWith(W(WeaponId.Pistol, 12, 48), W(WeaponId.Machete, 0, -1), 0);
            before = state;
            AssertFalse(LoadoutRules.TryConsumeRound(ref state), "disparo con otro espacio invalido");
            AssertUnchanged(before, state, "disparo con otro espacio invalido");
            AssertEqual(0, LoadoutRules.Reload(ref state, 12), "recarga con otro espacio invalido");
            AssertUnchanged(before, state, "recarga con otro espacio invalido");
            AssertFalse(
                LoadoutRules.TryReplaceEquipped(ref state, W(WeaponId.Rifle, 1, 1), out dropped),
                "sustituir con otro espacio invalido");
            AssertWeapon(default(WeaponState), dropped, "dropped default con otro espacio invalido");
            AssertUnchanged(before, state, "sustituir con otro espacio invalido");

            state = StateWith(W(WeaponId.Pistol, 12, 48), W(WeaponId.Machete, 1, 0), 0);
            before = state;
            AssertFalse(LoadoutRules.TryConsumeRound(ref state), "disparo con machete cargado en otro espacio");
            AssertUnchanged(before, state, "disparo con machete cargado en otro espacio");

            state = StateWith(W(WeaponId.Pistol, 12, 48), W((WeaponId)7, 0, 0), 0);
            before = state;
            AssertFalse(LoadoutRules.TryEquip(ref state, 1), "equipar arma desconocida");
            AssertUnchanged(before, state, "equipar arma desconocida");
        }

        private static void ConstructorKeepsReceivedData()
        {
            WeaponState raw = new WeaponState((WeaponId)42, -5, -9);

            AssertEqual(42, (int)raw.Id, "constructor conserva Id");
            AssertEqual(-5, raw.Magazine, "constructor conserva cargador");
            AssertEqual(-9, raw.Reserve, "constructor conserva reserva");
        }

        private static void EquippedWithInvalidIndex()
        {
            LoadoutState state = StateWith(W(WeaponId.Pistol, 12, 48), W(WeaponId.Machete, 0, 0), 5);

            AssertWeapon(default(WeaponState), state.Equipped, "Equipped con indice invalido");
        }

        private static void Run(string name, Action test)
        {
            _caseCount++;
            try
            {
                test();
            }
            catch (Exception exception)
            {
                Failures.Add(name + ": " + exception.Message);
            }
        }

        private static LoadoutState StateWith(WeaponState slot0, WeaponState slot1, int equippedSlot)
        {
            LoadoutState state = default;
            state.Slot0 = slot0;
            state.Slot1 = slot1;
            state.EquippedSlot = equippedSlot;
            return state;
        }

        private static WeaponState W(WeaponId id, int magazine, int reserve)
        {
            return new WeaponState(id, magazine, reserve);
        }

        private static void AssertEqual(int expected, int actual, string what)
        {
            _checkCount++;
            if (expected != actual)
                throw new Exception(what + ": esperado " + expected + ", obtenido " + actual);
        }

        private static void AssertTrue(bool value, string what)
        {
            _checkCount++;
            if (!value)
                throw new Exception(what + ": esperado true, obtenido false");
        }

        private static void AssertFalse(bool value, string what)
        {
            _checkCount++;
            if (value)
                throw new Exception(what + ": esperado false, obtenido true");
        }

        private static void AssertWeapon(WeaponState expected, WeaponState actual, string what)
        {
            _checkCount++;
            if (expected.Id != actual.Id || expected.Magazine != actual.Magazine || expected.Reserve != actual.Reserve)
                throw new Exception(what + ": esperado " + Describe(expected) + ", obtenido " + Describe(actual));
        }

        private static void AssertUnchanged(LoadoutState before, LoadoutState after, string what)
        {
            AssertWeapon(before.Slot0, after.Slot0, what + " espacio 0");
            AssertWeapon(before.Slot1, after.Slot1, what + " espacio 1");
            AssertEqual(before.EquippedSlot, after.EquippedSlot, what + " equipado");
        }

        private static string Describe(WeaponState weapon)
        {
            return weapon.Id + " " + weapon.Magazine + "/" + weapon.Reserve;
        }
    }
}
