#!/usr/bin/env bash
# Downloads the open model, checks its fingerprint, and serves it on this machine with llama.cpp.
set -euo pipefail
FILE="$MODEL_DIR/model.gguf"
mkdir -p "$MODEL_DIR"
[ -f "$FILE" ] || curl -fsSL --retry 3 -o "$FILE" "$MODEL_URL"
echo "$MODEL_SHA256  $FILE" | sha256sum -c -
docker run -d --name llm -p 127.0.0.1:8080:8080 -v "$MODEL_DIR:/models:ro" "$LLAMA_IMAGE" \
  -m /models/model.gguf --alias "$MODEL" --host 0.0.0.0 --port 8080 -c 4096 -np 1 --jinja --reasoning-budget 0 --temp 0
for _ in $(seq 60); do curl -fs http://127.0.0.1:8080/health && exit 0; sleep 3; done
docker logs llm | tail -60; exit 1
