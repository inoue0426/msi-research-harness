import json
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch

import broker
from examples.experiment import run


class WorkflowTests(unittest.TestCase):
    def test_pilot_and_replay(self):
        with sqlite3.connect(":memory:") as db:
            run(db, "a", 17, "pilot", 1e-12)
            with self.assertRaises(ValueError):
                run(db, "b", 17, "production", 1e-12)
            report = run(db, "a", 17, "production", 1e-12)
            self.assertTrue(report["passed"])
            self.assertEqual(report, run(db, "a", 17, "production", 1e-12))
            self.assertEqual(db.execute("SELECT count(*) FROM runs").fetchone()[0], 2)

    @patch("broker.ssh")
    def test_monitor(self, ssh):
        for queue, accounting, expected in [
            ("12,RUNNING", "", 2), ("", "12.batch|COMPLETED|0:0", 2),
            ("", "12|FAILED|1:0", 1), ("", "12|COMPLETED|0:0", 0),
            ("", "12|COMPLETED|1:0", 1),
        ]:
            ssh.side_effect = [queue, accounting]
            self.assertEqual(broker.watch({}, "12", 60, 1), expected)

    @patch("broker.ssh")
    def test_retry_and_unknown_receipt(self, ssh):
        cfg = json.loads(Path("broker.example.json").read_text())
        cfg.update(enabled=True, account="test", partition="test", remote_script="/fixed/job")
        req = dict(cpus=1, gpus=0, minutes=2, memory_gb=1)
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE jobs (key TEXT PRIMARY KEY, job TEXT NOT NULL)")
            ssh.side_effect = ["42", "", "42|NODE_FAIL|1:0", "43", "", "42|NODE_FAIL|1:0"]
            self.assertEqual(broker.submit(cfg, req, db), "42")
            self.assertEqual(broker.submit(cfg, req, db, "42"), "43")
            with self.assertRaises(ValueError):
                broker.submit(cfg, req, db, "42")
            ssh.side_effect = TimeoutError()
            req["minutes"] = 3
            with self.assertRaises(TimeoutError):
                broker.submit(cfg, req, db)
            with self.assertRaises(ValueError):
                broker.submit(cfg, req, db)
