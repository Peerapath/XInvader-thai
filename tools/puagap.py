from common import *
import io
from fontTools.ttLib import TTFont
env = load()
for obj in env.objects:
    if obj.type.name == "Font":
        d = obj.read()
        if d.m_Name not in ("GodoB","Bungee-Regular"): continue
        f = TTFont(io.BytesIO(bytes(d.m_FontData)))
        pua = sorted(c for c in f.getBestCmap() if 0xE000 <= c <= 0xF8FF)
        runs=[]; s=pua[0]; p=pua[0]
        for c in pua[1:]:
            if c!=p+1: runs.append((s,p)); s=c
            p=c
        runs.append((s,p))
        print(d.m_Name, obj.path_id, len(pua), [(hex(a),hex(b)) for a,b in runs][:60])
