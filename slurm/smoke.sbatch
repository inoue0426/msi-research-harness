#!/bin/bash
#SBATCH --job-name=msi-smoke
#SBATCH --time=00:05:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --output=slurm-%j.out
set -euo pipefail
echo "Synthetic CPU smoke test"
hostname
awk 'BEGIN { for(i=1;i<=1000;i++) s+=i; print "sum=" s; if(s!=500500) exit 1 }'
