from common import *
import collections, json
env = load()
objs = {}
for obj in env.objects:
    objs[(obj.assets_file.name, obj.path_id)] = obj
def resolve(af, pptr):
    fid, pid = pptr["m_FileID"], pptr["m_PathID"]
    if pid == 0: return None
    if fid == 0: name = af.name
    else: name = os.path.basename(af.externals[fid-1].path)
    return (name, pid)
scripts = collections.Counter()
tmp = []
for key, obj in objs.items():
    if obj.type.name != "MonoBehaviour": continue
    try:
        head = obj.parse_monobehaviour_head()
        sc = head.m_Script.deref_parse_as_object() if hasattr(head.m_Script,'deref_parse_as_object') else head.m_Script.read()
        cname = sc.m_ClassName
    except Exception as e:
        cname = "?ERR"
    scripts[cname]+=1
    if cname == "TMP_FontAsset":
        d = obj.read_typetree()
        src = resolve(obj.assets_file, d.get("m_SourceFontFile", {"m_FileID":0,"m_PathID":0}))
        fb = [resolve(obj.assets_file, p) for p in d.get("m_FallbackFontAssetTable", [])]
        tmp.append(dict(key=key, name=d["m_Name"], mode=d.get("m_AtlasPopulationMode"), src=src,
             srcname=objs[src].peek_name() if src and src in objs else None,
             fb=[(f, objs[f].peek_name() if f in objs else None) for f in fb],
             nchars=len(d.get("m_CharacterTable",[])), face=d.get("m_FaceInfo",{}).get("m_FamilyName"),
             pt=d.get("m_FaceInfo",{}).get("m_PointSize"), atlas=(d.get("m_AtlasWidth"),d.get("m_AtlasHeight")),
             upem=d.get("m_FaceInfo",{}).get("m_UnitsPerEM") if False else None, glyphs=len(d.get("m_GlyphTable",[]))))
for t in tmp: print(json.dumps(t, ensure_ascii=False, default=str))
print(scripts.most_common(80))
