using System;
using System.Collections.Generic;
using System.Linq;
using BansheeGz.BGDatabase;
using Newtonsoft.Json.Linq;

namespace XInvaderThai
{
    // Every text table in the game's BGDatabase has one column per language (t_english, t_korean, ...).
    // Thai goes into the unused t_russian column, and Get_langage_id sends the Thai language there.
    internal static class ThaiBG
    {
        private static bool _done;
        private static bool _hooked;
        internal static bool Failed;

        // Key of one row: "<table>/<row name>", or "<table>/#<index>" when the name is empty or repeated.
        internal static List<(BGEntity entity, string key)> Rows(BGMetaEntity meta)
        {
            var rows = new List<(BGEntity, string)>(meta.CountEntities);
            var seen = new Dictionary<string, int>();
            for (int i = 0; i < meta.CountEntities; i++)
            {
                string name = meta.GetEntity(i).Name ?? "";
                seen[name] = seen.TryGetValue(name, out int n) ? n + 1 : 1;
            }
            for (int i = 0; i < meta.CountEntities; i++)
            {
                BGEntity entity = meta.GetEntity(i);
                string name = entity.Name ?? "";
                string key = name.Length == 0 || seen[name] > 1 ? $"{meta.Name}/#{i}" : $"{meta.Name}/{name}";
                rows.Add((entity, key));
            }
            return rows;
        }

        internal static void Ensure()
        {
            if (_done)
            {
                return;
            }
            _done = true;
            if (!_hooked)
            {
                _hooked = true;
                BGRepo.OnLoad += _ => _done = false;  // a reload brings back the Russian column
            }
            int thai = 0, english = 0;
            BGRepo.I.ForEachMeta(meta =>
            {
                BGField en = meta.GetField(Plugin.EnglishColumn, false);
                BGField th = meta.GetField(Plugin.ThaiColumn, false);
                if (en == null || th == null || en.ValueType != th.ValueType)
                {
                    return;
                }
                foreach ((BGEntity entity, string key) in Rows(meta))
                {
                    JToken value = ThaiData.Bg(key);
                    if (en.ValueType == typeof(string))
                    {
                        string text = value?.Type == JTokenType.String ? (string)value : null;
                        string source = entity.Get<string>(Plugin.EnglishColumn);
                        if (text == null && ThaiData.Spike != null && !string.IsNullOrEmpty(source))
                        {
                            text = ThaiData.Spike;
                        }
                        if (text == null) { english++; text = source; } else { thai++; }
                        entity.Set(th, text);
                    }
                    else if (en.ValueType == typeof(List<string>))
                    {
                        List<string> source = entity.Get<List<string>>(Plugin.EnglishColumn);
                        List<string> list = value?.Type == JTokenType.Array ? value.ToObject<List<string>>() : null;
                        if (list != null && source != null && list.Count != source.Count)
                        {
                            Plugin.Warn($"{key}: Thai has {list.Count} items, English {source.Count}; using English");
                            list = null;
                        }
                        if (list != null && source != null)
                        {
                            for (int n = 0; n < list.Count; n++)
                            {
                                list[n] = list[n] ?? source[n];  // items without Thai keep the game's English
                            }
                        }
                        if (list == null && ThaiData.Spike != null && source != null)
                        {
                            list = source.Select(_ => ThaiData.Spike).ToList();
                        }
                        if (list == null) { english++; list = source == null ? null : new List<string>(source); } else { thai++; }
                        entity.Set(th, list);
                    }
                }
            });
            Plugin.Info($"Thai database text in place: {thai} rows Thai, {english} rows English");
        }
    }
}
