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
            "Empieza con una granada. Mantén Q para ver el arco y suelta para lanzarla.",
            "Lleva dos granadas al iniciar cada misión.",
            "Empieza con dos granadas. Recupera una cada 120 s hasta llevar tres.",
            "La explosión interrumpe durante 1,15 s a los infectados expuestos que sobreviven.",
            "Empieza con un botiquín. Pulsa H para curarte en individual o cooperativo.",
            "Usar un botiquín tarda 1,5 s en lugar de 2 s.",
            "Cada botiquín restaura hasta 60 de salud propia.",
            "Mantén E junto a un compañero caído para reanimarlo en 2,5 s en vez de 5 s. Tus botiquines curan hasta 70.",
            "Recarga pistola y fusil un 25 % más rápido.",
            "Al apuntar con un arma de fuego, el campo de visión se cierra de 48° a 43°.",
            "Exclusivo de Fusilero: empieza con dos cajas portátiles de munición (en vez de una). Pulsa G para desplegarlas para el equipo.",
            "Empieza con un fusil Tier 2, cargador de 30 y reserva de 90. El machete ocupa la segunda ranura.",
            "Cada ataque cuerpo a cuerpo con estamina consume 14 puntos en lugar de 18.",
            "La voltereta consume 22 puntos de estamina en lugar de 28.",
            "Recupera 27,5 puntos de estamina por segundo durante el descanso.",
            "El hacha inflige 64 de daño con estamina y 21 con fatiga."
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
            equip.onClick.AddListener(() => { ClassProfile.Selected = viewed; Refresh(); });
            buy.onClick.AddListener(Buy);
            back.onClick.AddListener(GoBack);
        }

        public void GoBack()
        {
            if (confirming) { confirming = false; Refresh(); }
            else Back?.Invoke();
        }

        private void OnEnable() => Show(ClassProfile.Selected);

        private void Show(OperatorClass op)
        {
            viewed = op;
            Select(Math.Min(4, ClassProfile.Level(op) + 1));
        }

        private void Select(int level)
        {
            selected = level;
            confirming = false;
            Refresh();
        }

        private void Buy()
        {
            if (confirming) ClassProfile.TryBuy(viewed, selected);
            confirming = !confirming && ClassProfile.Level(viewed) < selected;
            Refresh();
        }

        private void Refresh()
        {
            int owned = ClassProfile.Level(viewed);
            int balance = ClassProfile.Credits(viewed);
            int group = (int)viewed * 4;
            bool equipped = ClassProfile.Selected == viewed;
            title.text = ClassProfile.Label(viewed);
            role.text = Roles[(int)viewed];
            portrait.sprite = portraits[(int)viewed];
            designation.text = equipped ? "EQUIPADA  /  INDIVIDUAL" : "OPERADOR DISPONIBLE";
            credits.text = balance.ToString("N0") + "  PUNTOS";
            equip.interactable = !equipped;
            equip.GetComponentInChildren<Text>().text = equipped ? "CLASE EQUIPADA" : "EQUIPAR CLASE";
            for (int i = 0; i < tabs.Length; i++)
            {
                tabs[i].GetComponentInChildren<Text>().text = ClassProfile.Label((OperatorClass)i);
                Paint(tabs[i], i == (int)viewed ? new Color32(126,43,55,255) : new Color32(44,52,57,255));
            }
            for (int i = 0; i < nodes.Length; i++)
            {
                int level = i + 1;
                symbols[i].sprite = insignias[group+i];
                var state = level <= owned ? (equipped ? "ACTIVO" : "ADQUIRIDO") :
                    level == owned + 1 ? GrenadierLevels.Price(level) + " PTS" : "BLOQUEADO";
                captions[i].text = $"N{level}   /   {state}";
                symbols[i].color = level > owned + 1 ? new Color32(151,159,161,255) : Color.white;
                captions[i].color = level == selected ? new Color32(255,210,218,255) : Color.white;
                Paint(nodes[i], level == selected ? new Color32(255,91,112,255) : Color.white);
            }
            perkTitle.text = Names[group+selected-1];
            perkDetail.text = Effects[group+selected-1];
            int price = GrenadierLevels.Price(selected);
            buy.interactable = selected == owned + 1 && balance >= price;
            buy.GetComponentInChildren<Text>().text = selected <= owned ? "ADQUIRIDO" :
                selected > owned + 1 ? $"REQUIERE NIVEL {selected-1}" :
                balance < price ? $"FALTAN {price-balance} PTS" :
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
