#!/usr/bin/env python3
"""Prepare and score Michelin blinded A/B evaluations using JSONL files."""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
import secrets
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


def _reject_nonfinite(constant: str) -> Any:
    raise ValueError(f"non-standard JSON constant is not allowed: {constant}")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """Read newline-delimited JSON objects (also tolerates pretty-printed JSON objects or arrays)."""
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ValueError(f"file not found: {path}") from exc
    except UnicodeDecodeError as exc:
        raise ValueError(f"expected UTF-8 text in {path}: {exc}") from exc

    stripped = raw.strip()
    if not stripped:
        return []

    # Fast path: standard one-JSON-object-per-line JSONL (also accepts a single-line JSON array).
    lines = raw.splitlines()
    try:
        rows: list[dict[str, Any]] = []
        for line_number, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            row = json.loads(line, parse_constant=_reject_nonfinite)
            if isinstance(row, list):
                for item in row:
                    if not isinstance(item, dict):
                        raise ValueError(f"{path}:{line_number}: each JSONL row must be an object")
                    rows.append(item)
            elif isinstance(row, dict):
                rows.append(row)
            else:
                raise ValueError(f"{path}:{line_number}: each JSONL row must be an object")
        return rows
    except json.JSONDecodeError:
        pass

    # Fallback: accept multi-line pretty-printed JSON objects or a JSON array of objects.
    decoder = json.JSONDecoder(parse_constant=_reject_nonfinite)
    idx = 0
    length = len(raw)
    fallback_rows: list[dict[str, Any]] = []
    while idx < length:
        while idx < length and raw[idx].isspace():
            idx += 1
        if idx >= length:
            break
        try:
            obj, end = decoder.raw_decode(raw, idx)
        except json.JSONDecodeError as exc:
            line_no = raw.count("\n", 0, exc.pos) + 1
            raise ValueError(
                f"{path}:{line_no}: invalid JSON ({exc.msg}). "
                "Tip: write one valid JSON object per line (JSONL) or valid JSON objects."
            ) from exc
        if isinstance(obj, list):
            for item in obj:
                if not isinstance(item, dict):
                    raise ValueError(f"{path}: each record must be a JSON object")
                fallback_rows.append(item)
        elif isinstance(obj, dict):
            fallback_rows.append(obj)
        else:
            raise ValueError(f"{path}: each JSONL row must be an object")
        idx = end
    return fallback_rows


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")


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


def prepare(input_path: Path, tasks_path: Path, key_path: Path, seed: int | None = None) -> None:
    separate_paths(tasks_path, key_path, "tasks and key")
    separate_paths(tasks_path, input_path, "tasks and input")
    separate_paths(key_path, input_path, "key and input")
    rows = read_jsonl(input_path)
    if not rows:
        raise ValueError("benchmark input has no records")
    actual_seed = secrets.randbelow(2**31 - 1) + 1 if seed is None else seed
    rng = random.Random(actual_seed)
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
            "seed": actual_seed,
        })
    write_jsonl(tasks_path, tasks)
    write_jsonl(key_path, keys)
    print(f"prepared {len(tasks)} blinded pairs (seed={actual_seed})")
    print(f"tasks: {tasks_path}")
    print(f"secret key: {key_path}")


def as_score(row: dict[str, Any], field: str) -> float:
    value = row.get(field)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{row.get('pair_id', '<unknown>')}: {field} must be numeric")
    value = float(value)
    if not math.isfinite(value) or not 1 <= value <= 5:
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


