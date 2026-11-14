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
        private float strideDistance;
        private float lastMoved;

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

            float distance = Vector3.ProjectOnPlane(current - position, Vector3.up).magnitude;
            bool moving = distance > 0.001f && distance < 1f;
            if (!enemy.Alive || enemy.Stunned || Time.time - lastMoved > 0.22f)
                strideDistance = 0;
            if (enemy.Alive && !enemy.Stunned && moving)
            {
                lastMoved = Time.time;
                strideDistance += distance;
                if (strideDistance >= 1.32f)
                {
                    strideDistance -= 1.32f;
                    GameAudio.PlayWorld(AudioCue.EnemyStep, current, enemy: true);
                }
            }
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
            strideDistance = lastMoved = 0;
        }
    }
}
