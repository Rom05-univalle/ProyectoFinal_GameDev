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
            1 => 150, 2 => 250, 3 => 350, 4 => 450, _ => 0
        };

        public static string Effect(int level) => level switch
        {
            1 => "Empiezas con 1 granada fragmentaria. Mantén Q para apuntar el arco y suelta para lanzar.",
            2 => "Aumenta tu carga inicial a 2 granadas al comenzar cada misión.",
            3 => "Regenera 1 granada automáticamente cada 2 minutos, hasta acumular un máximo de 3.",
            4 => "La explosión aturde e interrumpe brevemente a los infectados que sobreviven al impacto.",
            _ => "Las granadas se desbloquean al nivel 1."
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
