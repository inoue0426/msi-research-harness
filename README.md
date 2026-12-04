# AI research harness for laboratory workstations

Run Claude Code or Codex on a persistent Linux workstation, record the evidence behind each experiment, and send approved workloads to Slurm. A laptop is only the terminal. This community template includes an MSI example for the University of Minnesota. A local LLM and workstation GPU are optional.

```mermaid
flowchart TD
  L["Researcher via SSH"] --> W["Workstation / tmux"]
  W --> A["Native or container agent"]
  A --> P["Approved project and run records"]
  P --> R["Operator reviews request"]
  R --> B["Trusted broker and private ledger"]
  B --> S["MSI login / Slurm scheduler"]
  S --> C["Allocated compute node"]
  R --> G["Bounded workstation compute"]
  C --> O["Operator reviews outputs"]
  G --> O
  O --> P
```

## Try a synthetic experiment

Use Git and Python 3.9+ on a laptop or workstation. In a checkout containing this guide, run:

```sh
python3 -m unittest discover -s tests
python3 review.py policy.example.json examples/plan.json
python3 examples/experiment.py pilot
python3 examples/experiment.py production
```

The pilot compares a known affine transformation with a constant baseline, a cyclically shifted control and an equivalent implementation. Both stages print a JSON report and persist it in `results/experiments.sqlite`. Replaying a stage retrieves the same report. This tests the workflow on synthetic data.

| Guide | Decision or task |
|---|---|
| [Deployment](docs/deployment.md) | Choose native or container, install, size and recover the workstation |
| [Research protocol](docs/research.md) | Set an objective, define controls, stop and hand off results |
| [MSI operations](docs/msi.md) | Submit a fixed workload, interpret monitoring and reconcile failures |
| [Security policy](SECURITY.md) | Isolate accounts, classify data, review changes and report exposure |
| [Architecture briefing (PDF)](docs/ai-research-infrastructure.pdf) | Discuss resources and rollout with a PI or administrator |

**Inherited capabilities.** Offline plan checker, shared agent instructions, CPU Slurm smoke test, Docker launcher and fixed-script broker with a private SQLite reservation ledger.

**In this update.** Native setup, rootless Podman option, configurable container caps, reusable image selection, synthetic pilot-to-production workflow, bounded accounting monitor and one operator-invoked infrastructure retry.

**Future work.** Cross-project scheduling, pinned image releases, remote metric collection and reboot supervision. The initial deployment uses manual restart and operator-reviewed transfer of HPC summaries.
