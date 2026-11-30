using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace XInvaderThai
{
    // Labels typed straight into the game's scenes and prefabs (no Text_localizer): "LANGUAGE", "TRY AGAIN"...
    // th.json "ui" maps FNV-1a 64 of the exact English text to Thai, so the mod never ships the English.
    // Applied to every TMP text in memory (scene objects and loaded prefabs) while Thai is the language,
    // and put back when the player switches to another language.
    internal static class UiText
    {
        private static readonly Dictionary<TMP_Text, (string english, string thai)> Applied =
            new Dictionary<TMP_Text, (string, string)>();

        internal static string Key(string text)
        {
            ulong h = 0xcbf29ce484222325UL;
            foreach (char c in text)
            {
                h ^= c;
                h *= 0x100000001b3UL;
            }
            return h.ToString("x16");
        }

        internal static void Refresh()
        {
            try
            {
                if (Plugin.Ready && Plugin.IsThai(Settings_static_data.lang))
                {
                    Apply();
                }
                else
                {
                    Revert();
                }
            }
            catch (Exception e)
            {
                Plugin.Error("UI text refresh failed", e);
            }
        }

        private static void Apply()
        {
            int count = 0;
            foreach (TMP_Text text in Resources.FindObjectsOfTypeAll<TMP_Text>())
            {
                if (text == null)
                {
                    continue;
                }
                string current = text.text;
                if (string.IsNullOrEmpty(current) || current.Length > 200)
                {
                    continue;
                }
                if (Applied.TryGetValue(text, out var done) && done.thai == current)
                {
                    continue;
                }
                string thai = ThaiData.Ui(Key(current));
                if (thai == null)
                {
                    continue;
                }
                Applied[text] = (current, thai);
                text.text = thai;
                count++;
            }
            if (count > 0)
            {
                Plugin.Debug($"UI text: {count} labels set to Thai");
            }
        }

        private static void Revert()
        {
            if (Applied.Count == 0)
            {
                return;
            }
            foreach (KeyValuePair<TMP_Text, (string english, string thai)> entry in Applied)
            {
                if (entry.Key != null && entry.Key.text == entry.Value.thai)
                {
                    entry.Key.text = entry.Value.english;
                }
            }
            Applied.Clear();
        }
    }
}
