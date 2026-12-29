import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "plugins" / "jayaann-markdown-pdf"


class DirectoryGuideTests(unittest.TestCase):
    def test_submission_folder_is_text_and_image_guidance_only(self):
        size = 0
        forbidden_text = re.compile(
            r"os\.environ|\$env:|\$\{CLAUDE_PLUGIN_ROOT\}|"
            r"(?m:^\s*(?:python3?|pip3?|uv|npm|npx|bash|powershell|cmd)\s)"
        )
        for path in GUIDE.rglob("*"):
            if not path.is_file():
                continue
            with self.subTest(path=path.relative_to(GUIDE)):
                self.assertFalse(path.is_symlink())
                if path.suffix == ".png":
                    self.assertTrue(path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
                    continue
                self.assertTrue(path.suffix in {".md", ".json"} or path.name == "LICENSE")
                data = path.read_bytes()
                size += len(data)
                self.assertNotIn(b"\x00", data)
                text = data.decode("utf-8")
                self.assertFalse(text.startswith("#!"))
                self.assertIsNone(forbidden_text.search(text))
        self.assertLessEqual(size, 500 * 1024)

    def test_guide_does_not_declare_executable_components(self):
        manifest = json.loads(
            (GUIDE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertFalse(
            {"hooks", "mcpServers", "lspServers", "userConfig", "commands", "agents"}
            & manifest.keys()
        )
        skill = (GUIDE / "skills" / "convert" / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = skill.split("---", 2)[1]
        self.assertNotIn("allowed-tools", frontmatter)
        self.assertNotIn("!`", skill)

    def test_marketplace_sources_resolve_to_distinct_plugins(self):
        marketplace = json.loads(
            (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        )
        names = set()
        for entry in marketplace["plugins"]:
            folder = (ROOT / entry["source"]).resolve()
            self.assertTrue(folder.is_relative_to(ROOT))
            manifest = json.loads(
                (folder / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
            )
            self.assertEqual(entry["name"], manifest["name"])
            self.assertNotIn(entry["name"], names)
            names.add(entry["name"])
        self.assertEqual(len(names), 2)


if __name__ == "__main__":
    unittest.main()
