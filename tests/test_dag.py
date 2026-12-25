import random
import unittest
from pathlib import Path

from branchbudgetatlas import analyze


class DAGInvariant(unittest.TestCase):
    def test_random_topological_closure(self):
        rng = random.Random(12)
        for _ in range(70):
            budget = rng.randrange(20)
            tasks = [
                {
                    "id": str(i),
                    "cost": rng.randrange(6),
                    "priority": rng.randrange(4),
                    "deps": [str(j) for j in range(i) if rng.random() < 0.2],
                }
                for i in range(12)
            ]
            result = analyze({"budget": budget, "tasks": tasks}, Path("."))
            table = {x["id"]: x for x in tasks}
            done = set()
            available = budget
            for item in result["details"]["trace"]:
                task = table[item["task"]]
                options = [
                    x
                    for x in tasks
                    if x["id"] not in done and x["cost"] <= available and set(x["deps"]) <= done
                ]
                expected = min(options, key=lambda x: (-x["priority"], x["id"]))
                self.assertEqual(task, expected)
                done.add(task["id"])
                available -= task["cost"]
                self.assertEqual(item["remaining"], available)
            self.assertFalse(
                any(
                    x["id"] not in done and x["cost"] <= available and set(x["deps"]) <= done
                    for x in tasks
                )
            )
