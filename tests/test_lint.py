import importlib.util
import unittest
import sys
from pathlib import Path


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

    def test_web_patterns(self):
        html = "<div class=\"card rounded-2xl text-center shadow-xl\"><div class=\"card rounded-2xl text-center shadow-xl\"><img src=\"x.png\"><div style=\"background:linear-gradient(90deg,#7c3aed,#3b82f6)\">A</div></div></div>"
        report = module.build_report(Path("page.html"), html, "en", "web")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("D01.web.ai_palette", ids)
        self.assertIn("D04.web.nested_cards", ids)
        self.assertIn("D12.web.alt", ids)

    def test_english_false_contrast(self):
        text = "The problem is not a lack of data. It is a lack of consistent definitions."
        report = module.build_report(Path("draft.txt"), text, "en", "text")
        ids = {item["rule_id"] for item in report["findings"]}
        self.assertIn("C05.en.false_contrast", ids)

    def test_code_fence_is_protected(self):
        text = "```\n在當今快速發展的數位時代，軟件賦能用戶。\n```\n正文很短。"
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


if __name__ == "__main__":
    unittest.main()
