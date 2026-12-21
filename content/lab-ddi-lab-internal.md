---
title: Lab DDI: DHCP, DNS and IP management for lab nodes (lab.internal)
section: eve-ng
category: eve-ng
tags: [dnsmasq, dhcp, dns, ddi, kali, docker, s6, eve-ng-pro]
summary: A dnsmasq Docker node for the EVE-NG Pro lab: automatic lab.internal names for every address, DHCP with hostname registration and MAC reservations, and the ddi command.
about: lab DNS/DHCP
created: 2026-12-11T06:00:00Z
updated: 2026-12-21T00:45:00Z
---

Every address in the lab subnet gets a DNS name under lab.internal automatically, so new lab-endpoints and other nodes resolve without adding a record for each one. The same node can also hand out addresses by DHCP, register each client's hostname, and list its leases (steps 8 and 9).

> **Note:** `lab.internal` and the 192.168.100.0/24 addresses throughout are placeholders: replace them with your lab's own domain and subnet in every file and command.

> **Note:** Supporting article for [Deploying LocalStack in EVE-NG Pro](#doc-azure-localstack-eve-ng): this is the DNS server that guide's clients and lab-endpoints rely on.

## How it works

dnsmasq's `synth-domain` option builds a name from each IP address in a range and answers for it, forward and reverse. No record is added per node: any node that takes an address in the subnet is reachable by name at once.

| IP address | Generated name |
| --- | --- |
| 192.168.100.22 | `ip-192-168-100-22.lab.internal` |
| 192.168.100.30 | `ip-192-168-100-30.lab.internal` |
| 192.168.100.41 | `ip-192-168-100-41.lab.internal` |

The main lab-endpoints node keeps its fixed record, so tools that use the default `localhost.localstack.cloud` name still reach 192.168.100.22.

Only one node can own the `localhost.localstack.cloud` names. Point the `address=` line at the emulator you use with the default names, and reserve that node’s address by MAC (`dhcp-host=`, step 8) so a new DHCP lease can’t move it. Reach other lab-endpoints by their own names, such as `http://ip-192-168-100-30.lab.internal:4566`. The `local=/localhost.localstack.cloud/` line beside it keeps IPv6 questions for those names in the lab, so no public CNAME or `awsdns-hostmaster.amazon.com` record comes back.

> **Note:** `local=/lab.internal/` makes the DNS node the only authority for `lab.internal`: lookups for that domain are never forwarded to 1.1.1.1 or 8.8.8.8, even if the name exists on the internet.

## Step 1: Hardcode 192.168.100.253 and the gateway into the kali-dns image

Lab nodes find the DNS server by its address, so it must never change. EVE's Docker node dialog has no static-IP field, so the `kali-dns` image sets its own network at every start: **192.168.100.253/24** as the primary address on eth0, a fixed default gateway (no DHCP), and itself as its resolver.

**1. Find the lab gateway.** On any lab node that still uses DHCP:

```bash
ip route | grep default        # e.g. "default via 192.168.100.1 dev eth0" -> gateway 192.168.100.1
```

**2. Test by hand,** in the running `kali-dns` node's console. Put the real gateway on the first line:

```bash
GW=192.168.100.1     # this lab's gateway, used only inside this node
ip addr add 192.168.100.253/24 dev eth0 2>/dev/null; ip -4 addr show eth0
ip route replace default via $GW dev eth0
ip route | grep default        # default via <gateway> dev eth0
dig @1.1.1.1 kali.org +short   # upstream works: public addresses (the image has no ping)
```

> **Note:** `Operation not permitted` from `ip` means the container can't change its network settings; stop there, because the image approach below can't work either.

**3. Bake it into the image,** on the EVE host. The script runs as an s6 service: it waits for EVE to attach eth0, sets the address, the default route and the resolver, then stays idle. Again, put the real gateway on the first line; `sed` writes it into the script:

```bash
cd ~/eve-kali-dns
GW=192.168.100.1     # this lab's gateway; only written into the kali-dns script below, the EVE host is not changed
cat > lab-ip <<'EOF'
#!/bin/sh
while ! ip link show eth0 >/dev/null 2>&1; do sleep 1; done
ip link set eth0 up
ip -4 addr show dev eth0 | grep -q ' 192.168.100.253/' || ip addr add 192.168.100.253/24 dev eth0
ip route replace default via GATEWAY dev eth0
printf 'nameserver 127.0.0.1\nsearch lab.internal\n' > /etc/resolv.conf
exec sleep infinity
EOF
sed -i "s/GATEWAY/$GW/" lab-ip
grep 'default via' lab-ip       # must show the real gateway, not GATEWAY
cat >> Dockerfile <<'EOF'
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 iputils-ping && rm -rf /var/lib/apt/lists/*
COPY lab-ip /custom-services.d/lab-ip
RUN chmod 755 /custom-services.d/lab-ip
EOF
tail -4 Dockerfile
```

> **Note:** The image is rebuilt in step 3, together with the new lab.conf. Leave DHCP unticked on the node's interface in EVE, so no second address or route is handed out.

## Step 2: Update lab.conf on the EVE host

The DNS node's settings are baked into the `eve-kali-dns` image, so edit them on the EVE host (`root@eve-host`). This replaces the whole file, keeping the existing upstream servers and lab-endpoints record:

```bash
cd ~/eve-kali-dns
cp lab.conf lab.conf.bak
cat > lab.conf <<'EOF'
# Upstream resolvers
no-resolv
server=1.1.1.1
server=8.8.8.8
cache-size=1000
log-queries

# Lab domain: answered here only, never forwarded
domain=lab.internal
local=/lab.internal/

# Automatic names for every address in the lab subnet
synth-domain=lab.internal,192.168.100.0/24,ip-

# Fixed names (synth-domain only creates ip-a-b-c-d names)
host-record=dns.lab.internal,192.168.100.253

# Main lab-endpoints node under its default name
address=/localhost.localstack.cloud/192.168.100.22
local=/localhost.localstack.cloud/
EOF
cat lab.conf
```

## Step 3: Rebuild the image and restart the node

```bash
dc build -t eve-kali-dns:latest .
```

> **Note:** The build ends with `Successfully tagged eve-kali-dns:latest`. The `DEPRECATED: legacy builder` notice is only a warning.

In EVE: **stop** the `kali-dns` node, right-click → **Wipe**, then **start** it. Wiping makes EVE create a new container from the rebuilt image; files changed by hand inside the old container are discarded.

## Step 4: Verify on the DNS node

In the `kali-dns` node's console:

```bash
s6-svstat /run/service/custom-svc-dnsmasq                 # up (pid …)
grep -E 'synth|local=|domain' /etc/dnsmasq.d/lab.conf     # the new lines are in the image
dig @127.0.0.1 ip-192-168-100-22.lab.internal +short           # 192.168.100.22
dig @127.0.0.1 ip-192-168-100-99.lab.internal +short           # 192.168.100.99, even with no node there
dig @127.0.0.1 -x 192.168.100.22 +short                     # ip-192-168-100-22.lab.internal.
dig @127.0.0.1 localhost.localstack.cloud +short          # 192.168.100.22
dig @127.0.0.1 kali.org +short                           # public addresses
```

If `s6-svstat` shows `down (exitcode 1)`, stop the restart loop and run dnsmasq in the foreground to see the error:

```bash
s6-svc -d /run/service/custom-svc-dnsmasq
dnsmasq --test -7 /etc/dnsmasq.d
dnsmasq -k --log-facility=- -7 /etc/dnsmasq.d
```

## Step 5: Point lab nodes at the DNS server

Each node that should use the names needs the DNS node as its resolver and `lab.internal` as its search domain. Set `DNS_IP` to the address from step 1 first, for example `DNS_IP=192.168.100.253`.

**Kali VM (NetworkManager):**

```bash
DNS_IP=192.168.100.253
CON=$(nmcli -g NAME connection show --active | head -1); echo "$CON"
sudo nmcli connection modify "$CON" ipv4.dns "$DNS_IP" ipv4.dns-search lab.internal ipv4.ignore-auto-dns yes
sudo nmcli connection up "$CON"
```

**EVE Docker nodes (lab-endpoints, Kali Docker):** in the node's interface settings in EVE, set the **DNS** field to the DNS node's IP. With DHCP ticked, the lab DHCP hands out its own DNS server and overwrites a hand-edited `/etc/resolv.conf` at the next lease, so the EVE setting is the one that lasts. For a quick test without restarting the node:

```bash
DNS_IP=192.168.100.253
printf 'nameserver %s\nsearch lab.internal\n' "$DNS_IP" > /etc/resolv.conf
```

**Check from any node:**

```bash
getent hosts ip-192-168-100-22                 # short name works through the search domain
dig ip-192-168-100-22.lab.internal +short         # 192.168.100.22
```

## Step 6: Use the names with lab-endpoints, and limits

A new lab-endpoints node is reachable as soon as it has an address. Point the lab-endpoints tools at its generated name:

```bash
aws --endpoint-url http://ip-192-168-100-30.lab.internal:4566 s3 ls
aws configure set default.s3.addressing_style path    # S3 by path, no per-bucket subdomains
```

So that URLs the lab-endpoints return (S3 object URLs, SQS queue URLs) carry the node's name instead of `localhost.localstack.cloud`, set `LOCALSTACK_HOST=ip-192-168-100-30.lab.internal:4566` in that node's image; EVE Pro's Docker dialog has no field for environment variables.

**Second lab-endpoints node.** The `az` CLI reaches the emulator through the `lstk` tool. When `lstk` didn't start the emulator itself, as with an EVE node, its tool proxies take the emulator's address from `LSTK_ENDPOINT_URL` (or `--endpoint-url`). With that lab-endpoints node at 192.168.100.30:

```bash
export LSTK_ENDPOINT_URL=http://ip-192-168-100-30.lab.internal:4566
lstk setup azure                                   # once: registers a LocalStack cloud in an isolated az config
lstk az group create --name rg-lab --location westeurope
lstk az group list
lstk az storage account list
```

To run plain `az` commands against the emulator instead of prefixing them, switch interception on, and off again when done:

```bash
lstk az start-interception
az group list
lstk az stop-interception                          # az talks to the real Azure cloud again
```

> **Note:** lab-endpoints data-plane URLs use names under the default domain, such as `<account>.blob.core.azure.localhost.localstack.cloud:4566`. The `address=/localhost.localstack.cloud/192.168.100.22` line sends all of those to the main lab-endpoints node, so storage, queue and similar data-plane calls work only against that node. Install `az` with `sudo apt install -y azure-cli` and `lstk` as the [LocalStack docs](https://docs.localstack.cloud/azure/integrations/az/) describe; sources: [lstk proxy commands](https://docs.localstack.cloud/aws/developer-tools/running-localstack/lstk/cloud-and-iac-commands/).

Limits of this setup:

| Limit | What to do |
| --- | --- |
| Names follow the IP. If a node gets a different address from DHCP, its name changes too. | Give lab-endpoints static IPs in EVE. |
| `synth-domain` answers the name itself, not subdomains, so S3 virtual-host style (`bucket.s3.<name>`) fails. | Use path style (above), or add one line per instance, e.g. `address=/ip-192-168-100-30.lab.internal/192.168.100.30`. |
| Names are IP-based, not friendly like `lab-endpoints2.lab.internal`. | Let dnsmasq hand out the lab's DHCP leases: it then registers each node's hostname under `lab.internal` automatically. This replaces the EVE NAT cloud's DHCP on that network. |
| `lab.internal` is a placeholder for your lab's domain. | Replace it everywhere with your own domain. A name under `.internal`, which is reserved for private networks, is safest: a real public domain stops lab nodes reaching that domain's websites, because `local=/<domain>/` never forwards it. |

## Step 7: Use the lab names from an external Windows machine

Step 6 runs on whichever machine runs the `aws` or `az` commands. Lab nodes inside EVE already reach the lab subnet; an external Windows machine needs three things first:

| Need | Lab nodes in EVE | External Windows machine |
| --- | --- | --- |
| Route to 192.168.100.0/24 | Already there | Open item: the lab sits behind EVE's NAT |
| `lab.internal` lookups answered by kali-dns | Step 5 | Name Resolution Policy rules (below) |
| `aws`, `az`, `lstk` installed | `apt` | `winget` (below) |

**1. Check the route.** In PowerShell:

```powershell
Test-NetConnection 192.168.100.253 -Port 53
```

> **Note:** `TcpTestSucceeded : True` means Windows reaches the lab. Open question: if it fails, the lab needs to join a network Windows can reach (for example EVE's Management (Cloud0) bridge) or a route through the EVE host; that design is not settled yet.

**2. Send only the lab names to kali-dns.** Windows keeps its normal DNS for everything else. In an administrator PowerShell:

```powershell
Add-DnsClientNrptRule -Namespace ".lab.internal" -NameServers "192.168.100.253"
Add-DnsClientNrptRule -Namespace "localhost.localstack.cloud", ".localhost.localstack.cloud" -NameServers "192.168.100.253"
Resolve-DnsName ip-192-168-100-22.lab.internal        # 192.168.100.22
Resolve-DnsName localhost.localstack.cloud        # 192.168.100.22
```

> **Note:** Skip the second rule if lab-endpoints also run on this Windows machine: it would send those names to the lab instead of to the local emulator. To remove the rules later:

```powershell
Get-DnsClientNrptRule | Remove-DnsClientNrptRule -Force
```

**3. Install the tools and run the step 6 commands.** Install `lstk` as the [LocalStack docs](https://docs.localstack.cloud/azure/integrations/az/) describe. PowerShell sets environment variables with `$env:`:

```powershell
winget install Amazon.AWSCLI
winget install Microsoft.AzureCLI

aws --endpoint-url http://ip-192-168-100-30.lab.internal:4566 s3 ls
$env:LSTK_ENDPOINT_URL = "http://ip-192-168-100-30.lab.internal:4566"
lstk setup azure
lstk az group list
```

## Add a fixed name for a node

The automatic names only take the form `ip-a-b-c-d.lab.internal`, so a node's own name, such as `kali-dns` or `lab-endpoints`, resolves only after a `host-record` line is added for it. Use this for nodes with a static address. The example gives the DNS node the name `dns.lab.internal`.

**1. Quick test, in the `kali-dns` node** (EVE console, prompt `root@kali-dns:~#`). Works at once, but only until the node is wiped:

```bash
echo 'host-record=dns.lab.internal,192.168.100.253' >> /etc/dnsmasq.d/lab.conf
s6-svc -r /run/service/custom-svc-dnsmasq
dig @127.0.0.1 dns.lab.internal +short     # 192.168.100.253
```

**2. Permanent, on the EVE host** (SSH, prompt `root@eve-host:~#`), where the image is built:

```bash
cd ~/eve-kali-dns
echo 'host-record=dns.lab.internal,192.168.100.253' >> lab.conf
dc build -t eve-kali-dns:latest .
```

Then in EVE: stop the `kali-dns` node, **Wipe** it and start it, so it runs from the rebuilt image. Part 2 alone is enough; part 1 only tests the name without a rebuild.

**3. Test from a client node,** for example a lab-endpoints node (prompt `root@lab-endpoints:~#`):

```bash
cat /etc/resolv.conf                 # nameserver 192.168.100.253
ping -c2 dns.lab.internal
```

> **Note:** `Name or service not known` while `/etc/resolv.conf` shows another nameserver means the client doesn't use kali-dns yet; set it up as in step 5. More names follow the same pattern, one line each, for example `host-record=lab-endpoints.lab.internal,192.168.100.30`.

## Step 8: Serve DHCP from the DNS node

The DNS node can hand out addresses as well. Each client that takes a lease is then registered under its own hostname, such as `kali2.lab.internal`, next to its `ip-a-b-c-d` name, because `domain=lab.internal` is already set in lab.conf.

Only one DHCP server may answer on a network. **Symptom:** clients get addresses outside the planned pool, or `/etc/resolv.conf` shows a nameserver other than `192.168.100.253`. Two DHCP servers are answering; turn the other one off for this lab network before going on.

### Find the current DHCP server

On a client that uses DHCP:

```bash
sudo dhclient -v -r eth0 && sudo dhclient -v eth0 2>&1 | grep -E 'DHCPOFFER|DHCPACK'
```

`DHCPOFFER of 192.168.100.x from 192.168.100.Y` names the current server, `Y`. Disable DHCP there for this network.

### Plan the addresses

| Range | Use |
| --- | --- |
| 192.168.100.1 | Gateway |
| 192.168.100.2 – .49 | Fixed addresses (lab-endpoints .22, reservations) |
| 192.168.100.50 – .199 | DHCP pool |
| 192.168.100.253 | DNS/DHCP node (`dns.lab.internal`) |

### Test in the running node

In the DNS node's console:

```bash
cat > /etc/dnsmasq.d/dhcp.conf <<'EOF'
dhcp-range=192.168.100.50,192.168.100.199,255.255.255.0,12h
dhcp-option=option:router,192.168.100.1
dhcp-option=option:dns-server,192.168.100.253
dhcp-option=option:domain-search,lab.internal
dhcp-authoritative
dhcp-sequential-ip
log-dhcp
EOF
dnsmasq --test -7 /etc/dnsmasq.d
s6-svc -r /run/service/custom-svc-dnsmasq
s6-svstat /run/service/custom-svc-dnsmasq        # up (pid …)
```

### Renew a client and check

- **EVE Docker nodes:** keep **DHCP** ticked on the interface, then stop and start the node.
- **Kali VM:** `sudo nmcli connection up "$(nmcli -g NAME connection show --active | head -1)"`

```bash
ip -4 addr | grep inet                  # an address in .50–.199, lowest free first
cat /etc/resolv.conf                    # nameserver 192.168.100.253, search lab.internal
ping -c2 dns.lab.internal
ping -c2 "$(hostname).lab.internal"    # its own name, registered by DHCP
```

### Reserve fixed addresses

Servers such as lab-endpoints keep the same address by MAC reservation. Take the MAC from the leases (step 9) or `ip link` on the node, and replace the example below with it:

```bash
echo 'dhcp-host=aa:bb:cc:dd:ee:22,lab-endpoints,192.168.100.22' >> /etc/dnsmasq.d/dhcp.conf
s6-svc -r /run/service/custom-svc-dnsmasq
```

The node then always gets .22 and the name `lab-endpoints.lab.internal`.

### Make it permanent

On the EVE host, replace the DHCP lines in `~/eve-kali-dns/lab.conf`, rebuild, then stop, **Wipe** and start the node:

```bash
cd ~/eve-kali-dns
cp lab.conf /root/lab.conf.build.bak     # backup outside the build folder
# remove any earlier DHCP block first, so running this twice can't duplicate it (dhcp-host reservations are kept)
sed -i '/^# DHCP$/d; /^dhcp-\(range\|option\|authoritative\|sequential-ip\)/d; /^log-dhcp$/d' lab.conf
cat >> lab.conf <<'EOF'

# DHCP
dhcp-range=192.168.100.50,192.168.100.199,255.255.255.0,12h
dhcp-option=option:router,192.168.100.1
dhcp-option=option:dns-server,192.168.100.253
dhcp-option=option:domain-search,lab.internal
dhcp-authoritative
dhcp-sequential-ip
log-dhcp
EOF
grep -c '^dhcp-range' lab.conf            # 1
dc build -t eve-kali-dns:latest .
```

The lease list starts empty after a wipe; clients request their addresses again.

**Symptom:** clients get no address at all. Watch the DHCP traffic from the EVE host with `dc logs -f --tail 30 <container-id>`: no `DHCPDISCOVER` lines means the requests never reach the node; `DHCPDISCOVER` without `DHCPOFFER` points to the `dhcp-range` not matching the node's subnet.

### Check the range dnsmasq loaded

**Symptom:** leases start at `192.168.100.100` or higher, even though `dhcp-range` starts at `.50`.

On the EVE host, find the node's container by the image it was started from, then read the range from its startup log. `ancestor=` filters miss a container made before the last rebuild, so this checks the image name instead:

```bash
CID=$(for id in $(dc ps -q); do [ "$(dc inspect -f '{{.Config.Image}}' "$id")" = eve-kali-dns:latest ] && echo "$id"; done | head -1)
echo "container: $CID"
dc logs "$CID" 2>&1 | grep 'DHCP, IP range' | tail -1     # DHCP, IP range 192.168.100.50 -- 192.168.100.199, lease time 12h
```

If the log shows `.50 -- .199`, the config is right. Clients renew the address they already hold, and without `dhcp-sequential-ip` dnsmasq picks a new client's address from a hash of its MAC, not the lowest free one. Clear the old leases in the node's console, then renew the clients:

```bash
s6-svc -d /run/service/custom-svc-dnsmasq
: > /var/lib/misc/dnsmasq.leases
s6-svc -u /run/service/custom-svc-dnsmasq
```

Watch the offers on the EVE host; the first renewed client should get `192.168.100.50`:

```bash
dc logs -f --tail 20 "$CID" 2>&1 | grep -E 'DHCPOFFER|DHCPACK'
```

If the log shows `.100 -- .199`, the container is running an older build. Rebuild with the config above, then stop, **Wipe** and start the node.

**Symptom:** `grep -n '^dhcp-range' /etc/dnsmasq.d/*.conf` lists more than one range, or the same DHCP lines appear several times. The DHCP block was appended more than once, and dnsmasq uses every range it reads. In the node's console, keep one copy of each line and a single `.50` range:

```bash
cd /etc/dnsmasq.d
cp lab.conf /root/lab.conf.bak            # never keep backups in /etc/dnsmasq.d
sed -i '/^dhcp-range=/d' lab.conf
awk '!(/^(dhcp-|log-dhcp)/ && seen[$0]++)' lab.conf > /tmp/lab.conf && cat /tmp/lab.conf > lab.conf
echo 'dhcp-range=192.168.100.50,192.168.100.199,255.255.255.0,12h' >> lab.conf
grep -n '^dhcp-\|^log-dhcp' lab.conf      # one of each
dnsmasq --test -7 /etc/dnsmasq.d          # dnsmasq: syntax check OK.
```

Then restart with an empty lease file, as above, and fix `~/eve-kali-dns/lab.conf` on the EVE host with the "Make it permanent" block, which replaces the DHCP block instead of adding another.

### Restart dnsmasq in the node

**Symptom:** `System has not been booted with systemd as init system (PID 1). Can't operate.` from `sudo systemctl restart dnsmasq`.

The DNS node is an EVE Docker node with no systemd; dnsmasq runs as an s6 service. Restart and check it with:

```bash
s6-svc -r /run/service/custom-svc-dnsmasq
s6-svstat /run/service/custom-svc-dnsmasq        # up (pid …)
```

**Symptom:** `dnsmasq: illegal repeated keyword at line 5 of /etc/dnsmasq.d/lab.conf.bak`, and `s6-svstat` shows `down (exitcode 1)`. dnsmasq reads every file in `/etc/dnsmasq.d`, backups included, so a copy of lab.conf there repeats every setting and dnsmasq refuses to start. DNS and DHCP are down until the copy is moved out:

```bash
mv /etc/dnsmasq.d/lab.conf.bak /root/lab.conf.bak
ls /etc/dnsmasq.d/                                   # lab.conf and README only
dnsmasq --test -7 /etc/dnsmasq.d                     # dnsmasq: syntax check OK.
s6-svc -u /run/service/custom-svc-dnsmasq
sleep 2; s6-svstat /run/service/custom-svc-dnsmasq   # up (pid …)
```

## Step 9: Show leases, DNS names and statistics

The `ddi` command (full script in the appendix) puts the node's DHCP and DNS state on one screen. It reads the lab domain from the `domain=` line in the dnsmasq config, so it needs no editing.

| Command | Shows |
| --- | --- |
| `ddi leases` | Each lease: IP, MAC, hostname, expiry, active or expired. Reservations show `never (static)`. |
| `ddi dns` | The DNS lines from the config, then every `host-record` and DHCP-registered name, looked up live and marked `ok` or with the expected IP. |
| `ddi stats` | Cache size, hits, misses and hit rate, plus queries and failures per upstream server. |
| `ddi` | All three. `ddi help` lists the options. |

### Install ddi in the image

Save the appendix script as `~/eve-kali-dns/ddi` on the EVE host, or copy the downloaded file there from Windows with `scp "$env:USERPROFILE\Downloads\ddi" root@<eve-host-ip>:~/eve-kali-dns/`. Then:

```bash
cd ~/eve-kali-dns
sed -i 's/\r$//' ddi                 # strips Windows line endings, if any
head -1 ddi                          # #!/usr/bin/env bash
cat >> Dockerfile <<'EOF'
COPY ddi /usr/local/bin/ddi
RUN chmod 755 /usr/local/bin/ddi
EOF
dc build -t eve-kali-dns:latest .
```

Then stop, **Wipe** and start the node, and run `ddi` in its console or over SSH.

### Without the script

The same information by hand, in the DNS node:

```bash
cat /var/lib/misc/dnsmasq.leases                  # expiry (epoch) · MAC · IP · hostname · client ID
grep -hE '^(domain|local|synth-domain|host-record|address|dhcp-host|dhcp-range)=' /etc/dnsmasq.d/*.conf
dig @127.0.0.1 +short chaos txt cachesize.bind hits.bind misses.bind
dig @127.0.0.1 +short chaos txt servers.bind
```

### Live query and DHCP log

dnsmasq logs to the container's output, so the log is read on the EVE host:

```bash
dc ps --filter ancestor=eve-kali-dns --format '{{.ID}}'
dc logs -f --tail 50 <container-id>
```

Each DNS query shows as `query[A] … from 192.168.100.x`; with `log-dhcp` on, every DHCP request and reply appears too.

**Symptom:** `dig not found: install it with 'apt-get install -y dnsutils'` from `ddi dns` or `ddi stats`. The image lacks `dnsutils`; add it to the `apt-get install` line in the Dockerfile and rebuild.

## Appendix: the ddi script

Save as `~/eve-kali-dns/ddi` on the EVE host (step 9). It is read-only: it shows state and changes nothing.

```bash
#!/usr/bin/env bash
# ddi - show DHCP leases, DNS names and dnsmasq stats on the lab DNS/DHCP node.
#
# Usage:
#   ddi leases     DHCP leases: IP, MAC, hostname, expiry
#   ddi dns        DNS names: config records plus DHCP-registered names, checked live
#   ddi stats      dnsmasq cache and upstream-server statistics
#   ddi all        all three (default)
#   ddi help       this text
#
# Settings (environment variables, all optional):
#   DDI_LEASES     lease file             (default /var/lib/misc/dnsmasq.leases)
#   DDI_CONF_DIR   dnsmasq config folder  (default /etc/dnsmasq.d)
#   DDI_DOMAIN     lab domain             (default: the domain= line in the config)
#   DDI_SERVER     DNS server to query    (default 127.0.0.1)

set -u

LEASES="${DDI_LEASES:-/var/lib/misc/dnsmasq.leases}"
CONF_DIR="${DDI_CONF_DIR:-/etc/dnsmasq.d}"
SERVER="${DDI_SERVER:-127.0.0.1}"

if [ -t 1 ]; then BOLD=$'\e[1m'; DIM=$'\e[2m'; RED=$'\e[31m'; GREEN=$'\e[32m'; RESET=$'\e[0m'
else BOLD=""; DIM=""; RED=""; GREEN=""; RESET=""; fi

conf_lines() {
  # Prints dnsmasq config lines matching the given option names (no comments).
  local pattern="$1"
  [ -d "$CONF_DIR" ] || return 0
  grep -hE "^(${pattern})=" "$CONF_DIR"/*.conf 2>/dev/null
}

domain() {
  if [ -n "${DDI_DOMAIN:-}" ]; then echo "$DDI_DOMAIN"; return; fi
  conf_lines 'domain' | head -1 | cut -d= -f2 | cut -d, -f1
}

heading() { printf '\n%s%s%s\n' "$BOLD" "$1" "$RESET"; }

need_dig() {
  if ! command -v dig >/dev/null 2>&1; then
    echo "${RED}dig not found: install it with 'apt-get install -y dnsutils'${RESET}" >&2
    return 1
  fi
}

cmd_leases() {
  heading "DHCP leases  ($LEASES)"
  if [ ! -s "$LEASES" ]; then
    echo "${DIM}No leases yet (file missing or empty). Is DHCP enabled in dnsmasq?${RESET}"
    return 0
  fi
  local now; now=$(date +%s)
  printf '%-16s %-18s %-24s %-20s %s\n' "IP" "MAC" "HOSTNAME" "EXPIRES" "STATUS"
  awk '{print $3, $2, $4, $1}' "$LEASES" | sort -t. -k1,1n -k2,2n -k3,3n -k4,4n |
  while read -r ip mac host exp; do
    [ "$host" = "*" ] && host="(no name)"
    local when status
    if [ "$exp" = "0" ]; then
      when="never (static)"; status="${GREEN}active${RESET}"
    else
      when=$(date -d "@$exp" '+%F %T' 2>/dev/null || echo "$exp")
      if [ "$exp" -gt "$now" ]; then status="${GREEN}active${RESET}"; else status="${RED}expired${RESET}"; fi
    fi
    printf '%-16s %-18s %-24s %-20s %s\n' "$ip" "$mac" "$host" "$when" "$status"
  done
  echo "${DIM}$(wc -l < "$LEASES") lease(s)${RESET}"
}

cmd_dns() {
  local dom; dom=$(domain)
  heading "DNS configuration  ($CONF_DIR)"
  local cfg; cfg=$(conf_lines 'domain|local|synth-domain|host-record|address|dhcp-host|dhcp-range|server')
  if [ -n "$cfg" ]; then echo "$cfg"; else echo "${DIM}No matching lines found.${RESET}"; fi

  need_dig || return 0

  heading "Fixed names (host-record), resolved now"
  local found=0
  while IFS= read -r line; do
    found=1
    local rec="${line#host-record=}"
    local name="${rec%%,*}"; local want="${rec##*,}"
    local got; got=$(dig +short @"$SERVER" "$name" A | tail -1)
    if [ "$got" = "$want" ]; then mark="${GREEN}ok${RESET}"; else mark="${RED}expected $want${RESET}"; fi
    printf '%-32s %-16s %s\n' "$name" "${got:-(no answer)}" "$mark"
  done < <(conf_lines 'host-record')
  [ $found -eq 0 ] && echo "${DIM}None configured.${RESET}"

  heading "Names registered through DHCP${dom:+ (.$dom)}, resolved now"
  if [ ! -s "$LEASES" ]; then
    echo "${DIM}No leases.${RESET}"
  elif [ -z "$dom" ]; then
    echo "${DIM}No domain= line in the config and DDI_DOMAIN not set.${RESET}"
  else
    found=0
    while read -r exp mac ip host id; do
      [ "$host" = "*" ] && continue
      found=1
      local fqdn="$host.$dom"
      local got; got=$(dig +short @"$SERVER" "$fqdn" A | tail -1)
      if [ "$got" = "$ip" ]; then mark="${GREEN}ok${RESET}"; else mark="${RED}expected $ip${RESET}"; fi
      printf '%-32s %-16s %s\n' "$fqdn" "${got:-(no answer)}" "$mark"
    done < "$LEASES"
    [ $found -eq 0 ] && echo "${DIM}No client sent a hostname.${RESET}"
  fi
}

cmd_stats() {
  need_dig || return 0
  heading "dnsmasq statistics  (server $SERVER)"
  local size hits misses
  size=$(dig +short @"$SERVER" chaos txt cachesize.bind | tr -d '"')
  hits=$(dig +short @"$SERVER" chaos txt hits.bind | tr -d '"')
  misses=$(dig +short @"$SERVER" chaos txt misses.bind | tr -d '"')
  printf '%-14s %s\n' "Cache size:" "${size:-?}" "Cache hits:" "${hits:-?}" "Cache misses:" "${misses:-?}"
  if [[ "$hits" =~ ^[0-9]+$ && "$misses" =~ ^[0-9]+$ ]] && [ $((hits + misses)) -gt 0 ]; then
    printf '%-14s %s%%\n' "Hit rate:" "$((100 * hits / (hits + misses)))"
  fi
  heading "Upstream servers  (address#port  queries  failures)"
  local servers; servers=$(dig +short @"$SERVER" chaos txt servers.bind | tr -d '"')
  if [ -n "$servers" ]; then echo "$servers" | tr ' ' '\n' | awk 'NF' | paste - - - | awk '{printf "%-22s %8s %9s\n", $1, $2, $3}'
  else echo "${DIM}No answer: is dnsmasq running on $SERVER?${RESET}"; fi
}

usage() { sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; }

case "${1:-all}" in
  leases) cmd_leases ;;
  dns)    cmd_dns ;;
  stats)  cmd_stats ;;
  all)    cmd_leases; cmd_dns; cmd_stats ;;
  help|-h|--help) usage ;;
  *) echo "Unknown command: $1" >&2; usage >&2; exit 2 ;;
esac
```

## Appendix: ARP table and DHCP leases on the DNS/DHCP node

Cisco's `show arp` is `ip neigh` on Linux, and `show ip dhcp binding` is the dnsmasq lease file, or `ddi leases`. Run these in the `kali-dns` node's console; `eth0` is its lab LAN interface.

| Cisco IOS | Linux (`kali-dns` node) |
| --- | --- |
| `show arp` | `ip neigh show` |
| `show ip arp 192.168.100.20` | `ip neigh show 192.168.100.20` |
| `clear arp` | `ip neigh flush dev eth0` |
| `show ip dhcp binding` | `ddi leases` |

### Show the ARP table

```bash
ip -4 neigh show dev eth0      # IPv4 neighbours on the lab LAN
arp -n                         # same table, old net-tools format
cat /proc/net/arp              # raw kernel table, always available
```

`REACHABLE` means confirmed recently, `STALE` means known but not checked lately, and `FAILED` means no reply. The table lists only hosts this node has talked to recently.

**Symptom:** `bash: arp: command not found`. The image has no net-tools; use `ip neigh`, or add `net-tools` to the `apt-get install` line in the Dockerfile (Step 1).

### Match ARP entries to DHCP leases

```bash
cat /var/lib/misc/dnsmasq.leases   # expiry (epoch) · MAC · IP · hostname · client ID
```

The same MAC in both lists means the client holds a lease and is answering now. **Symptom:** a client is in `ddi leases` but `ip neigh` shows `FAILED` for its address. The client is off, or it is on another network segment.

### Find hosts that aren't in the table yet

```bash
apt-get update && apt-get install -y arp-scan
arp-scan --interface=eth0 --localnet     # sweeps 192.168.100.0/24
```

A package installed in the console is gone after a Wipe. To keep `arp-scan`, add it to the `apt-get install` line in the Dockerfile (Step 1).

### Lease files on other Linux DHCP servers

| DHCP server | Lease file | Command |
| --- | --- | --- |
| dnsmasq (Debian/Ubuntu, this lab) | `/var/lib/misc/dnsmasq.leases` | `cat` the file, or `ddi leases` |
| dnsmasq (RHEL/Rocky) | `/var/lib/dnsmasq/dnsmasq.leases` | `cat` the file |
| ISC dhcpd (Debian/Ubuntu) | `/var/lib/dhcp/dhcpd.leases` | `dhcp-lease-list` |
| ISC dhcpd (RHEL/Rocky) | `/var/lib/dhcpd/dhcpd.leases` | `less` the file |
| Kea | `/var/lib/kea/kea-leases4.csv` | `column -s, -t < /var/lib/kea/kea-leases4.csv` |

Sources: [dnsmasq(8) man page, Debian](https://manpages.debian.org/trixie/dnsmasq-base/dnsmasq.8.en.html) (`--synth-domain`, `--local`, `--domain`).
