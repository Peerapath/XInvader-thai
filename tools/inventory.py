import UnityPy, sys, collections, time
sys.stdout.reconfigure(encoding='utf-8')
t=time.time()
env = UnityPy.load(r"D:\SteamLibrary\steamapps\common\X Invader\X Invader_Data\data.unity3d")
print("loaded", time.time()-t)
for name,f in env.files.items():
    print("FILE", name)
cnt=collections.Counter()
fonts=[]; texts=[]
for obj in env.objects:
    cnt[obj.type.name]+=1
    if obj.type.name=="Font":
        d=obj.read(); fonts.append((obj.assets_file.name, obj.path_id, d.m_Name, len(d.m_FontData or b"")))
    elif obj.type.name=="TextAsset":
        d=obj.read(); texts.append((obj.assets_file.name, obj.path_id, d.m_Name, len(d.m_Script.encode('utf-8','surrogateescape')) if isinstance(d.m_Script,str) else len(d.m_Script)))
print(cnt.most_common(40))
for f in fonts: print("FONT",f)
for x in texts: print("TEXT",x)
