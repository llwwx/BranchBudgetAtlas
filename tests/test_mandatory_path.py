"""Regressions for mandatory path."""

import json
import unittest
from pathlib import Path

from branchbudgetatlas import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="mandatory_path"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class MandatoryPathTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("mandatory_path.report"))
        self.assertEqual(data, example())

    def test_priority_inversion_and_legacy_order(self):
        data = example()
        self.assertFalse(analyze(dict(data, plan_mode="priority"), ROOT)["ok"])
        got = analyze(data, ROOT)
        self.assertTrue(got["ok"])
        self.assertEqual([r["task"] for r in got["details"]["trace"]], ["root", "b"])

    def test_diamond_charges_shared_prerequisite_once(self):
        data = example()
        tasks = data["tasks"]
        tasks[0]["required"] = False
        tasks.append(
            {"id": "finish", "deps": ["a", "b"], "cost": 2, "priority": -5, "required": True}
        )
        tasks.append({"id": "extra", "deps": [], "cost": 10, "priority": 99})
        for budget in (0, 9, 10, 11):
            got = analyze(dict(data, budget=budget), ROOT)
            self.assertEqual(got["summary"]["required_cost"], 10)
            self.assertEqual(got["summary"]["shortfall"], max(10 - budget, 0))
            self.assertEqual(got["ok"], budget >= 10)
            self.assertEqual(got["details"]["required_closure"], ["a", "b", "finish", "root"])

    def test_no_mandatory_tasks_preserves_priority(self):
        data = example()
        for task in data["tasks"]:
            task["required"] = False
        got = analyze(data, ROOT)
        self.assertEqual(got["summary"]["required_cost"], 0)
        self.assertEqual(got["details"]["trace"][-1]["task"], "a")
        self.assertEqual(got, analyze(dict(data, tasks=list(reversed(data["tasks"]))), ROOT))

    def test_invalid_mode_and_cycle(self):
        data = example()
        with self.assertRaises(ValueError):
            analyze(dict(data, plan_mode=None), ROOT)
        data["tasks"][0]["deps"] = ["b"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            analyze(data, ROOT)
