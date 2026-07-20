import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "package_skill.py"
spec = importlib.util.spec_from_file_location("package_skill", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


class PackageSkillTests(unittest.TestCase):
    def test_release_is_deterministic_and_self_verifying(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            root = tmp / "michelin"
            (root / "scripts").mkdir(parents=True)
            (root / "SKILL.md").write_text(
                "---\nname: michelin\ndescription: Test.\nmetadata:\n  version: \"1.2.3\"\n---\n",
                encoding="utf-8",
            )
            (root / "scripts" / "tool.py").write_text("print('ok')\n", encoding="utf-8")
            output = root / "dist"
            archive, checksum, digest = module.build_release(root, output, "2026-07-20")
            first_bytes = archive.read_bytes()
            archive, checksum, second_digest = module.build_release(root, output, "2026-07-20")
            self.assertEqual(first_bytes, archive.read_bytes())
            self.assertEqual(digest, second_digest)
            self.assertIn(digest, checksum.read_text(encoding="ascii"))
            manifest = module.verify_archive(archive)
            self.assertEqual(manifest["version"], "1.2.3")
            with zipfile.ZipFile(archive) as handle:
                self.assertEqual(handle.namelist(), sorted(handle.namelist()))
                self.assertIn("michelin/MANIFEST.json", handle.namelist())


if __name__ == "__main__":
    unittest.main()
