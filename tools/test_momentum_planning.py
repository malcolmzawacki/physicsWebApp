"""Integration checks for Momentum practice notes and worksheet coverage."""
from pathlib import Path
import sys
import unittest

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from utils.worksheet_ui import MOMENTUM_ACTIVITIES
from utils.session_progress import HISTORY_KEY


class MomentumPlanning(unittest.TestCase):
    @staticmethod
    def keep_direction_unselected(app):
        # AppTest expects a list for the graph's unanswered segmented control.
        for group in app.get("button_group"):
            if group.value is None:
                group.set_value([])

    def test_notes_are_ungraded_and_reset(self):
        for activity in MOMENTUM_ACTIVITIES:
            if activity == "Momentum":  # Checked fields have their own scoring tests.
                continue
            with self.subTest(activity=activity):
                app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30)
                app.session_state.router_section = "Momentum"
                app.session_state.router_activity = activity
                app.run()
                self.assertFalse(app.exception)
                prefix = activity.lower().replace(" ", "_")
                question = app.session_state[prefix + "_question_id"]
                key = f"{prefix}_plan_{question}_0_0"
                self.keep_direction_unselected(app)
                app.text_input(key=key).set_value("draft").run()
                self.assertEqual(app.text_input(key=key).value, "draft")
                self.assertEqual(app.session_state[prefix + "_question_id"], question)
                self.assertFalse(app.session_state.filtered_state.get(HISTORY_KEY))
                if activity in ("Impulse", "Collisions"):
                    self.assertFalse(app.session_state[prefix + "_submitted"])
                    button = prefix + "_new_question"
                else:
                    self.assertFalse(app.session_state.filtered_state.get(prefix + "_checks"))
                    button = f"{prefix}_next_{question}"
                self.keep_direction_unselected(app)
                app.button(key=button).click().run()
                self.assertFalse(app.exception)
                fields = [t for t in app.text_input if "_plan_" in (t.key or "")]
                self.assertTrue(fields)
                self.assertTrue(all(t.key != key and t.value == "" for t in fields))

    def test_every_topic_has_tailored_help_and_a_shorter_reading_option(self):
        from tools.activity_support import worksheet_support
        profiles = worksheet_support()
        self.assertEqual({name for area, name, *_ in profiles if area == "Momentum"},
                         set(MOMENTUM_ACTIVITIES))
        for key, profile in profiles.items():
            if key[0] == "Momentum":
                self.assertNotIn("General", profile[0], key)
                self.assertNotIn("Original", profile[1], key)


if __name__ == "__main__":
    unittest.main()
