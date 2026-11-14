using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace LineaDeRuptura.Audio
{
    public sealed class UiAudio : MonoBehaviour, IPointerEnterHandler
    {
        [SerializeField] private AudioCue activation = AudioCue.Click;
        private Selectable selectable;

        private void OnEnable()
        {
            selectable = GetComponent<Selectable>();
            if (selectable is Button button) button.onClick.AddListener(PlayActivation);
            if (selectable is Toggle toggle) toggle.onValueChanged.AddListener(PlayToggle);
        }

        private void OnDisable()
        {
            if (selectable is Button button) button.onClick.RemoveListener(PlayActivation);
            if (selectable is Toggle toggle) toggle.onValueChanged.RemoveListener(PlayToggle);
        }

        public void OnPointerEnter(PointerEventData data)
        {
            if (selectable.IsInteractable()) GameAudio.PlayUi(AudioCue.Hover);
        }

        private void PlayActivation() => GameAudio.PlayUi(activation);
        private void PlayToggle(bool value) => PlayActivation();
    }
}
