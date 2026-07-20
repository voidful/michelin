#!/usr/bin/env python3
"""Run reproducible source checks for the Michelin skill package."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from package_skill import payload_files, sha256_file


def frontmatter(root: Path) -> tuple[str, str, str]:
    path = root / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter is not closed") from exc
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.match(r"^([a-z][a-z0-9-]*):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip("\"'")
    name = fields.get("name", "")
    description = fields.get("description", "")
    compatibility = fields.get("compatibility", "")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        raise ValueError(f"invalid skill name: {name!r}")
    if name != root.name:
        raise ValueError(f"skill name {name!r} does not match directory {root.name!r}")
    if not 1 <= len(description) <= 1024:
        raise ValueError("description must contain 1 to 1024 characters")
    if compatibility and len(compatibility) > 500:
        raise ValueError("compatibility must not exceed 500 characters")
    return name, description, text


def check_markdown_links(root: Path) -> int:
    checked = 0
    for path in root.rglob("*.md"):
        if any(part in {".git", "__pycache__", "dist"} for part in path.relative_to(root).parts):
            continue
        text = path.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if "://" in target or target.startswith("#"):
                continue
            clean = target.split("#", 1)[0]
            if clean and not (path.parent / clean).resolve().exists():
                raise ValueError(f"broken local link in {path.relative_to(root)}: {target}")
            checked += 1
    return checked


def check_json(root: Path) -> int:
    checked = 0
    for path in root.rglob("*.json"):
        if any(part in {".git", "__pycache__", "dist"} for part in path.relative_to(root).parts):
            continue
        json.loads(path.read_text(encoding="utf-8"))
        checked += 1
    for path in root.rglob("*.jsonl"):
        if any(part in {".git", "__pycache__", "dist"} for part in path.relative_to(root).parts):
            continue
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                try:
                    json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{path.relative_to(root)}:{line_number}: {exc}") from exc
        checked += 1
    return checked


def check_utf8(root: Path) -> int:
    checked = 0
    for path in payload_files(root):
        if path.name == "MANIFEST.json":
            continue
        if path.suffix.lower() in {".md", ".py", ".json", ".jsonl", ".yaml", ".yml"} or path.name in {
            ".gitignore",
            "LICENSE",
        }:
            path.read_text(encoding="utf-8")
            checked += 1
    return checked


def check_manifest(root: Path) -> int:
    path = root / "MANIFEST.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("name") != root.name:
        raise ValueError("MANIFEST.json name does not match the skill directory")
    if manifest.get("hash_algorithm") != "sha256":
        raise ValueError("MANIFEST.json must declare sha256")
    expected = {
        item.relative_to(root).as_posix()
        for item in payload_files(root, include_manifest=False)
    }
    declared = set(manifest.get("files", {}))
    if expected != declared:
        missing = sorted(expected - declared)
        extra = sorted(declared - expected)
        raise ValueError(f"manifest file set mismatch; missing={missing}, extra={extra}")
    for relative, wanted in manifest["files"].items():
        got = sha256_file(root / relative)
        if got != wanted:
            raise ValueError(f"manifest checksum mismatch: {relative}")
    return len(declared)


def run(command: list[str], cwd: Path) -> None:
    result = subprocess.run(command, cwd=cwd, text=True)
    if result.returncode:
        raise ValueError(f"command failed ({result.returncode}): {' '.join(command)}")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate Michelin source, tests, and manifest.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--official", action="store_true", help="Also run the official skills-ref validator through uvx")
    parser.add_argument("--skip-manifest", action="store_true", help="Use only while regenerating MANIFEST.json")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    root = args.root.resolve()
    try:
        name, description, skill_text = frontmatter(root)
        line_count = len(skill_text.splitlines())
        if line_count >= 500:
            raise ValueError(f"SKILL.md has {line_count} lines; keep it under 500")
        links = check_markdown_links(root)
        json_files = check_json(root)
        utf8_files = check_utf8(root)
        run([sys.executable, "-m", "py_compile", *[str(path) for path in sorted((root / "scripts").glob("*.py"))]], root)
        run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], root)
        manifest_files = 0 if args.skip_manifest else check_manifest(root)
        if args.official:
            source = "git+https://github.com/agentskills/agentskills@38a2ff82958afee88dadf4831509e6f7e9d8ef4e#subdirectory=skills-ref"
            run(["uvx", "--from", source, "skills-ref", "validate", f"./{root.name}"], root.parent)
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(
        f"PASS: {name}; description={len(description)} chars; SKILL.md={line_count} lines; "
        f"links={links}; JSON/JSONL={json_files}; UTF-8 files={utf8_files}; manifest files={manifest_files}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
