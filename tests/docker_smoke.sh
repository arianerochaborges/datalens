#!/usr/bin/env bash
# Validate the demo runtime of a built image using the Compose security settings.
set -euo pipefail

image=${1:-datalens-history-local}
container=$(docker run --rm -d --read-only --tmpfs /tmp:size=64m \
    --cap-drop ALL --security-opt no-new-privileges \
    --publish 127.0.0.1::4200 "$image")
trap 'docker stop "$container" >/dev/null || true' EXIT
address=$(docker port "$container" 4200/tcp)
base_url="http://$address"

# The published port can accept connections before Uvicorn responds.
health=$(curl --silent --show-error --fail --max-time 5 --retry 8 --retry-delay 1 \
    --retry-all-errors "$base_url/api/v1/health")
python3 -c 'import json, sys; assert json.loads(sys.argv[1]) == {"status": "ok"}' "$health"
curl --silent --show-error --fail "$base_url/api/v1/ready" |
    python3 -c 'import json, sys; assert json.load(sys.stdin) == {"status": "ok"}'
curl --silent --show-error --fail "$base_url/" |
    python3 -c 'import sys; assert "<app-root" in sys.stdin.read()'
curl --silent --show-error --fail "$base_url/api/v1/analyze" \
    -H 'Content-Type: application/json' \
    -d '{"data":"YSxiCjEsMgo=","ext":"csv","compact":true}' |
    python3 -c 'import json, sys; result = json.load(sys.stdin); assert result["total"] == 1 and result["headers"] == ["a", "b"]'
printf '%s\n' 'Container health, application and analysis verified'
