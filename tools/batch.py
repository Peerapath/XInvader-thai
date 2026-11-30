"""Translation batches.

  python -m tools.batch export            -> data/batches/batch-NNN.txt (units still without Thai)
  python -m tools.batch check FILE.json   -> validate one finished batch {unit id: Thai}
  python -m tools.batch apply FILE.json   -> check, then merge into translations/th_units.json
  python -m tools.batch status
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from tools.paths import DATA_DIR, TRANSLATIONS_DIR
from tools.thai import (COMBINING, LAO_FIRST, LAO_LAST, NIKHAHIT, SARA_AA, TONE_MARKS, VOWEL_MARKS, ZWSP,
                        has_thai, is_assigned_thai)

BATCH_DIR = DATA_DIR / "batches"
TH_UNITS = TRANSLATIONS_DIR / "th_units.json"
MAX_CHARS = 7000

TAG_RE = re.compile(r"</?[A-Za-z][\w\-]*(?:=[^<>]*)?\s*/?>")  # TMP rich text; "<Obtained ...>" is plain text
VAR_RE = re.compile(r"\{\d+\}")
NUM_RE = re.compile(r"\d+(?:\.\d+)?")
# Text that may stay as it is: numbers, symbols, all-caps abbreviations, names in Latin letters.
ALLOWED_EXTRA = set("“”‘’…–—·•×→←↑↓%+-/:;!?()[]#'\",.&*=~^_|@$ \n\t♥★☆")


def load_units():
    return json.loads((DATA_DIR / "units.json").read_text(encoding="utf-8"))


def load_th():
    return json.loads(TH_UNITS.read_text(encoding="utf-8")) if TH_UNITS.exists() else {}


def _plain(text):
    return VAR_RE.sub(" ", TAG_RE.sub(" ", text))


def check_row(en: str, th: str) -> list[str]:
    errors = []
    if not isinstance(th, str) or not th.strip():
        return ["empty"]
    if TAG_RE.findall(en) != TAG_RE.findall(th):
        errors.append(f"tags differ: en={TAG_RE.findall(en)} th={TAG_RE.findall(th)}")
    if Counter(VAR_RE.findall(en)) != Counter(VAR_RE.findall(th)):
        errors.append(f"variables differ: en={VAR_RE.findall(en)} th={VAR_RE.findall(th)}")
    if en.count("\n") != th.count("\n"):
        errors.append(f"line breaks differ: en={en.count(chr(10))} th={th.count(chr(10))}")
    missing = Counter(NUM_RE.findall(_plain(en))) - Counter(NUM_RE.findall(_plain(th)))
    if missing:
        errors.append(f"numbers missing: {sorted(missing.elements())}")
    if re.search(r"[A-Za-z]{3}", _plain(en)) and not has_thai(th) and th != en and not re.fullmatch(r"[A-Z0-9 .\-:&!?/]+", _plain(th).strip()):
        errors.append("no Thai text")
    for ch in th:
        code = ord(ch)
        if LAO_FIRST <= code <= LAO_LAST:
            errors.append(f"Lao letter U+{code:04X}")
        elif ch == ZWSP:
            errors.append("zero-width space (the build adds them)")
        elif 0xE000 <= code <= 0xF8FF:
            errors.append(f"private-use U+{code:04X}")
        elif not (ch.isascii() or is_assigned_thai(ch) or ch in ALLOWED_EXTRA or ch in en):
            errors.append(f"unexpected character {ch!r} U+{code:04X}")
    for a, b in zip(th, th[1:]):
        if a in COMBINING and a == b:
            errors.append(f"doubled mark U+{ord(a):04X}")
        elif a in TONE_MARKS and b in TONE_MARKS:
            errors.append("two tone marks in a row")
        elif a in TONE_MARKS and b in VOWEL_MARKS:
            errors.append("tone mark before its vowel")
        elif a == NIKHAHIT and b == SARA_AA:
            errors.append("sara am typed as nikhahit + sara aa")
    if re.search(r"[฀-๿] ?ๆ", th) and re.search(r"[฀-๿]ๆ", th):
        errors.append("mai yamok needs a space before it")
    return sorted(set(errors))


def values_of(u, bg):
    """ls_value of the first key: what string.Format puts into {0}, {1}, ... (<sprite=N> = damage icon)."""
    for key in u["keys"]:
        row = bg.get(key.split(":", 1)[1]) if key.startswith("bg:") else None
        for f in (row or {}).get("fields") or []:
            if f.startswith("ls_value="):
                return f[len("ls_value="):].split("|")
    return None


def export():
    units, th = load_units(), load_th()
    bg = json.loads((DATA_DIR / "bg.json").read_text(encoding="utf-8"))
    todo = [(i, u) for i, u in units.items() if i not in th]
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    for old in BATCH_DIR.glob("batch-*.txt"):
        old.unlink()
    batches, cur, size = [], [], 0
    last_group = None
    for i, u in todo:
        n = len(u["en"]) + len(u.get("ko") or "") // 2
        if cur and (size + n > MAX_CHARS or (u["group"] != last_group and size > MAX_CHARS * 0.6)):
            batches.append(cur)
            cur, size = [], 0
        cur.append((i, u))
        size += n
        last_group = u["group"]
    if cur:
        batches.append(cur)
    for b, items in enumerate(batches, 1):
        lines, group = [], None
        for i, u in items:
            if u["group"] != group:
                group = u["group"]
                lines.append(f"\n### {group}")
            keys = ", ".join(k.split(":", 1)[1] for k in u["keys"][:3]) + (f" (+{len(u['keys']) - 3})" if len(u["keys"]) > 3 else "")
            who = f" [{u['speaker']}]" if u.get("speaker") else ""
            lines.append(f"@{i}  {keys}{who}")
            lines.append("EN: " + json.dumps(u["en"], ensure_ascii=False)[1:-1])
            vals = values_of(u, bg)
            if vals:
                lines.append("VALS: " + " | ".join(f"{{{n}}}={v}" for n, v in enumerate(vals)))
            if u.get("ko"):
                lines.append("KO: " + json.dumps(u["ko"], ensure_ascii=False)[1:-1])
        (BATCH_DIR / f"batch-{b:03d}.txt").write_text("\n".join(lines).lstrip() + "\n", encoding="utf-8")
    print(f"{len(todo)} units to translate in {len(batches)} batches -> {BATCH_DIR}")


def check_file(path: Path, units) -> tuple[dict, list[str]]:
    done = json.loads(path.read_text(encoding="utf-8"))
    # Royal Institute style: a space before ๆ (the build turns it into NBSP so it never starts a line)
    done = {i: re.sub(r"([ก-๎])ๆ", r" ๆ", t) if isinstance(t, str) else t for i, t in done.items()}
    errors = []
    for i, text in done.items():
        if i not in units:
            errors.append(f"{i}: unknown unit id")
            continue
        errors.extend(f"{i}: {e}  | EN={units[i]['en'][:70]!r}" for e in check_row(units[i]["en"], text))
    return done, errors


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = argv[0] if argv else "status"
    units = load_units()
    if cmd == "export":
        export()
    elif cmd in ("check", "apply"):
        path = Path(argv[1])
        done, errors = check_file(path, units)
        for e in errors:
            print("ERROR", e)
        if errors:
            print(f"{len(errors)} errors in {path.name}; nothing written")
            return 1
        if cmd == "apply":
            th = load_th()
            th.update(done)
            TRANSLATIONS_DIR.mkdir(parents=True, exist_ok=True)
            TH_UNITS.write_text(json.dumps(dict(sorted(th.items())), ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"ok: {len(done)} applied, {len(th)}/{len(units)} units translated")
        else:
            print(f"ok: {len(done)} lines")
    elif cmd == "status":
        th = load_th()
        print(f"{len(th)}/{len(units)} units translated")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
