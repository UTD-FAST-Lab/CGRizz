#!/usr/bin/env bash
# Start the CGRizz runner container, or run one command in it:
#   experiments/docker/run.sh                                  # interactive shell
#   experiments/docker/run.sh python experiments/replicate.py check
#
# CGRizz launches its JCG containers through the host's Docker, and the host resolves their
# bind mounts. So the repository is mounted at the same absolute path as on the host, and the
# container runs as the host user (files it writes stay yours).
set -euo pipefail

REPO="$(cd "$(dirname "$0")/../.." && pwd)"
IMAGE="${CGRIZZ_IMAGE:-cgrizz}"
SOCK=/var/run/docker.sock

args=(--rm -i --init
      --user "$(id -u):$(id -g)" --group-add "$(stat -c %g "$SOCK")"
      -v "$SOCK:$SOCK"
      -v "$REPO:$REPO" -w "$REPO")
[ -t 0 ] && [ -t 1 ] && args+=(-t)

# Claude credentials: an API key, or a Claude Code login in ~/.claude
[ -n "${ANTHROPIC_API_KEY:-}" ] && args+=(-e ANTHROPIC_API_KEY)
[ -d "$HOME/.claude" ] && args+=(-v "$HOME/.claude:/home/cgrizz/.claude")
[ -f "$HOME/.claude.json" ] && args+=(-v "$HOME/.claude.json:/home/cgrizz/.claude.json")

# Maven cache shared with the host, so test-case builds don't download everything each time
mkdir -p "$HOME/.m2"
args+=(-v "$HOME/.m2:/home/cgrizz/.m2")

# Data and results outside the repository (same path inside the container)
for v in CGRIZZ_DATA CGRIZZ_RESULTS; do
  if [ -n "${!v:-}" ]; then
    mkdir -p "${!v}"
    args+=(-e "$v" -v "${!v}:${!v}")
  fi
done

exec docker run "${args[@]}" "$IMAGE" "$@"
