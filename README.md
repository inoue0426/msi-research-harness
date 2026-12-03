# MSI Research Harness

Minimal, reusable starter for AI-assisted research with Codex or Claude Code and Minnesota Supercomputing Institute (MSI).

**Experimental community template; not an official UMN/MSI product.** Start with public or explicitly approved data only. Confirm university policy before sending research content to an AI service.

## Quick start

1. Clone this template into a dedicated local workspace, ideally a separate OS account or VM. Copy only approved project code and synthetic/public data into it.
2. Start Codex or Claude Code in that workspace with sandboxing and per-command approval enabled. Do not use unrestricted modes. Do not expose SSH keys, agent sockets, API credentials, host home directories or other projects to the agent. Review the installed client's current sandbox settings.
3. Use your normal MSI SSH login and Duo authentication **outside the agent session**. Create a dedicated project directory in your authorized MSI storage. Transfer reviewed files manually using your normal MSI workflow.
4. On MSI, review slurm/smoke.sbatch, set your authorized account/partition if required, then run `sbatch slurm/smoke.sbatch` yourself. Monitor with `squeue -u "$USER"` and inspect the job log. No GPU required for this smoke test.
5. Return only reviewed, non-sensitive metrics and logs to the agent for analysis. Record code revision, parameters, job ID and results.

## Security boundary

AGENTS.md and CLAUDE.md are instructions, not security boundaries. The local sandbox does not constrain remote jobs. Even a fixed SSH wrapper cannot safely isolate arbitrary Python or Slurm scripts running as your normal user. Do not grant an agent direct SSH, credentials, or unattended submission in this starter. Ask MSI about supported separate execution identities or isolation before enabling remote autonomy. A container alone is insufficient if sensitive directories or sockets are mounted.

Use the example policy as a human-reviewed checklist; it is not an enforced quota. Actual limits must be enforced by administrators or a trusted broker. Do not bypass MFA. Never compute on login nodes.

## Files

- AGENTS.md / CLAUDE.md: shared operating rules
- policy.example.json: conservative pilot defaults
- slurm/smoke.sbatch: CPU-only synthetic example
- review.py: offline resource-plan validator (not a security sandbox)
- tests/test_review.py: validator tests

Run locally: `python3 -m unittest discover -s tests`.
Validate the example plan: `python3 review.py policy.example.json examples/plan.json`.

MSI documentation: https://userdocs.msi.umn.edu/
UMN AI guidance: https://it.umn.edu/services-technologies/resources/artificial-intelligence-appropriate-use

To reuse, enable Settings > General > Template repository in GitHub, or clone/copy the files into a new project.
