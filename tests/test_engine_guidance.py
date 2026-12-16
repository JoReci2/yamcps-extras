"""Bundled guidance must follow the CLI and contracts of the supported engines."""

import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "src/yamcps_extras/skills"


def guidance_files():
    """Yield every bundled Markdown file except the historical engine changelog."""
    for path in sorted(SKILLS.rglob("*.md")):
        if path.relative_to(SKILLS).as_posix() != "extras-changelog/references/versions.md":
            yield path


class EngineGuidanceTests(unittest.TestCase):
    def test_changelog_documents_0_6_0(self):
        text = (SKILLS / "extras-changelog/references/versions.md").read_text(encoding="utf-8")
        summary = text.split("## Sommaire", 1)[1].split("\n## ", 1)[0]
        self.assertTrue(summary.strip().startswith("- 0.6.0"))
        entry = text.split("\n## 0.6.0", 1)[1].split("\n## 0.5.0", 1)[0]
        for marker in (
            "yamcps-core-rag",
            "rag_sources()",
            "configure_peers",
            "doctor_checks",
            "yamcps.cli",
            "yamcps rag models download",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, entry)

    def test_guidance_does_not_use_removed_rag_hooks(self):
        # Only the migration section may name the removed APIs, to replace them.
        migration = re.compile(r"### Migrer un plugin RAG.*?(?=\n## )", re.DOTALL)
        for path in guidance_files():
            text = migration.sub("", path.read_text(encoding="utf-8"))
            with self.subTest(resource=path.name):
                self.assertNotIn("yamcps[rag]", text)
                self.assertNotIn("def rag_config", text)
                self.assertNotIn("yamcps models download", text)

    def test_changelog_documents_0_5_0(self):
        text = (SKILLS / "extras-changelog/references/versions.md").read_text(encoding="utf-8")
        summary = text.split("## Sommaire", 1)[1].split("\n## ", 1)[0]
        self.assertIn("- 0.5.0", summary)
        entry = text.split("\n## 0.5.0", 1)[1].split("\n## 0.4.1", 1)[0]
        for marker in (
            "--allow-remote",
            "--allowed-origin",
            "rotate-token",
            "--debug",
            "yamcps client",
            "api_version",
            "yamcps.testing",
            "new-plugin",
            "connectors search",
            "doctor",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, entry)

    def test_verbose_flag_is_paired_with_debug(self):
        # yamcps 0.5.0 replaced `serve --verbose` with `--debug`: any mention of the
        # old flag must say which engine it belongs to on the same line.
        for path in guidance_files():
            for line in path.read_text(encoding="utf-8").splitlines():
                if "--verbose" in line:
                    with self.subTest(resource=path.name, line=line):
                        self.assertTrue(re.search(r"--debug|0\.4\.1|0\.5\.0", line))

    def test_removed_commands_are_not_recommended(self):
        for path in guidance_files():
            text = path.read_text(encoding="utf-8")
            with self.subTest(resource=path.name):
                self.assertNotIn("client-config", text)
                self.assertIsNone(re.search(r"--ip (?:0\.0\.0\.0|::)(?! --allow-remote)", text))

    def test_http_recipe_requires_bearer_token(self):
        text = (SKILLS / "extras-develop-plugin/assets/plugin-template.md").read_text(
            encoding="utf-8"
        )
        recipe = text.split("Pour HTTP local", 1)[1].split("Arrêter le serveur", 1)[0]
        self.assertIn("yamcps secrets rotate-token", recipe)
        self.assertIn("Authorization: Bearer", recipe)


if __name__ == "__main__":
    unittest.main()
