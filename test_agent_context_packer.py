import tempfile
import unittest
from pathlib import Path

from agent_context_packer import pack, render_markdown, is_secret, estimate_tokens, main

HERE = Path(__file__).parent


class PackTests(unittest.TestCase):
    def make_repo(self, tmp):
        root = Path(tmp)
        (root / "README.md").write_text("# Demo\n\n## Setup\n\nRun it.\n")
        (root / "main.py").write_text("print('hello')\n")
        (root / "package.json").write_text(
            '{"name": "demo", "version": "1.0.0", "scripts": {"test": "node t.js"},'
            ' "dependencies": {"left-pad": "1.0.0"}}')
        (root / ".env").write_text("API_KEY=should-never-appear\n")
        (root / "deploy.pem").write_text("-----BEGIN PRIVATE KEY-----\n")
        (root / "node_modules").mkdir()
        (root / "node_modules" / "junk.js").write_text("x" * 5000)
        return root

    def test_secrets_excluded_and_never_rendered(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = pack(self.make_repo(tmp), include_contents=True)
            self.assertIn(".env", bundle["excluded_secrets"])
            self.assertIn("deploy.pem", bundle["excluded_secrets"])
            md = render_markdown(bundle)
            self.assertNotIn("should-never-appear", md)
            self.assertNotIn("BEGIN PRIVATE KEY", md)

    def test_ignored_dirs_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = pack(self.make_repo(tmp))
            self.assertFalse(any("node_modules" in f["path"] for f in bundle["files"]))

    def test_file_map_entry_points_and_tokens(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = pack(self.make_repo(tmp))
            paths = {f["path"] for f in bundle["files"]}
            self.assertIn("main.py", paths)
            self.assertIn("main.py", bundle["entry_points"])
            self.assertGreater(bundle["total_tokens_est"], 0)
            main_entry = next(f for f in bundle["files"] if f["path"] == "main.py")
            self.assertEqual(main_entry["lines"], 2)

    def test_package_json_summarised(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = pack(self.make_repo(tmp))
            pkg = bundle["key_configs"]["package.json"]
            self.assertEqual(pkg["name"], "demo")
            self.assertEqual(pkg["scripts"], ["test"])
            self.assertEqual(pkg["dependencies"], ["left-pad"])

    def test_readme_headings_extracted(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = pack(self.make_repo(tmp))
            readme = next(f for f in bundle["files"] if f["path"] == "README.md")
            self.assertEqual(readme["headings"], ["Demo", "Setup"])

    def test_is_secret_patterns(self):
        for name in [".env", ".env.local", "server.key", "id_rsa", "credentials.json",
                     "my-secret.txt", ".netrc"]:
            self.assertTrue(is_secret(Path(name)), name)
        for name in ["main.py", "README.md", "environment.md"]:
            self.assertFalse(is_secret(Path(name)), name)

    def test_token_estimate(self):
        self.assertEqual(estimate_tokens(400), 100)
        self.assertEqual(estimate_tokens(0), 1)

    def test_sample_fixture_and_cli(self):
        bundle = pack(HERE / "fixtures" / "sample-repo")
        paths = {f["path"] for f in bundle["files"]}
        self.assertIn("src/main.py", paths)
        self.assertIn(".env", bundle["excluded_secrets"])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle.md"
            self.assertEqual(main([str(HERE / "fixtures" / "sample-repo"),
                                   "-o", str(out)]), 0)
            self.assertIn("Agent Context Bundle", out.read_text())


if __name__ == "__main__":
    unittest.main()
