---
title: Running LocalStack on EVE-NG Pro (Docker nodes)
section: eve-ng
category: eve-ng
logo: assets/localstack-1.png
tags: [localstack, docker, eve-ng-pro, aws, azure, snowflake]
summary: Fix "Failed to start node (12)" and license exit code 55 so LocalStack images run as EVE-NG Pro Docker nodes.
about: LocalStack
created: 2026-11-30T07:20:00Z
updated: 2026-11-30T08:05:00Z
---

## Overview

A stock LocalStack image fails as an EVE-NG Pro Docker node for three separate reasons, and all three must be fixed before the node stays up:

1. **Relative entrypoint.** EVE replaces every image's entrypoint with `/eve-net-gate` and passes the original command in `EVE_REAL_ARGV`, which must be an absolute path. LocalStack ships `ENTRYPOINT ["docker-entrypoint.sh"]`, so EVE refuses to create the container: `Failed to start node (12)`.
2. **No way to pass the auth token.** EVE Pro's Docker node dialog has no Docker options field, so `LOCALSTACK_AUTH_TOKEN` must be baked into the image. Without a valid token LocalStack exits with code 55 (`License activation failed`).
3. **No internet on the node.** EVE starts containers with `--net=none` and attaches only lab interfaces. LocalStack activates its license online at every start, so eth0 must sit on a cloud network with internet access **and get an address** — tick **DHCP** on the interface, or set a static IP, gateway and DNS.

The fix is a rebuilt image (absolute entrypoint + token) plus a node on a network with internet access. Tested on LocalStack 2026.11.1.

## Prerequisites

