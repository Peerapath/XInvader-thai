"""Make the font the mod ships: Thai letters only, plus the baked PUA glyphs and U+200B.

The plugin puts this font first in every game font's fallback list, so it must not carry
Latin letters or punctuation: those would replace the game's own fallbacks in every language.
Kanit is under the SIL OFL 1.1; the result is a Modified Version, so it gets a new family
name and keeps the copyright and licence notices (OFL clauses 2, 3 and 5).
"""
import tempfile
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from tools.puafont import add_baked_glyphs
from tools.thai import THAI_FIRST, THAI_LAST, ZWSP

FAMILY = "XInvaderThai"
OFL_URL = "https://openfontlicense.org"
MOD_NOTE = ("Modified for the X Invader Thai mod: reduced to Thai letters, mark positions "
            "pre-composed into Private Use Area glyphs, family renamed.")


def rename_family(font: TTFont, family: str) -> None:
    name_table = font["name"]
    style = name_table.getDebugName(2) or "Regular"
    postscript = f"{family}-{style}".replace(" ", "")
    values = {1: family, 3: postscript, 4: f"{family} {style}", 6: postscript, 16: family, 17: style}
    name_table.names = [r for r in name_table.names if r.nameID not in values]
    for name_id, value in values.items():
        name_table.setName(value, name_id, 3, 1, 0x409)


def state_license(font: TTFont) -> None:
    name_table = font["name"]
    copyright_ = (name_table.getDebugName(0) or "").strip()
    values = {0: f"{copyright_} {MOD_NOTE}".strip(),
              13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
              14: OFL_URL}
    name_table.names = [r for r in name_table.names if r.nameID not in values]
    for name_id, value in values.items():
        name_table.setName(value, name_id, 3, 1, 0x409)


def build_font(source_font, baked: dict, out_path, family: str = FAMILY) -> list[int]:
    """Write the shipped font to out_path. Returns the code points it maps."""
    with tempfile.TemporaryDirectory() as tmp:
        with_pua = Path(tmp) / "with-pua.ttf"
        add_baked_glyphs(source_font, baked, with_pua)
        with TTFont(with_pua) as font:
            thai = [cp for cp in font.getBestCmap() if THAI_FIRST <= cp <= THAI_LAST]
            options = subset.Options()
            options.drop_tables += ["GSUB", "GPOS", "GDEF"]  # TextMeshPro ignores them; marks are pre-placed
            options.name_IDs = ["*"]
            options.name_languages = ["*"]
            options.notdef_outline = True
            options.recalc_bounds = True
            subsetter = subset.Subsetter(options)
            subsetter.populate(unicodes=sorted({*thai, *baked, ord(ZWSP), 0x00A0}))  # NBSP glues ๆ to its word
            subsetter.subset(font)
            rename_family(font, family)
            state_license(font)
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            font.save(str(out_path))
    with TTFont(out_path) as saved:
        return sorted(saved.getBestCmap())
