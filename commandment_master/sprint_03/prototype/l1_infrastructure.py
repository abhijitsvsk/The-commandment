"""Layer 1 — Skill Infrastructure: managed discovery, provenance, integrity, and snapshots.

Strictly isolates managed synthetic skill storage outside Antigravity native discovery
paths (`.agents/`, `.agent/`, `~/.gemini/`), prevents symlink/traversal escapes,
rejects duplicate canonical skill identities, and produces deterministic immutable snapshots.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
from types import MappingProxyType
from typing import Iterable


SKILL_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,63}$")
NATIVE_DISCOVERY_MARKERS: tuple[str, ...] = (".agents", ".agent", ".gemini")


class UnsafeSkillPathError(PermissionError):
    """Raised when a skill root or SKILL.md path violates traversal, symlink, or native isolation rules."""


class DuplicateSkillIdentityError(ValueError):
    """Raised when multiple managed SKILL.md files declare the same canonical_id."""


@dataclass(frozen=True)
class SkillOrigin:
    canonical_id: str
    name: str
    description: str
    body_text: str
    raw_text: str
    source_category: str
    root_path: str
    relative_path: str
    resolved_path: str
    file_size_bytes: int
    content_sha256: str


@dataclass(frozen=True)
class CatalogSnapshot:
    catalog_sha256: str
    ordered_ids: tuple[str, ...]
    entries_by_id: MappingProxyType
    duplicate_conflicts: tuple[dict[str, str], ...]
    scanned_roots: tuple[str, ...]


def parse_skill_frontmatter(text: str) -> tuple[bool, dict[str, str], str, str | None]:
    """Conservative YAML frontmatter parser matching commandment_phase1/build_inventory.py semantics."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return False, {}, text, "Missing opening frontmatter delimiter '---'"

    end_idx = -1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx == -1:
        return False, {}, text, "Missing closing frontmatter delimiter '---'"

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    metadata: dict[str, str] = {}
    curr_key: str | None = None
    curr_val: list[str] = []

    for line in fm_lines:
        m = re.match(r"^([a-zA-Z0-9_-]+)\s*:\s*(.*)$", line)
        if m:
            if curr_key:
                metadata[curr_key] = " ".join(curr_val).strip()
            curr_key = m.group(1).lower()
            rest = m.group(2).strip()
            if rest in {">-", "|", ">", "|-"}:
                curr_val = []
            elif (rest.startswith('"') and rest.endswith('"')) or (rest.startswith("'") and rest.endswith("'")):
                curr_val = [rest[1:-1]]
            elif rest:
                curr_val = [rest]
            else:
                curr_val = []
        elif curr_key:
            curr_val.append(line.strip())

    if curr_key:
        metadata[curr_key] = " ".join(curr_val).strip()
    return True, metadata, body, None


def _reject_symlink_chain(path_obj: Path, label: str) -> str:
    abs_p = Path(os.path.abspath(str(path_obj)))
    for anc in (abs_p, *abs_p.parents):
        if anc.exists() and anc.is_symlink():
            raise UnsafeSkillPathError(f"{label}: symlink forbidden at {anc}")
    return os.path.realpath(str(abs_p))


def safe_resolve_root(root_path: str | os.PathLike[str], *, allow_native_paths: bool = False) -> str:
    raw = str(root_path)
    if not raw.strip():
        raise UnsafeSkillPathError("Empty skill root path")
    p_obj = Path(raw)
    if ".." in p_obj.parts:
        raise UnsafeSkillPathError(f"Path traversal '..' forbidden in root: {raw}")
    if not allow_native_paths:
        lowered_parts = {part.lower() for part in p_obj.parts}
        for marker in NATIVE_DISCOVERY_MARKERS:
            if marker in lowered_parts:
                raise UnsafeSkillPathError(
                    f"Managed root {raw!r} collides with native discovery directory {marker!r}"
                )
    real_root = _reject_symlink_chain(p_obj, "skill_root")
    if not os.path.isdir(real_root):
        raise FileNotFoundError(f"Skill root directory does not exist: {real_root}")
    return real_root


def safe_resolve_child(child_path: str | os.PathLike[str], real_root: str) -> str:
    raw = str(child_path)
    if ".." in Path(raw).parts:
        raise UnsafeSkillPathError(f"Path traversal '..' forbidden in child: {raw}")
    real_child = _reject_symlink_chain(Path(raw), "skill_file")
    try:
        if os.path.commonpath([real_root, real_child]) != real_root:
            raise UnsafeSkillPathError(f"Skill file {real_child!r} escapes managed root {real_root!r}")
    except ValueError as exc:
        raise UnsafeSkillPathError(f"Cross-drive escape on {real_child!r}") from exc
    return real_child


