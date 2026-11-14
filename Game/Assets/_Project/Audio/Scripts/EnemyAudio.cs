using LineaDeRuptura.Missions;
using UnityEngine;

namespace LineaDeRuptura.Audio
{
    public sealed class EnemyAudio
    {
        private bool observing;
        private bool alerted;
        private float health;
        private float nextBreath;
        private float nextReaction;
        private int attack;
        private Vector3 position;

        public void Observe(EnemyAgent enemy)
        {
            var current = enemy.transform.position;
            if (!observing)
            {
                observing = true;
                health = enemy.Health;
                attack = enemy.AttackSerial;
                alerted = attack != 0;
                position = current;
                nextBreath = Time.time + Random.Range(0.9f, 3.7f);
                return;
            }

            bool moving = (current - position).sqrMagnitude > 0.000001f;
            var cue = AudioCue.None;
            if (health > 0 && !enemy.Alive) cue = AudioCue.EnemyDown;
            else if (enemy.Alive && attack != enemy.AttackSerial) cue = AudioCue.EnemyAttack;
            else if (enemy.Alive && enemy.Health < health && Time.time >= nextReaction)
            {
                cue = AudioCue.EnemyImpact;
                nextReaction = Time.time + 0.38f;
            }
            else if (enemy.Alive && moving && !alerted)
            {
                alerted = true;
                cue = AudioCue.EnemyAlert;
            }
            else if (enemy.Alive && !enemy.Stunned && Time.time >= nextBreath)
                cue = AudioCue.EnemyBreath;

            position = current;
            health = enemy.Health;
            attack = enemy.AttackSerial;
            if (cue == AudioCue.None) return;
            nextBreath = Time.time + Random.Range(3.5f, 6.5f);
            GameAudio.PlayWorld(cue, current + Vector3.up * 1.4f, enemy: true);
        }

        public void Reset()
        {
            observing = false;
            nextReaction = 0;
        }
    }
}
