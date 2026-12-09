#!/bin/sh
# Assemble the Space repo (Dockerfile + README with Space metadata) and upload it with the hf CLI.
# Usage: sh deploy/push_space.sh <hf-user>/<space-name>
# Needs: `hf auth login` done once. The LLM key is set as a Space secret, never uploaded.
set -e
SPACE="$1"; [ -n "$SPACE" ] || { echo "usage: $0 <user>/<space>"; exit 1; }
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STAGE="$(mktemp -d)"
mkdir -p "$STAGE/mock-tools" "$STAGE/agent" "$STAGE/deploy"
cp "$ROOT/Dockerfile.deploy" "$STAGE/Dockerfile"
cp "$ROOT/deploy/space-README.md" "$STAGE/README.md"
cp "$ROOT/deploy/start.sh" "$STAGE/deploy/start.sh"
cp "$ROOT/mock-tools/app.py" "$ROOT/mock-tools/requirements.txt" "$STAGE/mock-tools/"
cp -r "$ROOT/mock-tools/data" "$STAGE/mock-tools/data"
cp "$ROOT/agent/requirements.txt" "$STAGE/agent/"
cp -r "$ROOT/agent/app" "$STAGE/agent/app"
cp -r "$ROOT/agent/seed" "$STAGE/agent/seed"
[ -d "$ROOT/agent/web_dist" ] && cp -r "$ROOT/agent/web_dist" "$STAGE/agent/web_dist"
find "$STAGE" -name "__pycache__" -type d -prune -exec rm -rf {} +
hf repo create "$SPACE" --repo-type space --space-sdk docker --exist-ok 2>/dev/null || true
hf upload "$SPACE" "$STAGE" . --repo-type space --commit-message "deploy $(git -C "$ROOT" rev-parse --short HEAD)"
echo "Uploaded. URL: https://huggingface.co/spaces/$SPACE"
