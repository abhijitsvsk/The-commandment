#!/usr/bin/env python3
"""
v5_metadata.py
Canonical 95-skill catalog deduplication, SKILL.md provenance-backed metadata
authoring, deterministic positive-field serialization, and validation (AMD-D5-A).
"""

import hashlib
import json
import os
import re
from v5_decomposition import GENERIC_STOP_VERBS, tokenize


def sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def resolve_canonical_catalog(profiles_path: str, v4_metadata_path: str) -> dict[str, dict]:
    """
    AMD-D5-A deterministic deduplication over profiles.json (97 -> 95 skills):
    1. Keep entries whose SKILL.md path exists on disk.
    2. Match v4 canonical category (tie-break: highest index).
    3. Record excluded duplicate/stale source paths cleanly.
    """
    with open(profiles_path, "r", encoding="utf-8") as f:
        profiles = json.load(f)
    with open(v4_metadata_path, "r", encoding="utf-8") as f:
        v4_skills = json.load(f)["skills"]

    by_id: dict[str, list[tuple[int, dict]]] = {}
    for idx, p in enumerate(profiles):
        by_id.setdefault(p["id"], []).append((idx, p))

    if set(by_id.keys()) != set(v4_skills.keys()):
        raise ValueError("Catalog mismatch between profiles.json and v4 metadata keys")

    canonical: dict[str, dict] = {}
    for sid in sorted(v4_skills.keys()):
        entries = by_id[sid]
        valid = [(idx, p) for idx, p in entries if os.path.exists(p.get("path", ""))]
        if not valid:
            raise FileNotFoundError(f"No valid on-disk SKILL.md path found for canonical skill '{sid}'")
        target_cat = v4_skills[sid]["category"]
        matched = [(idx, p) for idx, p in valid if p.get("category") == target_cat]
        chosen_idx, chosen_p = matched[-1] if matched else valid[-1]
        chosen_path = chosen_p["path"]
        excluded_paths = [p.get("path", "") for _, p in entries if p.get("path", "") != chosen_path]
        canonical[sid] = {
            "skill_id": sid,
            "profile_index": chosen_idx,
            "profile": chosen_p,
            "v4_category": target_cat,
            "v4_tokens": list(v4_skills[sid]["refined_tokens"]),
            "source_path": chosen_path,
            "source_sha256": sha256_file(chosen_path),
            "excluded_duplicate_sources": excluded_paths,
        }
    return canonical


def _parse_frontmatter(lines: list[str]) -> tuple[dict, int]:
    """Extract simple YAML frontmatter values and end line index (1-based)."""
    if not lines or lines[0].strip() != "---":
        return {}, 0
    end_idx = 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i + 1
            break
    fm = {}
    if end_idx > 0:
        cur_key = None
        buf = []
        for raw_line in lines[1 : end_idx - 1]:
            m = re.match(r"^([a-zA-Z0-9_\-]+):\s*(.*)$", raw_line)
            if m and not raw_line.startswith(" "):
                if cur_key:
                    fm[cur_key] = " ".join(buf).strip()
                cur_key = m.group(1).strip()
                val = m.group(2).strip()
                buf = [] if val in (">-", "|", ">", "|-") else [val.strip("'\"")]
            elif cur_key and raw_line.strip():
                buf.append(raw_line.strip())
        if cur_key:
            fm[cur_key] = " ".join(buf).strip()
    return fm, end_idx


def _extract_tagged_block(lines: list[str], tag: str) -> tuple[str, str | None]:
    """Extract text inside XML-style <tag>...</tag> in GSD SKILL.md files with line range."""
    start_re = re.compile(rf"<{tag}\b[^>]*>", re.IGNORECASE)
    end_re = re.compile(rf"</{tag}>", re.IGNORECASE)
    start_l = None
    buf = []
    for idx, line in enumerate(lines, 1):
        if start_l is None:
            if start_re.search(line):
                start_l = idx
                cleaned = start_re.sub("", line)
                if end_re.search(cleaned):
                    cleaned = end_re.sub("", cleaned)
                    return cleaned.strip(), f"L{start_l}-L{idx}"
                if cleaned.strip():
                    buf.append(cleaned.strip())
        else:
            if end_re.search(line):
                tail = end_re.sub("", line).strip()
                if tail:
                    buf.append(tail)
                return " ".join(buf).strip(), f"L{start_l}-L{idx}"
            buf.append(line.strip())
    return "", None


