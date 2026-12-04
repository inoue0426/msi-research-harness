# A reviewable research cycle

Copy this protocol into an approved project before starting a study.

| Field | Record before computing |
|---|---|
| Question | Hypothesis, population, intervention, expected falsifying observation |
| Inputs | Approved data class, version/digest, license, split unit and leakage check |
| Comparisons | Simple baseline, negative control, paired seeds and metrics |
| Correctness | Independent reference, tolerances, finite values, shape and unit checks |
| Budget | Wall time, CPU, RAM, GPU, disk, maximum attempts and deadline |
| Decision | Pilot acceptance, production size, stopping rule, reviewer and permitted actions |

For the supplied fixture, the hypothesis is that two expressions for an affine function agree within a configurable absolute tolerance. The constant predictor tests whether input values matter. Rotating the predictions breaks correspondence while preserving the distribution. The pilot has 64 samples, production has 4,096. Both comparisons must beat their controls and the maximum error must meet the bound. Use `--seed` and `--tolerance` consistently across stages.

1. Commit reviewed inputs and code or record private data version identifiers. Run unit tests. Use the offline checker for resource planning; its legacy policy requires human submission. The separately enabled broker can execute previously authorized requests.
2. Run the pilot. Inspect its error and both controls. A failing check ends the cycle. A passing pilot unlocks production only for the same revision, seed, tolerance and Python version. The tiny local fixture completes in one SQLite transaction. Do not hold a database transaction open during a real HPC workload.
3. Review the production JSON report. The stored next action is the handoff. Replaying the same stage prints it again. For real studies add environment digest, data fingerprint, split, job IDs, uncertainty estimates and artifact locations. Avoid sending raw patient records to an agent.
4. Stop on acceptance, deadline, exhausted budget, failed correctness, data ambiguity or inconclusive scheduler state. Record evidence, failure class, attempted remedies, remaining budget and one next action. Never reinterpret a scheduler exit code as scientific validation.
