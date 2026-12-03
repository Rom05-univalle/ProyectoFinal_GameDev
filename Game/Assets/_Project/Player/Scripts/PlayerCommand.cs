using Fusion;
using UnityEngine;

namespace LineaDeRuptura.Player
{
    public enum PlayerButton
    {
        Run, Crouch, Jump, Dodge, Aim, Fire, Reload, Interact, Heal, Slot0, Slot1, DeployAmmo,
        PrepareGrenade, ThrowGrenade, Assist, HealAlly, Ping
    }

    public struct PlayerCommand : INetworkInput
    {
        public Vector2 Move;
        public int FirePressSerial;
        public NetworkBool FireHeld;
        public float Yaw;
        public float Pitch;
        public Vector3 AimOrigin;
        public NetworkButtons Buttons;
    }
}
