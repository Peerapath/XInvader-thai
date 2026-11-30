from common import *
import collections, json
env = load()
objs = {(o.assets_file.name, o.path_id): o for o in env.objects}
def resolve(af, p):
    fid, pid = p["m_FileID"], p["m_PathID"]
    if pid == 0: return None
    return (af.name if fid == 0 else os.path.basename(af.externals[fid-1].path), pid)
fontuse = collections.Counter(); found = collections.Counter()
samples = []
for key, obj in objs.items():
    if obj.type.name != "MonoBehaviour": continue
    try:
        head = obj.parse_monobehaviour_head(); cname = head.m_Script.read().m_ClassName
    except Exception: continue
    if cname in ("DialogueDatabase","TMP_Settings","DialogueSystemController","TextAnimator","TextAnimatorPlayer","TMP_SpriteAsset","TMP_StyleSheet"):
        found[cname]+=1
        if cname in ("DialogueDatabase","TMP_Settings"):
            d = obj.read_typetree()
            if cname=="TMP_Settings":
                print("TMP_Settings", key, {k:v for k,v in d.items() if 'allback' in k or 'efault' in k or 'Font' in k})
            else:
                print("DB", key, d["m_Name"], "actors",len(d.get("actors",[])),"conv",len(d.get("conversations",[])), "items",len(d.get("items",[])))
                n=sum(len(c.get("dialogueEntries",[])) for c in d.get("conversations",[]))
                print(" entries", n)
                for c in d.get("conversations",[])[:3]:
                    for e in c.get("dialogueEntries",[])[:3]:
                        print("  ", [(f["title"], f["value"][:60]) for f in e["fields"]])
    if cname == "TextMeshProUGUI" or cname=="TextMeshPro":
        d = obj.read_typetree()
        fa = resolve(obj.assets_file, d["m_fontAsset"])
        fontuse[objs[fa].peek_name() if fa in objs else str(fa)] += 1
print(found)
print(fontuse.most_common())
