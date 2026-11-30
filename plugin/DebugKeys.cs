using Allaugh.Roguelike.TopDown_Custom;
using MoreMountains.TopDownEngine;
using UnityEngine;

namespace XInvaderThai
{
    // Debug only (config DumpText = true): F8 toggles player invulnerability, F9 fills the EXP bar,
    // so the level-up and add-on screens can be checked for Thai layout without playing a whole run.
    internal sealed class DebugKeys : MonoBehaviour
    {
        internal static void Create()
        {
            var go = new GameObject("XInvaderThai.DebugKeys");
            DontDestroyOnLoad(go);
            go.hideFlags = HideFlags.HideAndDontSave;
            go.AddComponent<DebugKeys>();
        }

        private void Update()
        {
            if (Input.GetKeyDown(KeyCode.F8) && TopDown_custom_myCharacter.instance != null)
            {
                Health health = TopDown_custom_myCharacter.instance.GetComponent<Health>();
                if (health != null)
                {
                    health.ImmuneToDamage = !health.ImmuneToDamage;
                    Plugin.Debug("invulnerable: " + health.ImmuneToDamage);
                }
            }
            if (Input.GetKeyDown(KeyCode.F9) && Infinity_mode_game_manager.instance != null)
            {
                Infinity_mode_game_manager.instance.current_exp = 1e9f;
                Plugin.Debug("EXP filled");
            }
        }
    }
}
