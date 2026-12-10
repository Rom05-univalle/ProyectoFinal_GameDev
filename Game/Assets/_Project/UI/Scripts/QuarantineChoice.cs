using UnityEngine;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    [DisallowMultipleComponent, RequireComponent(typeof(Button))]
    public sealed class QuarantineChoice : MonoBehaviour
    {
        [SerializeField] private Sprite inactive, active, disabled;

        public static bool Apply(Button button, bool chosen)
        {
            if (!button.TryGetComponent<QuarantineChoice>(out var style)) return false;

            var face = chosen ? style.active : style.inactive;
            if (button.image.sprite != face) button.image.sprite = face;

            // The chosen option can be disabled to prevent selecting it twice.
            var states = button.spriteState;
            var disabledFace = chosen ? style.active : style.disabled;
            if (states.disabledSprite != disabledFace)
            {
                states.disabledSprite = disabledFace;
                button.spriteState = states;
            }
            return true;
        }
    }
}
