"""Reproducible synthetic pilot, production check and durable JSON handoff."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import sqlite3
import subprocess
import sys


def run(db, revision, seed, stage, tolerance):
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")
    protocol = json.dumps([revision, seed, tolerance, sys.version.split()[0]])
    key = hashlib.sha256(protocol.encode()).hexdigest()
    db.execute("CREATE TABLE IF NOT EXISTS runs "
               "(protocol TEXT, stage TEXT, report TEXT, PRIMARY KEY(protocol, stage))")
    with db:
        db.execute("BEGIN IMMEDIATE")
        def lookup(phase):
            row = db.execute("SELECT report FROM runs WHERE protocol=? AND stage=?",
                             (key, phase)).fetchone()
            return json.loads(row[0]) if row else None
        previous = lookup(stage)
        if previous:
            return previous
        if stage == "production" and not (lookup("pilot") or {}).get("passed"):
            raise ValueError("run a passing pilot under the same protocol first")
        n = 64 if stage == "pilot" else 4096
        rng = random.Random(seed)
        x = [rng.uniform(-1, 1) for _ in range(n)]
        labels = [1 + 2*v for v in x]
        preds = [1 + v + v for v in x]
        def mse(values):
            return math.fsum((a-b)**2 for a, b in zip(values, labels)) / n
        metrics = {"candidate": mse(preds), "baseline": mse([1]*n),
                   "control": mse(preds[1:] + preds[:1]),
                   "max_error": max(abs(a-b) for a, b in zip(labels, preds))}
        passed = (metrics["max_error"] <= tolerance and
                  metrics["candidate"] < min(metrics["baseline"], metrics["control"]))
        report = dict(stage=stage, revision=revision, python=sys.version.split()[0],
                      seed=seed, samples=n, tolerance=tolerance, metrics=metrics,
                      passed=passed, next_action=("review failure" if not passed else
                          "run production" if stage == "pilot" else "stop and review report"))
        db.execute("INSERT INTO runs VALUES (?,?,?)", (key, stage, json.dumps(report)))
        return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["pilot", "production"])
    p.add_argument("--seed", type=int, default=17)
    p.add_argument("--tolerance", type=float, default=1e-12)
    args = p.parse_args()
    script = Path(__file__).resolve()
    root = script.parent.parent
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    committed = subprocess.check_output(["git", "show", head + ":examples/experiment.py"], cwd=root)
    if committed != script.read_bytes():
        p.error("commit experiment changes before running")
    out = root / "results"
    out.mkdir(exist_ok=True)
    with sqlite3.connect(out / "experiments.sqlite") as db:
        report = run(db, head, args.seed, args.stage, args.tolerance)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
