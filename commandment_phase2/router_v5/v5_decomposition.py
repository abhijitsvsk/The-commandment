#!/usr/bin/env python3
"""
v5_decomposition.py
Deterministic, standard-library-only conservative query decomposition and v4-identical
tokenization for The Commandment Router v5 (AMD-D2-A Revision 2).
"""

import re

STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but",
    "by", "can", "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for",
    "from", "further", "had", "has", "have", "having", "he", "her", "here", "hers", "herself",
    "him", "himself", "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself", "just",
    "me", "more", "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once",
    "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own", "s", "same", "she",
    "should", "so", "some", "such", "t", "than", "that", "the", "their", "theirs", "them",
    "themselves", "then", "there", "these", "they", "this", "those", "through", "to", "too",
    "under", "until", "up", "very", "was", "we", "were", "what", "when", "where", "which",
    "while", "who", "whom", "why", "will", "with", "would", "you", "your", "yours", "yourself",
    "via", "per", "onto", "upon",
}

GENERIC_STOP_VERBS = {
    "script", "scripts", "code", "coding", "inspect", "inspecting", "inspection",
    "configure", "configuring", "configuration", "build", "building", "setup", "setting",
    "help", "want", "need", "like", "write", "writing", "make", "making",
    "run", "running", "use", "using", "work", "working", "tool", "tools",
}

VERBS_BASE = {
    "analyze", "audit", "build", "check", "configure", "convert", "create", "debug",
    "decompile", "deploy", "diagnose", "document", "extract", "fix", "generate",
    "inspect", "migrate", "monitor", "optimize", "plan", "profile", "read",
    "recover", "review", "run", "scan", "search", "troubleshoot", "update",
    "validate", "verify", "write",
}

VERB_GERUNDS = {
    "analyzing", "auditing", "building", "checking", "configuring", "converting",
    "creating", "debugging", "decompiling", "deploying", "diagnosing", "documenting",
    "extracting", "fixing", "generating", "inspecting", "migrating", "monitoring",
    "optimizing", "planning", "profiling", "reading", "recovering", "reviewing",
    "running", "scanning", "searching", "troubleshooting", "updating", "validating",
    "verifying", "writing",
}

ALLOWED_VERB_FORMS = VERBS_BASE | VERB_GERUNDS

CLAUSE1_PREFIXES = (
    "could you please ", "would you please ", "can you please ",
    "i would like to ", "we would like to ", "i'd like to ", "we'd like to ",
    "help me to ", "help me ", "please ", "can you ", "could you ", "would you ",
    "i want to ", "i need to ", "we want to ", "we need to ", "let's ", "lets ",
)

CLAUSE2_PREFIXES = (
    "please ", "also ", "i need to ", "we need to ", "i want to ", "we want to ",
)

STRUCTURAL_NON_APOSTROPHE_RE = re.compile(r'["`()\[\]{}]|https?://')
SINGLE_QUOTED_SPAN_RE = re.compile(r"(?:^|(?<=[\s(\[{,;:=]))'[^'\n]+'(?=$|[\s)\]},;:.?!])")
ALLOWED_CONTRACTIONS_RE = re.compile(
    r"\b(?:i'd|we'd|let's|don't|doesn't|can't|won't|isn't|aren't|haven't|hasn't|shouldn't|wouldn't|couldn't)\b"
    r"|\b[a-z0-9]+'s\b"
)
NEGATION_RE = re.compile(
    r"\b(?:not|never|don't|do not|doesn't|cannot|can't|won't|without|instead of|rather than|except|avoid)\b"
)
SUBORDINATE_WHILE_RE = re.compile(r"\bwhile\b(?!\s+also\b)")
SUBORDINATE_OTHER_RE = re.compile(r"\b(?:if|unless|because|since|until|before|after)\b")
SEPARATORS_RE = re.compile(
    r"(?:,\s+and\s+then(?=\s|$)|,\s+and(?=\s|$)|\s+and\s+then(?=\s|$)|,\s+then(?=\s|$)"
    r"|\s+as\s+well\s+as(?=\s|$)|;\s*|\s+while\s+also(?=\s|$)|\s+then(?=\s|$)|\s+and(?=\s|$)|,\s*)"
)


