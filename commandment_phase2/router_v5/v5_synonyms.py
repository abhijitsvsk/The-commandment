#!/usr/bin/env python3
"""
v5_synonyms.py
Deterministic left-to-right position-outer domain-scoped synonym expander
for The Commandment Router v5 (AMD-D6-A Revision 2).
"""

import json
import re
from v5_decomposition import tokenize


def validate_synonym_rules(rules: list[dict], require_provenance: bool = True) -> list[dict]:
    """Validate immutable schema, OR domain anchors, v4-tokenized appends, and SKILL.md provenance."""
    normalized = []
    seen_ids = set()
    for r in rules:
        rid = r["rule_id"]
        if rid in seen_ids:
            raise ValueError(f"Duplicate synonym rule_id: {rid}")
        seen_ids.add(rid)

        trig = tuple(t.lower() for t in r["trigger"])
        if len(trig) < 1:
            raise ValueError(f"Empty trigger in rule {rid}")
        if len(trig) == 1 and not r.get("is_acronym_exception", False):
            raise ValueError(f"Single-token trigger {rid} must be flagged is_acronym_exception")

        anchors = frozenset(a.lower() for a in r["domain_anchors"])
        if len(anchors) < 1:
            raise ValueError(f"Rule {rid} requires >= 1 domain_anchor (OR semantics)")

        appends = list(r["append_tokens"])
        if len(appends) > 2:
            raise ValueError(f"Rule {rid} exceeds max 2 appended tokens: {appends}")
        for tok in appends:
            if tokenize(tok) != [tok]:
                raise ValueError(f"Rule {rid} appended token '{tok}' is not a canonical v4 token")

        if require_provenance:
            prov = r.get("provenance") or {}
            if not prov.get("skill_id") or not prov.get("source_path") or not prov.get("source_sha256"):
                raise ValueError(f"Rule {rid} missing SKILL.md provenance")

        normalized.append({
            "rule_id": rid,
            "trigger": trig,
            "domain_anchors": anchors,
            "append_tokens": appends,
            "is_acronym_exception": bool(r.get("is_acronym_exception", False)),
            "provenance": r.get("provenance", {}),
        })
    return normalized


def load_synonym_table(path: str) -> list[dict]:
    """Load and strictly validate versioned v5_synonyms.json dictionary."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    rules = data["rules"] if isinstance(data, dict) else data
    return validate_synonym_rules(rules, require_provenance=True)


def expand_synonyms(query_text: str, rules: list[dict]) -> tuple[list[str], list[str]]:
    """
    Execute approved AMD-D6-A expansion:
    - Left-to-right scan across alphanumeric stream.
    - At each position i, pick longest eligible matching trigger (OR domain anchor).
    - Tie-break equal length by ascending rule_id.
    - Consume matched span [i, i + L).
    - Fire each rule_id at most once per query.
    - Never recursively match appended tokens.
    """
    stream = re.findall(r"[a-z0-9]+", query_text.lower())
    raw_toks = tokenize(query_text)
    if not rules or not stream:
        return raw_toks, []

    anchor_universe = set(stream) | set(raw_toks)
    existing_set = set(raw_toks)
    fired_rules = set()
    fired_ids = []
    appended = []

    i = 0
    n = len(stream)
    while i < n:
        eligible = []
        for r in rules:
            rid = r["rule_id"]
            if rid in fired_rules:
                continue
            trig = r["trigger"]
            length = len(trig)
            if i + length <= n and tuple(stream[i : i + length]) == trig:
                if r["domain_anchors"] & anchor_universe:
                    eligible.append((length, rid, r))
        if eligible:
            eligible.sort(key=lambda x: (-x[0], x[1]))
            best_len, best_id, best_rule = eligible[0]
            fired_rules.add(best_id)
            fired_ids.append(best_id)
            for tok in best_rule["append_tokens"]:
                if tok not in existing_set:
                    existing_set.add(tok)
                    appended.append(tok)
            i += best_len
        else:
            i += 1

    return raw_toks + appended, fired_ids
