# MSI operator guide

Start with one researcher, one immutable CPU smoke workload and one outstanding job. Confirm account, partition, wall time, GPU syntax, allocation limits, MFA and permission for unattended use with MSI. Login nodes handle access and scheduler calls. Run heavy work and large installs inside allocations. [MSI node roles](https://userdocs.msi.umn.edu/compute/cluster_info.html) · [Batch HPC](https://msi.umn.edu/computing/batch-hpc).

1. Under the operator identity, configure an authorized SSH alias, verify its host key from a trusted source, and authenticate using the institution's MFA process. The broker uses BatchMode and disables agent forwarding. Reauthenticate interactively when needed.
2. Install a reviewed, fixed copy of slurm/smoke.sbatch in a protected remote directory. Review all imported code, data paths, working directory, environment and output permissions. Use absolute paths. Keep scripts, dependencies and directories outside agent write access. Record revision and checksum. Output is written relative to the submission directory unless the script sets an absolute output path.
3. Copy broker.py and broker.example.json into an operator-only directory (0700, umask 077). Set alias, script, account, partition and budgets, then enable. Use one ledger per immutable workload and keep it across restarts. Submit only a validated **operator-owned copy** of a request, never a path or symlink controlled by an agent. For the first test use examples/request.json and max_gpus=0.
4. In the trusted directory run the commands below. Replace JOBID with the numeric receipt. Adjust poll interval to site guidance.

```sh
python3 broker.py config.json ledger.db submit request.json
python3 broker.py config.json ledger.db watch JOBID --interval 120 --polls 30
```

Watch prints JSON observations. Exit 0 means scheduler completion and zero exit code, 1 means terminal failure, and 2 means the poll budget expired without a decisive result. SSH errors also stop observation; consult diagnostics. When a job leaves squeue, the monitor checks the exact allocation row in sacct. Missing rows may reflect accounting delay. Inspect the private output for the smoke test's expected sum 500500. Export only the reviewed summary.

## Admission, retry and recovery

- Each ledger reserves before submission, blocks duplicate resource requests and enforces a lifetime attempt count. Its key covers resources only. Keep a fixed reviewed workload, input, seed and revision for each ledger. Changing requested resources can change the key; the operator must also check scientific identity across ledgers. Never change parameters solely to bypass deduplication.
- The broker enforces per-request limits. For the initial pilot serialize admission under one operator, one active job and one GPU maximum across all project ledgers. Check pending and running jobs and unresolved reservations before authorizing another submission. Use scheduler-enforced account/QoS limits before opening concurrent submission to multiple operators. No cross-project quota service is included.
- For a confirmed NODE_FAIL or PREEMPTED attempt, check that partial outputs can be safely resumed or attempt-isolated. An operator may run `python3 broker.py config.json ledger.db retry request.json --original-job JOBID` once with the original immutable configuration and request. The retry consumes another budget slot. A second retry or an unknown outcome is rejected. Never automatically replay an ambiguous submission.
- If SSH times out after submission, the ledger may say pending even when Slurm accepted the job. Pause admission; match user, time, workload and scheduler records. Retain audit evidence. If the match remains ambiguous, stop and consult the operator. An expired MFA session needs a human login. An OOM or timeout needs resource diagnosis and a revised approved protocol. Cancellation or deletion needs operator review.
- Do not enable a GPU partition until a reviewed script exercises the chosen GPU and a pilot validates the allocation. No watcher daemon, automatic file transfer or arbitrary remote code deployment is installed. [Slurm accounting](https://slurm.schedmd.com/sacct.html).
