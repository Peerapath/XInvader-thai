using System;
using System.Collections.Generic;
using System.Linq;
using PixelCrushers.DialogueSystem;
using UnityEngine;

namespace XInvaderThai
{
    // Dialogue System databases hold one field per language: "en", "ko", ... on each line and
    // "Display Name en", ... on each actor. Thai goes into "th" / "Display Name th".
    internal static class ThaiDialogue
    {
        private static readonly HashSet<DialogueEntry> Done = new HashSet<DialogueEntry>();

        // "en" -> "th", "Menu Text en" -> "Menu Text th"; null for fields that are not English text.
        internal static string ThaiTitle(string title)
        {
            if (title == "en")
            {
                return Plugin.DialogueCode;
            }
            if (title != null && title.EndsWith(" en", StringComparison.Ordinal))
            {
                return title.Substring(0, title.Length - 3) + " " + Plugin.DialogueCode;
            }
            return null;
        }

        internal static IEnumerable<DialogueDatabase> Databases()
        {
            var all = new HashSet<DialogueDatabase>(Resources.FindObjectsOfTypeAll<DialogueDatabase>());
            if (DialogueManager.hasInstance && DialogueManager.masterDatabase != null)
            {
                all.Add(DialogueManager.masterDatabase);
            }
            return all;
        }

        internal static string EntryKey(Conversation conversation, DialogueEntry entry, string title) =>
            $"conv/{conversation.Title}/{entry.id}/{title}";

        internal static string ActorKey(Actor actor, string title) => $"actor/{actor.Name}/{title}";

        private static string Thai(string key, string english)
        {
            string text = ThaiData.Dlg(key);
            if (text == null && ThaiData.Spike != null && !string.IsNullOrEmpty(english))
            {
                text = ThaiData.Spike;
            }
            return text ?? english;
        }

        internal static void Ensure()
        {
            if (!ThaiData.Loaded)
            {
                return;
            }
            try
            {
                int lines = 0, actors = 0;
                foreach (DialogueDatabase db in Databases())
                {
                    foreach (Conversation conversation in db.conversations ?? Enumerable.Empty<Conversation>())
                    {
                        foreach (DialogueEntry entry in conversation.dialogueEntries ?? Enumerable.Empty<DialogueEntry>())
                        {
                            if (entry?.fields == null || !Done.Add(entry))
                            {
                                continue;
                            }
                            foreach (Field field in entry.fields.ToList())
                            {
                                string th = ThaiTitle(field.title);
                                if (th != null)
                                {
                                    Field.SetValue(entry.fields, th, Thai(EntryKey(conversation, entry, field.title), field.value), FieldType.Localization);
                                    lines++;
                                }
                            }
                        }
                    }
                    foreach (Actor actor in db.actors ?? Enumerable.Empty<Actor>())
                    {
                        if (actor?.fields == null)
                        {
                            continue;
                        }
                        foreach (Field field in actor.fields.ToList())
                        {
                            string th = ThaiTitle(field.title);
                            if (th == null)
                            {
                                continue;
                            }
                            string value = Thai(ActorKey(actor, field.title), field.value);
                            Field.SetValue(actor.fields, th, value, FieldType.Localization);
                            if (DialogueManager.hasInstance)
                            {
                                DialogueLua.SetActorField(actor.Name, th, value);  // display names are read from Lua
                            }
                            actors++;
                        }
                    }
                }
                Plugin.Debug($"ThaiDialogue.Ensure: {Databases().Count()} databases, {lines} new lines, {actors} actor names, language {Localization.language}");
                if (lines > 0)
                {
                    Plugin.Info($"Thai dialogue in place: {lines} lines, {actors} actor names");
                }
            }
            catch (Exception e)
            {
                Plugin.Error($"Could not put Thai into the dialogue database: {e}");
            }
        }
    }
}
