from common import *
env = load()
for obj in env.objects:
    if obj.type.name != "MonoBehaviour": continue
    if obj.assets_file.name!="sharedassets1.assets" or obj.path_id not in (34694,34695): continue
    d = obj.read_typetree()
    print("==", d["m_Name"], [k for k in d.keys()])
    for a in d["actors"][:20]:
        print(" actor", a["id"], [(f["title"], f["value"]) for f in a["fields"] if f["value"]])
    for it in d["items"][:5]:
        print(" item", it["id"], [(f["title"], f["value"][:50]) for f in it["fields"] if f["value"]])
    for c in d["conversations"]:
        t = [f["value"] for f in c["fields"] if f["title"]=="Title"]
        menu = sum(1 for e in c["dialogueEntries"] for f in e["fields"] if f["title"].startswith("Menu Text") and f["value"])
        print(" conv", c["id"], t, len(c["dialogueEntries"]), "menu", menu)
