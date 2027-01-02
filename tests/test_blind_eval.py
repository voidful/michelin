import contextlib
import importlib.util
import io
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

    def test_prepare_supports_pretty_json_and_optional_seed(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            row = {
                "id": "p1",
                "modality": "text",
                "locale": "zh-TW",
                "scene": "website-copy",
                "brief": "same brief",
                "candidate": {"type": "text", "value": "candidate"},
                "human_reference": {"type": "text", "value": "human"},
            }
            source = tmp / "pretty.jsonl"
            source.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                module.prepare(source, tmp / "tasks.jsonl", tmp / "key.jsonl", None)
            keys = module.read_jsonl(tmp / "key.jsonl")
            self.assertEqual(len(keys), 1)
            self.assertIsInstance(keys[0]["seed"], int)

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

    def test_score_distinguishes_incomplete_from_candidate_fail_and_supports_zh(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            key = tmp / "key.jsonl"
            judgments = tmp / "judgments.jsonl"
            report_en = tmp / "report-en.md"
            report_zh = tmp / "report-zh.md"
            key.write_text(json.dumps({"pair_id": "p1", "candidate_slot": "A"}) + "\n", encoding="utf-8")
            row = {
                "pair_id": "p1", "judge_id": "j1", "ai_guess": "B",
                "confidence": 1, "quality_a": 4, "quality_b": 4,
                "brief_fit_a": 4, "brief_fit_b": 4, "locale_a": 4, "locale_b": 4,
                "fidelity_a": 5, "fidelity_b": 5, "craft_a": 4, "craft_b": 4,
                "hard_fail_a": False, "hard_fail_b": False,
                "failure_families_a": [], "failure_families_b": [],
            }
            judgments.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                rc_en = module.score(key, judgments, report_en, min_judgments=3, pilot=True, lang="en")
                rc_zh = module.score(key, judgments, report_zh, min_judgments=3, pilot=True, lang="zh-TW")
            self.assertEqual(rc_en, 1)
            self.assertEqual(rc_zh, 1)
            self.assertIn("**Status: INCOMPLETE**", report_en.read_text(encoding="utf-8"))
            self.assertIn("Evaluation is incomplete", report_en.read_text(encoding="utf-8"))
            self.assertIn("INCOMPLETE（評審或樣本數尚未湊齊", report_zh.read_text(encoding="utf-8"))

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
            with contextlib.redirect_stdout(io.StringIO()):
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
            with contextlib.redirect_stdout(io.StringIO()):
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
            with contextlib.redirect_stdout(io.StringIO()):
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

    def test_rejects_nan_and_validates_human_slot_and_single_line_array(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            nan_bench = p / "nan.jsonl"
            nan_bench.write_text(
                '{"id":"p1","modality":"text","locale":"en","scene":"s","brief":"b",'
                '"candidate":{"type":"text","value":"a"},"human_reference":{"type":"text","value":"b"},'
                '"metadata":{"x":NaN}}\n',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "non-standard JSON"):
                module.prepare(nan_bench, p / "t.jsonl", p / "k.jsonl", 1)

            key = p / "k.jsonl"
            key.write_text(json.dumps({"pair_id": "p1", "candidate_slot": "A"}) + "\n", encoding="utf-8")
            bad_human = p / "bad_human.jsonl"
            bad_human.write_text(
                json.dumps({
                    "pair_id": "p1", "judge_id": "j1", "ai_guess": "B", "confidence": 1,
                    "quality_a": 4, "quality_b": 4, "brief_fit_a": 4, "brief_fit_b": 4,
                    "locale_a": 4, "locale_b": 4, "fidelity_a": 5, "fidelity_b": 5,
                    "hard_fail_a": False, "hard_fail_b": "NOT_A_BOOL",
                    "failure_families_a": [], "failure_families_b": [],
                }) + "\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "true or false"):
                module.score(key, bad_human, p / "r.md", min_judgments=1, pilot=True)

            arr_file = p / "arr.jsonl"
            arr_file.write_text(
                json.dumps([
                    {
                        "pair_id": "p1", "judge_id": f"j{i}", "ai_guess": "B", "confidence": 1,
                        "quality_a": 4, "quality_b": 4, "brief_fit_a": 4, "brief_fit_b": 4,
                        "locale_a": 4, "locale_b": 4, "fidelity_a": 5, "fidelity_b": 5,
                        "hard_fail_a": False, "hard_fail_b": False,
                        "failure_families_a": [], "failure_families_b": [],
                    }
                    for i in range(3)
                ]) + "\n",
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                rc = module.score(key, arr_file, p / "r_arr.md", min_judgments=3, pilot=True, lang="zh-TW")
            self.assertEqual(rc, 0)
            rep = (p / "r_arr.md").read_text(encoding="utf-8")
            self.assertIn("通過：總評分筆數達標", rep)
            self.assertIn("任務貼合度：候選 4.000 / 5", rep)

    def test_export_and_import_csv_round_trip(self):
        import csv as csv_mod

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            bench = p / "bench.jsonl"
            tasks = p / "tasks.jsonl"
            key = p / "key.jsonl"
            sheet = p / "judgments.csv"
            imported = p / "judgments.jsonl"
            report = p / "report.md"
            bench.write_text(
                json.dumps({
                    "id": "tw-001", "modality": "text", "locale": "zh-TW",
                    "scene": "website-copy", "brief": "保留 NT$299",
                    "candidate": {"type": "text", "value": "方案 A"},
                    "human_reference": {"type": "text", "value": "方案 B"},
                }, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                module.prepare(bench, tasks, key, 42)
                module.export_csv(tasks, sheet, ["alice", "bob", "carol"])

            self.assertTrue(sheet.read_bytes().startswith(b"\xef\xbb\xbf"))
            with sheet.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv_mod.DictReader(handle))
            self.assertEqual(len(rows), 3)
            for idx, r in enumerate(rows):
                r["ai_guess"] = "A" if idx % 2 == 0 else "B"
                r["confidence"] = "1"
                r["quality_a"] = "4"
                r["quality_b"] = "4"
                r["brief_fit_a"] = "4"
                r["brief_fit_b"] = "4"
                r["locale_a"] = "5"
                r["locale_b"] = "5"
                r["fidelity_a"] = "5"
                r["fidelity_b"] = "5"
                r["hard_fail_a"] = "否"
                r["hard_fail_b"] = "false"
                r["failure_families_a"] = "C05; C10"
                r["evidence"] = "第一點觀察; 第二點觀察"
            with sheet.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv_mod.DictWriter(handle, fieldnames=module.CSV_COLUMNS)
                writer.writeheader()
                writer.writerows(rows)

            with contextlib.redirect_stdout(io.StringIO()):
                module.import_csv(sheet, imported)
                rc = module.score(key, imported, report, min_judgments=3, pilot=True, lang="zh-TW")
            self.assertEqual(rc, 0)
            self.assertIn("PILOT PASS", report.read_text(encoding="utf-8"))
            parsed = module.read_jsonl(imported)
            self.assertEqual(parsed[0]["failure_families_a"], ["C05", "C10"])
            self.assertEqual(parsed[0]["evidence"], ["第一點觀察", "第二點觀察"])
            self.assertEqual(parsed[0]["craft_a"], 4)


if __name__ == "__main__":
    unittest.main()
