using LineaDeRuptura.Combat;
using LineaDeRuptura.Equipment;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Player;
using UnityEngine;

namespace LineaDeRuptura.Audio
{
    public sealed class PlayerAudio : MonoBehaviour
    {
        private PlayerMotor motor;
        private PlayerCombat combat;
        private PlayerVitals vitals;
        private bool observing;
        private bool reloading;
        private bool magazineInserted;
        private bool healing;
        private int shot;
        private int melee;
        private int contact;
        private int reload;
        private int dry;
        private int interaction;
        private int deploy;
        private int heal;
        private float health;
        private float nextHeartbeat;
        private float nextPainVoice;
        private Vector3 previousPosition;
        private float stride;
        private float previousGaitPhase = -1;
        private WeaponId reloadWeapon;

        private bool IsFemale => motor != null && motor.Operator == OperatorClass.Medic;

        private void Awake()
        {
            motor = GetComponent<PlayerMotor>();
            combat = GetComponent<PlayerCombat>();
            vitals = GetComponent<PlayerVitals>();
        }

        public void ResetObservation() => observing = false;

        public void Observe(string state, bool changed, Animator animator)
        {
            if (!observing)
            {
                observing = true;
                shot = combat.ShotSerial;
                melee = combat.MeleeSerial;
                contact = combat.MeleeContactSerial;
                reload = combat.ReloadCompleteSerial;
                dry = combat.DryFireSerial;
                interaction = combat.InteractionSerial;
                deploy = combat.DeploySerial;
                heal = vitals.HealCompleteSerial;
                health = vitals.Health;
                reloading = combat.Reloading;
                magazineInserted = reloading;
                reloadWeapon = combat.Equipped.Id;
                healing = vitals.Healing;
                previousPosition = transform.position;
                stride = 0;
                previousGaitPhase = -1;
                return;
            }

            PlayCombat();
            PlayVitals();
            PlayMotion(state, changed, animator);
        }

        private void PlayCombat()
        {
            if (Changed(ref shot, combat.ShotSerial))
            {
                GameAudio.PlayWorld(combat.LastShotWeapon == WeaponId.Rifle ? AudioCue.Rifle : AudioCue.Pistol,
                    combat.ShotOrigin);
                PlayImpact(combat.ShotImpact, combat.ImpactPoint, false);
            }
            if (Changed(ref melee, combat.MeleeSerial))
                Play(combat.LastMeleeWeapon switch
                {
                    WeaponId.Axe => AudioCue.Axe,
                    WeaponId.Bat => AudioCue.Bat,
                    _ => AudioCue.Machete
                });
            if (Changed(ref contact, combat.MeleeContactSerial))
                PlayImpact(combat.MeleeImpact, combat.MeleeContactPoint, true);
            if (Changed(ref dry, combat.DryFireSerial)) Play(AudioCue.DryFire);

            if (combat.Reloading && !reloading)
            {
                reloadWeapon = combat.Equipped.Id;
                magazineInserted = false;
                Play(ReloadCue(AudioCue.PistolMagazineOut, AudioCue.RifleMagazineOut));
            }
            if (combat.Reloading && !magazineInserted &&
                combat.ReloadRemaining < (reloadWeapon == WeaponId.Rifle ? 0.71f : 0.49f))
            {
                magazineInserted = true;
                Play(ReloadCue(AudioCue.PistolMagazineIn, AudioCue.RifleMagazineIn));
            }
            if (Changed(ref reload, combat.ReloadCompleteSerial))
                Play(combat.LastReloadWeapon == WeaponId.Rifle ? AudioCue.RifleBolt : AudioCue.PistolBolt);
            reloading = combat.Reloading;

            if (Changed(ref interaction, combat.InteractionSerial))
                Play(combat.LastInteraction switch
                {
                    InteractionResult.Panel => AudioCue.Panel,
                    InteractionResult.Supply => AudioCue.Supply,
                    _ => AudioCue.Pickup
                });
            if (Changed(ref deploy, combat.DeploySerial)) Play(AudioCue.Deploy);
        }