def _clean_md_text(text: str) -> str:
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"@?~/.gemini/\S+", " ", text)
    text = re.sub(r"[`*_{}\[\]()<>#|]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _extract_qualified_verb_phrases(text: str) -> list[str]:
    """Extract verb + noun-object bigrams/trigrams avoiding bare GENERIC_STOP_VERBS."""
    words = tokenize(text)
    action_roots = {
        "analyze", "audit", "build", "check", "configure", "convert", "create", "debug",
        "decompile", "deploy", "diagnose", "document", "extract", "fix", "generate",
        "inspect", "migrate", "monitor", "optimize", "plan", "profile", "read", "recover",
        "review", "run", "scan", "search", "troubleshoot", "update", "validate", "verify",
        "write", "capture", "compare", "compile", "emulate", "enforce", "filter", "format",
        "orchestrate", "parse", "partition", "provision", "render", "resolve", "synthesize",
        "trace", "track", "promote", "archive", "resume", "pause", "ship", "undo",
    }
    phrases = []
    for i, w in enumerate(words):
        if w in action_roots and i + 1 < len(words):
            obj = words[i + 1]
            if obj not in action_roots and obj not in GENERIC_STOP_VERBS:
                phr = f"{w} {obj}"
                if i + 2 < len(words) and words[i + 2] not in action_roots:
                    cand3 = f"{phr} {words[i + 2]}"
                    if len(cand3) <= 42:
                        phr = cand3
                if phr not in phrases:
                    phrases.append(phr)
    return phrases


def serialize_positive_fields(
    v4_tokens: list[str],
    canonical_name: str,
    domain_category: str,
    core_capabilities: list[str],
    user_action_verbs: list[str],
    technical_aliases: list[str],
) -> list[str]:
    """
    AMD-D5-A deterministic serialization:
    - Preserves v4_tokens verbatim as prefix.
    - Concatenates ONLY positive fields in fixed order (anti_triggers never included).
    - Tokenizes via v4 tokenize(), rejects bare GENERIC_STOP_VERBS, appends unseen tokens in order.
    """
    combined = " ".join(
        [canonical_name, domain_category]
        + list(core_capabilities)
        + list(user_action_verbs)
        + list(technical_aliases)
    )
    existing = set(v4_tokens)
    appended = []
    for tok in tokenize(combined):
        if tok in GENERIC_STOP_VERBS:
            continue
        if tok not in existing:
            existing.add(tok)
            appended.append(tok)
    return list(v4_tokens) + appended


def author_skill_entry_from_skill_md(canon_info: dict, target_max_tokens: int = 78) -> dict:
    """
    Deterministically author structured metadata strictly from canonical SKILL.md.
    Natural length guidance: aims near 50-80 total tokens without artificial padding;
    retains provenance lines, excluded duplicates, and audit-only anti_triggers.
    """
    sid = canon_info["skill_id"]
    path = canon_info["source_path"]
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        raw_lines = f.read().splitlines()

    fm, fm_end = _parse_frontmatter(raw_lines)
    desc = fm.get("description", canon_info["profile"].get("description", ""))
    line_ranges = [f"L1-L{fm_end if fm_end else min(10, len(raw_lines))}"]

    # Separate positive content lines from negative exclusion sentences (anti_triggers)
    anti_triggers = []
    headings = []
    for idx, line in enumerate(raw_lines, 1):
        s = line.strip()
        if idx <= fm_end:
            continue
        if s.startswith("#") and not s.startswith("#!"):
            htxt = _clean_md_text(s)
            if htxt and len(htxt) >= 3:
                headings.append((idx, htxt))
        if re.search(r"\b(don't use|do not use|skip .+ for|not apply to|instead use|never use)\b", s, re.IGNORECASE):
            cleaned_neg = _clean_md_text(s)
            if cleaned_neg and cleaned_neg not in anti_triggers:
                anti_triggers.append(cleaned_neg)

    # Extract GSD XML blocks if present, plus high-signal markdown bullets & bold items
    obj_txt, obj_rng = _extract_tagged_block(raw_lines, "objective")
    ctx_txt, ctx_rng = _extract_tagged_block(raw_lines, "context")
    proc_txt, proc_rng = _extract_tagged_block(raw_lines, "process")
    for rng in (obj_rng, ctx_rng, proc_rng):
        if rng:
            line_ranges.append(rng)

    # Extract don't-use clause inside frontmatter description as anti_trigger too
    fm_dont = re.search(r"(Don't use.*|Do not use.*)", desc, re.IGNORECASE)
    if fm_dont:
        anti_triggers.insert(0, _clean_md_text(fm_dont.group(1)))

    # Domain category clean label
    v4_cat = canon_info["v4_category"]
    domain_cat = "gsd-workflow" if sid.startswith("gsd-") else re.sub(r"^plugin:", "", v4_cat)

    # Technical aliases from backticked code spans in SKILL.md (filtered from boilerplate paths/flags noise)
    code_spans = re.findall(r"`([^`\n]{2,45})`", "\n".join(raw_lines))
    tech_aliases = []
    seen_alias = set()
    for sp in code_spans:
        if any(bad in sp for bad in ("$HOME", "~/.gemini", "node ", "mkdir", "/tmp/", "http", "{", "}")):
            continue
        sp_clean = re.sub(r"^/+", "", sp).strip()
        if sp_clean and sp_clean.lower() not in seen_alias and len(tokenize(sp_clean)) >= 1:
            seen_alias.add(sp_clean.lower())
            tech_aliases.append(sp_clean)
        if len(tech_aliases) >= 10:
            break

    # Canonical name: YAML name + H1 if informative
    h1_list = [h for _, h in headings if not h.lower().startswith("phase ")]
    canonical_name = sid.replace("-", " ")
    if h1_list:
        line_ranges.append(f"L{headings[0][0]}")
        canonical_name = f"{sid} {h1_list[0]}"

    # Gather structured core capabilities from objective -> headings -> positive description -> body bullets
    core_capabilities = []
    positive_desc = re.sub(r"(Don't use.*|Do not use.*)", "", desc, flags=re.IGNORECASE).strip()
    if positive_desc:
        core_capabilities.append(_clean_md_text(positive_desc))
    if obj_txt:
        core_capabilities.append(_clean_md_text(obj_txt))
    if headings:
        for lnum, htxt in headings[:10]:
            if htxt.lower() not in {"workflow", "prerequisites", "references", "examples", "steps"}:
                core_capabilities.append(htxt)
                rng = f"L{lnum}"
                if rng not in line_ranges:
                    line_ranges.append(rng)
    # Bolded phrases & step titles in body (capped to genuine skill concepts)
    body_text_for_steps = "\n".join(raw_lines[fm_end : min(len(raw_lines), fm_end + 180)])
    bold_items = re.findall(r"\*\*([^*]{4,70})\*\*", body_text_for_steps)
    for b in bold_items:
        bc = _clean_md_text(b)
        if bc and not re.search(r"\b(note|warning|important|caution|tip|don't)\b", bc, re.IGNORECASE):
            core_capabilities.append(bc)
        if len(core_capabilities) >= 14:
            break
    if ctx_txt:
        core_capabilities.append(_clean_md_text(ctx_txt)[:280])
    if proc_txt and len(" ".join(core_capabilities).split()) < 45:
        core_capabilities.append(_clean_md_text(proc_txt)[:280])

    # Qualified action verb phrases grounded directly in this skill's capabilities
    cap_blob = " ".join(core_capabilities)
    action_phrases = _extract_qualified_verb_phrases(cap_blob)[:10]

    # Build tokens within natural budget (preserve all v4_tokens verbatim, append unseen tokens)
    # If canonical_name/core_capabilities/aliases yield fewer tokens than target_max_tokens, keep natural SKILL.md tokens;
    # if very long SKILL.md (like 1900-line graphify) adds many terms, stop adding optional phrases cleanly around target_max_tokens
    # while never truncating v4_tokens.
    cur_caps = []
    v4_toks = canon_info["v4_tokens"]
    for cap in core_capabilities:
        trial = serialize_positive_fields(v4_toks, canonical_name, domain_cat, cur_caps + [cap], [], [])
        if cur_caps and len(trial) > target_max_tokens - 10:
            break
        cur_caps.append(cap)

    cur_verbs = []
    for vp in action_phrases:
        trial = serialize_positive_fields(v4_toks, canonical_name, domain_cat, cur_caps, cur_verbs + [vp], [])
        if len(trial) > target_max_tokens:
            break
        cur_verbs.append(vp)

    cur_aliases = []
    for al in tech_aliases:
        trial = serialize_positive_fields(v4_toks, canonical_name, domain_cat, cur_caps, cur_verbs, cur_aliases + [al])
        if len(trial) > target_max_tokens:
            break
        cur_aliases.append(al)

    enriched_tokens = serialize_positive_fields(
        v4_toks, canonical_name, domain_cat, cur_caps, cur_verbs, cur_aliases
    )

    return {
        "skill_id": sid,
        "canonical_name": canonical_name,
        "domain_category": domain_cat,
        "core_capabilities": cur_caps,
        "user_action_verbs": cur_verbs,
        "technical_aliases": cur_aliases,
        "anti_triggers": anti_triggers,
        "v4_tokens": v4_toks,
        "enriched_tokens": enriched_tokens,
        "token_count_v4": len(v4_toks),
        "token_count_v5": len(enriched_tokens),
        "outside_50_80_band": not (50 <= len(enriched_tokens) <= 80),
        "provenance": {
            "source_path": canon_info["source_path"],
            "source_sha256": canon_info["source_sha256"],
            "line_ranges": line_ranges[:12],
            "excluded_duplicate_sources": canon_info["excluded_duplicate_sources"],
        },
    }


def validate_v5_metadata_index(data: dict) -> dict:
    """Validate ID completeness (95), no duplicates, non-empty cards, v4 prefixes, and provenance."""
    skills = data.get("skills", {})
    if len(skills) != 95:
        raise ValueError(f"Expected 95 canonical skills, found {len(skills)}")
    outside_band = []
    for sid, entry in skills.items():
        if entry["skill_id"] != sid:
            raise ValueError(f"Key mismatch for {sid}")
        v4_t = entry["v4_tokens"]
        v5_t = entry["enriched_tokens"]
        if not v5_t or v5_t[: len(v4_t)] != v4_t:
            raise ValueError(f"v4_tokens prefix not preserved for {sid}")
        prov = entry.get("provenance", {})
        if not prov.get("source_path") or not os.path.exists(prov["source_path"]):
            raise ValueError(f"Missing disk source_path for {sid}")
        if not prov.get("source_sha256") or not prov.get("line_ranges"):
            raise ValueError(f"Incomplete provenance for {sid}")
        if not (50 <= len(v5_t) <= 80):
            outside_band.append((sid, len(v5_t)))
    return {
        "total_skills": len(skills),
        "min_tokens": min(len(e["enriched_tokens"]) for e in skills.values()),
        "max_tokens": max(len(e["enriched_tokens"]) for e in skills.values()),
        "mean_tokens": round(sum(len(e["enriched_tokens"]) for e in skills.values()) / 95.0, 2),
        "outside_50_80_count": len(outside_band),
        "outside_50_80": outside_band,
    }
