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
        [SerializeField] private Text designation;
        [SerializeField] private Text title;
        [SerializeField] private Text role;
        [SerializeField] private Text credits;
        [SerializeField] private Text perkTitle;
        [SerializeField] private Text perkDetail;
        [SerializeField] private Button equip;
        [SerializeField] private Button buy;
        [SerializeField] private Button back;
        private OperatorClass viewed;
        private Text equipLabel;
        private Text buyLabel;
        public Button FirstAction => tabs[(int)viewed];
        public event Action Back;

        private void Awake()
        {
            for (int index = 0; index < tabs.Length; index++)
            {
                var selection = (OperatorClass)index;
                tabs[index].onClick.AddListener(() => Show(selection));
            }
            equipLabel = equip.GetComponentInChildren<Text>();
            buyLabel = buy.GetComponentInChildren<Text>();
            equip.onClick.AddListener(Equip);
            buy.onClick.AddListener(Buy);
            back.onClick.AddListener(() => Back?.Invoke());
        }

        private void OnEnable() => Show(ClassProfile.Selected);

        private void Show(OperatorClass selection)
        {
            viewed = selection;
            bool equipped = ClassProfile.Selected == selection;
            bool medical = selection == OperatorClass.Medic;
            bool grenadier = selection == OperatorClass.Combatant;
            int available = ClassProfile.Credits(selection);
            bool owned = medical && ClassProfile.HasMedicalKit;
            title.text = ClassProfile.Label(selection);
            designation.text = equipped ? "EQUIPADA PARA CAMPAÑA INDIVIDUAL" : "DISPONIBLE PARA CAMPAÑA INDIVIDUAL";
            role.text = selection switch
            {
                OperatorClass.Medic => "Perfil de apoyo médico.",
                OperatorClass.Technician => "Perfil de operación y reparación.",
                OperatorClass.Scout => "Especialista cuerpo a cuerpo. Empieza con pistola y hacha.",
                _ => "Perfil de primera línea."
            };
            credits.text = $"{available:N0} monedas";
            perkTitle.text = medical ? "Reserva de emergencia" : "Mejoras de clase";
            perkDetail.text = medical
                ? "Empieza las operaciones individuales con un botiquín. Se equipa al comprar."
                : "El catálogo de esta clase está en preparación.";
            buy.gameObject.SetActive(medical);
            buy.interactable = medical && !owned && available >= ClassProfile.MedicalKitPrice;
            buyLabel.text = owned ? "ADQUIRIDA" : $"COMPRAR  /  {ClassProfile.MedicalKitPrice}";
            if (grenadier) ShowGrenadier(available);
            equip.interactable = !equipped;
            equipLabel.text = equipped ? "CLASE EQUIPADA" : "EQUIPAR CLASE";
            for (int index = 0; index < tabs.Length; index++)
            {
                var tab = tabs[index];
                tab.GetComponentInChildren<Text>().text = ClassProfile.Label((OperatorClass)index) +
                    ((OperatorClass)index == ClassProfile.Selected ? "  ·  EQUIPADA" : "");
                var colors = tab.colors;
                colors.normalColor = index == (int)viewed ? new Color32(103, 34, 44, 255) : new Color32(37, 43, 47, 255);
                colors.selectedColor = new Color32(122, 46, 57, 255);
                tab.colors = colors;
            }
        }

        private void ShowGrenadier(int available)
        {
            int level = ClassProfile.GrenadierLevel;
            int next = level + 1;
            int price = GrenadierLevels.Price(next);
            perkTitle.text = $"Granadas · Nivel {level}/{GrenadierLevels.Maximum}";
            perkDetail.text = price > 0 ? $"Nivel {next} · {GrenadierLevels.Effect(next)}" : GrenadierLevels.Effect(level);
            buy.gameObject.SetActive(true);
            buy.interactable = price > 0 && available >= price;
            buyLabel.text = price > 0 ? $"COMPRAR NIVEL {next}  /  {price}" : "NIVEL MÁXIMO";
        }

        private void Equip()
        {
            ClassProfile.Selected = viewed;
            Show(viewed);
        }

        private void Buy()
        {
            bool bought = viewed == OperatorClass.Combatant
                ? ClassProfile.TryBuyGrenadierLevel() : ClassProfile.TryBuyMedicalKit(viewed);
            if (bought) Show(viewed);
        }
    }
}