def render_report_en(
    status: str,
    setup_only_fail: bool,
    key_path: Path,
    judgments_path: Path,
    n: int,
    pairs: set[str],
    judges: set[str],
    key_map: dict[str, dict[str, Any]],
    pilot: bool,
    min_judgments: int,
    required_pairs: int,
    required_judges: int,
    origin_accuracy: float,
    ci_low: float,
    ci_high: float,
    confidence: float,
    advantage: float,
    high_conf_correct: int,
    high_conf_limit: int,
    candidate_quality: list[float],
    human_quality: list[float],
    candidate_brief: list[float],
    human_brief: list[float],
    candidate_locale: list[float],
    human_locale: list[float],
    candidate_craft: list[float],
    human_craft: list[float],
    quality_gap: float,
    brief_gap: float,
    locale_gap: float,
    craft_gap: float,
    fidelity: float,
    hard_fail_pairs: set[str],
    hard_fail_judgments: int,
    setup_checks: dict[str, bool],
    candidate_checks: dict[str, bool],
    family_counts: Counter[str],
    passed: bool,
) -> list[str]:
    lines = [
        "# Michelin blind evaluation report",
        "",
        f"**Status: {status}**",
        "",
        "## Setup",
        "",
        f"- key file: `{key_path.name}`",
        f"- judgments file: `{judgments_path.name}`",
        f"- mode: {'pilot' if pilot else 'benchmark'}",
        f"- judgments: {n} (required >= {min_judgments})",
        f"- unique pairs: {len(pairs)} (required >= {required_pairs})",
        f"- unique judges: {len(judges)} (required >= {required_judges})",
        f"- key pairs covered: {len(pairs)} / {len(key_map)}",
        "",
        "## Origin discrimination",
        "",
        f"- origin accuracy: {fmt(origin_accuracy)}, where 0.500 represents chance level and values near or below 0.500 mean AI origin is harder to spot",
        f"- Wilson 95% interval: [{fmt(ci_low)}, {fmt(ci_high)}], which must contain 0.500 in benchmark mode",
        f"- mean confidence: {fmt(confidence)} / 5 on a scale from 1 for a guess to 5 for near-certainty",
        f"- confidence-weighted advantage: {fmt(advantage)} on a scale from -1 to +1, where values near 0 indicate no reliable AI detection",
        f"- high-confidence correct judgments with confidence at least 4: {high_conf_correct}, with a pilot cap of {high_conf_limit}",
        "",
        "## Quality and fidelity",
        "",
        f"- candidate quality: {fmt(mean(candidate_quality))} / 5 vs. human {fmt(mean(human_quality))} / 5, gap {fmt(quality_gap)}, gate at least -0.250",
        f"- brief fit: {fmt(mean(candidate_brief))} / 5 vs. human {fmt(mean(human_brief))} / 5, gap {fmt(brief_gap)}, gate at least -0.250",
        f"- locale naturalness: {fmt(mean(candidate_locale))} / 5 vs. human {fmt(mean(human_locale))} / 5, gap {fmt(locale_gap)}, gate at least -0.250",
        f"- craft and structure, informational only: {fmt(mean(candidate_craft))} / 5 vs. human {fmt(mean(human_craft))} / 5, gap {fmt(craft_gap)}",
        f"- candidate fidelity: {fmt(fidelity)} / 5, gate at least 4.000",
        f"- candidate hard-fail pairs: {len(hard_fail_pairs)}",
        f"- candidate hard-fail judgments: {hard_fail_judgments}",
        "",
        "## Gate checks",
        "",
        "### Sample & setup completeness",
        "",
    ]
    for label, result in setup_checks.items():
        lines.append(f"- {'PASS' if result else 'FAIL'}: {label}")
    lines.extend(["", "### Candidate quality, fidelity & origin", ""])
    for label, result in candidate_checks.items():
        lines.append(f"- {'PASS' if result else 'FAIL'}: {label}")
    lines.extend(["", "## Failure families", ""])
    if family_counts:
        for family, count in family_counts.most_common(10):
            lines.append(f"- {family}: {count}")
    else:
        lines.append("- none reported")
    lines.extend(["", "## Interpretation", ""])
    if passed and pilot:
        lines.append("The candidate passed the configured pilot gates. This is a small-sample internal check, not statistical evidence of universal indistinguishability.")
    elif passed:
        lines.append("Under this benchmark, validator set, and thresholds, no stable origin-discrimination advantage was observed, and candidate quality stayed within the configured non-inferiority margins.")
    elif setup_only_fail:
        lines.append("Evaluation is incomplete: all candidate quality, fidelity, and origin gates passed, but the minimum judgment, pair, or unique-judge counts were not reached yet. Collect the remaining blind judgments before deciding whether to revise the draft.")
    else:
        lines.append("The candidate did not pass every configured quality, fidelity, or origin gate. Revise only the highest-impact reported failure families, rerun fidelity checks, then use a new blinded order or holdout set.")
    lines.extend([
        "",
        "This report does not prove authorship. Repeated judgments by the same judge or on related pairs are not fully independent.",
    ])
    return lines


