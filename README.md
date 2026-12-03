# MSI Research Harness v0.2

Community starter, not an official UMN/MSI product. Local agent autonomy with a separate trusted HPC broker. Use only data approved for the selected AI service.

## Quick start

Install Docker and create a **dedicated** project directory containing only approved files (including AGENTS.md and CLAUDE.md). Do not mount your home directory, Docker socket, SSH agent, credentials, other projects, or sensitive data. Inspect the project for secrets and nested mounts first.

Run `bash launch.sh /path/to/project codex` or replace codex with claude. Authenticate using the client's supported login flow inside the container; temporary authentication state disappears on exit. Client versions are currently unpinned: review and pin before production. Container network access is enabled for AI service access; approved project contents may be transmitted. The container can read its own system files and write temporary files, but only the project is intentionally mounted from the host. Docker is not an absolute security guarantee. Keep Docker updated and consider a separate VM for higher assurance. Linux host file ownership may need adjustment; do not make sensitive files world-writable.

## Agate workflow

1. Consult https://userdocs.msi.umn.edu/ and https://it.umn.edu/services-technologies/resources/artificial-intelligence-appropriate-use for current access and AI rules. Confirm unattended submissions with MSI. Never bypass Duo. Configure an authorized SSH alias (agate) using MSI's current instructions; authenticate as the operator. BatchMode fails if interaction is needed.
2. Independently review and install a fixed Slurm script in an authorized MSI project directory, outside agent-writable paths. The supplied smoke.sbatch is CPU-only. Set actual approved account and partition; GPU scripts require a suitable reviewed workload and partition.
3. Copy broker.py and broker.example.json into a trusted operator-only directory, **outside the agent mount**; set enabled=true only after review. Keep ledger there too. Do not expose SSH credentials to the agent.
4. Agent creates requests like examples/request.json. A trusted operator can process them with `python3 broker.py /trusted/config.json /trusted/ledger.db submit /project/requests/request.json`. For monitoring use `python3 broker.py /trusted/config.json /trusted/ledger.db status JOBID`. These operations need no per-job interaction after authorization and a valid SSH session. An external operator-managed scheduler may invoke the broker; no watcher is installed in v0.2.
5. Return reviewed non-sensitive results to the project. Agent analyzes and iterates locally.

The broker permits only a fixed script and numeric resource parameters; duplicate requests and lifetime submission count are tracked in SQLite. A failed or uncertain submission consumes a reservation until manual reconciliation. No arbitrary remote commands, file transfers, cancellation or auto-retry. This is intentionally limited, not a remote filesystem sandbox. Remote code runs with the operator's MSI permissions. Never execute agent-written remote code automatically under that identity. Full autonomous code deployment requires MSI-approved isolation (separate identity or equivalent). A Slurm resource request is not a hard institutional quota; site limits apply. Do not run compute on login nodes.

## Validation

`python3 -m unittest discover -s tests`

The original review.py and policy.example.json remain an offline advisory plan checker, not enforced quotas. Docker and MSI integration require live validation before production. No MSI credentials or data are included.

## Reuse

Copy this repository or enable GitHub Settings > General > Template repository. Use separate project workspaces and trusted broker configurations per project.
