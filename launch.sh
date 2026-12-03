#!/usr/bin/env bash
set -euo pipefail
[[ $# == 2 ]] || { echo 'Usage: bash launch.sh PROJECT_DIR codex|claude'; exit 2; }
project="$(cd "$1" && pwd -P)"
case "$2" in codex|claude) ;; *) exit 2;; esac
[[ "$project" != / && "$project" != "$HOME" && "$project" != /Users && "$project" != /home ]] || { echo 'Use a dedicated project directory'; exit 2; }
[[ "$project" != *,* ]] || exit 2
engine=${HARNESS_ENGINE:-docker}
case "$engine" in
  docker) identity=(--user "$(id -u):$(id -g)") ;;
  podman)
    [[ "$("$engine" info --format '{{.Host.Security.Rootless}}')" == true ]] || exit 2
    identity=(--userns=keep-id --user "$(id -u):$(id -g)") ;;
  *) echo 'Choose docker or rootless podman'; exit 2 ;;
esac
[[ "$(id -u)" != 0 ]] || { echo 'Use an unprivileged account'; exit 2; }
if [[ "$engine" == docker && "$("$engine" info --format '{{json .SecurityOptions}}')" == *rootless* ]]; then
  identity=(--user 0:0) # maps to invoking unprivileged host user
fi
image=${HARNESS_IMAGE:-}
if [[ -z "$image" ]]; then
  "$engine" build -t msi-research-agent "$(cd "$(dirname "$0")" && pwd)"
  image=msi-research-agent
fi
"$engine" run "${identity[@]}" --rm -it --init --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 256 --memory "${HARNESS_MEMORY:-4g}" --cpus "${HARNESS_CPUS:-2}" \
  --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=512m \
  --mount "type=bind,source=$project,target=/workspace" \
  --workdir /workspace --entrypoint /bin/sh "$image" \
  -c 'mkdir -p "$HOME"; exec "$1"' agent "$2"