def render_report_zh(
    status: str,
    setup_only_fail: bool,
    key_path: Path,
    judgments_path: Path,
    n: int,
    pairs: set[str],
    judges: set[str],
    key_map: dict[str, dict[str, Any]],
    pilot: bool,
    min_judgments: int,
    required_pairs: int,
    required_judges: int,
    origin_accuracy: float,
    ci_low: float,
    ci_high: float,
    confidence: float,
    advantage: float,
    high_conf_correct: int,
    high_conf_limit: int,
    candidate_quality: list[float],
    human_quality: list[float],
    candidate_brief: list[float],
    human_brief: list[float],
    candidate_locale: list[float],
    human_locale: list[float],
    candidate_craft: list[float],
    human_craft: list[float],
    quality_gap: float,
    brief_gap: float,
    locale_gap: float,
    craft_gap: float,
    fidelity: float,
    hard_fail_pairs: set[str],
    hard_fail_judgments: int,
    setup_checks: dict[str, bool],
    candidate_checks: dict[str, bool],
    family_counts: Counter[str],
    passed: bool,
) -> list[str]:
    status_zh = {
        "PILOT PASS": "PILOT PASS（小規模前測通過）",
        "PASS": "PASS（正式門檻通過）",
        "INCOMPLETE": "INCOMPLETE（評審或樣本數尚未湊齊，非稿件不及格）",
        "FAIL": "FAIL（稿件未通過品質、保真或辨識門檻）",
    }.get(status, status)
    lines = [
        "# Michelin 匿名盲測報告",
        "",
        f"**結論狀態：{status_zh}**",
        "",
        "## 評測設定與來源",
        "",
        f"- 答案檔（key）：`{key_path.name}`",
        f"- 評分檔（judgments）：`{judgments_path.name}`",
        f"- 模式：{'pilot（小規模內部前測）' if pilot else 'benchmark（正式評測）'}",
        f"- 總評分筆數：{n}（門檻 >= {min_judgments}）",
        f"- 獨立題組數（pairs）：{len(pairs)}（門檻 >= {required_pairs}）",
        f"- 獨立評審數（judges）：{len(judges)}（門檻 >= {required_judges}）",
        f"- key 題組覆蓋率：{len(pairs)} / {len(key_map)}",
        "",
        "## 來源辨識（評審猜不猜得出哪份是 AI）",
        "",
        f"- 猜中 AI 比例：{fmt(origin_accuracy)}（目前共 {n} 筆；0.500 等於隨機亂猜，越接近或低於 0.500 越難分辨）",
        f"- 95% 信賴區間（Wilson）：[{fmt(ci_low)}, {fmt(ci_high)}]（樣本少時區間較寬；正式評測要求區間包含 0.500，代表無法排除隨機猜測）",
        f"- 平均信心：{fmt(confidence)} / 5（1 = 純猜測，5 = 非常確定）",
        f"- 信心加權辨識優勢：{fmt(advantage)}（範圍 -1 至 +1；接近 0 代表評審沒有穩定辨識優勢）",
        f"- 高信心猜中筆數（信心 >= 4）：{high_conf_correct}（pilot 上限 <= {high_conf_limit}）",
        "",
        "## 品質與事實保真（滿分 5 分）",
        "",
        f"- 整體品質：候選 {fmt(mean(candidate_quality))} / 5、對照 {fmt(mean(human_quality))} / 5（差值 {fmt(quality_gap)}，門檻 >= -0.250）",
        f"- 任務貼合度：候選 {fmt(mean(candidate_brief))} / 5、對照 {fmt(mean(human_brief))} / 5（差值 {fmt(brief_gap)}，門檻 >= -0.250）",
        f"- 在地自然度：候選 {fmt(mean(candidate_locale))} / 5、對照 {fmt(mean(human_locale))} / 5（差值 {fmt(locale_gap)}，門檻 >= -0.250）",
        f"- 結構與排版完成度（僅供參考，不設門檻）：候選 {fmt(mean(candidate_craft))} / 5、對照 {fmt(mean(human_craft))} / 5（差值 {fmt(craft_gap)}）",
        f"- 候選稿事實保真度：{fmt(fidelity)} / 5（門檻 >= 4.000）",
        f"- 嚴重失誤題組數（hard fail）：{len(hard_fail_pairs)}（共 {hard_fail_judgments} 筆評分）",
        "",
        "## 門檻檢查",
        "",
        "### 1. 評測流程完整性（樣本與評審數）",
        "",
    ]
    for label, result in setup_checks.items():
        lines.append(f"- {'通過' if result else '未達標'}：{label}")
    lines.extend(["", "### 2. 稿件表現（保真、品質與來源辨識）", ""])
    for label, result in candidate_checks.items():
        lines.append(f"- {'通過' if result else '未達標'}：{label}")
    lines.extend(["", "## 回報的問題分類", ""])
    if family_counts:
        for family, count in family_counts.most_common(10):
            lines.append(f"- {family}: {count}")
    else:
        lines.append("- 無回報問題分類")
    lines.extend(["", "## 判讀與下一步", ""])
    if passed and pilot:
        lines.append("候選稿已通過小規模前測（pilot）門檻。這代表內部初檢過關，但不構成統計意義上的全面不可區分證明。")
    elif passed:
        lines.append("在本次 benchmark、評審設定與門檻下，未觀察到穩定的來源辨識優勢，且候選稿品質與在地度皆在預設容許範圍內。")
    elif setup_only_fail:
        lines.append("流程尚未補齊：稿件本身的品質、保真與辨識門檻皆已通過，目前僅因評分筆數、題組數或獨立評審人數不足而未結案。請先補齊剩餘盲評，不需急著退回改稿。")
    else:
        lines.append("候選稿未通過品質、保真或來源辨識門檻。請只針對上方回報的高影響問題分類做局部修改，重跑保真檢查後，以新的亂序 seed 重新盲測。")
    lines.extend([
        "",
        "本報告不能證明作者身分。同一位評審對多組相關樣本的判斷並非完全獨立。",
    ])
    return lines


