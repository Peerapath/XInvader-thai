"""Thai character classes shared by the validator and the segmenter."""

ZWSP = chr(0x200B)
THAI_FIRST, THAI_LAST = 0x0E00, 0x0E7F
LAO_FIRST, LAO_LAST = 0x0E80, 0x0EFF
PUA_FIRST, PUA_LAST = 0xE000, 0xF8FF

# assigned Thai code points: letters, vowels and marks U+0E01-U+0E3A, baht sign, digits and punctuation U+0E3F-U+0E5B
THAI_ASSIGNED = ((0x0E01, 0x0E3A), (0x0E3F, 0x0E5B))

TONE_MARKS = frozenset(chr(c) for c in range(0x0E48, 0x0E4C))  # mai ek .. mai chattawa
# marks that sit above or below a consonant and must come before a tone mark in Unicode order
VOWEL_MARKS = frozenset(chr(c) for c in (0x0E31, *range(0x0E34, 0x0E3B), 0x0E47))
COMBINING = TONE_MARKS | VOWEL_MARKS | frozenset(chr(c) for c in (0x0E4C, 0x0E4D, 0x0E4E))
MAI_YAMOK, PAIYANNOI = chr(0x0E46), chr(0x0E2F)
# a line must not start with these: repetition mark, abbreviation mark, combining marks
NO_LINE_START = COMBINING | {MAI_YAMOK, PAIYANNOI}
NIKHAHIT, SARA_AA = chr(0x0E4D), chr(0x0E32)


def is_thai(ch: str) -> bool:
    return THAI_FIRST <= ord(ch) <= THAI_LAST


def has_thai(text: str) -> bool:
    return any(is_thai(ch) for ch in text)


def is_latin_or_digit(ch: str) -> bool:
    return ch.isascii() and ch.isalnum()


def is_assigned_thai(ch: str) -> bool:
    return any(first <= ord(ch) <= last for first, last in THAI_ASSIGNED)
