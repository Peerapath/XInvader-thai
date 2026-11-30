"""Build the mod payload: dist/build/

  th.json                     {"build": id, "bg": {...}, "dlg": {...}, "ui": {...}}  Thai only, shaped
  XInvaderThai-<id>.ttf       Kanit reduced to Thai + the baked PUA glyphs for exactly that text

Every Thai string gets U+200B between words (TextMeshPro wraps only at spaces and U+200B), NBSP
before ๆ, and then its Thai runs are replaced by HarfBuzz-shaped PUA glyphs (TMP has no shaping).
Never ships English: rows without Thai are left out, list items without Thai are null, and the
plugin fills those from the player's own game data.
"""
import hashlib
import json
import re
import shutil
import sys

from tools.batch import check_row, load_th, load_units
from tools.fontbuild import build_font
from tools.paths import DIST_DIR, THAI_FONT, TRANSLATIONS_DIR
from tools.segment import segment_text
from tools.thaishape import bake_texts

BUILD_DIR = DIST_DIR / "build"
NBSP = " "
NAME_GROUPS = {"Addon_type_name_DT", "Weapon_name_DT", "Map_name_DT", "Tag_name_DT", "Stat_icon_name_DT",
               "Avatar_name_DT", "Meta_upgrade_name_DT", "Relic_name_DT", "SoulCode_name_DT", "Addon_name_DT",
               "Weapon_upgradeName_DT", "actor"}
LIST_KEY = re.compile(r"^(.*)\[(\d+)\]$")


def glossary_words(units, th) -> frozenset:
    words = set()
    for uid, u in units.items():
        if u["group"] in NAME_GROUPS and uid in th:
            for w in re.split(r"[\s/:&()“”\"]+", th[uid]):
                if 2 <= len(w) <= 20 and re.fullmatch(r"[฀-๿]+", w):
                    words.add(w)
    extra = (TRANSLATIONS_DIR / "words.txt")
    if extra.exists():
        words.update(w.strip() for w in extra.read_text(encoding="utf-8").splitlines() if w.strip() and not w.startswith("#"))
    return frozenset(words)


def fnv1a64(text: str) -> str:
    """Same hash as UiText.Key in the plugin: FNV-1a 64 over UTF-16 code units. Keys hard-coded UI text
    without shipping the English."""
    h = 0xcbf29ce484222325
    data = text.encode("utf-16-le")
    for i in range(0, len(data), 2):
        h ^= data[i] | (data[i + 1] << 8)
        h = (h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return f"{h:016x}"


def prepare(text: str, words) -> str:
    text = re.sub(r" ๆ", NBSP + "ๆ", text)
    return segment_text(text, words)


def build():
    sys.stdout.reconfigure(encoding="utf-8")
    units, th = load_units(), load_th()
    overrides_path = TRANSLATIONS_DIR / "overrides.json"
    overrides = json.loads(overrides_path.read_text(encoding="utf-8")) if overrides_path.exists() else {}
    errors = [f"{u}: {e}" for u, t in th.items() for e in check_row(units[u]["en"], t)]
    errors += [f"{k}: {e}" for k, (en, t) in overrides.items() for e in check_row(en, t)]
    ui_path = TRANSLATIONS_DIR / "ui.json"
    ui = json.loads(ui_path.read_text(encoding="utf-8")) if ui_path.exists() else {}
    errors += [f"ui {en!r}: {e}" for en, t in ui.items() for e in check_row(en, t)]
    if errors:
        print("\n".join(errors))
        raise SystemExit(f"{len(errors)} validation errors; nothing built")
    words = glossary_words(units, th)

    # key -> Thai (raw)
    per_key = {}
    for uid, u in units.items():
        if uid in th:
            for key in u["keys"]:
                per_key[key] = th[uid]
    for key, (en, text) in overrides.items():
        per_key[key] = text
    for en, text in ui.items():
        per_key["ui:" + fnv1a64(en)] = text

    keys = sorted(per_key)
    prepared = [prepare(per_key[k], words) for k in keys]
    baked, glyphs = bake_texts(THAI_FONT, prepared)
    final = dict(zip(keys, baked))

    bg, lists, dlg, ui_out = {}, {}, {}, {}
    list_len = {}
    for uid, u in units.items():
        for key in u["keys"]:
            m = LIST_KEY.match(key)
            if key.startswith("bg:") and m:
                list_len[m.group(1)] = max(list_len.get(m.group(1), 0), int(m.group(2)) + 1)
    for key, text in final.items():
        kind, rest = key.split(":", 1)
        if kind == "ui":
            ui_out[rest] = text
            continue
        if kind == "dlg":
            dlg[rest] = text
            continue
        m = LIST_KEY.match(key)
        if m:
            base = m.group(1)
            arr = lists.setdefault(base[3:], [None] * list_len[base])
            arr[int(m.group(2))] = text
        else:
            bg[rest] = text
    bg.update(lists)

    # Legacy UnityEngine.UI.Text cannot draw the PUA glyphs (they live only in the TMP font); the plugin
    # turns them back into the plain Thai characters there. Glyph names are uniXXXX[.variant].
    unbake = {}
    for cp, glyph in glyphs.items():
        if not all(name.startswith("uni") for name, _, _ in glyph.parts):
            raise SystemExit(f"cannot unbake U+{cp:04X}: {glyph.parts}")
        chars = "".join(chr(int(name.split(".")[0][3:], 16)) for name, _, _ in glyph.parts)
        unbake[f"{cp:x}"] = chars
    payload = {"bg": dict(sorted(bg.items())), "dlg": dict(sorted(dlg.items())), "ui": dict(sorted(ui_out.items())),
               "unbake": dict(sorted(unbake.items()))}
    build_id = hashlib.sha1(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    payload = {"build": build_id, **payload}
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    BUILD_DIR.mkdir(parents=True)
    cps = build_font(THAI_FONT, glyphs, BUILD_DIR / f"XInvaderThai-{build_id}.ttf")
    (BUILD_DIR / "th.json").write_text(json.dumps(payload, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"build {build_id}: {len(bg)} database rows, {len(dlg)} dialogue lines, "
          f"{len(glyphs)} baked glyphs, font maps {len(cps)} code points, {len(th)}/{len(units)} units translated")
    return BUILD_DIR


if __name__ == "__main__":
    out = build()
    if "--deploy" in sys.argv:
        from tools.deploy import deploy
        deploy(out, dump="--dump" in sys.argv)
