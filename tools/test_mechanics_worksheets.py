"""Worksheet direction boundaries and alternate wording for Kinematics and Dynamics."""
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docx import Document

from utils.worksheet_ui import ACTIVITIES, generate_sections, render_document


def section(activity, kind, level="Standard"):
    return generate_sections([(activity, kind, level, "mixed", 2)])[0]


class MechanicsText(unittest.TestCase):
    def test_force_directions_and_options(self):
        for activity in ("Change of State", "Force and Motion Matching"):
            kind = ACTIVITIES[activity]().get_problem_types()[0]
            group = section(activity, kind)
            doc = Document(io.BytesIO(render_document([group], "None", False)))
            self.assertEqual(sum("Select all" in p.text for p in doc.paragraphs), 1)
            for p, block in zip(group["problems"], doc.tables):
                self.assertNotIn("Select all", p["question"])
                choices = p["worksheet_parts"][0]["choices"]
                self.assertEqual(len(choices), 4)
                text = block.cell(0, 0).tables[0].cell(0, 0).text
                for choice in choices:
                    self.assertIn(choice, text)

    def test_kinematics_directions(self):
        for name, kind, cue in (
            ("Distance & Displacement", "One Dimensional", "net displacement"),
            ("Relative Motion", "Combined", "positive"),
            ("Constant Motion", "Combined Constant Motion", "average velocity"),
            ("Projectiles", "Type 2", "launch height"),
        ):
            group = section(name, kind, "Hard")
            self.assertIn(cue, group["section_instructions"])
            for p in group["problems"]:
                self.assertNotIn(cue, p["question"])
                self.assertNotIn("What is the", p["question"])
                self.assertNotIn("It lands at the same height", p["question"])
                if name == "Constant Motion":
                    self.assertEqual(p["simple_question"].count("Leg "), 3)

    def test_projectile_givens(self):
        for kind in ("Type 1", "Type 2", "Type 3"):
            for level in ("Easy", "Medium", "Hard"):
                for p in section("Projectiles", kind, level)["problems"]:
                    for value in p["diagram_data"]["givens"].values():
                        self.assertIn(str(value), p["simple_question"])
                    self.assertIn("Find the", p["simple_question"])

    def test_newton_friction(self):
        group = section("Newton's Second Law", "Newton's Second Law", "Medium")
        self.assertIn("level ground", group["section_instructions"])
        for p in group["problems"]:
            self.assertNotIn("level ground", p["question"])
            self.assertIn("Find the net force", p["simple_question"])
            for value in p["extras"]["force_plan"]["given"].values():
                self.assertIn(f"{value:.2f}", p["simple_question"])

    def test_linear_motion_uses_only_given_fields(self):
        group = section("Accelerated Motion", "No Time", "Hard")
        for p in group["problems"]:
            simple = p["simple_question"]
            self.assertNotIn("Time =", simple)
            fields = p["extras"]["setup"]["fields"]
            self.assertEqual(simple.count(" = "), sum(f["status"] == "given" for f in fields.values()))
            self.assertIn("Find the", simple)


if __name__ == "__main__":
    unittest.main()
