using System;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Progression;
using UnityEngine;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class ClassMenu : MonoBehaviour
    {
        [SerializeField] private Button[] tabs;
        [SerializeField] private Text designation, title, role, credits, perkTitle, perkDetail;
        [SerializeField] private Button equip, buy, back;
        [SerializeField] private Button[] nodes;
        [SerializeField] private Image[] symbols;
        [SerializeField] private Text[] captions;
        [SerializeField] private Sprite[] insignias, portraits;
        [SerializeField] private Image portrait;
        private OperatorClass viewed;
        private int selected;
        private bool confirming;
        private bool lobbyContext;
        private OperatorClass lobbyClass;
        private Action<OperatorClass> onLobbyEquip;
        public Button FirstAction => tabs[(int)viewed];
        public event Action Back;

        private static readonly string[] Roles = { "Control de grupos", "Medicina de campo", "Fuego sostenido", "Rescate y combate cercano" };
        private static readonly string[] Names = {
            "Lanzamiento", "Carga doble", "Reposición", "Onda de choque",
            "Reserva de emergencia", "Vendaje rápido", "Cura reforzada", "Triaje de campo",
            "Recarga rápida", "Mira cerrada", "Suministro móvil", "Fusil de dotación",
            "Golpe medido", "Paso de rescate", "Segundo aire", "Corte de rescate"
        };
        private static readonly string[] Effects = {
            "Empiezas con 1 granada fragmentaria. Mantén Q para apuntar el arco y suelta para lanzar.",
            "Aumenta tu carga inicial a 2 granadas al comenzar cada misión.",
            "Regenera 1 granada automáticamente cada 2 minutos, hasta acumular un máximo de 3.",
            "La explosión aturde e interrumpe brevemente a los infectados que sobreviven al impacto.",
            "Empiezas cada misión con 1 botiquín adicional. Pulsa H para curarte o F para curar aliados (+25 % extra como Médico).",
            "Aplicas los botiquines un 25 % más rápido a ti y a tus compañeros.",
            "Tus botiquines restauran un 25 % más de salud (y aún más al curar compañeros).",
            "Reanimas a compañeros caídos el doble de rápido (50 % menos tiempo) y tus botiquines restauran un 50 % más de salud.",
            "Recargas pistola y fusil un 25 % más rápido.",
            "Mejora la precisión y el zoom táctico al apuntar con armas de fuego.",
            "Exclusivo de Fusilero: empiezas con 2 cajas portátiles de munición (en vez de 1). Pulsa G para desplegarlas al equipo.",
            "Comienzas cada misión equipado directamente con un fusil Tier 2 y reserva completa.",
            "Los ataques cuerpo a cuerpo consumen un 22 % menos de resistencia.",
            "La voltereta evasiva consume un 21 % menos de resistencia.",
            "Recuperas resistencia un 25 % más rápido al descansar.",
            "El hacha de rescate inflige un 40 % más de daño en ataques con resistencia."
        };

        private void Awake()
        {
            for (int i = 0; i < tabs.Length; i++)
            {
                var op = (OperatorClass)i;
                tabs[i].onClick.AddListener(() => Show(op));
            }
            for (int i = 0; i < nodes.Length; i++)
            {
                int level = i + 1;
                nodes[i].onClick.AddListener(() => Select(level));
            }
            equip.onClick.AddListener(EquipViewed);
            buy.onClick.AddListener(Buy);
            back.onClick.AddListener(GoBack);
        }

        public void OpenForSolo()
        {
            lobbyContext = false;
            onLobbyEquip = null;
        }

        public void OpenForLobby(OperatorClass currentClass, Action<OperatorClass> onEquip)
        {
            lobbyContext = true;
            lobbyClass = currentClass;
            onLobbyEquip = onEquip;
        }

        private void EquipViewed()
        {
            ClassProfile.Selected = viewed;
            if (lobbyContext)
            {
                lobbyClass = viewed;
                onLobbyEquip?.Invoke(viewed);
            }
            Refresh();
        }

        public void GoBack()
        {
            if (confirming) { confirming = false; Refresh(); }
            else Back?.Invoke();
        }

        private void OnEnable() => Show(lobbyContext ? lobbyClass : ClassProfile.Selected);

        private void Show(OperatorClass op)
        {
            viewed = op;
            Select(Math.Min(GrenadierLevels.Maximum, ClassProfile.Level(op) + 1));
        }

        private void Select(int level)
        {
            selected = level;
            confirming = false;
            Refresh();
        }

        private void Buy()
        {
            bool bought = confirming && ClassProfile.TryBuy(viewed, selected);
            confirming = !confirming && ClassProfile.Level(viewed) < selected;
            if (bought && lobbyContext && viewed == lobbyClass)
                onLobbyEquip?.Invoke(viewed);
            Refresh();
        }

        private void Refresh()
        {
            int owned = ClassProfile.Level(viewed);
            int balance = ClassProfile.Credits(viewed);
            int group = (int)viewed * 4;
            bool equipped = lobbyContext ? (lobbyClass == viewed) : (ClassProfile.Selected == viewed);
            title.text = ClassProfile.Label(viewed);
            role.text = Roles[(int)viewed];
            portrait.sprite = portraits[(int)viewed];
            designation.text = lobbyContext
                ? (equipped ? "ACTIVA  /  EN SALA" : "DISPONIBLE  /  EN SALA")
                : (equipped ? "EQUIPADA  /  INDIVIDUAL" : "OPERADOR DISPONIBLE");
            credits.text = balance.ToString("N0") + "  PUNTOS";
            equip.interactable = !equipped;
            equip.GetComponentInChildren<Text>().text = equipped
                ? (lobbyContext ? "EN USO EN SALA" : "CLASE EQUIPADA")
                : (lobbyContext ? "USAR EN SALA" : "EQUIPAR CLASE");
            for (int i = 0; i < tabs.Length; i++)
            {
                tabs[i].GetComponentInChildren<Text>().text = ClassProfile.Label((OperatorClass)i);
                bool active = i == (int)viewed;
                if (!QuarantineChoice.Apply(tabs[i], active))
                    Paint(tabs[i], active ? new Color32(126, 43, 55, 255) : new Color32(50, 51, 53, 255));
            }
            for (int i = 0; i < nodes.Length; i++)
            {
                int level = i + 1;
                symbols[i].sprite = insignias[group + i];
                var state = level <= owned ? (equipped ? "ACTIVO" : "ADQUIRIDO") :
                    level == owned + 1 ? GrenadierLevels.Price(level) + " PTS" : "BLOQUEADO";
                captions[i].text = $"NIVEL {level}   /   {state}";
                symbols[i].color = level > owned + 1 ? new Color32(151, 159, 161, 255) : Color.white;
                captions[i].color = level == selected ? new Color32(255, 210, 218, 255) : Color.white;
                Paint(nodes[i], level == selected ? new Color32(255, 91, 112, 255) : Color.white);
            }
            perkTitle.text = Names[group + selected - 1];
            perkDetail.text = Effects[group + selected - 1];
            if (selected == ClassProfile.BaseLevel)
            {
                buy.interactable = false;
                buy.GetComponentInChildren<Text>().text = "INCLUIDO";
                return;
            }
            int price = GrenadierLevels.Price(selected);
            buy.interactable = selected == owned + 1 && balance >= price;
            buy.GetComponentInChildren<Text>().text = selected <= owned ? "ADQUIRIDO" :
                selected > owned + 1 ? $"REQUIERE NIVEL {selected - 1}" :
                balance < price ? $"FALTAN {price - balance} PTS" :
                confirming ? $"CONFIRMAR  /  {price} PTS" : $"COMPRAR  /  {price} PTS";
        }

        private static void Paint(Button button, Color normal)
        {
            var colors = button.colors;
            colors.normalColor = normal;
            button.colors = colors;
        }
    }
}
