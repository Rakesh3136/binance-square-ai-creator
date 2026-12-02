import tempfile
import unittest
from pathlib import Path

from src.nic_skills import build_skill_context, discover_skills, load_skill


class NicSkillsTests(unittest.TestCase):
    def test_discovers_and_loads_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "sample-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                "---\nname: sample-skill\ndescription: A test skill\n---\nDo careful work.",
                encoding="utf-8",
            )
            skills = discover_skills(tmp)
            self.assertEqual([s.name for s in skills], ["sample-skill"])
            self.assertEqual(load_skill("sample-skill", tmp).instructions, "Do careful work.")
            self.assertIn("Do careful work.", build_skill_context(["sample-skill"], tmp))

    def test_rejects_path_traversal(self):
        with self.assertRaises(ValueError):
            load_skill("../secrets")

    def test_ignores_invalid_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "bad-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text("not frontmatter", encoding="utf-8")
            self.assertEqual(discover_skills(tmp), [])

    def test_context_budget_is_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "long-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                "---\nname: long-skill\ndescription: Long\n---\n" + "x" * 200,
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                build_skill_context(["long-skill"], tmp, max_chars=20)


if __name__ == "__main__":
    unittest.main()
