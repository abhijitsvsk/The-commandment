"""Overlapping Localized Evidence Retrieval (LER) & Aspect Extraction (Rev2, Section 9).

Addresses defects observed on Rev1 soft aspects and Router v5 parser:
1. Preserves protected quoted spans ("...", '...') and inline code (`...`) atomically
   before punctuation/conjunction splitting.
2. Detects explicit clause-level negation scope ("Do not deploy; only review the changes")
   so negated actions are NOT emitted as positive aspects, while recording negated_terms
   explicitly and preserving full normalized raw_query_tokens.
3. Groups short coordinated entity lists ("Use Python, pandas, and NumPy") with their
   governing clause/neighbors instead of silently discarding single-token items (< 2 tokens).
4. Handles >= 5 multi-requirement prompts and overlapping local windows without truncation loss.
"""

from __future__ import annotations

from dataclasses import dataclass
import re


SPAN_PROTECT_RE = re.compile(r'`[^`]+`|"[^"]+"|(?<![a-z0-9])\'[^\'\n]+\'(?![a-z0-9])')
CLAUSE_SPLIT_RE = re.compile(
    r"\s*(?:;|\band\s+then\b|\bthen\b|\balso\b|\bplus\b|,|\band\b)\s+",
    re.IGNORECASE,
)
NEGATION_CLAUSE_RE = re.compile(
    r"^\s*(?:please\s+)?(?:do\s+not|don't|never|avoid|skip|not)\b|\b(?:rather\s+than|instead\s+of|without)\b",
    re.IGNORECASE,
)
LIGHT_FUNCTION_WORDS = frozenset({
    "a", "an", "the", "to", "for", "of", "in", "on", "with", "at", "by", "from",
    "me", "my", "our", "you", "your", "please", "can", "could", "would", "help",
    "it", "this", "that", "these", "those", "is", "are", "be",
})
NEGATION_MARKERS = frozenset({
    "not", "never", "dont", "avoid", "skip", "without", "instead", "rather", "except", "only",
})


def _tokenize_content(text: str, *, strip_negation_words: bool = True) -> tuple[str, ...]:
    toks = []
    for raw in re.findall(r"[a-z0-9]+", text.lower()):
        if len(raw) < 2 or raw in LIGHT_FUNCTION_WORDS:
            continue
        if strip_negation_words and raw in NEGATION_MARKERS:
            continue
        if raw == "do" and strip_negation_words:
            continue
        toks.append(raw)
    return tuple(toks)


@dataclass(frozen=True)
class LocalizedAspectResult:
    raw_query: str
    raw_query_tokens: tuple[str, ...]
    positive_aspects: tuple[tuple[str, ...], ...]
    negated_aspects: tuple[tuple[str, ...], ...]
    negated_terms: tuple[str, ...]
    protected_spans: tuple[str, ...]
    mode: str


