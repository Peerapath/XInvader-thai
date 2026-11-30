using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using BansheeGz.BGDatabase;
using Newtonsoft.Json;
using PixelCrushers.DialogueSystem;

namespace XInvaderThai
{
    // Debug only (DumpText = true): writes the game's own English and Korean text, read from the running game,
    // so translators see every line with its key. The dump is the game's text: never ship it.
    internal static class Dump
    {
        private static bool _bgDone;
        private static readonly Dictionary<string, Dictionary<string, object>> Dialogue =
            new Dictionary<string, Dictionary<string, object>>();

        private static Dictionary<string, Dictionary<string, object>> Sorted(Dictionary<string, Dictionary<string, object>> rows) =>
            rows.OrderBy(r => r.Key, StringComparer.Ordinal).ToDictionary(r => r.Key, r => r.Value);

        internal static void Write()
        {
            try
            {
                string dir = Path.Combine(Plugin.Dir, "dump");
                Directory.CreateDirectory(dir);
                if (!_bgDone)
                {
                    _bgDone = true;
                    TextFile.Write(Path.Combine(dir, "bg.json"), JsonConvert.SerializeObject(Sorted(Database()), Formatting.Indented));
                }
                int before = Dialogue.Count;
                CollectDialogue();
                if (Dialogue.Count != before)
                {
                    TextFile.Write(Path.Combine(dir, "dialogue.json"), JsonConvert.SerializeObject(Sorted(Dialogue), Formatting.Indented));
                    Plugin.Info($"Dumped {Dialogue.Count} dialogue fields to {dir}");
                }
            }
            catch (Exception e)
            {
                Plugin.Error($"Dump failed: {e}");
            }
        }

        private static Dictionary<string, Dictionary<string, object>> Database()
        {
            var rows = new Dictionary<string, Dictionary<string, object>>();
            BGRepo.I.ForEachMeta(meta =>
            {
                BGField en = meta.GetField(Plugin.EnglishColumn, false);
                if (en == null)
                {
                    return;
                }
                BGField ko = meta.GetField("t_korean", false);
                int index = 0;
                foreach ((BGEntity entity, string key) in ThaiBG.Rows(meta))
                {
                    var row = new Dictionary<string, object> { ["i"] = index++, ["name"] = entity.Name };
                    row["en"] = Value(entity, en);
                    if (ko != null)
                    {
                        row["ko"] = Value(entity, ko);
                    }
                    var others = new List<string>();
                    meta.ForEachField(f =>
                    {
                        if (f.Name.StartsWith("t_") || f.Name == "name")
                        {
                            return;
                        }
                        string s = f.ToString(entity.Index);
                        if (!string.IsNullOrEmpty(s) && s.Length < 200)
                        {
                            others.Add(f.Name + "=" + s);
                        }
                    });
                    if (others.Count > 0)
                    {
                        row["fields"] = others;
                    }
                    rows[key] = row;
                }
            });
            Plugin.Info($"Dumped {rows.Count} database rows");
            return rows;
        }

        private static object Value(BGEntity entity, BGField field)
        {
            if (field.ValueType == typeof(List<string>))
            {
                return entity.Get<List<string>>(field.Name);
            }
            if (field.ValueType == typeof(string))
            {
                return entity.Get<string>(field.Name);
            }
            return field.ToString(entity.Index);
        }

        private static void CollectDialogue()
        {
            foreach (DialogueDatabase db in ThaiDialogue.Databases())
            {
                var actorNames = (db.actors ?? new List<Actor>()).ToDictionary(a => a.id, a => a.Name);
                foreach (Conversation conversation in db.conversations ?? new List<Conversation>())
                {
                    foreach (DialogueEntry entry in conversation.dialogueEntries ?? new List<DialogueEntry>())
                    {
                        foreach (Field field in entry.fields ?? new List<Field>())
                        {
                            if (ThaiDialogue.ThaiTitle(field.title) == null || string.IsNullOrEmpty(field.value))
                            {
                                continue;
                            }
                            string koTitle = field.title == "en" ? "ko" : field.title.Substring(0, field.title.Length - 2) + "ko";
                            Dialogue[ThaiDialogue.EntryKey(conversation, entry, field.title)] = new Dictionary<string, object>
                            {
                                ["db"] = db.name,
                                ["speaker"] = actorNames.TryGetValue(entry.ActorID, out string a) ? a : entry.ActorID.ToString(),
                                ["en"] = field.value,
                                ["ko"] = Field.LookupValue(entry.fields, koTitle),
                            };
                        }
                    }
                }
                foreach (Actor actor in db.actors ?? new List<Actor>())
                {
                    foreach (Field field in actor.fields ?? new List<Field>())
                    {
                        if (ThaiDialogue.ThaiTitle(field.title) != null && !string.IsNullOrEmpty(field.value))
                        {
                            Dialogue[ThaiDialogue.ActorKey(actor, field.title)] = new Dictionary<string, object>
                            {
                                ["db"] = db.name,
                                ["en"] = field.value,
                                ["ko"] = Field.LookupValue(actor.fields, field.title.Substring(0, field.title.Length - 2) + "ko"),
                            };
                        }
                    }
                }
            }
        }
    }
}
