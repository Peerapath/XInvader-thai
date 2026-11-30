"""Set the saved game language (Easy Save JSON) for testing: python -m tools.setlang Thai"""
import re, sys
from pathlib import Path
SAVE = Path.home() / "AppData" / "LocalLow" / "AllafGames" / "X Invader"
lang = sys.argv[1]
for name in ("SaveFile.es3", "Back_up.es3"):
    p = SAVE / name
    s = p.read_text(encoding="utf-8")
    s2, n = re.subn(r'("Language" : \{\s*"__type" : "string",\s*"value" : ")[^"]*(")', lambda m: m.group(1) + lang + m.group(2), s)
    p.write_text(s2, encoding="utf-8")
    print(name, n)
