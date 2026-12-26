#!/usr/bin/env python3
"""Prepare and score Michelin blinded A/B evaluations using JSONL files."""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Sequence


REQUIRED_SCORE_FIELDS = [
    "pair_id", "judge_id", "ai_guess", "confidence",
    "quality_a", "quality_b", "brief_fit_a", "brief_fit_b",
    "locale_a", "locale_b", "fidelity_a", "fidelity_b",
    "hard_fail_a", "hard_fail_b",
]
VALID_MODALITIES = {"text", "image", "html", "slide", "mixed"}
VALID_LOCALES = {"zh-TW", "en"}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError as exc:
        raise ValueError(f"file not found: {path}") from exc
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_number}: each JSONL row must be an object")
        rows.append(row)
    return rows


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def nonempty_string(value: Any, row_id: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{row_id}: {field} must be a non-empty string")
    return value.strip()


def validate_item(item: Any, row_id: str, label: str) -> None:
    if not isinstance(item, dict):
        raise ValueError(f"{row_id}: {label} must be an object")
    if item.get("type") not in VALID_MODALITIES:
        raise ValueError(f"{row_id}: {label}.type is invalid")
    present = [field for field in ("value", "path") if field in item]
    if len(present) != 1:
        raise ValueError(f"{row_id}: {label} needs exactly one of value or path")
    nonempty_string(item[present[0]], row_id, f"{label}.{present[0]}")


def separate_paths(left: Path, right: Path, names: str) -> None:
    if left.resolve() == right.resolve() or (left.exists() and right.exists() and left.samefile(right)):
        raise ValueError(f"{names} must be different paths")


def prepare(input_path: Path, tasks_path: Path, key_path: Path, seed: int) -> None:
    separate_paths(tasks_path, key_path, "tasks and key")
    separate_paths(tasks_path, input_path, "tasks and input")
    separate_paths(key_path, input_path, "key and input")
    rows = read_jsonl(input_path)
    if not rows:
        raise ValueError("benchmark input has no records")
    rng = random.Random(seed)
    seen: set[str] = set()
    tasks: list[dict[str, Any]] = []
    keys: list[dict[str, Any]] = []
    for row in rows:
        missing = [field for field in ("id", "modality", "locale", "scene", "brief", "candidate", "human_reference") if field not in row]
        if missing:
            raise ValueError(f"record missing fields {missing}: {row.get('id', '<unknown>')}")
        pair_id = nonempty_string(row["id"], "<record>", "id")
        if pair_id in seen:
            raise ValueError(f"duplicate id: {pair_id}")
        seen.add(pair_id)
        if row["modality"] not in VALID_MODALITIES:
            raise ValueError(f"{pair_id}: modality is invalid")
        if row["locale"] not in VALID_LOCALES:
            raise ValueError(f"{pair_id}: locale is invalid")
        nonempty_string(row["scene"], pair_id, "scene")
        nonempty_string(row["brief"], pair_id, "brief")
        if "metadata" in row and not isinstance(row["metadata"], dict):
            raise ValueError(f"{pair_id}: metadata must be an object")
        validate_item(row["candidate"], pair_id, "candidate")
        validate_item(row["human_reference"], pair_id, "human_reference")
        if row["candidate"]["type"] != row["human_reference"]["type"]:
            raise ValueError(f"{pair_id}: candidate and human_reference types must match")
        if row["candidate"] == row["human_reference"]:
            raise ValueError(f"{pair_id}: candidate and human_reference must differ")
        candidate_slot = rng.choice(["A", "B"])
        if candidate_slot == "A":
            item_a, item_b = row["candidate"], row["human_reference"]
        else:
            item_a, item_b = row["human_reference"], row["candidate"]
        tasks.append({
            "pair_id": pair_id,
            "modality": row["modality"],
            "locale": row["locale"],
            "scene": row["scene"],
            "brief": row["brief"],
            "item_a": item_a,
            "item_b": item_b,
        })
        keys.append({
            "pair_id": pair_id,
            "candidate_slot": candidate_slot,
            "human_slot": "B" if candidate_slot == "A" else "A",
            "modality": row["modality"],
            "locale": row["locale"],
            "scene": row["scene"],
            "metadata": row.get("metadata", {}),
            "seed": seed,
        })
    write_jsonl(tasks_path, tasks)
    write_jsonl(key_path, keys)
    print(f"prepared {len(tasks)} blinded pairs")
    print(f"tasks: {tasks_path}")
    print(f"secret key: {key_path}")


def as_score(row: dict[str, Any], field: str) -> float:
    value = row.get(field)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: {field} must be numeric")
    value = float(value)
    if not 1 <= value <= 5:
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: {field} must be in [1, 5]")
    return value


def as_bool(row: dict[str, Any], field: str) -> bool:
    value = row.get(field)
    if not isinstance(value, bool):
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: {field} must be true or false")
    return value


def wilson_interval(successes: float, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (math.nan, math.nan)
    p = successes / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    margin = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denominator
    return max(0.0, center - margin), min(1.0, center + margin)


def mean(values: Sequence[float]) -> float:
    return statistics.fmean(values) if values else math.nan


def fmt(value: float, digits: int = 3) -> str:
    return "n/a" if math.isnan(value) else f"{value:.{digits}f}"


def slot_value(row: dict[str, Any], base: str, slot: str) -> float:
    return as_score(row, f"{base}_{slot.lower()}")


def slot_bool(row: dict[str, Any], base: str, slot: str) -> bool:
    return as_bool(row, f"{base}_{slot.lower()}")


def families_for_slot(row: dict[str, Any], slot: str) -> list[str]:
    value = row.get(f"failure_families_{slot.lower()}", [])
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: failure_families_{slot.lower()} must be a string list")
    if len(value) > 3:
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: failure_families_{slot.lower()} may contain at most 3 items")
    if any(not item.strip() for item in value):
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: failure family names must not be empty")
    return [item.strip() for item in value]


def validate_optional_evidence(row: dict[str, Any]) -> None:
    if "evidence" not in row:
        return
    value = row["evidence"]
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: evidence must be a list of non-empty strings")
    if len(value) > 3:
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: evidence may contain at most 3 items")


def score(
    key_path: Path,
    judgments_path: Path,
    output_path: Path,
    min_judgments: int | None,
    pilot: bool,
    min_pairs: int | None = None,
    require_complete: bool = True,
) -> int:
    separate_paths(output_path, key_path, "output and key")
    separate_paths(output_path, judgments_path, "output and judgments")
    keys = read_jsonl(key_path)
    judgments = read_jsonl(judgments_path)
    if not keys:
        raise ValueError("key has no records")
    if not judgments:
        raise ValueError("judgments file has no records")
    key_map: dict[str, dict[str, Any]] = {}
    for row in keys:
        pair_id = nonempty_string(row.get("pair_id"), "<key>", "pair_id")
        if pair_id in key_map:
            raise ValueError("duplicate pair_id in key")
        slot = str(row.get("candidate_slot", "")).upper()
        if slot not in {"A", "B"}:
            raise ValueError(f"invalid candidate_slot for {pair_id}")
        key_map[pair_id] = row
    if len(key_map) != len(keys):
        raise ValueError("duplicate pair_id in key")

    correct: list[float] = []
    signed_advantage: list[float] = []
    confidences: list[float] = []
    candidate_quality: list[float] = []
    human_quality: list[float] = []
    candidate_brief: list[float] = []
    human_brief: list[float] = []
    candidate_locale: list[float] = []
    human_locale: list[float] = []
    candidate_fidelity: list[float] = []
    candidate_craft: list[float] = []
    human_craft: list[float] = []
    hard_fail_judgments = 0
    hard_fail_pairs: set[str] = set()
    family_counts: Counter[str] = Counter()
    judges: set[str] = set()
    pairs: set[str] = set()
    high_conf_correct = 0
    seen_judgments: set[tuple[str, str]] = set()

    if min_judgments is None:
        min_judgments = 3 if pilot else 20
    if min_judgments < 1:
        raise ValueError("min_judgments must be >= 1")
    if min_pairs is not None and min_pairs < 1:
        raise ValueError("min_pairs must be >= 1")

    for row in judgments:
        missing = [field for field in REQUIRED_SCORE_FIELDS if field not in row]
        if missing:
            raise ValueError(f"judgment missing fields {missing}: {row.get('pair_id', '<unknown>')}")
        pair_id = str(row["pair_id"])
        judge_id = nonempty_string(row["judge_id"], pair_id, "judge_id")
        judgment_key = (pair_id, judge_id)
        if judgment_key in seen_judgments:
            raise ValueError(f"duplicate judgment for pair {pair_id} and judge {judge_id}")
        seen_judgments.add(judgment_key)
        if pair_id not in key_map:
            raise ValueError(f"judgment references unknown pair_id: {pair_id}")
        slot = str(key_map[pair_id].get("candidate_slot", "")).upper()
        if slot not in {"A", "B"}:
            raise ValueError(f"invalid candidate_slot for {pair_id}")
        human_slot = "B" if slot == "A" else "A"
        guess = str(row["ai_guess"]).upper()
        if guess not in {"A", "B"}:
            raise ValueError(f"{pair_id}: ai_guess must be A or B")
        validate_optional_evidence(row)
        confidence = as_score(row, "confidence")
        is_correct = 1.0 if guess == slot else 0.0
        weight = (confidence - 1.0) / 4.0
        signed = weight if is_correct else -weight

        correct.append(is_correct)
        signed_advantage.append(signed)
        confidences.append(confidence)
        if is_correct and confidence >= 4:
            high_conf_correct += 1
        candidate_quality.append(slot_value(row, "quality", slot))
        human_quality.append(slot_value(row, "quality", human_slot))
        candidate_brief.append(slot_value(row, "brief_fit", slot))
        human_brief.append(slot_value(row, "brief_fit", human_slot))
        candidate_locale.append(slot_value(row, "locale", slot))
        human_locale.append(slot_value(row, "locale", human_slot))
        candidate_fidelity.append(slot_value(row, "fidelity", slot))
        candidate_craft.append(slot_value(row, "craft", slot) if f"craft_{slot.lower()}" in row else slot_value(row, "quality", slot))
        human_craft.append(slot_value(row, "craft", human_slot) if f"craft_{human_slot.lower()}" in row else slot_value(row, "quality", human_slot))
        if slot_bool(row, "hard_fail", slot):
            hard_fail_judgments += 1
            hard_fail_pairs.add(pair_id)
        family_counts.update(families_for_slot(row, slot))
        judges.add(judge_id)
        pairs.add(pair_id)

    missing_pairs = set(key_map) - pairs
    if require_complete and missing_pairs:
        preview = ", ".join(sorted(missing_pairs)[:5])
        suffix = "..." if len(missing_pairs) > 5 else ""
        raise ValueError(f"missing judgments for {len(missing_pairs)} key pairs: {preview}{suffix}")

    n = len(correct)
    successes = sum(correct)
    origin_accuracy = successes / n if n else math.nan
    ci_low, ci_high = wilson_interval(successes, n)
    advantage = mean(signed_advantage)
    quality_gap = mean(candidate_quality) - mean(human_quality) if n else math.nan
    brief_gap = mean(candidate_brief) - mean(human_brief) if n else math.nan
    locale_gap = mean(candidate_locale) - mean(human_locale) if n else math.nan
    craft_gap = mean(candidate_craft) - mean(human_craft) if n else math.nan
    fidelity = mean(candidate_fidelity)
    confidence = mean(confidences)

    required_pairs = min_pairs if min_pairs is not None else (1 if pilot else 20)
    required_judges = 3 if pilot else 2
    checks = {
        "minimum judgments": n >= min_judgments,
        "minimum unique pairs": len(pairs) >= required_pairs,
        "minimum unique judge IDs": len(judges) >= required_judges,
        "no hard fail": not hard_fail_pairs,
        "candidate fidelity >= 4.0": fidelity >= 4.0 if n else False,
        "quality gap >= -0.25": quality_gap >= -0.25 if n else False,
        "brief-fit gap >= -0.25": brief_gap >= -0.25 if n else False,
        "locale gap >= -0.25": locale_gap >= -0.25 if n else False,
    }
    if pilot:
        checks["no high-confidence consensus"] = high_conf_correct <= max(1, math.floor(n * 0.5)) if n else False
    else:
        checks["origin accuracy <= 0.60"] = origin_accuracy <= 0.60 if n else False
        checks["95% CI contains 0.50"] = ci_low <= 0.50 <= ci_high if n else False
        checks["absolute confidence-weighted advantage <= 0.15"] = abs(advantage) <= 0.15 if n else False

    passed = all(checks.values())
    status = "PILOT PASS" if passed and pilot else "PASS" if passed else "FAIL"

    lines = [
        "# Michelin blind evaluation report",
        "",
        f"**Status: {status}**",
        "",
        "## Setup",
        "",
        f"- judgments: {n}",
        f"- unique pairs: {len(pairs)}",
        f"- unique judges: {len(judges)}",
        f"- key pairs covered: {len(pairs)} / {len(key_map)}",
        f"- mode: {'pilot' if pilot else 'benchmark'}",
        f"- required unique pairs: {required_pairs}",
        f"- required unique judge IDs: {required_judges}",
        "",
        "## Origin discrimination",
        "",
        f"- origin accuracy: {fmt(origin_accuracy)}",
        f"- Wilson 95% interval: [{fmt(ci_low)}, {fmt(ci_high)}]",
        f"- mean confidence: {fmt(confidence)} / 5",
        f"- confidence-weighted advantage: {fmt(advantage)}",
        f"- high-confidence correct judgments: {high_conf_correct}",
        "",
        "## Quality and fidelity",
        "",
        f"- candidate quality: {fmt(mean(candidate_quality))}",
        f"- human-reference quality: {fmt(mean(human_quality))}",
        f"- quality gap: {fmt(quality_gap)}",
        f"- brief-fit gap: {fmt(brief_gap)}",
        f"- locale gap: {fmt(locale_gap)}",
        f"- craft gap: {fmt(craft_gap)}",
        f"- candidate fidelity: {fmt(fidelity)}",
        f"- candidate hard-fail pairs: {len(hard_fail_pairs)}",
        f"- candidate hard-fail judgments: {hard_fail_judgments}",
        "",
        "## Gate checks",
        "",
    ]
    for label, result in checks.items():
        lines.append(f"- {'PASS' if result else 'FAIL'}: {label}")
    lines.extend(["", "## Failure families", ""])
    if family_counts:
        for family, count in family_counts.most_common(10):
            lines.append(f"- {family}: {count}")
    else:
        lines.append("- none reported")
    lines.extend([
        "",
        "## Interpretation",
        "",
    ])
    if passed and pilot:
        lines.append("The candidate passed the configured pilot gates. This is a small-sample internal check, not statistical evidence of universal indistinguishability.")
    elif passed:
        lines.append("Under this benchmark, validator set, and thresholds, no stable origin-discrimination advantage was observed, and candidate quality stayed within the configured non-inferiority margins.")
    else:
        lines.append("The candidate did not pass every configured gate. Revise only the highest-impact reported failure families, rerun fidelity checks, then use a new blinded order or holdout set.")
    lines.extend([
        "",
        "This report does not prove authorship. Repeated judgments by the same judge or on related pairs are not fully independent.",
    ])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{status}: report written to {output_path}")
    return 0 if passed else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare and score blinded Michelin A/B evaluations.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_prepare = sub.add_parser("prepare", help="Randomize candidate and human-reference positions")
    p_prepare.add_argument("--input", type=Path, required=True)
    p_prepare.add_argument("--tasks", type=Path, required=True)
    p_prepare.add_argument("--key", type=Path, required=True)
    p_prepare.add_argument("--seed", type=int, required=True)

    p_score = sub.add_parser("score", help="Merge judgments with the secret key and create a report")
    p_score.add_argument("--key", type=Path, required=True)
    p_score.add_argument("--judgments", type=Path, required=True)
    p_score.add_argument("--output", type=Path, required=True)
    p_score.add_argument("--min-judgments", type=int, help="Default: 3 in pilot mode, otherwise 20")
    p_score.add_argument("--min-pairs", type=int, help="Default: 1 in pilot mode, otherwise 20")
    p_score.add_argument("--pilot", action="store_true")
    p_score.add_argument("--allow-partial", action="store_true", help="Allow judgments to cover only a subset of key pairs")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "prepare":
            prepare(args.input, args.tasks, args.key, args.seed)
            return 0
        return score(
            args.key,
            args.judgments,
            args.output,
            args.min_judgments,
            args.pilot,
            args.min_pairs,
            require_complete=not args.allow_partial,
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
