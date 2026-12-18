"""Check optional Dynamics notes on routed practice pages and in the catalog."""
from pathlib import Path
import sys
import unittest

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class PlanningTests(unittest.TestCase):
    def test_planning_does_not_submit_or_follow_a_question(self):
        for activity, prefix, button in (
            ("Tension", "tension", "new_question"),
            ("Center of Mass", "com", "new_question"),
            ("Inclined Planes", "incline", "new_question"),
            ("Atwood Machines", "atwood", "new_question"),
            ("Centripetal Force", "centripetal_force", "new_question"),
        ):
            with self.subTest(activity=activity):
                app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30)
                app.session_state.nav_level = "advanced"
                app.session_state.router_section = "Dynamics"
                app.session_state.router_activity = activity
                app.run()
                self.assertFalse(app.exception)
                question = app.session_state[prefix + "_question_id"]
                key = f"{prefix}_plan_{question}_0_0"
                app.text_input(key=key).set_value("draft").run()
                self.assertEqual(app.text_input(key=key).value, "draft")
                self.assertFalse(app.session_state[prefix + "_submitted"])
                self.assertEqual(app.session_state[prefix + "_question_id"], question)
                app.button(key=f"{prefix}_{button}").click().run()
                self.assertFalse(app.exception)
                fields = [t for t in app.text_input if "_plan_" in (t.key or "")]
                self.assertTrue(fields)
                self.assertTrue(all(t.key != key and t.value == "" for t in fields))

    def test_centripetal_shortcut(self):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30)
        app.session_state.nav_level = "advanced"
        app.session_state.router_section = "Dynamics"
        app.session_state.router_activity = "Centripetal Force"
        app.run()
        app.button(key="worksheet_shortcut_Centripetal Force").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key="forces_worksheet_activity").value, "Centripetal Force")

    def test_all_dynamics_topics_have_dedicated_organizers(self):
        from tools.activity_support import worksheet_support
        from utils.worksheet_ui import FORCES_ACTIVITIES
        profiles = worksheet_support()
        self.assertEqual({name for area, name, *_ in profiles if area == "Dynamics"},
                         set(FORCES_ACTIVITIES))
        for key, profile in profiles.items():
            if key[0] == "Dynamics":
                self.assertNotIn("General", profile[0], key)
                self.assertNotIn("Original", profile[1], key)


if __name__ == "__main__":
    unittest.main()
