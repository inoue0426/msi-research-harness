import json
import unittest
from pathlib import Path
from review import validate

ROOT = Path(__file__).resolve().parents[1]

class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((ROOT / "policy.example.json").read_text())
        self.plan = json.loads((ROOT / "examples/plan.json").read_text())

    def test_example(self):
        self.assertEqual(validate(self.policy, self.plan), [])

    def test_excess_resources(self):
        for key in ("gpus", "minutes", "cpus", "memory_gb"):
            with self.subTest(key=key):
                self.assertTrue(validate(self.policy, dict(self.plan, **{key: 1000})))

    def test_unknown_data(self):
        self.assertTrue(validate(self.policy, dict(self.plan, data_class="restricted")))

    def test_invalid_values(self):
        for value in (True, -1, "1", None):
            self.assertTrue(validate(self.policy, dict(self.plan, gpus=value)))

    def test_no_auto_submission(self):
        self.assertTrue(validate(dict(self.policy, human_submission_required=False), self.plan))

    def test_unknown_fields(self):
        self.assertTrue(validate(self.policy, dict(self.plan, command="anything")))

if __name__ == "__main__":
    unittest.main()
