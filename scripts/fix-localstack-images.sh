#!/bin/bash
# fix-localstack-images.sh: make LocalStack images start as EVE-NG Pro Docker nodes.
# For each image it:
#   1. Replaces a relative entrypoint (e.g. docker-entrypoint.sh) with its absolute path,
#      which EVE's /eve-net-gate requires (otherwise: "Failed to start node (12)").
#   2. Bakes in LOCALSTACK_AUTH_TOKEN, because EVE Pro's Docker node has no Docker options field.
# Usage: bash fix-localstack-images.sh '<auth-token>' [image ...]
# Azure and Snowflake images need their own license assigned in LocalStack's Users & Licenses page.
# localstack-aws:latest is a LOCAL tag (not on Docker Hub). Create it first:
#   dc tag localstack/localstack:latest localstack-aws:latest
# Never commit a real token: pass it on the command line.

TOKEN="${1:?usage: $0 <auth-token> [image ...]}"; shift
IMAGES=("$@")
[ ${#IMAGES[@]} -eq 0 ] && IMAGES=(localstack-aws:latest localstack/localstack-azure:latest localstack/snowflake:latest localstack/localstack:latest)

# 'dc' is only an interactive alias on EVE, so define it for the script
dc() { docker -H=tcp://127.0.0.1:4243 "$@"; }

fix_image() {
  local img="$1" ep first abs newep
  echo "=== $img"
  if ! dc image inspect "$img" >/dev/null 2>&1; then
    echo "  not found locally, pulling..."
    dc pull "$img" || { echo "  SKIP: pull failed"; return; }
  fi

  ep=$(dc image inspect "$img" --format '{{json .Config.Entrypoint}}')
  echo "  current entrypoint: $ep"
  if [ "$ep" = "null" ] || [ "$ep" = "[]" ]; then
    echo "  SKIP: image has no entrypoint; check .Config.Cmd by hand"; return
  fi

  first=$(dc image inspect "$img" --format '{{index .Config.Entrypoint 0}}')
  case "$first" in
    /*) abs="$first" ;;
    *)  abs=$(dc run --rm --entrypoint sh "$img" -c "command -v '$first'" 2>/dev/null | tr -d '\r') ;;
  esac
  if [ -z "$abs" ]; then echo "  SKIP: could not find '$first' inside the image"; return; fi

  newep=$(printf '%s' "$ep" | python3 -c 'import json,sys; e=json.load(sys.stdin); e[0]=sys.argv[1]; print(json.dumps(e))' "$abs")
  echo "  new entrypoint:     $newep"

  dc rm -f ls-tmp >/dev/null 2>&1
  dc create --name ls-tmp "$img" >/dev/null
  dc commit \
    --change "ENTRYPOINT $newep" \
    --change "ENV LOCALSTACK_AUTH_TOKEN=$TOKEN" \
    ls-tmp "$img" >/dev/null
  dc rm ls-tmp >/dev/null

  dc image inspect "$img" --format '  result entrypoint: {{json .Config.Entrypoint}}'
  dc image inspect "$img" --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -q '^LOCALSTACK_AUTH_TOKEN=' \
    && echo "  token: set" || echo "  token: MISSING"
}

for img in "${IMAGES[@]}"; do fix_image "$img"; done
echo "Done. In EVE: wipe each node, connect eth0 to a cloud with internet access, then start it."