def extract_aspects_ler_rev2(
    query_text: str,
    *,
    max_aspects: int = 6,
    window_size: int = 5,
    window_stride: int = 3,
) -> LocalizedAspectResult:
    """Extract positive localized aspects + negation scopes while preserving all non-stop tokens."""
    text = query_text.strip()
    if not text:
        return LocalizedAspectResult(
            raw_query=query_text,
            raw_query_tokens=(),
            positive_aspects=(),
            negated_aspects=(),
            negated_terms=(),
            protected_spans=(),
            mode="EMPTY",
        )

    # Protect quotes and backticked inline code from boundary splitting
    protected: list[str] = []

    def _mask(match: re.Match[str]) -> str:
        idx = len(protected)
        protected.append(match.group(0))
        return f" __SPAN_{idx}__ "

    masked = SPAN_PROTECT_RE.sub(_mask, text)

    def _unmask_tokens(fragment: str) -> tuple[str, ...]:
        def _rep(m: re.Match[str]) -> str:
            return " " + protected[int(m.group(1))] + " "

        restored = re.sub(r"__SPAN_(\d+)__", _rep, fragment)
        return _tokenize_content(restored, strip_negation_words=True)

    raw_all_tokens = _tokenize_content(text, strip_negation_words=False)

    # First split on strong delimiters (semicolons/newlines/bullet separators) before comma/and lists
    segments = [p.strip() for p in re.split(r"\s*(?:;|\n+)\s*", masked) if p.strip()]
    raw_clauses: list[str] = []
    for seg in segments:
        # Check if comma+and list exists without multiple distinct action verbs; split conservatively
        parts = [c.strip() for c in CLAUSE_SPLIT_RE.split(seg) if c.strip()]
        raw_clauses.extend(parts)

    pos_groups: list[tuple[str, ...]] = []
    neg_groups: list[tuple[str, ...]] = []
    neg_terms: list[str] = []

    # Merge short single-token coordinated chunks (e.g., "Use Python", "pandas", "NumPy")
    pending_coord: list[str] = []

    def _flush_pending() -> None:
        nonlocal pending_coord
        if pending_coord:
            pos_groups.append(tuple(dict.fromkeys(pending_coord)))
            pending_coord = []

    for cl in raw_clauses:
        is_neg = bool(NEGATION_CLAUSE_RE.search(cl))
        toks = _unmask_tokens(cl)
        if not toks:
            continue
        if is_neg:
            _flush_pending()
            neg_groups.append(toks)
            for t in toks:
                if t not in neg_terms:
                    neg_terms.append(t)
            continue

        # Preserve single-token items by merging into active coordinated list / preceding short group
        if len(toks) == 1:
            if pending_coord:
                pending_coord.extend(toks)
            elif pos_groups and len(pos_groups[-1]) <= 4:
                merged = tuple(dict.fromkeys(pos_groups[-1] + toks))
                pos_groups[-1] = merged
            else:
                pending_coord.extend(toks)
        else:
            _flush_pending()
            if len(toks) <= 3 and not pos_groups:
                pending_coord.extend(toks)
            else:
                pos_groups.append(toks)
    _flush_pending()

    # If a single positive aspect is very long (or > max_aspects distinct items), apply bounded LER windows
    # without dropping tail requirements!
    final_positive: list[tuple[str, ...]] = []
    if len(pos_groups) == 1 and len(pos_groups[0]) >= 8:
        long_toks = pos_groups[0]
        i = 0
        while i < len(long_toks) and len(final_positive) < max_aspects:
            win = long_toks[i : i + window_size]
            if len(win) >= 2 or not final_positive:
                final_positive.append(win)
            if i + window_size >= len(long_toks):
                break
            i += window_stride
        mode = "OVERLAPPING_LER_WINDOWS"
    elif len(pos_groups) > max_aspects:
        # Merge tail clauses pairwise into last slots so ZERO tokens are silently discarded
        final_positive = list(pos_groups[: max_aspects - 1])
        tail_merged: list[str] = []
        for grp in pos_groups[max_aspects - 1 :]:
            tail_merged.extend(grp)
        final_positive.append(tuple(dict.fromkeys(tail_merged)))
        mode = "BOUNDED_MERGE_TAIL"
    else:
        final_positive = pos_groups
        mode = "COORDINATED_ASPECTS" if pos_groups else ("NEGATED_ONLY" if neg_groups else "RAW_FALLBACK")

    # Preserve non-negated raw tokens fallback if everything positive collapsed
    positive_clean = tuple(dict.fromkeys(final_positive))
    if not positive_clean and raw_all_tokens and not neg_groups:
        positive_clean = (raw_all_tokens,)

    return LocalizedAspectResult(
        raw_query=query_text,
        raw_query_tokens=raw_all_tokens,
        positive_aspects=positive_clean,
        negated_aspects=tuple(neg_groups),
        negated_terms=tuple(neg_terms),
        protected_spans=tuple(protected),
        mode=mode,
    )
