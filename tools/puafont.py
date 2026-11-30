"""Add HarfBuzz-baked Thai glyphs (see tools/thaishape.py) to the Thai font itself.

TextMeshPro draws glyph by glyph without OpenType shaping, so every substituted,
moved or stacked glyph gets its own Private Use Area code point, drawn from the
font's own outlines at the shaped offsets.
"""
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ZERO_WIDTH_SPACE = 0x200B
PER_GLYPH_TABLES = ("hdmx", "LTSH", "VDMX")


def _draw(font: TTFont, parts):
    """Draw (glyph name, dx, dy) parts as one glyph."""
    glyph_set = font.getGlyphSet()
    pen = TTGlyphPen(None)
    for name, dx, dy in parts:
        recording = DecomposingRecordingPen(glyph_set)
        glyph_set[name].draw(recording)
        recording.replay(TransformPen(pen, (1, 0, 0, 1, dx, dy)))
    return pen.glyph()


def _add_glyph(font: TTFont, order: list[str], name: str, glyph, advance: int) -> None:
    glyf = font["glyf"]
    if name in glyf.glyphs:
        raise ValueError(f"the font already has a glyph named {name}")
    order.append(name)
    glyf.glyphs[name] = glyph
    glyph.recalcBounds(glyf)
    font["hmtx"].metrics[name] = (advance, glyph.xMin if glyph.numberOfContours else 0)


def _extend_windows_bounds(font: TTFont, names: list[str]) -> None:
    """Grow usWinAscent/usWinDescent so raised tone marks are not clipped; hhea stays as is."""
    glyf = font["glyf"]
    boxes = [glyf[n] for n in names if glyf[n].numberOfContours]
    if not boxes:
        return
    os2 = font["OS/2"]
    os2.usWinAscent = max(os2.usWinAscent, max(g.yMax for g in boxes))
    os2.usWinDescent = max(os2.usWinDescent, -min(g.yMin for g in boxes))


def add_baked_glyphs(font_path, baked: dict, out_path) -> list[int]:
    """Write font_path plus one glyph per baked PUA code point (and U+200B) to out_path.

    baked maps code points to objects with `.parts` ((glyph name, dx, dy), ...) and
    `.name` (whose advance width the new glyph takes). Returns the added code points.
    """
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    order = list(font.getGlyphOrder())
    added: dict[int, str] = {}
    for cp, glyph in sorted(baked.items()):
        if cp in cmap:
            raise ValueError(f"U+{cp:04X} is already used by {font_path}")
        name = f"pua{cp:04X}"
        _add_glyph(font, order, name, _draw(font, glyph.parts), font["hmtx"][glyph.name][0])
        added[cp] = name
    if ZERO_WIDTH_SPACE not in cmap:
        _add_glyph(font, order, "zwsp", TTGlyphPen(None).glyph(), 0)
        added[ZERO_WIDTH_SPACE] = "zwsp"
    font.setGlyphOrder(order)
    font["glyf"].glyphOrder = order
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap.update(added)
    for tag in PER_GLYPH_TABLES:
        if tag in font:
            del font[tag]
    _extend_windows_bounds(font, list(added.values()))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    font.save(str(out_path))
    with TTFont(out_path) as saved:
        saved.ensureDecompiled()  # fail loudly if any table is now inconsistent
    return sorted(added)
