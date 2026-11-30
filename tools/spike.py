"""Rendering spike: every game line shows one Thai test line (th.json "spike"), drawn with the baked font."""
import json, shutil, sys
from pathlib import Path
from tools.paths import THAI_FONT, DIST_DIR
from tools.deploy import deploy
from tools.thaishape import bake_texts
from tools.fontbuild import build_font
from tools.segment import segment_text

TEST = ("ที่ ปี่ ฝี ฟี เป็น กั๊ก ญี่ปุ่น เพื่อ สิ้น ที่นี่ ผู้ ปู่ ฟู่ ฎุ ฐ น้ำ "
        "ทดสอบการตัดบรรทัดภาษาไทยในกล่องข้อความของเกมนี้ว่าไม่ล้นขอบกรอบ")

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    seg = segment_text(TEST)
    texts, baked = bake_texts(THAI_FONT, [seg, "ภาษาไทย"])
    build = "spike1"
    out = DIST_DIR / "spike"
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    cps = build_font(THAI_FONT, baked, out / f"XInvaderThai-{build}.ttf")
    data = {"build": build, "spike": texts[0], "bg": {"System_text_DT/Lang_text": texts[1]}, "dlg": {}, "ui": {}}
    (out / "th.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("baked", len(baked), "font cps", len(cps))
    deploy(out, dump=True)

if __name__ == "__main__":
    main()
