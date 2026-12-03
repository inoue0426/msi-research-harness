"""Offline advisory resource-plan validation; never executes jobs."""
import argparse
import json
from pathlib import Path

LIMITS = {"gpus": "max_gpus_per_job", "minutes": "max_minutes",
          "cpus": "max_cpus_per_job", "memory_gb": "max_memory_gb"}

def validate(policy, plan):
    if not isinstance(policy, dict) or not isinstance(plan, dict):
        return ["policy and plan must be JSON objects"]
    errors = []
    if policy.get("human_submission_required") is not True:
        errors.append("human submission must remain required")
    allowed = policy.get("allowed_data_classes")
    if not isinstance(allowed, list) or not allowed or any(
        x not in ("public", "synthetic", "approved") for x in allowed
    ):
        errors.append("invalid allowed data classes")
    elif plan.get("data_class") not in allowed:
        errors.append("data class not allowed")
    for key, limit in LIMITS.items():
        value, maximum = plan.get(key), policy.get(limit)
        minimum = 0 if key == "gpus" else 1
        if type(maximum) is not int or maximum < minimum:
            errors.append(f"invalid policy limit: {limit}")
        elif type(value) is not int or not minimum <= value <= maximum:
            errors.append(f"{key} must be integer in [{minimum}, {maximum}]")
    if not isinstance(plan.get("experiment"), str) or not plan["experiment"].strip():
        errors.append("experiment description required")
    if set(plan) - (set(LIMITS) | {"experiment", "data_class"}):
        errors.append("unknown plan fields")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy", type=Path)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        errors = validate(json.loads(args.policy.read_text()), json.loads(args.plan.read_text()))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Invalid input: {exc}\n")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print("Plan within advisory limits; human review and submission still required.")

if __name__ == "__main__":
    main()