def tokenize(text: str) -> list[str]:
    """Exact Router v4 tokenizer: lowercase regex, strip non-alnum, len>=2, stopword filter."""
    raw_tokens = re.findall(r"\b[a-zA-Z0-9_\-\.]{2,}\b", text.lower())
    cleaned = []
    for t in raw_tokens:
        c = re.sub(r"[^a-z0-9]", "", t)
        if len(c) >= 2 and c not in STOP_WORDS:
            cleaned.append(c)
    return cleaned


def _has_single_quoted_or_stray_apostrophe(low: str) -> bool:
    """Detect actual single-quoted spans or unapproved apostrophes while permitting known contractions."""
    if SINGLE_QUOTED_SPAN_RE.search(low):
        return True
    masked = ALLOWED_CONTRACTIONS_RE.sub(lambda m: " " * len(m.group(0)), low)
    return "'" in masked


def _strip_lead_in_prefix(clause: str, prefixes: tuple[str, ...]) -> str:
    s = clause.strip()
    for p in prefixes:
        if s.startswith(p):
            return s[len(p):].strip()
    return s


def _validate_clause(clause: str, is_second: bool) -> tuple[bool, str, list[str]]:
    prefixes = CLAUSE2_PREFIXES if is_second else CLAUSE1_PREFIXES
    c = _strip_lead_in_prefix(clause, prefixes)
    c_clean = re.sub(r"[.?!]+$", "", c).strip()
    if not c_clean:
        return False, "", []
    words = re.findall(r"[a-z0-9]+", c_clean)
    if not words or words[0] not in ALLOWED_VERB_FORMS:
        return False, c_clean, []
    toks = tokenize(c_clean)
    after_verb_toks = tokenize(" ".join(words[1:]))
    non_verb_after = [t for t in after_verb_toks if t not in ALLOWED_VERB_FORMS]
    if len(toks) < 2 or len(non_verb_after) < 1:
        return False, c_clean, toks
    return True, c_clean, toks


def decompose_query(query_text: str) -> dict:
    """
    Conservative Approach A deterministic clause splitter (AMD-D2-A Revision 2).
    Original query Q_0 is always preserved by callers; returns:
      {"mode": str, "M": int, "aspects": list[str], "reason": str}
    where M is strictly 0 or 2.
    """
    raw = query_text.strip()
    if not raw:
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "EMPTY"}

    low = re.sub(r"[ \t\r\n]+", " ", raw.lower())

    if STRUCTURAL_NON_APOSTROPHE_RE.search(low):
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "REJECT_STRUCTURAL"}

    if _has_single_quoted_or_stray_apostrophe(low):
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "REJECT_QUOTED_SPAN"}

    if NEGATION_RE.search(low):
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "REJECT_NEGATION"}

    if SUBORDINATE_WHILE_RE.search(low):
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "SUBORDINATE_WHILE"}

    if SUBORDINATE_OTHER_RE.search(low):
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "REJECT_SUBORDINATE"}

    seps_found = SEPARATORS_RE.findall(low)
    if not seps_found:
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "NO_SEPARATOR"}

    parts = SEPARATORS_RE.split(low)
    if any(not p.strip() for p in parts):
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "EMPTY_CLAUSE"}

    valid_clauses = []
    seen_toksets = set()
    for idx, part in enumerate(parts):
        ok, c_clean, toks = _validate_clause(part, is_second=(idx > 0))
        if not ok:
            return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "INVALID_CLAUSE"}
        tset = frozenset(toks)
        if tset not in seen_toksets:
            seen_toksets.add(tset)
            valid_clauses.append(c_clean)

    if len(valid_clauses) <= 1:
        return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "DEDUP_SINGLE"}

    if len(valid_clauses) > 2:
        return {"mode": "FALLBACK_UNSPLIT", "M": 0, "aspects": [], "reason": "APPROACH_A_OVERFLOW"}

    if len(seps_found) == 1 and seps_found[0].strip() == "and":
        c1, c2 = valid_clauses[0], valid_clauses[1]
        if re.search(r"\b(?:using|with)\b", c2) and not re.search(r"\b(?:using|with)\b", c1):
            return {"mode": "UNSPLIT", "M": 0, "aspects": [], "reason": "AMBIGUOUS_SHARED_TOOL"}

    return {
        "mode": "DECOMPOSED",
        "M": 2,
        "aspects": valid_clauses,
        "reason": "TWO_INDEPENDENT_CLAUSES",
    }
