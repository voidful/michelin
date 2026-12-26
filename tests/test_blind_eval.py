import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "blind_eval.py"
spec = importlib.util.spec_from_file_location("blind_eval", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


class BlindEvalTests(unittest.TestCase):
    def test_prepare_rejects_ambiguous_or_empty_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            empty = tmp / "empty.jsonl"
            empty.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no records"):
                module.prepare(empty, tmp / "tasks.jsonl", tmp / "key.jsonl", 1)

            row = {
                "id": "p1",
                "modality": "text",
                "locale": "zh-TW",
                "scene": "website-copy",
                "brief": "same brief",
                "candidate": {"type": "text", "value": "candidate", "path": "candidate.txt"},
                "human_reference": {"type": "text", "value": "human"},
            }
            source = tmp / "benchmark.jsonl"
            source.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly one"):
                module.prepare(source, tmp / "tasks.jsonl", tmp / "key.jsonl", 1)

    def test_score_requires_complete_key_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            key = tmp / "key.jsonl"
            judgments = tmp / "judgments.jsonl"
            report = tmp / "report.md"
            key.write_text(
                "\n".join([
                    json.dumps({"pair_id": "p1", "candidate_slot": "A"}),
                    json.dumps({"pair_id": "p2", "candidate_slot": "B"}),
                ]) + "\n",
                encoding="utf-8",
            )
            row = {
                "pair_id": "p1", "judge_id": "j1", "ai_guess": "B",
                "confidence": 1, "quality_a": 4, "quality_b": 4,
                "brief_fit_a": 4, "brief_fit_b": 4, "locale_a": 4, "locale_b": 4,
                "fidelity_a": 5, "fidelity_b": 5, "craft_a": 4, "craft_b": 4,
                "hard_fail_a": False, "hard_fail_b": False,
                "failure_families_a": [], "failure_families_b": [],
            }
            judgments.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing judgments"):
                module.score(key, judgments, report, min_judgments=1, pilot=True)

    def test_score_limits_failure_families_and_evidence(self):
        row = {
            "pair_id": "p1",
            "failure_families_a": ["C01", "C02", "C03", "C04"],
        }
        with self.assertRaisesRegex(ValueError, "at most 3"):
            module.families_for_slot(row, "A")
        row["evidence"] = ["1", "2", "3", "4"]
        with self.assertRaisesRegex(ValueError, "at most 3"):
            module.validate_optional_evidence(row)

    def test_prepare_and_pilot_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            benchmark = tmp / "benchmark.jsonl"
            tasks = tmp / "tasks.jsonl"
            key = tmp / "key.jsonl"
            judgments = tmp / "judgments.jsonl"
            report = tmp / "report.md"
            row = {
                "id": "p1",
                "modality": "text",
                "locale": "zh-TW",
                "scene": "website-copy",
                "brief": "same brief",
                "candidate": {"type": "text", "value": "candidate"},
                "human_reference": {"type": "text", "value": "human"},
            }
            benchmark.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
            module.prepare(benchmark, tasks, key, 7)
            key_row = module.read_jsonl(key)[0]
            candidate = key_row["candidate_slot"]
            wrong_guess = "B" if candidate == "A" else "A"
            rows = []
            for judge in range(3):
                rows.append({
                    "pair_id": "p1", "judge_id": f"j{judge}", "ai_guess": wrong_guess,
                    "confidence": 1, "quality_a": 4, "quality_b": 4,
                    "brief_fit_a": 4, "brief_fit_b": 4, "locale_a": 4, "locale_b": 4,
                    "fidelity_a": 5, "fidelity_b": 5, "craft_a": 4, "craft_b": 4,
                    "hard_fail_a": False, "hard_fail_b": False,
                    "failure_families_a": [], "failure_families_b": [],
                })
            judgments.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            result = module.score(key, judgments, report, min_judgments=3, pilot=True)
            self.assertEqual(result, 0)
            self.assertIn("PILOT PASS", report.read_text(encoding="utf-8"))

    def test_benchmark_requires_pairs_and_independent_judges(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            key = tmp / "key.jsonl"
            judgments = tmp / "judgments.jsonl"
            report = tmp / "report.md"
            keys = []
            rows = []
            for pair_index in range(20):
                pair_id = f"p{pair_index}"
                candidate_slot = "A" if pair_index % 2 == 0 else "B"
                keys.append({"pair_id": pair_id, "candidate_slot": candidate_slot})
                for judge_index in range(2):
                    guess = "A" if (pair_index + judge_index) % 2 == 0 else "B"
                    rows.append({
                        "pair_id": pair_id, "judge_id": f"j{judge_index}", "ai_guess": guess,
                        "confidence": 1, "quality_a": 4, "quality_b": 4,
                        "brief_fit_a": 4, "brief_fit_b": 4, "locale_a": 4, "locale_b": 4,
                        "fidelity_a": 5, "fidelity_b": 5, "craft_a": 4, "craft_b": 4,
                        "hard_fail_a": False, "hard_fail_b": False,
                        "failure_families_a": [], "failure_families_b": [],
                    })
            key.write_text("\n".join(json.dumps(r) for r in keys) + "\n", encoding="utf-8")
            judgments.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            result = module.score(key, judgments, report, min_judgments=40, pilot=False, min_pairs=20)
            self.assertEqual(result, 0)
            self.assertIn("**Status: PASS**", report.read_text(encoding="utf-8"))

    def test_wilson_contains_half_for_balanced(self):
        low, high = module.wilson_interval(10, 20)
        self.assertLessEqual(low, 0.5)
        self.assertGreaterEqual(high, 0.5)

    def test_protect_inputs_before_writing_either_file(self):
        with tempfile.TemporaryDirectory() as folder:
            parent = Path(folder)
            source = parent / "benchmark.jsonl"
            source.write_text("[]", encoding="utf-8")
            unused = parent / "unused.jsonl"
            alias = parent / "alias"
            alias.hardlink_to(source)
            for tasks, key in [(source, unused), (unused, source), (alias, unused), (unused, alias),
                               (source, alias)]:
                with self.assertRaisesRegex(ValueError, "different paths"):
                    module.prepare(source, tasks, key, 7)
                self.assertFalse(unused.exists())
            for key, judgments in [(source, unused), (unused, source)]:
                with self.assertRaisesRegex(ValueError, "different paths"):
                    module.score(key, judgments, alias, None, True)
            self.assertEqual(source.read_text(encoding="utf-8"), "[]")


if __name__ == "__main__":
    unittest.main()