def score(
    key_path: Path,
    judgments_path: Path,
    output_path: Path,
    min_judgments: int | None,
    pilot: bool,
    min_pairs: int | None = None,
    require_complete: bool = True,
    lang: str = "en",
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
            known_ids = ", ".join(sorted(key_map)[:5]) + ("..." if len(key_map) > 5 else "")
            raise ValueError(f"judgment references unknown pair_id: {pair_id} (key contains: {known_ids})")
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
        # Validate both candidate and human slots against schema bounds.
        slot_value(row, "fidelity", human_slot)
        candidate_craft.append(slot_value(row, "craft", slot) if f"craft_{slot.lower()}" in row else slot_value(row, "quality", slot))
        human_craft.append(slot_value(row, "craft", human_slot) if f"craft_{human_slot.lower()}" in row else slot_value(row, "quality", human_slot))
        slot_bool(row, "hard_fail", human_slot)
        families_for_slot(row, human_slot)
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
    high_conf_limit = max(1, math.floor(n * 0.5)) if n else 0

    if lang == "zh-TW":
        setup_checks = {
            f"總評分筆數達標（{n} / {min_judgments}）": n >= min_judgments,
            f"獨立題組數達標（{len(pairs)} / {required_pairs}）": len(pairs) >= required_pairs,
            f"獨立評審人數達標（{len(judges)} / {required_judges}）": len(judges) >= required_judges,
        }
        candidate_checks = {
            "無嚴重失誤（hard fail = 0）": not hard_fail_pairs,
            "候選稿事實保真度 >= 4.0": fidelity >= 4.0 if n else False,
            "整體品質差 >= -0.25": quality_gap >= -0.25 if n else False,
            "任務貼合度差 >= -0.25": brief_gap >= -0.25 if n else False,
            "在地自然度差 >= -0.25": locale_gap >= -0.25 if n else False,
        }
        if pilot:
            candidate_checks[f"未出現高信心一致猜中（<= {high_conf_limit}）"] = high_conf_correct <= high_conf_limit if n else False
        else:
            candidate_checks["猜中 AI 比例 <= 0.60"] = origin_accuracy <= 0.60 if n else False
            candidate_checks["95% 信賴區間包含 0.50"] = ci_low <= 0.50 <= ci_high if n else False
            candidate_checks["信心加權辨識優勢絕對值 <= 0.15"] = abs(advantage) <= 0.15 if n else False
    else:
        setup_checks = {
            f"minimum judgments ({n} / {min_judgments})": n >= min_judgments,
            f"minimum unique pairs ({len(pairs)} / {required_pairs})": len(pairs) >= required_pairs,
            f"minimum unique judge IDs ({len(judges)} / {required_judges})": len(judges) >= required_judges,
        }
        candidate_checks = {
            "no hard fail": not hard_fail_pairs,
            "candidate fidelity >= 4.0": fidelity >= 4.0 if n else False,
            "quality gap >= -0.25": quality_gap >= -0.25 if n else False,
            "brief-fit gap >= -0.25": brief_gap >= -0.25 if n else False,
            "locale gap >= -0.25": locale_gap >= -0.25 if n else False,
        }
        if pilot:
            candidate_checks["no high-confidence consensus"] = high_conf_correct <= high_conf_limit if n else False
        else:
            candidate_checks["origin accuracy <= 0.60"] = origin_accuracy <= 0.60 if n else False
            candidate_checks["95% CI contains 0.50"] = ci_low <= 0.50 <= ci_high if n else False
            candidate_checks["absolute confidence-weighted advantage <= 0.15"] = abs(advantage) <= 0.15 if n else False

    setup_passed = all(setup_checks.values())
    candidate_passed = all(candidate_checks.values())
    passed = setup_passed and candidate_passed
    setup_only_fail = (not setup_passed) and candidate_passed

    if passed:
        status = "PILOT PASS" if pilot else "PASS"
    elif setup_only_fail:
        status = "INCOMPLETE"
    else:
        status = "FAIL"

    renderer = render_report_zh if lang == "zh-TW" else render_report_en
    lines = renderer(
        status,
        setup_only_fail,
        key_path,
        judgments_path,
        n,
        pairs,
        judges,
        key_map,
        pilot,
        min_judgments,
        required_pairs,
        required_judges,
        origin_accuracy,
        ci_low,
        ci_high,
        confidence,
        advantage,
        high_conf_correct,
        high_conf_limit,
        candidate_quality,
        human_quality,
        candidate_brief,
        human_brief,
        candidate_locale,
        human_locale,
        candidate_craft,
        human_craft,
        quality_gap,
        brief_gap,
        locale_gap,
        craft_gap,
        fidelity,
        hard_fail_pairs,
        hard_fail_judgments,
        setup_checks,
        candidate_checks,
        family_counts,
        passed,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{status}: report written to {output_path}")
    return 0 if passed else 1


CSV_COLUMNS = [
    "pair_id", "scene", "brief", "judge_id", "ai_guess", "confidence",
    "quality_a", "quality_b", "brief_fit_a", "brief_fit_b",
    "locale_a", "locale_b", "fidelity_a", "fidelity_b",
    "craft_a", "craft_b", "hard_fail_a", "hard_fail_b",
    "failure_families_a", "failure_families_b", "evidence", "notes",
]


def _parse_csv_score(raw: str | None, row_label: str, field: str) -> int | float:
    text = (raw or "").strip()
    if not text:
        raise ValueError(f"{row_label}: missing required score '{field}'")
    try:
        value = float(text)
    except ValueError as exc:
        raise ValueError(f"{row_label}: {field} must be numeric, got {text!r}") from exc
    if not math.isfinite(value) or not 1 <= value <= 5:
        raise ValueError(f"{row_label}: {field} must be in [1, 5], got {text!r}")
    return int(value) if value.is_integer() else value


def _parse_csv_bool(raw: str | None, row_label: str, field: str) -> bool:
    text = (raw or "").strip().lower()
    if text in {"", "false", "no", "n", "0", "否"}:
        return False
    if text in {"true", "yes", "y", "1", "是"}:
        return True
    raise ValueError(f"{row_label}: {field} must be true/false (or 是/否), got {raw!r}")


def export_csv(tasks_path: Path, output_path: Path, judges: Sequence[str] = ()) -> None:
    separate_paths(output_path, tasks_path, "output and tasks")
    tasks = read_jsonl(tasks_path)
    if not tasks:
        raise ValueError("tasks file has no records")
    judge_list = [j.strip() for j in judges if j.strip()] or [""]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    row_count = 0
    # UTF-8 with BOM opens cleanly in Excel and Google Sheets without garbled CJK characters.
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for task in tasks:
            pair_id = nonempty_string(task.get("pair_id"), "<task>", "pair_id")
            for judge_id in judge_list:
                row = {col: "" for col in CSV_COLUMNS}
                row["pair_id"] = pair_id
                row["scene"] = str(task.get("scene", ""))
                row["brief"] = str(task.get("brief", ""))
                row["judge_id"] = judge_id
                row["hard_fail_a"] = "false"
                row["hard_fail_b"] = "false"
                writer.writerow(row)
                row_count += 1
    print(f"exported {row_count} fillable rows to {output_path}")


def import_csv(input_path: Path, output_path: Path) -> None:
    separate_paths(output_path, input_path, "output and input")
    try:
        raw = input_path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        raise ValueError(f"file not found: {input_path}") from exc
    except UnicodeDecodeError as exc:
        raise ValueError(f"expected UTF-8 CSV in {input_path}: {exc}") from exc

    reader = csv.DictReader(raw.splitlines())
    if not reader.fieldnames:
        raise ValueError("CSV file has no header row")
    required_cols = [
        "pair_id", "judge_id", "ai_guess", "confidence",
        "quality_a", "quality_b", "brief_fit_a", "brief_fit_b",
        "locale_a", "locale_b", "fidelity_a", "fidelity_b",
    ]
    missing_cols = [col for col in required_cols if col not in reader.fieldnames]
    if missing_cols:
        raise ValueError(f"CSV missing required columns: {missing_cols}")

    records: list[dict[str, Any]] = []
    for row_num, row in enumerate(reader, start=2):
        if not any((v or "").strip() for v in row.values()):
            continue
        label = f"{input_path.name}:{row_num}"
        pair_id = nonempty_string(row.get("pair_id", ""), label, "pair_id")
        judge_id = nonempty_string(row.get("judge_id", ""), label, "judge_id")
        ai_guess = (row.get("ai_guess") or "").strip().upper()
        if ai_guess not in {"A", "B"}:
            raise ValueError(f"{label}: ai_guess must be A or B, got {row.get('ai_guess')!r}")
        quality_a = _parse_csv_score(row.get("quality_a"), label, "quality_a")
        quality_b = _parse_csv_score(row.get("quality_b"), label, "quality_b")
        craft_a_raw = (row.get("craft_a") or "").strip()
        craft_b_raw = (row.get("craft_b") or "").strip()
        craft_a = _parse_csv_score(craft_a_raw, label, "craft_a") if craft_a_raw else quality_a
        craft_b = _parse_csv_score(craft_b_raw, label, "craft_b") if craft_b_raw else quality_b

        fam_a = [s.strip() for s in re.split(r"[;,\s]+", row.get("failure_families_a") or "") if s.strip()]
        fam_b = [s.strip() for s in re.split(r"[;,\s]+", row.get("failure_families_b") or "") if s.strip()]
        if len(fam_a) > 3:
            raise ValueError(f"{label}: failure_families_a may contain at most 3 items")
        if len(fam_b) > 3:
            raise ValueError(f"{label}: failure_families_b may contain at most 3 items")

        ev_raw = (row.get("evidence") or "").strip()
        evidence = [s.strip() for s in re.split(r"[;|]+", ev_raw) if s.strip()] if ev_raw else []
        if len(evidence) > 3:
            raise ValueError(f"{label}: evidence may contain at most 3 items (separate with ';' or '|')")

        record: dict[str, Any] = {
            "pair_id": pair_id,
            "judge_id": judge_id,
            "ai_guess": ai_guess,
            "confidence": _parse_csv_score(row.get("confidence"), label, "confidence"),
            "quality_a": quality_a,
            "quality_b": quality_b,
            "brief_fit_a": _parse_csv_score(row.get("brief_fit_a"), label, "brief_fit_a"),
            "brief_fit_b": _parse_csv_score(row.get("brief_fit_b"), label, "brief_fit_b"),
            "locale_a": _parse_csv_score(row.get("locale_a"), label, "locale_a"),
            "locale_b": _parse_csv_score(row.get("locale_b"), label, "locale_b"),
            "fidelity_a": _parse_csv_score(row.get("fidelity_a"), label, "fidelity_a"),
            "fidelity_b": _parse_csv_score(row.get("fidelity_b"), label, "fidelity_b"),
            "craft_a": craft_a,
            "craft_b": craft_b,
            "hard_fail_a": _parse_csv_bool(row.get("hard_fail_a"), label, "hard_fail_a"),
            "hard_fail_b": _parse_csv_bool(row.get("hard_fail_b"), label, "hard_fail_b"),
            "failure_families_a": fam_a,
            "failure_families_b": fam_b,
        }
        if evidence:
            record["evidence"] = evidence
        notes = (row.get("notes") or "").strip()
        if notes:
            record["notes"] = notes
        records.append(record)

    if not records:
        raise ValueError("CSV file has no filled judgment rows")
    write_jsonl(output_path, records)
    print(f"imported {len(records)} judgments to {output_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare and score blinded Michelin A/B evaluations.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Exit codes:\n"
            "  0  Command succeeded (or score passed all gates).\n"
            "  1  score finished with FAIL or INCOMPLETE (sample/judge shortfall).\n"
            "  2  Input, schema, or path error.\n"
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_prepare = sub.add_parser(
        "prepare",
        help="Randomize candidate and human-reference positions into anonymized tasks and a secret key",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p_prepare.add_argument("--input", type=Path, required=True, help="Benchmark JSONL file (see evals/benchmark.schema.json)")
    p_prepare.add_argument("--tasks", type=Path, required=True, help="Output path for anonymized A/B tasks JSONL to give validators")
    p_prepare.add_argument("--key", type=Path, required=True, help="Output path for the secret answer key JSONL (keep out of validator context)")
    p_prepare.add_argument("--seed", type=int, default=None, help="Integer random seed for reproducible A/B shuffling (optional; auto-generated if omitted)")

    p_export = sub.add_parser(
        "export-csv",
        help="Export a spreadsheet-ready UTF-8 CSV judging sheet from tasks.jsonl for Excel or Google Sheets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p_export.add_argument("--tasks", type=Path, required=True, help="Anonymized tasks JSONL generated by `prepare`")
    p_export.add_argument("--output", type=Path, required=True, help="Output CSV path for human reviewers to fill in")
    p_export.add_argument("--judges", default="", help="Optional comma-separated judge IDs to pre-fill rows (e.g. judge-1,judge-2,judge-3)")

    p_import = sub.add_parser(
        "import-csv",
        help="Convert a filled judging CSV (from Excel or Google Sheets) into validated judgments.jsonl",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p_import.add_argument("--input", type=Path, required=True, help="Filled CSV judging sheet")
    p_import.add_argument("--output", type=Path, required=True, help="Output path for validated judgments JSONL")

    p_score = sub.add_parser(
        "score",
        help="Merge blind judgments with the secret key and generate a Markdown report",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p_score.add_argument("--key", type=Path, required=True, help="Secret key JSONL generated by `prepare`")
    p_score.add_argument("--judgments", type=Path, required=True, help="Validator judgments JSONL (see evals/judgment.schema.json)")
    p_score.add_argument("--output", type=Path, required=True, help="Output path for the Markdown evaluation report (must differ from key/judgments)")
    p_score.add_argument("--min-judgments", type=int, help="Minimum total judgments required (default: 3 in --pilot mode, 20 in benchmark mode)")
    p_score.add_argument("--min-pairs", type=int, help="Minimum unique pairs required (default: 1 in --pilot mode, 20 in benchmark mode)")
    p_score.add_argument("--pilot", action="store_true", help="Use pilot gates (requires >= 3 unique judge IDs, >= 1 pair, no high-confidence consensus)")
    p_score.add_argument("--allow-partial", action="store_true", help="Allow judgments to cover only a predefined subset of key pairs")
    p_score.add_argument("--lang", choices=["en", "zh-TW"], default="en", help="Report language (default: en; use zh-TW for Traditional Chinese)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "prepare":
            prepare(args.input, args.tasks, args.key, args.seed)
            return 0
        if args.command == "export-csv":
            judges = [j.strip() for j in args.judges.split(",") if j.strip()] if args.judges else []
            export_csv(args.tasks, args.output, judges)
            return 0
        if args.command == "import-csv":
            import_csv(args.input, args.output)
            return 0
        return score(
            args.key,
            args.judgments,
            args.output,
            args.min_judgments,
            args.pilot,
            args.min_pairs,
            require_complete=not args.allow_partial,
            lang=args.lang,
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
