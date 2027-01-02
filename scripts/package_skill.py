#!/usr/bin/env python3
"""Build a deterministic Michelin release ZIP and SHA-256 checksum.

The archive always contains one top-level ``michelin/`` directory. Generated
artifacts, caches, version-control metadata, and the previous manifest are not
treated as source payload.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from datetime import date
from pathlib import Path
from typing import Iterable, Sequence


IGNORED_PARTS = {".git", "__pycache__", "dist"}
IGNORED_NAMES = {".DS_Store"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def is_payload(path: Path, root: Path, include_manifest: bool = True) -> bool:
    relative = path.relative_to(root)
    if not path.is_file() or any(part in IGNORED_PARTS for part in relative.parts):
        return False
    if path.name in IGNORED_NAMES or path.suffix in IGNORED_SUFFIXES:
        return False
    if not include_manifest and relative.as_posix() == "MANIFEST.json":
        return False
    return True


def payload_files(root: Path, include_manifest: bool = True) -> list[Path]:
    return sorted(
        (path for path in root.rglob("*") if is_payload(path, root, include_manifest)),
        key=lambda path: path.relative_to(root).as_posix(),
    )


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def skill_version(root: Path) -> str:
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"(?m)^  version:\s*[\"']?([^\"'\s]+)[\"']?\s*$", text)
    if not match:
        raise ValueError("SKILL.md metadata.version is missing")
    version = match.group(1)
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", version):
        raise ValueError(f"SKILL.md metadata.version is not semantic: {version}")
    return version


def build_manifest(root: Path, generated: str) -> dict:
    files = {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in payload_files(root, include_manifest=False)
    }
    return {
        "name": root.name,
        "version": skill_version(root),
        "generated": generated,
        "hash_algorithm": "sha256",
        "files": files,
    }


def write_manifest(root: Path, generated: str) -> dict:
    manifest = build_manifest(root, generated)
    (root / "MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def zip_mode(relative: Path) -> int:
    return 0o755 if relative.parts[0] == "scripts" and relative.suffix == ".py" else 0o644


def write_archive(root: Path, archive: Path) -> None:
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        archive,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
        strict_timestamps=True,
    ) as handle:
        for path in payload_files(root):
            relative = path.relative_to(root)
            info = zipfile.ZipInfo(f"{root.name}/{relative.as_posix()}", FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (zip_mode(relative) & 0xFFFF) << 16
            info.create_system = 3
            handle.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def verify_archive(archive: Path) -> dict:
    with zipfile.ZipFile(archive) as handle:
        names = handle.namelist()
        if not names:
            raise ValueError("archive is empty")
        roots = {name.split("/", 1)[0] for name in names}
        if roots != {"michelin"}:
            raise ValueError(f"archive must contain only michelin/: {sorted(roots)}")
        if names != sorted(names):
            raise ValueError("archive entries are not sorted")
        manifest_name = "michelin/MANIFEST.json"
        if manifest_name not in names:
            raise ValueError("archive is missing michelin/MANIFEST.json")
        manifest = json.loads(handle.read(manifest_name))
        expected = {f"michelin/{path}" for path in manifest["files"]}
        actual = set(names) - {manifest_name}
        if actual != expected:
            raise ValueError("archive payload does not match MANIFEST.json")
        for relative, wanted in manifest["files"].items():
            got = sha256_bytes(handle.read(f"michelin/{relative}"))
            if got != wanted:
                raise ValueError(f"archive checksum mismatch: {relative}")
    return manifest


def build_release(root: Path, output_dir: Path, generated: str) -> tuple[Path, Path, str]:
    if root.name != "michelin":
        raise ValueError(f"skill directory must be named michelin, got {root.name}")
    resolved_root = root.resolve()
    resolved_out = output_dir.resolve()
    try:
        rel_out = resolved_out.relative_to(resolved_root)
    except ValueError:
        rel_out = None
    if rel_out is not None and (not rel_out.parts or rel_out.parts[0] not in IGNORED_PARTS):
        raise ValueError(
            f"--output-dir ({output_dir}) is inside the skill root and would be packed into the archive; "
            "use <root>/dist or a directory outside the skill root"
        )
    write_manifest(root, generated)
    version = skill_version(root)
    archive = output_dir / f"michelin-{version}.zip"
    checksum = output_dir / f"michelin-{version}.zip.sha256"
    write_archive(root, archive)
    verify_archive(archive)
    digest = sha256_file(archive)
    checksum.write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    return archive, checksum, digest


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a deterministic Michelin skill release archive.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-dir", type=Path, help="Output directory outside the payload (default: <root>/dist)")
    parser.add_argument("--date", default=date.today().isoformat(), help="Manifest date in YYYY-MM-DD format (default: today)")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    import sys

    args = parse_args(argv)
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
            raise ValueError("--date must use YYYY-MM-DD")
        date.fromisoformat(args.date)
    except ValueError as exc:
        print(f"error: invalid --date ({exc})", file=sys.stderr)
        return 2
    root = args.root.resolve()
    output_dir = (args.output_dir or (root / "dist")).resolve()
    try:
        archive, checksum, digest = build_release(root, output_dir, args.date)
    except (OSError, ValueError, json.JSONDecodeError, zipfile.BadZipFile) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"archive: {archive}")
    print(f"checksum file: {checksum}")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