        private void PlayVitals()
        {
            if (vitals.Healing && !healing) Play(AudioCue.HealStart);
            healing = vitals.Healing;
            if (Changed(ref heal, vitals.HealCompleteSerial)) Play(AudioCue.HealDone);
            float next = vitals.Health;
            if (next < health)
            {
                if (next <= 0)
                {
                    Play(AudioCue.Down);
                    Play(IsFemale ? AudioCue.VoiceDownFemale : AudioCue.VoiceDownMale, transform.position + Vector3.up * 1.55f);
                }
                else
                {
                    Play(AudioCue.Damage);
                    if (Time.time >= nextPainVoice)
                    {
                        nextPainVoice = Time.time + 1.35f;
                        Play(IsFemale ? AudioCue.VoicePainFemale : AudioCue.VoicePainMale, transform.position + Vector3.up * 1.55f);
                    }
                }
            }
            if (next > 0 && next <= 25 && combat.HasInputAuthority && Time.time >= nextHeartbeat)
            {
                GameAudio.PlayUi(AudioCue.Critical);
                nextHeartbeat = Time.time + Mathf.Lerp(1.15f, 1.85f, next / 25f);
            }
            health = next;
        }

        private void PlayMotion(string state, bool changed, Animator animator)
        {
            var position = transform.position;
            var step = position - previousPosition;
            previousPosition = position;
            if (changed)
            {
                stride = 0;
                previousGaitPhase = -1;
                if (state == "Dodge") Play(AudioCue.Roll);
                if (state == "JumpStart") Play(AudioCue.Jump);
                if (state == "Land") Play(AudioCue.Land, position);
            }

            var cue = state switch
            {
                "CrouchWalk" => AudioCue.Crouch,
                "Walk" => AudioCue.Walk,
                "Run" => AudioCue.Run,
                _ => AudioCue.None
            };
            if (cue == AudioCue.None || step.sqrMagnitude > 2.25f)
            {
                stride = 0;
                previousGaitPhase = -1;
                return;
            }

            if (cue != AudioCue.Crouch)
            {
                var gait = animator.GetCurrentAnimatorStateInfo(0);
                if (animator.IsInTransition(0) || !gait.IsName(state))
                {
                    previousGaitPhase = -1;
                    return;
                }

                // Both locomotion clips contain two footfalls per loop.
                float phase = gait.normalizedTime * 2f;
                bool contact = previousGaitPhase >= 0 && phase >= previousGaitPhase &&
                    Mathf.FloorToInt(phase) > Mathf.FloorToInt(previousGaitPhase);
                previousGaitPhase = phase;
                if (contact) Play(cue, position);
                return;
            }

            stride += new Vector2(step.x, step.z).magnitude;
            const float length = 0.78f;
            if (stride < length) return;
            stride %= length;
            Play(cue, position);
        }

        private AudioCue ReloadCue(AudioCue pistol, AudioCue rifle) => reloadWeapon == WeaponId.Rifle ? rifle : pistol;

        private static bool Changed(ref int previous, int next)
        {
            if (previous == next) return false;
            previous = next;
            return true;
        }

        private void PlayImpact(CombatImpact impact, Vector3 position, bool melee)
        {
            var cue = impact switch
            {
                CombatImpact.Head => AudioCue.Headshot,
                CombatImpact.Body => melee ? AudioCue.MeleeSlashHit : AudioCue.Flesh,
                CombatImpact.Surface => AudioCue.Metal,
                _ => AudioCue.None
            };
            if (cue != AudioCue.None) GameAudio.PlayWorld(cue, position);
            if (melee && impact == CombatImpact.Head)
                GameAudio.PlayWorld(AudioCue.MeleeSlashHit, position);
            if (combat.HasInputAuthority && impact is (CombatImpact.Body or CombatImpact.Head))
                GameAudio.PlayUi(impact == CombatImpact.Head ? AudioCue.HeadConfirm : AudioCue.HitConfirm);
        }

        private void Play(AudioCue cue) => Play(cue, transform.position + Vector3.up);
        private static void Play(AudioCue cue, Vector3 position) => GameAudio.PlayWorld(cue, position);
    }
}
