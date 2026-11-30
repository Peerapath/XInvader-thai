"""List TMP/legacy Text strings baked into scenes/prefabs whose GameObject has no Text_localizer."""
import sys, json, collections, re
sys.path.insert(0, r"D:\Projects\XInvader-thai\tools")
from common import load
env = load()
objs = {(o.assets_file.name, o.path_id): o for o in env.objects}
def cls(o):
    try: return o.parse_monobehaviour_head().m_Script.read().m_ClassName
    except Exception: return None
go_comps = collections.defaultdict(set)
texts = []
for key, o in objs.items():
    if o.type.name != "MonoBehaviour": continue
    c = cls(o)
    if c not in ("TextMeshProUGUI", "TextMeshPro", "Text", "Text_localizer", "Loading_page_tips_localizer"): continue
    d = o.read_typetree()
    go = (o.assets_file.name, d["m_GameObject"]["m_PathID"])
    go_comps[go].add(c)
    if c in ("TextMeshProUGUI", "TextMeshPro", "Text"):
        t = d.get("m_text") if c != "Text" else d.get("m_Text")
        if t and re.search(r"[A-Za-z]{2}", t):
            texts.append((go, c, t))
cnt = collections.Counter()
for go, c, t in texts:
    if "Text_localizer" in go_comps[go] or "Loading_page_tips_localizer" in go_comps[go]: continue
    cnt[t] += 1
json.dump(cnt.most_common(), open(r"D:\Projects\XInvader-thai\data\hardcoded.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(cnt))
for t, n in cnt.most_common(150): print(n, repr(t)[:100])
