import contextlib
import importlib.util
import io
import json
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


if __name__ == "__main__":
    unittest.main()
