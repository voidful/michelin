import contextlib
import importlib.util
import io
import json
import re
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "michelin_lint.py"
spec = importlib.util.spec_from_file_location("michelin_lint", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = module
spec.loader.exec_module(module)


class MichelinLintTests(unittest.TestCase):
    def test_zh_tw_bad_patterns(self):
        text = "在當今快速發展的數位時代，軟件公司致力於賦能用戶。研究顯示，這不只是一個工具，更是一場革命。"
        report = module.build_report(Path("draft.md"), text, "zh-TW", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("C01.zh.generic_opening", ids)
        self.assertIn("C10.tw.software", ids)
        self.assertIn("C04.zh.vague_authority", ids)
        # Ensure "這不只是一個工具，更是" does not double-fire C05 and C07 on the same phrase.
        self.assertIn("C05.zh.false_contrast", ids)
        self.assertNotIn("C07.zh.empty_closing", ids)

    def test_web_patterns_and_sibling_cards_not_nested(self):
        nested_html = (
            '<div class="card rounded-2xl text-center shadow-xl">'
            '<div class="card rounded-2xl text-center shadow-xl">'
            '<img src="x.png">'
            '<div style="background:linear-gradient(90deg,#7c3aed,#3b82f6)">A</div>'
            '</div></div>'
        )
        report = module.build_report(Path("page.html"), nested_html, "en", "web")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("D01.web.ai_palette", ids)
        self.assertIn("D04.web.nested_cards", ids)
        self.assertIn("D12.web.alt", ids)

        sibling_html = (
            '<section class="pricing">'
            '<article class="card"><h2>Free</h2></article>'
            '<article class="card"><h2>Team</h2></article>'
            '<article class="card"><h2>Enterprise</h2></article>'
            '</section>'
        )
        sib_report = module.build_report(Path("pricing.html"), sibling_html, "en", "web")
        sib_ids = {item["rule_id"] for item in sib_report["findings"]}
        self.assertNotIn("D04.web.nested_cards", sib_ids)

    def test_css_focus_visible_not_false_positive(self):
        css = (
            ".btn { padding: 8px; margin: 4px; border-radius: 6px; outline: none; "
            "background: #111; color: #fff; font-weight: 600; transition: all 150ms ease; border: 1px solid #333; }\n"
            ".btn:focus-visible { box-shadow: 0 0 0 2px #000; }\n"
        )
        report = module.build_report(Path("style.css"), css, "en", "web")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertNotIn("D12.web.focus", ids)

        bad_css = ".btn { outline: none; }\n"
        bad_report = module.build_report(Path("bad.css"), bad_css, "en", "web")
        bad_ids = {item["rule_id"] for item in bad_report["findings"]}
        self.assertIn("D12.web.focus", bad_ids)

    def test_english_false_contrast(self):
        text = "The problem is not a lack of data. It is a lack of consistent definitions."
        report = module.build_report(Path("draft.txt"), text, "en", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("C05.en.false_contrast", ids)

    def test_bilingual_auto_checks_both_languages(self):
        text = (
            "這是一份台灣團隊發布的雙語公告，我們會保留既有規格。\n"
            "In today's fast-paced world, our cutting-edge tool unlocks seamless workflows for distributed engineering teams.\n"
        )
        locale = module.infer_locale(text)
        self.assertEqual(locale, "bilingual")
        report = module.build_report(Path("bilingual.md"), text, locale, "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("C01.en.generic_opening", ids)
        self.assertIn("C03.en.jargon", ids)

    def test_threads_and_x_community_rules(self):
        text = (
            "其實很簡單,你不是不夠努力,你是還沒懂底層邏輯!請好好接住自己,懂的人自然懂!\n"
            "🚀✨🔥💡🎉📌 馬上行動！\n"
        )
        report = module.build_report(Path("post.md"), text, "zh-TW", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("C05.zh.false_contrast", ids)
        self.assertIn("C10.tw.halfwidth_punct", ids)
        self.assertIn("C11.zh.threads_cliche", ids)
        self.assertIn("C12.structure.emoji_density", ids)

        grad_html = '<h1 class="bg-gradient-to-r bg-clip-text text-transparent">Hero</h1>'
        grad_report = module.build_report(Path("hero.html"), grad_html, "en", "web")
        grad_ids = {item["rule_id"] for item in grad_report["findings"]}
        self.assertIn("D01.web.gradient_text", grad_ids)

    def test_code_fence_is_protected_and_md_prose_not_web(self):
        text = "```\n在當今快速發展的數位時代，軟件賦能用戶。\n```\n正文討論 <section> 與 <main> 語意標籤。"
        self.assertEqual(module.infer_modality(Path("docs.md"), text), "text")
        report = module.build_report(Path("docs.md"), text, "zh-TW", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertNotIn("C01.zh.generic_opening", ids)
        self.assertNotIn("C10.tw.software", ids)

    def test_clean_text_has_no_major(self):
        text = "把發票拖進來，系統會抓出金額、日期和統編。會計確認後就能送出。"
        report = module.build_report(Path("clean.md"), text, "zh-TW", "text")
        self.assertEqual(report["counts"]["major"], 0)

    def test_web_modality_includes_typescript_and_astro(self):
        self.assertEqual(module.infer_modality(Path("page.ts"), "export const x = 1"), "web")
        self.assertEqual(module.infer_modality(Path("page.astro"), "<main>Hi</main>"), "web")

    def test_single_em_dash_is_not_a_density_finding(self):
        report = module.build_report(Path("draft.txt"), "One clause — then another.", "en", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertNotIn("C07.punctuation.em_dash_density", ids)
        report = module.build_report(Path("draft.txt"), "One — two — three — four.", "en", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("C07.punctuation.em_dash_density", ids)

    def test_required_literals_are_prioritized_and_summarized(self):
        terms = ["Note Pro", "最多 3 GB", "最多 3 GB", "7 天"]
        report = module.build_report(Path("稿.md"), "Note Pro 試用 7 天，每日 3 GB。", "zh-TW", "text", terms)
        missing = [f for f in report["findings"] if f["rule_id"] == "F01.required"]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0]["excerpt"], "最多 3 GB")
        self.assertIsNone(missing[0]["line"])
        self.assertEqual(report["findings"][0]["rule_id"], "F01.required")
        self.assertEqual(report["required"]["passed"], ["Note Pro", "7 天"])
        self.assertEqual(report["required"]["missing"], ["最多 3 GB"])
        rendered = module.render_text(report)
        self.assertIn("F01.required in file", rendered)
        self.assertIn("必留文字核對：通過 2/3", rendered)
        with self.assertRaisesRegex(ValueError, "non-blank"):
            module.build_report(Path("draft.txt"), "Test", "en", "text", [" "])

    def test_ignore_flag_and_inline_ignore(self):
        html = '<!-- michelin-ignore: D12.web.alt -->\n<img src="x.png">\n'
        report = module.build_report(Path("x.html"), html, "en", "web")
        self.assertEqual(report["findings"], [])

        html2 = '<img src="x.png">\n'
        report2 = module.build_report(Path("x.html"), html2, "en", "web", ignore=["D12.web.alt"])
        self.assertEqual(report2["findings"], [])

    def test_lint_outputs_multi_file_auto_json_and_overwrite_guard(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            draft = root / "稿.md"
            draft.write_text("Sync Pro 7 天", encoding="utf-8")
            alias = draft.with_name("alias")
            alias.hardlink_to(draft)
            for output in (draft, alias, draft.parent / "new" / ".." / draft.name):
                buf = io.StringIO()
                with contextlib.redirect_stderr(buf):
                    self.assertEqual(module.main([str(draft), "--output", str(output)]), 2)
                self.assertIn("different file", buf.getvalue())
                self.assertEqual(draft.read_text(encoding="utf-8"), "Sync Pro 7 天")

            # Auto JSON format from .json output suffix + stdout confirmation
            json_out = root / "out" / "report.json"
            out_buf = io.StringIO()
            with contextlib.redirect_stdout(out_buf):
                rc = module.main([str(draft), "--output", str(json_out), "--require", "7 天"])
            self.assertEqual(rc, 0)
            self.assertIn("wrote json report", out_buf.getvalue())
            parsed = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertEqual(parsed["required"]["passed"], ["7 天"])

            # Directory scanning
            second = root / "sub" / "page.html"
            second.parent.mkdir(parents=True)
            second.write_text('<img src="a.png">', encoding="utf-8")
            dir_out = root / "out" / "dir.json"
            with contextlib.redirect_stdout(io.StringIO()):
                rc_dir = module.main([str(root / "sub"), str(draft), "--output", str(dir_out)])
            self.assertEqual(rc_dir, 1)
            dir_data = json.loads(dir_out.read_text(encoding="utf-8"))
            self.assertEqual(len(dir_data["reports"]), 2)
            self.assertEqual(dir_data["counts"]["major"], 1)

    def test_en_inflections_tailwind_gradient_and_unknown_ignore_warning(self):
        text = "Our revolutionary platform empowers and unlocks seamless workflows."
        report = module.build_report(Path("en.md"), text, "en", "text")
        excerpts = {f["excerpt"].lower() for f in report["findings"] if f["rule_id"] == "C03.en.jargon"}
        self.assertTrue({"revolutionary", "empowers", "unlocks", "seamless"}.issubset(excerpts))

        tw = '<h1 class="bg-gradient-to-r from-purple-600 to-blue-500">Hi</h1>'
        tw_report = module.build_report(Path("tw.html"), tw, "en", "web")
        self.assertIn("D01.web.ai_palette", {f["rule_id"] for f in tw_report["findings"]})

        with TemporaryDirectory() as directory:
            draft = Path(directory) / "ok.md"
            draft.write_text("Plain sentence.", encoding="utf-8")
            err_buf = io.StringIO()
            with contextlib.redirect_stderr(err_buf), contextlib.redirect_stdout(io.StringIO()):
                rc = module.main([str(draft), "--ignore", "D99.typo"])
            self.assertEqual(rc, 0)
            self.assertIn("did not match any built-in rule", err_buf.getvalue())

    def test_stdin_invalid_utf8_and_duplicate_dash_return_exit_2(self):
        class FakeStdin:
            def __init__(self, payload: bytes):
                self.buffer = io.BytesIO(payload)

        orig_stdin = sys.stdin
        try:
            sys.stdin = FakeStdin(b"\xff\xfe\x00\x80")
            err_buf = io.StringIO()
            with contextlib.redirect_stderr(err_buf):
                rc = module.main(["-"])
            self.assertEqual(rc, 2)
            self.assertIn("expected UTF-8 text on stdin", err_buf.getvalue())

            err_buf2 = io.StringIO()
            with contextlib.redirect_stderr(err_buf2):
                rc2 = module.main(["-", "-"])
            self.assertEqual(rc2, 2)
            self.assertIn("only be specified once", err_buf2.getvalue())
        finally:
            sys.stdin = orig_stdin

    def test_paper_review_is_opt_in_and_keeps_background(self):
        text = ("As tools become increasingly complex, data collection is challenging. "
                "We conduct an analysis of extensive experiments, highlighting a pattern.")
        self.assertFalse(module.build_report(Path("p.md"), text, "en", "text")["findings"])
        report = module.build_report(Path("p.md"), text, "en", "text", academic=True)
        self.assertEqual({x["rule_id"] for x in report["findings"]}, {
            "C01.en.paper_opening", "C02.en.evidence_scope",
            "C09.en.nominalization", "C07.en.participle_tail",
        })
        clear = ("Editors now manage several drafts at once. Missing timestamps make it hard to tell "
                 "which copy to review. In this work, we propose a task for comparing draft histories.")
        self.assertFalse(module.build_report(Path("p.md"), clear, "en", "text", academic=True)["findings"])

    def test_claim_strength_rules_are_opt_in_and_individually_ignorable(self):
        text = ("This experiment proves the mechanism.\nThe trend may possibly reflect demand.\n"
                "No conclusions can be drawn from these data.")
        path = Path("draft.tex")
        self.assertFalse(module.build_report(path, text, "en", "text")["findings"])
        alerts = module.build_report(path, text, "en", "text", academic=True)["findings"]
        expected = {"C02.en.overclaim": 1, "C02.en.hedge_stack": 2, "C02.en.defensive_scope": 3}
        self.assertEqual({f["rule_id"]: f["line"] for f in alerts}, expected)
        for rule_id in expected:
            self.assertIn(rule_id, module.render_rule_catalog())
            report = module.build_report(path, text, "en", "text", academic=True, ignore=[rule_id])
            self.assertEqual({f["rule_id"] for f in report["findings"]}, set(expected) - {rule_id})

    def test_claim_strength_both_drafts_and_controls(self):
        folder = MODULE_PATH.parents[1] / "sims" / "claims"
        for row in (folder / "cases.jsonl").read_text(encoding="utf-8").splitlines():
            case = json.loads(row)
            for variant in ("strong", "weak", "control"):
                if variant not in case:
                    continue
                with self.subTest(case=case["id"], variant=variant):
                    report = module.build_report(Path("p.txt"), case[variant], "en", "text", academic=True)
                    ids = {f["rule_id"] for f in report["findings"]}
                    if variant == "control":
                        self.assertFalse(ids)
                    elif variant == "strong":
                        self.assertEqual(ids, {"C02.en.overclaim"})
                    else:
                        self.assertTrue(ids and ids <= {"C02.en.hedge_stack", "C02.en.defensive_scope"})

    def test_qualifiers_with_different_jobs_survive(self):
        for text in (
            "In this sample, the association may reflect prior experience.",
            "A larger training set could potentially improve recall.",
            "We hypothesize that the gain may depend on the source language.",
            "A was not\nsignificantly better than B.",
            "No conclusions can be drawn from these data\nabout long-term harm.",
            "We did not test transfer. We cannot rule out residual confounding.",
            "The estimated rate ratio was 0.92 (95% CI 0.76 to 1.11).",
            "A null result does not establish equivalence.",
            "The groups were equivalent within the prespecified margin of 2 ms.",
            "We do not claim that our method is universally valid outside this population.",
        ):
            with self.subTest(text=text):
                self.assertFalse(module.build_report(Path("p.md"), text, "en", "text", academic=True)["findings"])

    def test_disavowals_and_formal_results_do_not_trigger_empirical_overclaims(self):
        for text in (
            "Theoretical results prove convergence under Assumption B.",
            "We do not claim that Atlas outperforms all prior methods.",
            "These experiments do not prove causality.",
            "This does not imply that the association establishes a causal link.",
            "The results prove useful in the final step.",
            "We prove that a minimum exists. Theorem 1 guarantees uniqueness.",
        ):
            with self.subTest(text=text):
                self.assertFalse(module.build_report(Path("p.md"), text, "en", "text", academic=True)["findings"])
        for text in (
            "This association establishes causality.", "The correlation demonstrates a causal link.",
            "These observations conclusively prove the mechanism.", "Our study proves that it works.",
            "There was no significant difference, so the groups are equivalent.",
            "A nonsignificant result implies no effect.", "Our data prove causation.",
            "Our method guarantees robust generalization.",
        ):
            report = module.build_report(Path("p.md"), text, "en", "text", academic=True)
            self.assertEqual([f["rule_id"] for f in report["findings"]], ["C02.en.overclaim"])

    def test_claim_alerts_preserve_offsets_and_paragraph_scope(self):
        text = ("% This result proves the hypothesis.\n" r"\cite{may possibly} $x=\text{might perhaps}$"
                "\nThe data appear to\nsuggest an effect.\n\nMay\n\nPossibly unrelated.")
        report = module.build_report(Path("p.tex"), text, "en", "text", academic=True)
        self.assertEqual([(f["rule_id"], f["line"]) for f in report["findings"]], [("C02.en.hedge_stack", 3)])

    def test_gap_scope_is_a_review_prompt_only(self):
        text = ("In this paper, we ask how resets should be scheduled.\n"
                "Whether and to what extent later readings\nimprove accuracy remains unclear.")
        path = Path("abstract.tex")
        self.assertFalse(module.build_report(path, text, "en", "text")["findings"])
        report = module.build_report(path, text, "en", "text", academic=True)
        rule = "C01.en.gap_scope"
        self.assertEqual([(f["rule_id"], f["line"], f["severity"]) for f in report["findings"]],
                         [(rule, 1, "minor"), (rule, 2, "minor")])
        self.assertIn(rule, module.render_rule_catalog())
        ignored = module.build_report(path, text, "en", "text", academic=True, ignore=[rule])
        self.assertFalse(ignored["findings"])

    def test_keep_specific_questions_and_defined_windows(self):
        for text in (
            "For small centers, it is unclear whether a reserved line reduces missed calls.",
            "The authors tested whether and to what extent demand fluctuates.",
            "In this paper, we ask whether caching improves recall on the validation split.",
            "In this work, we propose a task for detecting stalled jobs.",
            "The message must finish within the current cycle.",
            "The scan must finish within the allotted time of 8 seconds.",
            "The scan must finish within the allotted time (8 s).",
            "We list prior work, motivating examples and limitations.",
        ):
            with self.subTest(text=text):
                report = module.build_report(Path("draft.md"), text, "en", "text", academic=True)
                self.assertFalse(report["findings"])

    def test_deadline_and_motivation_are_separate_checks(self):
        text = ("% The message fits within the allotted time.\n"
                r"\cite{motivating2020} \texttt{within the allotted time}" "\n"
                "The message must finish within the allotted time,\n"
                "motivating the use of short phrases.")
        report = module.build_report(Path("p.tex"), text, "en", "text", academic=True)
        self.assertCountEqual([(f["rule_id"], f["line"]) for f in report["findings"]],
                              [("C04.en.time_window", 3), ("C07.en.participle_tail", 3)])
        self.assertIn("C04.en.time_window", module.render_rule_catalog())
        scoped = "The scan sets the deadline. We chose short phrases so the alert could finish before the scan ends."
        self.assertFalse(module.build_report(Path("p.tex"), scoped, "en", "text", academic=True)["findings"])

    def test_academic_content_checks_precede_sentence_checks(self):
        guide = (MODULE_PATH.parents[1] / "references/academic-en.md").read_text(encoding="utf-8")
        content, sentences = guide.split("## 3. Seven sentence checks")
        def numbers(section):
            return [int(n) for n in re.findall(r"^(\d+)\. \*\*", section, flags=re.M)]

        self.assertEqual(numbers(content), list(range(1, 12)))
        self.assertEqual(numbers(sentences.split("## 4.")[0]), list(range(12, 19)))
        self.assertIn("11. **Unresolved question.", content)
        self.assertIn("17. **Trailing participles.", sentences)

    def test_academic_sentence_runs_are_local(self):
        text = ("Moreover, we ran the study.\nFurthermore, we repeated the trial. Additionally, we scored it.\n\n"
                "We sampled by site. We trained a model.\nWe evaluated its outputs.\n\n"
                "We set a threshold. We tested the model.\n\nWe shared the results.")
        report = module.build_report(Path("p.md"), text, "en", "text", academic=True)
        hits = [(f["rule_id"], f["line"]) for f in report["findings"]]
        self.assertEqual(hits, [("C01.en.transition_run", 2), ("C07.en.repeated_start", 5)])
        self.assertIn("C07.en.repeated_start", module.render_rule_catalog())

    def test_supplementary_and_method_clauses(self):
        text = ("We therefore used the training fold only, which reduced the sample. "
                "We therefore repeated the run, which took an hour.")
        report = module.build_report(Path("p.tex"), text, "en", "text", academic=True)
        self.assertEqual({x["excerpt"] for x in report["findings"]}, {"therefore", ", which"})
        clear = ("We therefore estimated the threshold using the training fold only. "
                 "The result, which may reflect selection bias, is consistent with the pilot.")
        self.assertFalse(module.build_report(Path("p.tex"), clear, "en", "text", academic=True)["findings"])

    def test_paper_preference_and_dashes(self):
        text = "Three raters preferred the generated text—an unexpected result."
        report = module.build_report(Path("p.md"), text, "en", "text", academic=True)
        self.assertEqual({x["rule_id"] for x in report["findings"]},
                         {"C04.en.preference_baseline", "C07.en.paper_dash"})
        clear = "Three raters preferred the revised summary over the baseline summary."
        self.assertFalse(module.build_report(Path("p.md"), clear, "en", "text", academic=True)["findings"])

    def test_paper_aliases_and_latex(self):
        text = (
            "Top: Short runs. Bottom: Longer runs.\n"
            r"\citep[see][p. 3]{SeqScore} \ref{SeqScore} \(\text{SeqScore}\) $SeqScore$" "\n"
            r"\caption{SeqScore by run.} \label{fig:SeqScore}" "\n"
            "The sequence score was stable. ASeqScore and SeqScore2 are unrelated.\n"
            "The score fell."
        )
        report = module.build_report(Path("p.tex"), text, "en", "text", academic=True,
                                     aliases=[("SeqScore", "sequence score"), ("score", "sequence score")])
        self.assertEqual([(x["line"], x["excerpt"]) for x in report["findings"]],
                         [(3, "SeqScore"), (5, "score")])
        self.assertIn("sequence score", report["findings"][0]["message"])

    def test_paper_retest_scope_and_parallel_control(self):
        source = MODULE_PATH.parents[1] / "sims" / "retest" / "new-cases.jsonl"
        for line in source.read_text(encoding="utf-8").splitlines():
            case = json.loads(line)
            with self.subTest(case=case["id"]):
                report = module.build_report(Path("p.tex"), case["input"], "en", "text", academic=True)
                ids = {f["rule_id"] for f in report["findings"]}
                if case.get("control"):
                    self.assertEqual(ids, {"C07.en.repeated_start"})
                    self.assertEqual(report["findings"][0]["severity"], "minor")
                else:
                    self.assertIn("C02.en.evidence_scope", ids)

    def test_paper_cli_alias_validation_and_ignore(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "draft.tex"
            path.write_text("We use the old label.", encoding="utf-8")
            args = [str(path), "--academic", "--alias", "old label", "new label", "--fail-on", "moderate"]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(module.main(args), 1)
                self.assertEqual(module.main(args + ["--ignore", "C10.en.term_alias"]), 0)
                self.assertEqual(module.main(args + ["--alias", "old label", "third label"]), 2)
                self.assertEqual(module.main(args + ["--alias", " ", "name"]), 2)
                self.assertEqual(module.main(args + ["--modality", "web"]), 2)
            self.assertEqual(path.read_text(encoding="utf-8"), "We use the old label.")

    def test_academic_framing_and_controls_from_sims(self):
        source = MODULE_PATH.parents[1] / "sims" / "cases.jsonl"
        for line in source.read_text(encoding="utf-8").splitlines():
            case = json.loads(line)
            with self.subTest(case=case["id"]):
                report = module.build_report(Path("paper.tex"), case["input"], "en", "text")
                ids = {item["rule_id"] for item in report["findings"]}
                if case.get("control"):
                    self.assertEqual(ids, set())
                if case["id"] in "BHJ":
                    self.assertTrue({"C01.en.empty_framing", "C07.en.empty_summary"} <= ids)
                if case["id"] == "A":
                    self.assertGreaterEqual(len(report["findings"]), 5)
                    for item in report["findings"]:
                        self.assertIn(item["excerpt"], item["context"])
                        self.assertLessEqual(len(item["context"]), 120)

    def test_wrapped_framing_masks_and_suppression(self):
        phrase = "Prior studies have laid a strong\nfoundation for further research."
        text = "We collected the data.\n" + phrase + "\nThese findings pave the way for future work."
        report = module.build_report(Path("paper.md"), text, "en", "text", ignore=["C07.en.empty_summary"])
        self.assertEqual([f["rule_id"] for f in report["findings"]], ["C01.en.empty_framing"])
        self.assertEqual(report["findings"][0]["line"], 2)
        self.assertIn("strong foundation", report["findings"][0]["context"])
        guarded = "~~~\n" + text + "\n~~~\n" + r"\cite{advance the field as a whole}"
        self.assertEqual(module.build_report(Path("p.tex"), guarded, "en", "text")["findings"], [])
        for rule in ("C01.en.empty_framing", "C07.en.empty_summary"):
            self.assertIn(rule, module.all_known_rule_ids())
            self.assertIn(rule, module.render_rule_catalog())

    def test_precise_opening_and_zero_hit_readback(self):
        text = "A closer look at the results revealed 17 duplicate scans. We excluded those scans."
        for lang, cue in (("en", "opening or closing"), ("zh-TW", "首尾句")):
            report = module.build_report(Path("paper.md"), text, "en", "text", lang=lang)
            self.assertEqual(report["findings"], [])
            self.assertIn(cue, report["notice"])
            self.assertIn(cue, module.render_text(report))

    def test_leverage_disambiguated_locally(self):
        text = ("We used the diagonal of the hat matrix to compute leverage scores.\n"
                "We removed high-leverage observations.\n"
                "We leverage a frozen encoder to estimate the leverage of each observation.\n"
                "The classifier leverages pooled representations.")
        report = module.build_report(Path("p.tex"), text, "en", "text")
        hits = [(f["line"], f["excerpt"]) for f in report["findings"] if f["rule_id"] == "C03.en.jargon"]
        self.assertEqual(hits, [(3, "leverage"), (4, "leverages")])

    def test_long_line_punctuation_context_keeps_the_hit(self):
        text = "  " + "A short statement. " * 15 + "Our approach: we train once; we compare five models."
        text += " (using extra trials) (after this step) (in that order)"
        report = module.build_report(Path("p.tex"), text, "en", "text")
        contexts = {f["rule_id"]: f["context"] for f in report["findings"]}
        self.assertIn("approach:", contexts["C07.punctuation.colon_prose"])
        self.assertIn("once;", contexts["C07.punctuation.semicolon_prose"])
        self.assertIn("(using extra trials)", contexts["C07.punctuation.parentheses_density"])

    def test_required_phrase_protects_endpoint_order(self):
        text = "The median fell from 37 ms to 42 ms."
        required = ["42 ms", "37 ms", "from 42 ms to 37 ms"]
        report = module.build_report(Path("p.txt"), text, "en", "text", required)
        self.assertEqual(report["required"]["passed"], required[:2])
        self.assertEqual(report["required"]["missing"], required[2:])

    def test_directory_extension_help_matches_scan(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            tex, other = root / "p.tex", root / "r.out"
            for path in (tex, other):
                path.write_text("This experiment used 8 folds.", encoding="utf-8")
            self.assertEqual(module.expand_targets([directory]), [tex])
            self.assertEqual(module.expand_targets([str(other)]), [other])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), self.assertRaises(SystemExit) as result:
                module.parse_args(["--help"])
            self.assertEqual(result.exception.code, 0)
            for suffix in module.SCAN_SUFFIXES | {".out"}:
                self.assertIn(suffix, buf.getvalue())

    def test_academic_example_numbers_come_from_draft(self):
        guide = MODULE_PATH.parents[1] / "references" / "academic-en.md"
        examples = guide.read_text(encoding="utf-8").split("## 5. Before and after examples")[1].split("## 6.")[0]
        pairs = re.findall(r"^Before\n\n> (.+)\n\nAfter\n\n> (.+)$", examples, flags=re.M)
        self.assertGreaterEqual(len(pairs), 2)
        for before, after in pairs:
            numbers = r"[−-]?\d+(?:,\d{3})*(?:\.\d+)?%?"
            self.assertEqual(re.findall(numbers, before), re.findall(numbers, after))

    def test_academic_english_rules_and_punctuation(self):
        text = (
            "In recent years, rapid advancements in transformers have changed NLP.\n"
            "The problem: existing models overlook intricate cues; furthermore, calibration plays a pivotal role.\n"
            "We delve into win rate (50 = equal) and human score (1 = low, 5 = high) to underscore our method.\n"
            "We also test small models (which are cheaper to train on a single GPU) on long docs "
            "(since users often paste full PDFs here) with two seeds (because compute was tight).\n"
        )
        report = module.build_report(Path("paper.md"), text, "en", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("C01.en.recent_years", ids)
        self.assertIn("C02.en.role_inflation", ids)
        self.assertIn("C03.en.academic_ai_vocab", ids)
        self.assertIn("C07.punctuation.colon_prose", ids)
        self.assertIn("C07.punctuation.semicolon_prose", ids)
        self.assertIn("C07.punctuation.parenthetical_shorthand", ids)
        self.assertIn("C07.punctuation.parentheses_density", ids)

    def test_academic_english_pre_gpt4_and_latex_zero_false_positives(self):
        clean_paper = (
            "% Draft for ACL submission: comments with colons; and semicolons should be ignored\n"
            "Table 1: Accuracy on natural language inference (NLI) across three random seeds.\n"
            "Following prior work (Vaswani et al., 2017; Devlin et al., 2019), we evaluate BERT-base (BERT-base) "
            "and compare with [RoBERTa](https://arxiv.org/abs/1907.11692) and [LoRA](https://arxiv.org/abs/2106.09685) "
            "and [T5](https://arxiv.org/abs/1910.10683) on 1,200 questions.\n"
            "We define a linear projection $f: \\mathbb{R}^d \\to \\mathbb{R}^k$ with learning rate (lr = 3e-5, n = 120) "
            "and report paired bootstrap tests (p < 0.01) in Section 3 (see Table 2; Appendix A).\n"
            "See \\ref{sec:method} and \\cite{vaswani2017attention} for setup details; training costs $50 to $100 per run.\n"
        )
        # Note: verify semicolon in prose is still caught separately, so test clean version without prose semicolon first.
        clean_paper = clean_paper.replace("details; training", "details. Training")
        report = module.build_report(Path("paper.tex"), clean_paper, "en", "text")
        self.assertEqual(report["findings"], [])

    def test_chained_clauses_preserve_decimal_and_wrapped_offsets(self):
        s = ("Summary.\n\nAt both clinics the nurses reviewed the log\n"
             "and the mean delay fell to 12.5 minutes and the patient mix changed that week\n"
             "and shorter visits might explain the difference in waiting times.")
        for locale, academic in [("en", False), ("en", True), ("bilingual", False)]:
            with self.subTest(locale=locale, academic=academic):
                report = module.build_report(Path("p.md"), s, locale, "text", academic=academic)
                hits = [f for f in report["findings"] if f["rule_id"] == "C07.en.and_chain"]
                self.assertEqual(len(hits), 1)
                self.assertEqual(hits[0]["line"], 4)
                self.assertEqual(hits[0]["severity"], "minor")
                self.assertIn("12.5", hits[0]["excerpt"])
                self.assertIn("12.5", hits[0]["context"])
                self.assertIn("條件" if locale == "bilingual" else "conditions", hits[0]["suggestion"])

    def test_and_is_not_a_word_count_or_list_penalty(self):
        for example in (
            "The workshop supplies training and practice data for seven courses as well as a server "
            "and leaderboard that allows participants to evaluate and compare their systems on unseen records.",
            "The city reviewed the records and a second team checked every entry and both groups signed\n\n"
            "The audit took two weeks and we then returned all records to the field office.",
            "We record the date and time and the length and width.",
            "Weighed and measured on arrival, the trays were sealed and shipped to the laboratory, "
            "and the team recorded any damage and checked the seals on the following day.",
        ):
            with self.subTest(example=example):
                report = module.build_report(Path("sample.txt"), example, "en", "text")
                self.assertNotIn("C07.en.and_chain", {f["rule_id"] for f in report["findings"]})

    def test_action_nouns_respect_sections_and_technical_terms(self):
        text = ("The implementation of the pilot depended on the\ncompletion of training.\n\n"
                "The expansion of the archive.\nThe publication of the letters.\n"
                "Classification and regression use the same normalization and standard deviation.\n"
                "The evaluation of the visit\n\nThe deployment of buses")
        report = module.build_report(Path("notes.txt"), text, "en", "text")
        self.assertEqual([(f["rule_id"], f["line"]) for f in report["findings"]],
                         [("C09.en.action_stack", 1)])
        self.assertIn("completion of", report["findings"][0]["context"])

    def test_prose_hints_exclude_quotes_code_tables_citations_and_links(self):
        terms = "The evaluation of data and the publication of results"
        text = "\n".join((f"“{terms}”", f'"{terms}"', "> " + terms,
                          chr(96) + terms + chr(96), "- " + terms, "| " + terms + " |",
                          "## " + terms, r"\cite{" + terms + "}", r"\[" + terms + r"\]",
                          "[notes](https://example.org/the-evaluation-of-data)",
                          "We agree (Adams, 2021;\nJones, 2022)."))
        report = module.build_report(Path("p.tex"), text, "en", "text", academic=True)
        self.assertEqual(report["findings"], [])

    def test_punctuation_depends_on_genre_and_preserves_quotes(self):
        text = "This room was quiet; the others were occupied."
        for academic in (False, True):
            report = module.build_report(Path("p.txt"), text, "en", "text", academic=academic)
            finding, = report["findings"]
            self.assertEqual(finding["severity"], "minor")
            self.assertEqual("Paper style" in finding["message"], academic)
            self.assertNotIn("LLM tell", finding["message"])
            quoted = 'The exhibition included a tapestry. “' + text + '”'
            report = module.build_report(Path("p.txt"), quoted, "en", "text", required=[text], academic=academic)
            self.assertEqual(report["findings"], [])
            self.assertEqual(report["required"]["passed"], [text])

    def test_only_review_redundant_contrasts_in_context(self):
        text = ("It is not a diagnosis.\n\nIt is late.\n"
                "This is not merely useful but also essential.\n"
                "We measured the number of visits, not their duration. We report precision, recall and F1.")
        hits = module.build_report(Path("p.txt"), text, "en", "text")["findings"]
        self.assertEqual([(f["rule_id"], f["line"]) for f in hits], [("C05.en.not_only", 4)])
        weak, = module.build_report(Path("p.txt"), "The cover has an intricate border.", "en", "text")["findings"]
        self.assertEqual(weak["severity"], "minor")

    def test_zh_image_change_flags_location_and_allows_suppression(self):
        text = "第一段。\n\n這個平台是一座燈塔，為你啟動引擎。\n它像一張地毯，又像一顆衛星。"
        rule = "C11.zh.image_stack"
        for locale in ("zh-TW", "bilingual"):
            rows = module.build_report(Path("a.md"), text, locale, "text")["findings"]
            self.assertEqual([(f["rule_id"], f["line"]) for f in rows], [(rule, 3), (rule, 4)])
            self.assertTrue(all(f["severity"] == "minor" for f in rows))
            self.assertIn("比喻", rows[0]["suggestion"])
            self.assertFalse(module.build_report(Path("a.md"), text, locale, "text", ignore=[rule])["findings"])
        self.assertIn("scene", module.build_report(Path("a.md"), text, "zh-TW", "text",
                                                   lang="en")["findings"][0]["suggestion"])

    def test_single_image_literary_voice_and_literal_objects(self):
        for text in ("窗台上，黃昏把尾巴收了起來。",
                     "港邊有一座燈塔。船長啟動引擎，水手揚起風帆。",
                     "雨是一把鑰匙。海是一座燈塔。",
                     "像一座燈塔，又像一座燈塔。",
                     "「她是火炬，也是引擎。」",
                     "那是時間的羅盤\n\n這是方向的鑰匙。"):
            with self.subTest(text=text):
                report = module.build_report(Path("a.md"), text, "zh-TW", "text")
                self.assertEqual(report["findings"], [])
                self.assertIn("上下文", report["notice"])

    def test_prose_review_rules_are_text_only_and_discoverable(self):
        text = "The implementation of X and the publication of Y.\n它像一顆星辰，又像一把鑰匙。"
        rules = {"C07.en.and_chain", "C09.en.action_stack", "C11.zh.image_stack"}
        self.assertTrue(rules.issubset(module.all_known_rule_ids()))
        for rule in rules:
            self.assertIn(rule, module.render_rule_catalog())
        web = module.build_report(Path("a.html"), text, "bilingual", "web")
        self.assertFalse(rules.intersection(f["rule_id"] for f in web["findings"]))
        en = module.build_report(Path("a.md"), text, "en", "text")
        self.assertEqual([f["rule_id"] for f in en["findings"]], ["C09.en.action_stack"])
        zh = module.build_report(Path("a.md"), text, "zh-TW", "text")
        self.assertEqual([f["rule_id"] for f in zh["findings"]], ["C11.zh.image_stack"])


if __name__ == "__main__":
    unittest.main()
