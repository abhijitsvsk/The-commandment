"""Aspect Extraction & Localized Evidence Closure (ERTR-R2-02 through ERTR-R2-05).

Addresses all five independent counterexamples verified on Rev2 `aspect_extraction_rev2.py`:
1. ERTR-R2-02 ("Review the deployment script without executing it"):
   Inline exclusion markers ("without", "instead of", "rather than", "except") split the
   clause locally so ONLY the post-marker scope is negated (`executing`), while keeping the
   positive prefix (`review`, `deployment`, `script`) intact.
2. ERTR-R2-02 ("Avoid pandas and NumPy"):
   Leading prohibitions (`avoid`, `never`, `do not`, `don't`, `skip`) propagate negation scope
   across coordinated items joined by `,` / `and` / `or` inside the same clause (`pandas` and
   `numpy` BOTH negated, zero false positive `numpy` emission).
3. ERTR-R2-03 ("Don't just review the code; fix it too"):
   Detects explicit contrastive-additive constructions (`don't just X`, `do not only X`,
   `not only X`) BEFORE exclusion, preserving `review` & `code` as requested positive terms.
4. ERTR-R2-04 (30 distinct tokens under max_aspects=6):
   Guarantees 100% token coverage across all `L` tokens within `<= max_aspects` windows by
   adapting stride/window size (`span_cover_complete=True`), never dropping tail tokens `20..29`.
5. ERTR-R2-05 (Literal user input `"__SPAN_0__"`):
   Selects a collision-free sentinel prefix dynamically guaranteed not to appear anywhere in
   `query_text` (e.g., `\x01ERTRSPAN_...` or non-colliding counter), making IndexError impossible.
6. Explicit fallback & uncertainty flags:
   Records `ambiguous_negation` and `fallback_to_raw_query` cleanly rather than overclaiming
   deep semantic parsing.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import re


SPAN_PROTECT_RE = re.compile(r'`[^`]+`|"[^"]+"|(?<![a-z0-9])\'[^\'\n]+\'(?![a-z0-9])')
HARD_DELIM_RE = re.compile(r"\s*(?:;|\n+|\band\s+then\b|\bthen\b)\s+", re.IGNORECASE)
INLINE_EXCLUSION_RE = re.compile(
    r"\s+\b(without|instead\s+of|rather\s+than|except(?:\s+for)?)\b\s+",
    re.IGNORECASE,
)
CONTRASTIVE_ADDITIVE_RE = re.compile(
    r"^\s*(?:please\s+)?(?:do\s+not|don't|dont)\s+(?:just|only|merely)\s+|^\s*not\s+only\s+",
    re.IGNORECASE,
)
LEADING_PROHIBITION_RE = re.compile(
    r"^\s*(?:please\s+)?(?:avoid|never|do\s+not|don't|dont|skip)\b",
    re.IGNORECASE,
)
DOUBLE_NEG_OR_CONTRAST_RE = re.compile(
    r"\bnot\s+(?:without|avoid)\b|\bavoid\s+not\b|\bbut\b|\binstead\b",
    re.IGNORECASE,
)
SOFT_CONJ_SPLIT_RE = re.compile(r"\s*(?:,|\band\b|\bplus\b|\balso\b)\s+", re.IGNORECASE)

LIGHT_WORDS = frozenset({
    "a", "an", "and", "or", "plus", "the", "to", "for", "of", "in", "on", "with", "at",
    "by", "from", "me", "my", "our", "you", "your", "please", "can", "could", "would",
    "help", "it", "this", "that", "these", "those", "is", "are", "be", "too", "also",
    "using", "via",
})
STOP_MODIFIERS = frozenset({
    "not", "never", "dont", "avoid", "skip", "without", "instead", "rather",
    "except", "only", "just", "merely", "do",
})


def _tokenize(text: str, *, strip_neg_modifiers: bool = True) -> tuple[str, ...]:
    out: list[str] = []
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        if len(tok) < 2 or tok in LIGHT_WORDS:
            continue
        if strip_neg_modifiers and tok in STOP_MODIFIERS:
            continue
        out.append(tok)
    return tuple(out)


def _fresh_sentinel_prefix(text: str) -> str:
    candidate = "__ERTR_PROTECTED_"
    idx = 0
    while candidate in text:
        idx += 1
        candidate = f"__ERTR_PROTECTED_{idx}_"
    return candidate


@dataclass(frozen=True)
class AspectClosureResult:
    raw_query: str
    raw_query_tokens: tuple[str, ...]
    positive_aspects: tuple[tuple[str, ...], ...]
    negated_aspects: tuple[tuple[str, ...], ...]
    negated_terms: tuple[str, ...]
    protected_spans: tuple[str, ...]
    ambiguous_negation: bool
    fallback_to_raw_query: bool
    span_cover_complete: bool
    mode: str


def _cover_all_tokens_bounded_windows(
    tokens: tuple[str, ...],
    *,
    max_aspects: int,
    window_size: int,
    window_stride: int,
) -> tuple[tuple[tuple[str, ...], ...], bool]:
    """Produce <= max_aspects overlapping windows covering 100% of tokens."""
    n = len(tokens)
    if n == 0 or max_aspects <= 0:
        return (), False
    if n <= window_size or max_aspects == 1:
        return (tokens,), True

    # Check if nominal (window_size, window_stride) fits completely; otherwise compute
    # minimal adaptive window/stride spanning all n tokens without truncation loss.
    max_reach = window_size + (max_aspects - 1) * window_stride
    if n <= max_reach:
        w_eff = window_size
        stride = window_stride
    else:
        # Ensure max_aspects * w_eff >= n; choose minimal overlap when needed
        w_eff = max(window_size, math.ceil(n / max_aspects) + (1 if max_aspects > 1 and n > max_aspects * window_size else 0))
        if w_eff > n:
            w_eff = n
        span = max(1, n - w_eff)
        stride = max(1, math.floor(span / (max_aspects - 1)))
        while w_eff + (max_aspects - 1) * stride < n:
            stride += 1

    windows: list[tuple[str, ...]] = []
    pos = 0
    while pos < n and len(windows) < max_aspects:
        win = tokens[pos : pos + w_eff]
        windows.append(win)
        if pos + w_eff >= n:
            break
        pos += stride

    # Defensive tail stitch if stride rounding missed final tokens
    covered_end = pos + len(windows[-1]) if windows else 0
    if covered_end < n and windows:
        windows[-1] = tokens[max(0, n - w_eff) : n]

    covered_tokens = {t for w in windows for t in w}
    complete = set(tokens).issubset(covered_tokens)
    return tuple(dict.fromkeys(windows)), complete


def extract_aspects_ler_closure(
    query_text: str,
    *,
    max_aspects: int = 6,
    window_size: int = 5,
    window_stride: int = 3,
) -> AspectClosureResult:
    """Collision-free conservative localized evidence extractor with explicit uncertainty fallback."""
    text = query_text.strip()
    if not text:
        return AspectClosureResult(
            raw_query=query_text,
            raw_query_tokens=(),
            positive_aspects=(),
            negated_aspects=(),
            negated_terms=(),
            protected_spans=(),
            ambiguous_negation=False,
            fallback_to_raw_query=False,
            span_cover_complete=True,
            mode="EMPTY",
        )

    prefix = _fresh_sentinel_prefix(text)
    protected: list[str] = []

    def _mask(match: re.Match[str]) -> str:
        idx = len(protected)
        protected.append(match.group(0))
        return f" {prefix}{idx}__ "

    masked = SPAN_PROTECT_RE.sub(_mask, text)
    unmask_re = re.compile(re.escape(prefix) + r"(\d+)__")

    def _restore(fragment: str) -> str:
        return unmask_re.sub(lambda m: " " + protected[int(m.group(1))] + " ", fragment)

    raw_all_tokens = _tokenize(text, strip_neg_modifiers=False)
    hard_clauses = [c.strip() for c in HARD_DELIM_RE.split(masked) if c.strip()]

    pos_groups: list[tuple[str, ...]] = []
    neg_groups: list[tuple[str, ...]] = []
    neg_terms: list[str] = []
    ambiguous = bool(DOUBLE_NEG_OR_CONTRAST_RE.search(masked))

    for hcl in hard_clauses:
        # 1. Explicit contrastive-additive ("don't just review the code", "not only ...") -> POSITIVE!
        if CONTRASTIVE_ADDITIVE_RE.search(hcl):
            stripped = CONTRASTIVE_ADDITIVE_RE.sub("", hcl).strip()
            toks = _tokenize(_restore(stripped), strip_neg_modifiers=True)
            if toks:
                pos_groups.append(toks)
            continue

        # 2. Inline exclusion split ("Review deployment script without executing it")
        excl_parts = INLINE_EXCLUSION_RE.split(hcl, maxsplit=1)
        if len(excl_parts) == 3:
            pre_part, _marker, post_part = excl_parts
            pre_toks = _tokenize(_restore(pre_part), strip_neg_modifiers=True)
            post_toks = _tokenize(_restore(post_part), strip_neg_modifiers=True)
            if LEADING_PROHIBITION_RE.search(pre_part):
                # e.g. "Avoid deploy without review" -> ambiguous double-scope!
                ambiguous = True
            elif pre_toks:
                pos_groups.append(pre_toks)
            if post_toks:
                neg_groups.append(post_toks)
                for t in post_toks:
                    if t not in neg_terms:
                        neg_terms.append(t)
            continue

        # 3. Leading prohibition ("Avoid pandas and NumPy", "Do not run bash")
        # Propagates negation across internal commas / "and" inside the clause!
        if LEADING_PROHIBITION_RE.search(hcl):
            body = LEADING_PROHIBITION_RE.sub("", hcl).strip()
            toks = _tokenize(_restore(body), strip_neg_modifiers=True)
            if toks:
                neg_groups.append(toks)
                for t in toks:
                    if t not in neg_terms:
                        neg_terms.append(t)
            continue

        # 4. Standard positive coordination / entity grouping (never drops single entities!)
        subparts = [s.strip() for s in SOFT_CONJ_SPLIT_RE.split(hcl) if s.strip()]
        pending: list[str] = []

        def _flush() -> None:
            nonlocal pending
            if pending:
                pos_groups.append(tuple(dict.fromkeys(pending)))
                pending = []

        for sp in subparts:
            if LEADING_PROHIBITION_RE.search(sp):
                _flush()
                toks = _tokenize(_restore(LEADING_PROHIBITION_RE.sub("", sp)), strip_neg_modifiers=True)
                if toks:
                    neg_groups.append(toks)
                    for t in toks:
                        if t not in neg_terms:
                            neg_terms.append(t)
                continue
            toks = _tokenize(_restore(sp), strip_neg_modifiers=True)
            if not toks:
                continue
            if len(toks) == 1:
                if pending:
                    pending.extend(toks)
                elif pos_groups and len(pos_groups[-1]) <= 4:
                    pos_groups[-1] = tuple(dict.fromkeys(pos_groups[-1] + toks))
                else:
                    pending.extend(toks)
            else:
                _flush()
                if len(toks) <= 3:
                    pending.extend(toks)
                else:
                    pos_groups.append(toks)
        _flush()

    final_pos: tuple[tuple[str, ...], ...] = ()
    cover_complete = True
    fallback = False

    if len(pos_groups) == 1 and len(pos_groups[0]) >= 8:
        final_pos, cover_complete = _cover_all_tokens_bounded_windows(
            pos_groups[0],
            max_aspects=max_aspects,
            window_size=window_size,
            window_stride=window_stride,
        )
        mode = "ADAPTIVE_FULL_COVERAGE_LER"
    elif len(pos_groups) > max_aspects:
        head = list(pos_groups[: max_aspects - 1])
        tail: list[str] = []
        for g in pos_groups[max_aspects - 1 :]:
            tail.extend(g)
        head.append(tuple(dict.fromkeys(tail)))
        final_pos = tuple(dict.fromkeys(head))
        mode = "BOUNDED_MERGE_TAIL"
    elif pos_groups:
        final_pos = tuple(dict.fromkeys(pos_groups))
        mode = "COORDINATED_CONSERVATIVE"
    else:
        # Pure prohibition ("Avoid pandas and NumPy") or fallback
        mode = "PROHIBITION_ONLY" if neg_groups else "RAW_QUERY_FALLBACK"
        if not neg_groups and raw_all_tokens:
            final_pos = (raw_all_tokens,)
            fallback = True

    if ambiguous and not final_pos and raw_all_tokens:
        fallback = True

    return AspectClosureResult(
        raw_query=query_text,
        raw_query_tokens=raw_all_tokens,
        positive_aspects=final_pos,
        negated_aspects=tuple(neg_groups),
        negated_terms=tuple(neg_terms),
        protected_spans=tuple(protected),
        ambiguous_negation=ambiguous,
        fallback_to_raw_query=fallback,
        span_cover_complete=cover_complete,
        mode=mode,
    )
