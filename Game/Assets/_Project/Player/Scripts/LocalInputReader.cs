using Fusion;
using UnityEngine;
using UnityEngine.InputSystem;

namespace LineaDeRuptura.Player
{
    public sealed class LocalInputReader : MonoBehaviour
    {
        [SerializeField] private float sensitivity = 0.12f;
        private PlayerCommand command;
        private NetworkButtons pressed;
        public bool Captured { get; private set; }
        public float Yaw => command.Yaw;
        public float Pitch => command.Pitch;
        public bool Aiming => command.Buttons.IsSet(PlayerButton.Aim);

        public void SetInitialLook(float yaw, float pitch = 6f)
        {
            command.Yaw = Mathf.Repeat(yaw, 360f);
            command.Pitch = Mathf.Clamp(pitch, -65f, 70f);
        }

        public void Capture(bool enabled)
        {
            Captured = enabled;
            Cursor.lockState = enabled ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !enabled;
            command.Move = Vector2.zero;
            command.Buttons = default;
            command.FireHeld = false;
            pressed = default;
        }

        private void Update()
        {
            var keyboard = Keyboard.current;
            var mouse = Mouse.current;
            if (keyboard == null || mouse == null) return;
            if (keyboard.escapeKey.wasPressedThisFrame && Captured) Capture(false);
            if (!Captured) return;
            var delta = mouse.delta.ReadValue() * (sensitivity * UI.OptionsMenu.LookScale);
            command.Yaw = Mathf.Repeat(command.Yaw + delta.x, 360f);
            command.Pitch = Mathf.Clamp(command.Pitch + (UI.OptionsMenu.InvertY ? delta.y : -delta.y), -65f, 70f);
            command.Move = Vector2.ClampMagnitude(new Vector2(
                (keyboard.dKey.isPressed ? 1 : 0) - (keyboard.aKey.isPressed ? 1 : 0),
                (keyboard.wKey.isPressed ? 1 : 0) - (keyboard.sKey.isPressed ? 1 : 0)), 1f);
            command.Buttons.Set(PlayerButton.Run, keyboard.leftShiftKey.isPressed);
            command.Buttons.Set(PlayerButton.Aim, mouse.rightButton.isPressed);
            command.FireHeld = mouse.leftButton.isPressed;
            command.Buttons.Set(PlayerButton.Fire, command.FireHeld);
            command.Buttons.Set(PlayerButton.PrepareGrenade, keyboard.qKey.isPressed);
            Latch(PlayerButton.ThrowGrenade, keyboard.qKey.wasReleasedThisFrame);
            if (mouse.leftButton.wasPressedThisFrame)
            {
                command.FirePressSerial++;
                Latch(PlayerButton.Fire, true);
            }
            Latch(PlayerButton.Crouch, keyboard.leftCtrlKey.wasPressedThisFrame);
            Latch(PlayerButton.Jump, keyboard.spaceKey.wasPressedThisFrame);
            Latch(PlayerButton.Dodge, keyboard.leftAltKey.wasPressedThisFrame);
            Latch(PlayerButton.Reload, keyboard.rKey.wasPressedThisFrame);
            command.Buttons.Set(PlayerButton.Assist, keyboard.eKey.isPressed);
            Latch(PlayerButton.Interact, keyboard.eKey.wasPressedThisFrame);
            Latch(PlayerButton.Heal, keyboard.hKey.wasPressedThisFrame);
            Latch(PlayerButton.HealAlly, keyboard.fKey.wasPressedThisFrame);
            Latch(PlayerButton.Slot0, keyboard.digit1Key.wasPressedThisFrame);
            Latch(PlayerButton.Slot1, keyboard.digit2Key.wasPressedThisFrame);
            Latch(PlayerButton.DeployAmmo, keyboard.gKey.wasPressedThisFrame);
            Latch(PlayerButton.Ping, mouse.middleButton.wasPressedThisFrame || keyboard.vKey.wasPressedThisFrame);
        }

        private void Latch(PlayerButton button, bool down)
        {
            if (down) pressed.Set(button, true);
        }

        public PlayerCommand Read()
        {
            var result = command;
            if (Camera.main != null) result.AimOrigin = Camera.main.transform.position;
            foreach (PlayerButton button in System.Enum.GetValues(typeof(PlayerButton)))
                if (pressed.IsSet(button)) result.Buttons.Set(button, true);
            pressed = default;
            return result;
        }

        private void OnDisable() => Capture(false);
    }
}
