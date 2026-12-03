#!/usr/bin/env bash
set -euo pipefail
[[ $# == 2 ]] || { echo 'Usage: bash launch.sh PROJECT_DIR codex|claude'; exit 2; }
project="$(cd "$1" && pwd -P)"
case "$2" in codex|claude) ;; *) exit 2;; esac
[[ "$project" != / && "$project" != "$HOME" && "$project" != /Users && "$project" != /home ]] || { echo 'Use a dedicated project directory'; exit 2; }
[[ "$project" != *,* ]] || exit 2
docker build -t msi-research-agent "$(cd "$(dirname "$0")" && pwd)"
docker run --rm -it --init --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 256 --memory 4g --cpus 2 \
  --tmpfs /tmp:rw,nosuid,nodev,mode=1777 \
  --mount "type=bind,source=$project,target=/workspace" \
  --workdir /workspace --entrypoint /bin/sh msi-research-agent \
  -c 'mkdir -p "$HOME"; exec "$1"' agent "$2"
