import UnityPy, sys, os
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
sys.stdout.reconfigure(encoding='utf-8')
GAME = r"D:\SteamLibrary\steamapps\common\X Invader"
DATA = os.path.join(GAME, "X Invader_Data")
def load(path=None):
    env = UnityPy.load(path or os.path.join(DATA, "data.unity3d"))
    g = TypeTreeGenerator("2021.3.8f1")
    g.load_local_dll_folder(os.path.join(DATA, "Managed"))
    env.typetree_generator = g
    return env
def script_name(obj):
    try:
        d = obj.read(check_read=False) if False else None
    except Exception: pass
