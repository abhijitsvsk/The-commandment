"""Layer 2 — Skill Knowledge: compatible tokenization & isolated BM25 channel indexing.

Reuses untouched `tokenize` and `ImmutableBM25Engine` (`k1=1.2`, `b=0.75`, exact Okapi BM25
formula + `round(..., 4)`) from `commandment_phase2/track_b_drr/drr_gate.py`.
Strictly isolated from frozen 95/97 research files; no BM25F or new ranking changes.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys
from types import MappingProxyType

from .l1_infrastructure import CatalogSnapshot


_REPO_ROOT = Path(__file__).resolve().parents[3]
_DRR_DIR = _REPO_ROOT / "commandment_phase2" / "track_b_drr"
if str(_DRR_DIR) not in sys.path:
    sys.path.insert(0, str(_DRR_DIR))

from drr_gate import ImmutableBM25Engine, tokenize  # noqa: E402


@dataclass(frozen=True)
class SkillKnowledgeRecord:
    canonical_id: str
    meta_tokens: tuple[str, ...]
    full_tokens: tuple[str, ...]
    name_tokens: tuple[str, ...]


@dataclass(frozen=True)
class KnowledgeIndex:
    catalog_sha256: str
    index_sha256: str
    skill_ids: frozenset[str]
    ordered_ids: tuple[str, ...]
    records_by_id: MappingProxyType
    engine_meta: ImmutableBM25Engine
    engine_full: ImmutableBM25Engine
    engine_name: ImmutableBM25Engine


def build_knowledge_index(catalog: CatalogSnapshot) -> KnowledgeIndex:
    """Build isolated meta, full, and name Okapi BM25 engines from a synthetic CatalogSnapshot."""
    docs_meta: list[tuple[str, list[str]]] = []
    docs_full: list[tuple[str, list[str]]] = []
    docs_name: list[tuple[str, list[str]]] = []
    records: dict[str, SkillKnowledgeRecord] = {}
    hash_payload: list[dict[str, object]] = []

    for sid in catalog.ordered_ids:
        entry = catalog.entries_by_id[sid]
        meta_toks = tokenize(f"{entry.name} {entry.description}")
        full_toks = tokenize(entry.raw_text)
        name_toks = tokenize(entry.name) + tokenize(entry.canonical_id)

        docs_meta.append((sid, meta_toks))
        docs_full.append((sid, full_toks))
        docs_name.append((sid, name_toks))

        records[sid] = SkillKnowledgeRecord(
            canonical_id=sid,
            meta_tokens=tuple(meta_toks),
            full_tokens=tuple(full_toks),
            name_tokens=tuple(name_toks),
        )
        hash_payload.append({
            "id": sid,
            "meta": meta_toks,
            "full_len": len(full_toks),
            "name": name_toks,
        })

    canon = json.dumps(
        {"catalog_sha256": catalog.catalog_sha256, "docs": hash_payload},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    index_sha256 = hashlib.sha256(canon).hexdigest().lower()

    return KnowledgeIndex(
        catalog_sha256=catalog.catalog_sha256,
        index_sha256=index_sha256,
        skill_ids=frozenset(catalog.ordered_ids),
        ordered_ids=catalog.ordered_ids,
        records_by_id=MappingProxyType(records),
        engine_meta=ImmutableBM25Engine(docs_meta, k1=1.2, b=0.75),
        engine_full=ImmutableBM25Engine(docs_full, k1=1.2, b=0.75),
        engine_name=ImmutableBM25Engine(docs_name, k1=1.2, b=0.75),
    )
