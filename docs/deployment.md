# Workstation deployment

Assume an always-on Linux workstation with SSH access, individual accounts and persistent storage. Inventory cores, RAM, disk quota, GPU/VRAM, driver and reboot policy. Cloud model inference happens at the provider. Client processes, build tools, tests, indexing and analysis still consume host resources.

| Decision | Native | Container |
|---|---|---|
| Setup | Git, Python, tmux and an approved CLI | Host tools plus Docker or rootless Podman |
| Host files visible | All files readable by the agent account | Dedicated project bind mount; inspect nested mounts |
| Limits | Managed systemd slice, disk quota | CPU, RAM, PID and tmpfs caps; host quota for bind mount |
| Reproduction | Record OS, CLI and locked Python environment | Record immutable image ID and source revision |
| Good first fit | Dedicated account with approved files | Multiple projects or narrower host visibility |

## Native installation

1. Have IT provision Git, Python 3.9+, venv, tmux and openssh-client. Install an approved version of one CLI under an unprivileged agent account. Record its version. [Claude Code setup](https://code.claude.com/docs/en/setup) · [Codex CLI](https://developers.openai.com/codex/cli/).
2. Keep the operator's SSH credentials, private broker and ledger under a different OS identity. Use individual researcher logins and separate agent accounts or VMs where project-only access is required. Native CLI rules alone cannot isolate readable files.
3. SSH into the workstation. In the approved project run `python3 -m venv .venv`, activate it and install locked project dependencies. Start `tmux new -s research`, then `codex` or `claude`. Copy AGENTS.md and CLAUDE.md into new projects. Keep client permission checks enabled.
4. Detach with Ctrl-b d and reconnect with `tmux attach -t research`. Verify logout survival under the site's session policy. After a reboot start a fresh session and read the handoff. Queued jobs have their own Slurm lifecycle.

## Container installation

From a trusted checkout run `bash launch.sh /absolute/approved/project codex`. Substitute `claude` as needed. Prefix with `HARNESS_ENGINE=podman` for rootless Podman. Launch inside workstation tmux. Check cgroup enforcement, ownership, nested mounts and provider egress. The project bind mount persists. The read-only image and temporary home keep credentials out of the project; authenticate again after relaunch. Never mount a home directory, SSH agent, private keys or the engine socket.

The image build resolves upstream clients at build time. Review a build, record its immutable ID with `docker image inspect --format '{{.Id}}' msi-research-agent` (or Podman equivalent), and set HARNESS_IMAGE to that ID for subsequent launches. Archive the reviewed image privately for off-host recovery. On SELinux hosts ask IT to provision an appropriately labeled project directory.

## Capacity planning

Illustrative admission budgets in GB, not benchmark results. Agent envelope includes subprocesses. Reserve covers the OS, services and operating margin. The last column of memory is available for separately scheduled local computation; datasets, workers and models determine actual peaks.

| RAM | Reserve | Agent envelope | Local compute ceiling | Starting scenario |
|---:|---:|---:|---:|---|
| 16 | 8 | 1 x 4 | 4 | Edit, tiny pilot; offload larger work |
| 32 | 12 | 1 x 4 | 16 | Recommended single-project trial |
| 64 | 16 | 2 x 4 | 40 | Admit a second measured project |
| 128 | 32 | 4 x 4 | 80 | Shared analysis with quotas |
| 256 | 64 | 8 x 4 | 160 | Check CPU, I/O and VRAM bottlenecks |

Start with one agent capped at 2 CPUs, 4 GiB and zero GPUs. Configure HARNESS_CPUS and HARNESS_MEMORY per launch. Measure idle, indexing, tests and pilot peaks separately with engine stats or cgroup memory.peak; check swap and free memory. Native deployments can enforce MemoryMax, CPUQuota and TasksMax in an administrator-managed systemd slice. Sum limits across projects before admission. A bind mount needs a host filesystem quota. Begin the synthetic trial with a 10 GiB project quota; size later quotas from inputs, intermediates, outputs and backup copies.

Keep local compute in a separate process or compute container. Assign one identified GPU to a pilot, check VRAM with nvidia-smi, and serialize access under one operator. For a reviewed compute image, Docker supports scoped device exposure with `--gpus device=0`; a configured rootless Podman CDI installation can use `--device nvidia.com/gpu=0`. Validate driver/toolkit support locally. Visibility does not cap VRAM. Route larger runs and concurrent sweeps to Slurm.

## Storage and recovery

Use persistent project storage for manifests and results and a private local filesystem for each operator ledger. Back up SQLite using its backup API or a consistent offline copy. Keep raw logs private. Recover active job IDs from the ledger and reconcile with scheduling and accounting before accepting new work. Test terminal disconnect, container teardown and a workstation reboot. Document who restores backups and how much progress may be lost.