def compute_catalog_sha256(origins: Iterable[SkillOrigin]) -> str:
    payload = [
        {
            "canonical_id": o.canonical_id,
            "content_sha256": o.content_sha256,
            "relative_path": o.relative_path,
            "source_category": o.source_category,
        }
        for o in origins
    ]
    canon = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canon).hexdigest().lower()


def scan_managed_catalog(
    roots: Iterable[tuple[str | os.PathLike[str], str]],
    *,
    allow_native_paths: bool = False,
    strict_duplicates: bool = True,
) -> CatalogSnapshot:
    """Scan managed roots deterministically, enforce safe paths/SHA-256, and detect duplicates."""
    discovered: list[SkillOrigin] = []
    by_id: dict[str, SkillOrigin] = {}
    duplicates: list[dict[str, str]] = []
    scanned_roots: list[str] = []

    for root_raw, category in roots:
        real_root = safe_resolve_root(root_raw, allow_native_paths=allow_native_paths)
        scanned_roots.append(real_root)
        for dirpath, dirnames, filenames in os.walk(real_root, followlinks=False):
            # Reject symlinked subdirectories rather than silently traversing or hiding them
            for dname in sorted(dirnames):
                full_d = os.path.join(dirpath, dname)
                if os.path.islink(full_d):
                    raise UnsafeSkillPathError(f"Symlink subdirectory forbidden: {full_d}")
            dirnames.sort()

            skill_files = sorted(fn for fn in filenames if fn.lower() == "skill.md")
            if not skill_files:
                continue
            raw_skill_path = os.path.join(dirpath, skill_files[0])
            real_skill_path = safe_resolve_child(raw_skill_path, real_root)
            with open(real_skill_path, "rb") as f:
                raw_bytes = f.read()
            sha = hashlib.sha256(raw_bytes).hexdigest().lower()
            raw_text = raw_bytes.decode("utf-8", errors="strict")

            ok, meta, body, err = parse_skill_frontmatter(raw_text)
            if not ok:
                raise ValueError(f"Invalid SKILL.md frontmatter at {real_skill_path}: {err}")

            dir_slug = os.path.basename(dirpath).strip().lower()
            declared_name = str(meta.get("name", dir_slug)).strip().lower()
            canonical_id = declared_name or dir_slug
            if not SKILL_ID_RE.match(canonical_id):
                raise ValueError(f"Invalid canonical skill ID {canonical_id!r} at {real_skill_path}")
            description = str(meta.get("description", "")).strip()
            if not description:
                raise ValueError(f"Skill {canonical_id!r} missing required frontmatter description")

            rel_path = os.path.relpath(real_skill_path, real_root).replace(os.sep, "/")
            entry = SkillOrigin(
                canonical_id=canonical_id,
                name=str(meta.get("name", canonical_id)).strip(),
                description=description,
                body_text=body.strip(),
                raw_text=raw_text,
                source_category=str(category),
                root_path=real_root,
                relative_path=rel_path,
                resolved_path=real_skill_path,
                file_size_bytes=len(raw_bytes),
                content_sha256=sha,
            )

            if canonical_id in by_id:
                conflict = {
                    "canonical_id": canonical_id,
                    "first_path": by_id[canonical_id].resolved_path,
                    "duplicate_path": real_skill_path,
                }
                duplicates.append(conflict)
                if strict_duplicates:
                    raise DuplicateSkillIdentityError(
                        f"Duplicate canonical skill ID {canonical_id!r}: "
                        f"{conflict['first_path']} vs {conflict['duplicate_path']}"
                    )
                continue

            by_id[canonical_id] = entry
            discovered.append(entry)

    discovered.sort(key=lambda o: o.canonical_id)
    ordered_ids = tuple(o.canonical_id for o in discovered)
    ordered_map = MappingProxyType({o.canonical_id: o for o in discovered})
    return CatalogSnapshot(
        catalog_sha256=compute_catalog_sha256(discovered),
        ordered_ids=ordered_ids,
        entries_by_id=ordered_map,
        duplicate_conflicts=tuple(duplicates),
        scanned_roots=tuple(scanned_roots),
    )
