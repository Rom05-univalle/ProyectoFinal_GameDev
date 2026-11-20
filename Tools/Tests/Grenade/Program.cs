using System;
using LineaDeRuptura.Progression;

static void Equal<T>(T expected, T actual)
{
    if (!Equals(expected, actual)) throw new Exception($"Expected {expected}, got {actual}.");
}

for (int level = 0; level <= GrenadierLevels.Maximum; level++)
{
    Equal(new[] { 0, 1, 2, 2, 2 }[level], GrenadierLevels.InitialCharges(level));
    Equal(new[] { 0, 1, 2, 3, 3 }[level], GrenadierLevels.Capacity(level));
    Equal(level >= 3, GrenadierLevels.Replenishes(level));
    Equal(level == 4, GrenadierLevels.Interrupts(level));
    Equal(new[] { 0, 300, 400, 600, 1000 }[level], GrenadierLevels.Price(level));
}

Equal(0, GrenadierLevels.Clamp(-1));
Equal(4, GrenadierLevels.Clamp(int.MaxValue));
Equal(120f, GrenadierLevels.ReplenishSeconds);
Equal(true, GrenadierLevels.TryPurchase(1, 400, out var upgraded, out var remaining));
Equal(2, upgraded);
Equal(0, remaining);
Equal(false, GrenadierLevels.TryPurchase(2, 599, out upgraded, out remaining));
Equal(2, upgraded);
Equal(599, remaining);
Equal(false, GrenadierLevels.TryPurchase(4, 2000, out upgraded, out remaining));
Equal(4, upgraded);
Equal(2000, remaining);
Console.WriteLine("Grenadier level and purchase rules passed.");
