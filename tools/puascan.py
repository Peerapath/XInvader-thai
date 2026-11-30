from common import *
import io
from fontTools.ttLib import TTFont
env = load()
objs = {(o.assets_file.name, o.path_id): o for o in env.objects}
used = {}
for key, obj in objs.items():
    if obj.type.name == "Font":
        d = obj.read()
        data = bytes(d.m_FontData or b"")
        if not data: continue
        try:
            f = TTFont(io.BytesIO(data), fontNumber=0)
            pua = [c for c in f.getBestCmap() if 0xE000 <= c <= 0xF8FF]
            if pua: used[d.m_Name] = (min(pua), max(pua), len(pua))
        except Exception as e: print("ERR", d.m_Name, e)
    elif obj.type.name == "MonoBehaviour":
        try:
            if obj.parse_monobehaviour_head().m_Script.read().m_ClassName != "TMP_FontAsset": continue
        except Exception: continue
        d = obj.read_typetree()
        pua = [c["m_Unicode"] for c in d.get("m_CharacterTable", []) if 0xE000 <= c["m_Unicode"] <= 0xF8FF]
        if pua: used["TMP:"+d["m_Name"]] = (min(pua), max(pua), len(pua))
for k,v in used.items(): print(k, hex(v[0]), hex(v[1]), v[2])
