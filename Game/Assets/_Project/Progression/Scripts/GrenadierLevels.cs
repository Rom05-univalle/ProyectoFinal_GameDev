namespace LineaDeRuptura.Progression
{
    public static class GrenadierLevels
    {
        public const int Maximum = 4;
        public const float ReplenishSeconds = 120f;

        public static int Clamp(int level) => System.Math.Clamp(level, 0, Maximum);
        public static int InitialCharges(int level) => System.Math.Min(Clamp(level), 2);
        public static bool Replenishes(int level) => Clamp(level) >= 3;
        public static int Capacity(int level) => Replenishes(level) ? 3 : InitialCharges(level);
        public static bool Interrupts(int level) => Clamp(level) == Maximum;

        public static int Price(int level) => level switch
        {
            1 => 300, 2 => 400, 3 => 600, 4 => 1000, _ => 0
        };

        public static string Effect(int level) => level switch
        {
            1 => "Una granada al iniciar la misión. Mantén Q para apuntar y suelta para lanzar.",
            2 => "Dos granadas al iniciar la misión.",
            3 => "Empieza con dos. Recupera una cada dos minutos, hasta acumular tres.",
            4 => "La explosión interrumpe brevemente a los infectados que sobreviven.",
            _ => "Las granadas se desbloquean con el nivel 1."
        };

        public static bool TryPurchase(int level, int credits, out int nextLevel, out int remaining)
        {
            nextLevel = Clamp(level);
            remaining = credits;
            int price = Price(nextLevel + 1);
            if (price == 0 || credits < price) return false;
            nextLevel++;
            remaining -= price;
            return true;
        }
    }
}