- EVE-NG Pro on bare metal, with root SSH to the EVE host. All commands below run there.
- `dc` is EVE's alias for `docker -H=tcp://127.0.0.1:4243` (EVE's own Docker daemon). Inside scripts, define it yourself; aliases don't expand.
- A LocalStack account at [app.localstack.cloud](https://app.localstack.cloud) (free Hobby tier works for AWS).
- An auth token from the **Auth Tokens** page.
- A license **assigned to yourself** on the **Users & Licenses** page. A valid token with no assigned license still fails activation.
- For `localstack/localstack-azure`: an Azure license assigned to you. Without Azure access, that image exits with code 55 even with a correct token.
- For `localstack/snowflake`: a license with Snowflake access assigned to you (a trial or paid plan). Same code-55 failure without it.

## Step 1 — Pull the images

```bash
dc pull localstack/localstack:latest
dc tag localstack/localstack:latest localstack-aws:latest   # local alias used in the lab
dc pull localstack/localstack-azure:latest   # only if you need Azure
dc pull localstack/snowflake:latest          # only if you need Snowflake
dc images | grep -i localstack
```

The images live in EVE's Docker daemon, not the host's default one, so always use `dc`.

## Step 2 — Rebuild one image (manual)

Rebuild from the original image every time, so a bad value from an earlier attempt never carries over.

**2a. Find the entrypoint's absolute path inside the image.** The script lives inside the image, not on the EVE host, so `ls /usr/local/bin` on the host won't show it.

```bash
dc inspect localstack/localstack:latest --format '{{json .Config.Entrypoint}}'
dc run --rm --entrypoint sh localstack/localstack:latest -c 'command -v docker-entrypoint.sh'
# expected: /usr/local/bin/docker-entrypoint.sh
```

**2b. Commit a new image with the absolute entrypoint and the token.**

```bash
dc rm -f ls-tmp 2>/dev/null
dc create --name ls-tmp localstack/localstack:latest
dc commit \
  --change 'ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]' \
  --change 'ENV LOCALSTACK_AUTH_TOKEN=ls-YOUR-TOKEN' \
  ls-tmp eve-localstack:latest
dc rm ls-tmp
```

Repeat `--change 'ENV NAME=value'` for other settings (e.g. `SERVICES=s3,sqs,dynamodb`).

**2c. Verify.** Each Env line must end in a bare `$`; `^M$` or quote marks mean a bad paste.

```bash
dc inspect eve-localstack:latest --format '{{json .Config.Entrypoint}}'
dc inspect eve-localstack:latest --format '{{range .Config.Env}}{{println .}}{{end}}' | grep LOCALSTACK | cat -A
```

## Step 3 — Rebuild several images (script)

The script ([scripts/fix-localstack-images.sh](https://github.com/ws360/LabTime/blob/main/scripts/fix-localstack-images.sh)) does Step 2 for each image: it finds the entrypoint's absolute path inside that image (the Azure and Snowflake images may not use `/usr/local/bin`), keeps any extra entrypoint arguments, bakes in the token, and fixes the image **in place under its own tag**. Paste the whole block into the EVE host's shell:

```bash
cat > /root/fix-localstack-images.sh <<'EOF'
#!/bin/bash
# Make LocalStack images start as EVE-NG Pro Docker nodes:
#  - absolute entrypoint (EVE /eve-net-gate requirement)
#  - LOCALSTACK_AUTH_TOKEN baked in (EVE Pro has no Docker options field)
TOKEN="${1:?usage: $0 <auth-token> [image ...]}"; shift
IMAGES=("$@")
[ ${#IMAGES[@]} -eq 0 ] && IMAGES=(localstack-aws:latest localstack/localstack-azure:latest localstack/snowflake:latest localstack/localstack:latest)

dc() { docker -H=tcp://127.0.0.1:4243 "$@"; }   # 'dc' alias doesn't exist inside scripts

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
  dc commit --change "ENTRYPOINT $newep" --change "ENV LOCALSTACK_AUTH_TOKEN=$TOKEN" ls-tmp "$img" >/dev/null
  dc rm ls-tmp >/dev/null
  dc image inspect "$img" --format '  result entrypoint: {{json .Config.Entrypoint}}'
  dc image inspect "$img" --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -q '^LOCALSTACK_AUTH_TOKEN=' \
    && echo "  token: set" || echo "  token: MISSING"
}

for img in "${IMAGES[@]}"; do fix_image "$img"; done
echo "Done. In EVE: wipe each node, connect eth0 to a cloud with internet access, then start it."
EOF
```

Run it with `bash` (no `chmod` needed). Keep the token in single quotes:

```bash
# default list: localstack-aws, localstack/localstack-azure, localstack/snowflake, localstack/localstack
bash /root/fix-localstack-images.sh 'ls-YOUR-TOKEN'

# or only specific images
bash /root/fix-localstack-images.sh 'ls-YOUR-TOKEN' localstack/snowflake:latest
```

Each image should report a `result entrypoint` with a full path and `token: set`. A `SKIP` line names what to check by hand. `localstack-aws:latest` is a local tag, not on Docker Hub: create it first (Step 1) or the script skips it.

## Step 4 — Test the image outside EVE

This runs the image on Docker's default network, which reaches the internet through the EVE host. It proves the image, token and license before EVE's networking is involved.

```bash
dc run --rm localstack-aws:latest      # Ctrl+C to stop; use any image you fixed
```

Pass when the log shows `Successfully requested and activated new license` and ends with `Ready.` The `Docker not available` line is expected (see Limitations). If this fails with code 55, the problem is the token or license, not EVE.

## Step 5 — Configure the EVE node

1. **Add the node:** Add Node → Docker → the image you fixed (e.g. `localstack-aws:latest` or `localstack/snowflake:latest`). Give it 2 vCPU and at least 2048 MB RAM.
2. **Connect eth0 to a cloud with internet access**: Management/Cloud0 (bridged to your LAN) or the NAT cloud. An internal lab segment alone won't work.
3. **Give eth0 an address — tick DHCP on the interface.** This is the setting most often missed: with DHCP unchecked and no static address, the node has no IP, the license check fails, and LocalStack exits with code 55 even though Step 4 passed. If the cloud has no DHCP server, leave DHCP off and set a static IP, gateway and DNS instead (e.g. `192.168.x.50/24` plus your LAN gateway).
4. **Optional sanity check:** put another node (e.g. Kali) on the same cloud and run `curl -sI https://api.localstack.cloud`. If that fails, fix the cloud/bridge first.
5. **Wipe the node, then start it.** Always wipe after rebuilding an image or changing interface settings; an unwiped node reuses its old container (`existing gated container ... (update only)` in the log).

Need it on an isolated lab segment too? Add a second interface for that and keep eth0 on the internet cloud.

## Step 6 — Verify

**On the EVE host** (the container is named `<lab-uuid>-0-<node-id>`):

```bash
dc ps -a | grep -i local
dc logs <lab-uuid>-0-<node-id> 2>&1 | tail -15     # expect "activated new license" ... "Ready."
dc inspect <lab-uuid>-0-<node-id> --format '{{.Image}}'   # must match the image's Id below
dc inspect localstack-aws:latest --format '{{.Id}}'
```

**From your PC or another lab node:**

```bash
curl http://<node-ip>:4566/_localstack/info        # "is_license_activated": true

export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=us-east-1
aws --endpoint-url http://<node-ip>:4566 s3 mb s3://labtest
aws --endpoint-url http://<node-ip>:4566 s3 ls
```

## Troubleshooting

EVE's side is logged in `/opt/unetlab/data/Logs/unl_wrapper.txt`; LocalStack's own errors only appear in `dc logs <lab-uuid>-0-<node-id>`.

| Symptom | Where it shows | Cause | Fix |
| --- | --- | --- | --- |
| `Failed to start node (12)` + `docker effective argv0 not absolute: docker-entrypoint.sh` | unl_wrapper.txt | Relative entrypoint | Step 2 or 3 |
| `cannot resolve docker effective argv` with no argv0 line | unl_wrapper.txt | Image name/tag not present, or no entrypoint | `dc images`; re-pull, re-run Step 3 |
| Node starts, then stops in seconds | UI; `dc ps -a` shows Exited | LocalStack exited; see `dc logs` | Rows below |
| `exit code 55 — License activation failed … credentials … invalid` | dc logs | Token missing, wrong, or no license assigned (Azure/Snowflake need their own) | Check Env with `cat -A`; assign license in Users & Licenses; Step 4 test |
| Step 4 reaches `Ready.` but EVE node still exits 55 | dc logs | Node has no address or no route to the license server — most often **DHCP not ticked** on eth0 | Step 5: tick DHCP (or set static IP, gateway, DNS), wipe, start |
| Changes don't take effect | `existing gated container … (update only)`, or container image Id differs from the tag's Id | Node not wiped | Wipe, then start |
| A local tag (e.g. `localstack-aws`) still fails after fixing `localstack/localstack` | dc logs | A tag points at one build; fixing the source image doesn't update it | Re-run the script on the tag, or `dc tag eve-localstack:latest localstack-aws:latest` |
| `chmod: cannot access '/tmp/admin'` | unl_wrapper.txt | Harmless noise | None |
| `yaml_parse_file() … line 15, column 3` | unl_wrapper.txt | A malformed YAML file read by init.php (likely a custom template) | `sed -n 55,70p /opt/unetlab/html/includes/init.php` to find the file; fix indentation |

## Limitations and maintenance

- **No Lambda, ECS or EKS.** `Docker not available` means LocalStack can't spawn its own containers inside an EVE node. S3, SQS, SNS, DynamoDB, IAM/STS and similar work. For Lambda, run LocalStack with Docker Compose inside an Ubuntu QEMU node instead.
- **Wipe = empty LocalStack.** Buckets, queues and tables live only in the container; keep your setup in a script or Terraform and re-run it.
- **Internet at every start.** License activation happens on each boot, so eth0 must stay on the internet cloud with DHCP (or a static address).
- **`dc pull` undoes the fix** for images fixed in place (`localstack/localstack`, `localstack/localstack-azure`, `localstack/snowflake`). After pulling, re-tag `localstack-aws` (Step 1) and re-run Step 3.
- **Token rotation.** The token is stored in the image on the EVE host. After generating a new one on the Auth Tokens page, re-run Step 2 or 3 and wipe the nodes.
- **Clean up dangling layers** after several rebuilds: `dc image prune -f`.

## Sources

- [LocalStack: Auth Token](https://docs.localstack.cloud/getting-started/auth-token/)
- [LocalStack: Users and Licenses](https://docs.localstack.cloud/user-guide/web-application/users-and-licenses)
- [LocalStack: move to a single image (March 2026)](https://blog.localstack.cloud/localstack-single-image-next-steps/)
