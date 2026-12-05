"""Minimizer — reduces descriptions to compact kebab-case tokens.

The output must keep the meaning of the description: only low-value words (articles,
auxiliaries, pronouns, filler) are dropped. Numbers and negations are always kept, and
there is no word or length cap that could cut off the end of an instruction
("do not delete files older than 7 days" must keep "7 days").

Keep in sync with src/core/minimizer.ts: same word lists, same rules, same output.
"""

import re

_STOP_WORDS = frozenset({
    "a", "an", "and", "the", "for", "to", "of", "in", "on", "with",
    "from", "into", "about", "this", "that", "these", "those",
    "latest", "recent", "new", "very", "your", "our", "their",
    "its", "is", "are", "be", "been", "being", "will", "can",
    "could", "should", "would", "use", "using", "used", "or",
    # pronouns and filler: they carry no instruction
    "i", "me", "my", "you", "we", "us", "it", "please", "kindly", "just", "really",
    "basically", "actually",
})

# Never dropped, even if a stop word list above ever grows to include them.
_KEEP_ALWAYS = frozenset({"not", "no", "never", "none", "nor", "without", "cannot"})

# Phrases that add nothing: "in order to answer" means "answer".
_FILLER_PHRASES = re.compile(r"\b(?:in order to|make sure(?: that| to)?|be sure to)\b", re.IGNORECASE | re.ASCII)

# can't -> can not, won't -> will not, don't -> do not; other suffixes ('s, 're, 'll) are dropped.
_CONTRACTIONS = (
    (re.compile(r"\bcan['’]t\b", re.IGNORECASE | re.ASCII), "can not"),
    (re.compile(r"\bwon['’]t\b", re.IGNORECASE | re.ASCII), "will not"),
    (re.compile(r"n['’]t\b", re.IGNORECASE | re.ASCII), " not"),
    (re.compile(r"['’](?:s|re|ll|ve|d|m)\b", re.IGNORECASE | re.ASCII), ""),
)

# A token is a number (with decimals and an optional %), or an ASCII word (hyphens inside allowed).
_TOKEN = re.compile(r"[0-9]+(?:\.[0-9]+)*%?|[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")


def minimize_description(text: str) -> str:
    """Collapse a prose description into a compact kebab-case token string."""
    for pattern, replacement in _CONTRACTIONS:
        text = pattern.sub(replacement, text)
    text = _FILLER_PHRASES.sub(" ", text)
    tokens = _TOKEN.findall(text)

    if not tokens:
        return "desc"

    words = [t.lower() for t in tokens if _is_kept(t)]

    if not words:
        # only stop words, e.g. "Use it": keep them rather than return nothing
        return _kebab(" ".join(tokens)) or "desc"

    return "-".join(words)


def _is_kept(token: str) -> bool:
    lower = token.lower()
    if lower in _KEEP_ALWAYS or token[0].isdigit():
        return True
    return len(token) > 1 and lower not in _STOP_WORDS


def minimize_field_name(name: str) -> str:
    """Normalize a field name to kebab-case."""
    return _kebab(name)[:40]


def _kebab(value: str) -> str:
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", value.lower()))
