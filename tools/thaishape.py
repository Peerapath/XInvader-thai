"""Bake HarfBuzz Thai mark positions into Private Use Area glyphs.

The game draws glyph by glyph without OpenType shaping, and it draws only the
first zero-width mark after a base letter. We shape Thai runs with HarfBuzz at
build time, then give every substituted, moved or stacked result its own Private
Use Area code point: one glyph per base letter, plus at most one glyph holding
all of that letter's marks, already in their shaped positions.
"""
import re
from dataclasses import dataclass
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

PUA_FIRST, PUA_LAST = 0xE500, 0xF6BF  # GodoB (dynamic game font) uses E001-E47E and F805-F84F, Bungee E100-E25E and F6C3
THAI_RUN_RE = re.compile(r"[\u0e00-\u0e7f]+")
DISABLED_FEATURES = {"kern": False, "dist": False}
SNAP = 24  # offsets this small (2.4% of an em) are invisible; snapping keeps the glyph count low


def _snap(value: int) -> int:
    return 0 if abs(value) <= SNAP else value


@dataclass(frozen=True, order=True)
class BakedGlyph:
    """Thai-font glyphs drawn as one glyph, each part moved by (dx, dy) font units."""
    parts: tuple[tuple[str, int, int], ...]

    @property
    def name(self) -> str:
        """First part's glyph name; its advance is the advance of the whole glyph."""
        return self.parts[0][0]

    @property
    def is_plain(self) -> bool:
        """True when one unmoved glyph, so the character's own code point still draws it."""
        return len(self.parts) == 1 and self.parts[0][1] == 0 and self.parts[0][2] == 0


class ThaiShaper:
    def __init__(self, thai_font_path):
        path = Path(thai_font_path)
        self._font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        tt = TTFont(path)
        cmap = tt.getBestCmap()
        self._thai_code_point = {name: cp for cp, name in cmap.items() if 0x0E00 <= cp <= 0x0E7F}
        self._advance = {name: metrics[0] for name, metrics in tt["hmtx"].metrics.items()}

    def shape_run(self, run: str) -> list[BakedGlyph]:
        """Shape one Thai run into base glyphs, each followed by at most one combined mark glyph."""
        buf = hb.Buffer()
        buf.add_str(run)
        buf.guess_segment_properties()
        buf.flags = hb.BufferFlags.DO_NOT_INSERT_DOTTED_CIRCLE
        hb.shape(self._font, buf, DISABLED_FEATURES)
        groups: list[list[tuple[str, int, int]]] = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            if info.codepoint == 0:
                raise ValueError(f"{run!r} contains a character the Thai font does not cover")
            name = self._font.glyph_to_string(info.codepoint)
            if pos.x_advance != self._advance[name]:
                raise ValueError(f"unexpected advance for {name} in {run!r}: {pos.x_advance}")
            part = (name, _snap(pos.x_offset), _snap(pos.y_offset))
            if self._advance[name] == 0 and groups and self._advance[groups[-1][0][0]] == 0:
                groups[-1].append(part)  # the game draws one mark per letter, so merge the stack
            else:
                groups.append([part])
        return [BakedGlyph(tuple(parts)) for parts in groups]

    def plain_code_point(self, glyph: BakedGlyph) -> int | None:
        """Code point that already draws this glyph unshaped, or None if it needs a PUA slot."""
        if not glyph.is_plain:
            return None
        return self._thai_code_point.get(glyph.name)


def bake_texts(thai_font_path, texts: list[str]) -> tuple[list[str], dict[int, BakedGlyph]]:
    """Return (texts with Thai runs rewritten, PUA code point -> glyph to add to fonts)."""
    shaper = ThaiShaper(thai_font_path)
    shaped = {run: shaper.shape_run(run) for text in texts for run in THAI_RUN_RE.findall(text)}
    needed = sorted({g for glyphs in shaped.values() for g in glyphs if shaper.plain_code_point(g) is None})
    if len(needed) > PUA_LAST - PUA_FIRST + 1:
        raise ValueError(f"too many baked glyphs: {len(needed)}")
    pua = {glyph: PUA_FIRST + i for i, glyph in enumerate(needed)}

    def rewrite(match: re.Match) -> str:
        return "".join(
            chr(shaper.plain_code_point(g) or pua[g]) for g in shaped[match.group(0)]
        )

    baked = [THAI_RUN_RE.sub(rewrite, text) for text in texts]
    return baked, {cp: glyph for glyph, cp in pua.items()}
