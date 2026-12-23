import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from converter import load_kb_file
from engine import backward_chaining, evaluate_condition, forward_chaining

RULES = {
    "rules": [
        {"id": "R1", "if": ["a", "b"], "then": "c"},
        {"id": "R2", "if": ["c"], "then": "d"},
    ],
}


def run(generator, answer=False):
    """Va jusqu'au résultat en répondant `answer` à chaque question."""
    event, reply = next(generator), None
    while event["type"] != "result":
        reply = answer if event["type"] == "ask" else None
        event = generator.send(reply)
    return event


class EngineTest(unittest.TestCase):
    def test_conditions(self):
        self.assertTrue(evaluate_condition({"any": ["x", "a"]}, {"a"}))
        self.assertFalse(evaluate_condition({"all": ["x", "a"]}, {"a"}))
        self.assertTrue(evaluate_condition({"not": "x"}, {"a"}))

    def test_forward_chaining(self):
        result = run(forward_chaining(RULES, {"a", "b"}, "d"))
        self.assertTrue(result["success"])
        self.assertEqual(result["fired"], 2)
        self.assertFalse(run(forward_chaining(RULES, {"a"}, "d"))["success"])

    def test_backward_chaining_asks_for_missing_facts(self):
        self.assertTrue(run(backward_chaining(RULES, {"a"}, "d"), answer=True)["success"])
        self.assertFalse(run(backward_chaining(RULES, {"a"}, "d"), answer=False)["success"])

    def test_every_scenario_is_proved_both_ways(self):
        kb = load_kb_file(str(ROOT / "knowledge_base.json"))
        self.assertEqual(len(kb["scenarios"]), 99)
        for scenario in kb["scenarios"]:
            with self.subTest(scenario["name"]):
                for method in (forward_chaining, backward_chaining):
                    self.assertTrue(run(method(kb, set(scenario["facts"]), scenario["goal"]))["success"])


if __name__ == "__main__":
    unittest.main()
