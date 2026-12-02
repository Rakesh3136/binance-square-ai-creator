"""Dependency-free, task-scoped Agent Skills loader for NIC.

Implements the portable Agent Skills folder convention: each skill is a directory
containing SKILL.md with YAML frontmatter (name and description). Skills are
instructions, not executable code; loading one never grants tools or permissions.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DEFAULT_SKILLS_DIR = Path(__file__).resolve().parents[1] / "skills"
MAX_SKILL_BYTES = 48_000
MAX_CONTEXT_CHARS = 24_000
_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    instructions: str
    path: str


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must begin with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("SKILL.md frontmatter is not closed")
    metadata: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError("Only simple key: value frontmatter is supported")
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip().strip('"').strip("'")
    return metadata, text[end + 5:].strip()


def discover_skills(skills_dir: str | Path | None = None) -> list[Skill]:
    """Discover valid skills in immediate child directories; ignore unsafe entries."""
    root = Path(skills_dir or os.environ.get("NIC_SKILLS_DIR", DEFAULT_SKILLS_DIR)).resolve()
    if not root.is_dir():
        return []
    found: list[Skill] = []
    for directory in sorted(root.iterdir()):
        if not directory.is_dir() or not _NAME_RE.fullmatch(directory.name):
            continue
        manifest = directory / "SKILL.md"
        try:
            resolved = manifest.resolve(strict=True)
            resolved.relative_to(root)
            if resolved.stat().st_size > MAX_SKILL_BYTES:
                continue
            raw = resolved.read_text(encoding="utf-8")
            metadata, instructions = _parse_frontmatter(raw)
            name = metadata.get("name", "")
            description = metadata.get("description", "")
            if name != directory.name or not description or not instructions:
                continue
            found.append(Skill(name, description, instructions, str(resolved)))
        except (OSError, UnicodeError, ValueError, RuntimeError):
            continue
    return found


def load_skill(name: str, skills_dir: str | Path | None = None) -> Skill:
    """Load exactly one discovered skill by its validated directory name."""
    if not _NAME_RE.fullmatch(name):
        raise ValueError("Invalid skill name")
    for skill in discover_skills(skills_dir):
        if skill.name == name:
            return skill
    raise KeyError(f"Skill not found: {name}")


def build_skill_context(names: Iterable[str], skills_dir: str | Path | None = None,
                        max_chars: int = MAX_CONTEXT_CHARS) -> str:
    """Build bounded prompt context; caller retains all tool/permission decisions."""
    if max_chars < 1 or max_chars > MAX_CONTEXT_CHARS:
        raise ValueError(f"max_chars must be between 1 and {MAX_CONTEXT_CHARS}")
    selected = [load_skill(name, skills_dir) for name in dict.fromkeys(names)]
    chunks: list[str] = []
    remaining = max_chars
    for skill in selected:
        chunk = f"## Skill: {skill.name}\n{skill.description}\n\n{skill.instructions}"
        if len(chunk) > remaining:
            if not chunks:
                raise ValueError("Selected skill exceeds the context budget")
            break
        chunks.append(chunk)
        remaining -= len(chunk) + 2
    return "\n\n".join(chunks)


def skill_catalog(skills_dir: str | Path | None = None) -> list[dict[str, str]]:
    """Return metadata only; no instructions or executable content."""
    return [{"name": s.name, "description": s.description} for s in discover_skills(skills_dir)]
