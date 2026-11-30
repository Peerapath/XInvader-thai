"""Insert zero-width spaces where TextMeshPro may break a line: between Thai words.

Thai has no spaces between words, and TextMeshPro wraps only at spaces and U+200B.
Done at build time only; translations/th.json never holds U+200B.
"""
import re
from functools import lru_cache

from pythainlp.corpus import thai_words
from pythainlp.tokenize import word_tokenize
from pythainlp.util import dict_trie

from tools.thai import NO_LINE_START, ZWSP, is_latin_or_digit, is_thai

PROTECTED_RE = re.compile(r"(</?[A-Za-z][\w\-]*(?:=[^<>]*)?\s*/?>|\{[^{}]*\})")
OPENING_TAG_RE = re.compile(r"<(?!br\b)[A-Za-z]+(?:=[^<>]*)?>")


@lru_cache(maxsize=None)
def _dictionary(extra_words: frozenset[str]):
    return dict_trie(set(thai_words()) | set(extra_words))


def _break_between(a: str, b: str) -> bool:
    """A break opportunity between two touching letters: Thai|Thai word edge, or Thai|Latin."""
    return (is_thai(a) and is_latin_or_digit(b)) or (is_latin_or_digit(a) and is_thai(b))


def segment_plain(text: str, extra_words: frozenset[str] = frozenset()) -> str:
    """Segment text that holds no tags or {variables}."""
    out: list[str] = []
    for word in word_tokenize(text, custom_dict=_dictionary(extra_words), engine="newmm",
                              keep_whitespace=True):
        if out and word:
            a, b = out[-1][-1], word[0]
            if b not in NO_LINE_START and ((is_thai(a) and is_thai(b)) or _break_between(a, b)):
                out.append(ZWSP)
        out.append(word)
    return "".join(out)


def segment_text(text: str, extra_words: frozenset[str] = frozenset()) -> str:
    """Segment Thai words; also allow breaks between Thai and a tag or {variable}.

    An opening tag (<shake>, <size=70%>) stays glued to the word after it, and a closing
    tag (</shake>) to the word before it. <stop/>, <br>, <?Event> and {0} may break on both sides.
    """
    parts = [p for p in PROTECTED_RE.split(text.replace(ZWSP, "")) if p]
    protected = [bool(PROTECTED_RE.fullmatch(p)) for p in parts]
    out: list[str] = []

    def add_break() -> None:
        if out and out[-1] != ZWSP:
            out.append(ZWSP)

    for i, part in enumerate(parts):
        if not protected[i]:
            out.append(segment_plain(part, extra_words))
            continue
        # nearest visible character on each side, looking past neighbouring tags
        before = next((parts[j][-1] for j in range(i - 1, -1, -1) if not protected[j]), "")
        after = next((parts[j][0] for j in range(i + 1, len(parts)) if not protected[j]), "")
        opening = bool(OPENING_TAG_RE.fullmatch(part))
        closing = part.startswith("</")
        if before and is_thai(before) and not closing:
            add_break()
        out.append(part)
        if after and is_thai(after) and after not in NO_LINE_START and not opening:
            add_break()
    return "".join(out)
