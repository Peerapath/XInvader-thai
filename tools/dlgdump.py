"""Static dump of both Dialogue System databases, keyed like the plugin (conv/<Title>/<id>/<field>, actor/<Name>/<field>)."""
import json, sys
sys.path.insert(0, r"D:\Projects\XInvader-thai\tools")
from common import load
env = load()
out = {}
for obj in env.objects:
    if obj.type.name != "MonoBehaviour" or obj.assets_file.name != "sharedassets1.assets" or obj.path_id not in (34694, 34695):
        continue
    d = obj.read_typetree()
    actors = {a["id"]: next((f["value"] for f in a["fields"] if f["title"] == "Name"), str(a["id"])) for a in d["actors"]}
    for a in d["actors"]:
        name = actors[a["id"]]
        for f in a["fields"]:
            t = f["title"]
            if (t == "en" or t.endswith(" en")) and f["value"]:
                ko = next((g["value"] for g in a["fields"] if g["title"] == t[:-2] + "ko"), None)
                out[f"actor/{name}/{t}"] = {"db": d["m_Name"], "en": f["value"], "ko": ko}
    for c in d["conversations"]:
        title = next(f["value"] for f in c["fields"] if f["title"] == "Title")
        for e in c["dialogueEntries"]:
            fields = {f["title"]: f["value"] for f in e["fields"]}
            for t, v in fields.items():
                if (t == "en" or t.endswith(" en")) and v:
                    ko_t = "ko" if t == "en" else t[:-2] + "ko"
                    actor = actors.get(int(fields.get("Actor", "0") or 0), fields.get("Actor"))
                    out[f"conv/{title}/{e['id']}/{t}"] = {"db": d["m_Name"], "conv": title, "id": e["id"], "speaker": actor,
                                                          "en": v, "ko": fields.get(ko_t)}
json.dump(dict(sorted(out.items())), open(r"D:\Projects\XInvader-thai\data\dialogue_static.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out))
