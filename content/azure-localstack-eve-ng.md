---
title: LocalStack for Azure on EVE-NG Pro
section: CloudCave
category: CloudCave
logo: assets/localstack-1.png
tags: [localstack, azure, az-cli, lstk, dnsmasq, docker, sysbox, eve-ng-pro]
summary: Drive a LocalStack for Azure node in EVE-NG Pro with the Azure CLI from Windows, WSL and lab nodes: lab DNS, lstk setup, and storage with Docker-in-Docker.
about: LocalStack
created: 2026-11-30T07:00:00Z
updated: 2026-12-23T19:55:00Z
---

## Overview

This guide turns a working `localstack/localstack-azure` node in EVE-NG Pro into an Azure emulator you can drive with the Azure CLI from three places: a Windows machine outside the lab, WSL on that machine, and Ubuntu and Kali nodes inside the lab.

The hard part is DNS, not LocalStack. The emulator serves every Azure endpoint under `*.localhost.localstack.cloud`, and public DNS resolves those names to 127.0.0.1. That only works when the emulator runs on the same machine as the client. Here it runs on an EVE node, so every client must resolve those names to the node's IP instead.

The fix is a DNS server that answers `*.localhost.localstack.cloud` with the node's IP. The hostnames stay the same, so LocalStack's TLS certificate still matches and HTTPS works without disabling verification.

![Clients resolve LocalStack names through lab DNS, then call the node on port 4566](assets/azure-localstack-lab-layout.png)

Each client asks the DNS server for a LocalStack name, gets the node's IP back, then calls the emulator over HTTPS on port 4566. The node itself needs internet access for its license check at startup.

It assumes the node already starts cleanly with the auth token baked into the image, as covered in the LabTime guide [Running LocalStack on EVE-NG Pro (Docker nodes)](#doc-localstack-on-eve-ng-pro).

## Before you start

> **Note:** Before you start, you need a LocalStack node built from `localstack/localstack-azure` that reaches "Ready." with the license activated, and an auth token whose license covers Azure. Every client needs the Azure CLI, or the ability to install it in step 4, and internet access while you install tools.

Replace these placeholders everywhere in the guide:

| Placeholder | What it is | Example |
| --- | --- | --- |
| `<LS_IP>` | The LocalStack node's eth0 address | 192.168.1.50 |
| `<DNS_IP>` | The DNS server from step 2: the Kali or Ubuntu dnsmasq node (Option A) or the physical network router (Option B) | 192.168.1.60 or 192.168.1.1 |
| `<DNS_NODE_IP>` | The address of the Kali or Ubuntu node running dnsmasq, used only in Option A | 192.168.1.60 |

> **Note:** `<DNS_IP>` is the only value that changes between Option A and Option B. It appears only in step 3.

## Step 1: Give the node a stable, reachable address <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Put the node on a segment that your Windows machine and the lab nodes can all reach, and keep its IP fixed.

1. Connect the LocalStack node's eth0 to the Cloud0/Management cloud that's bridged to your LAN. Don't use the NAT cloud: nothing outside the EVE host can reach a node behind it.
2. Tick DHCP on the interface and reserve its address on your DHCP server. If the cloud has no DHCP, set a static IP, gateway and DNS.
3. Give the Ubuntu and Kali nodes a path to `<LS_IP>`: the same cloud, or a router node that routes to it.
4. Wipe and start the node after any interface change, so it doesn't reuse the old container.

Check from Windows:

```powershell
Test-NetConnection <LS_IP> -Port 4566
curl.exe http://<LS_IP>:4566/_localstack/health
```

Both should succeed. The health call returns JSON.

## Step 2: Set up DNS for the LocalStack names <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Pick one option. Option A answers every name automatically. Option B uses your physical network router, but IOS `ip host` has no wildcards, so you add one line per hostname.

| | Option A: Kali or Ubuntu dnsmasq node | Option B: Physical network router |
| --- | --- | --- |
| New resources | Covered automatically | One `ip host` line per hostname |
| Extra node | Uses a Kali or Ubuntu node you already have | No |
| `<DNS_IP>` in step 3 | `<DNS_NODE_IP>` | The router's IP |
| Best for | Labs where you create many resources | Small labs with fixed resource names |

### Option A: Kali or Ubuntu node running dnsmasq <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

> **Note:** To run the DNS server as an EVE-NG Pro Docker node instead, follow [Lab DDI: DHCP, DNS and IP management for lab nodes (lab.internal)](#doc-lab-ddi-lab-internal). The same node can also serve DHCP with hostname registration, list its leases with the ddi command, and give every lab node an automatic `lab.internal` name.

Pick one node to run dnsmasq. The configuration is the same on both; only the setup around it differs.

**Kali**

```bash
sudo apt update && sudo apt install -y dnsmasq
sudo tee /etc/dnsmasq.d/localstack.conf <<'EOF'
listen-address=<DNS_NODE_IP>
bind-interfaces
no-resolv
server=1.1.1.1
address=/localhost.localstack.cloud/<LS_IP>
local=/localhost.localstack.cloud/
EOF
sudo systemctl enable dnsmasq
sudo systemctl restart dnsmasq
sudo ss -lunp | grep ':53 '   # dnsmasq should be listening on <DNS_NODE_IP>
```

**Ubuntu**

```bash
sudo apt update && sudo apt install -y dnsmasq
sudo tee /etc/dnsmasq.d/localstack.conf <<'EOF'
listen-address=<DNS_NODE_IP>
bind-interfaces
no-resolv
server=1.1.1.1
address=/localhost.localstack.cloud/<LS_IP>
local=/localhost.localstack.cloud/
EOF
sudo systemctl enable dnsmasq
sudo systemctl restart dnsmasq
sudo ss -lunp | grep ':53 '   # dnsmasq on <DNS_NODE_IP>, systemd-resolved on 127.0.0.53
```

> **Note:** On Ubuntu, dnsmasq may fail to start during `apt install`, because systemd-resolved already holds port 53 on 127.0.0.53. That's expected: the restart after writing the config succeeds, because `bind-interfaces` keeps dnsmasq on `<DNS_NODE_IP>` only.

- `address=` answers the base name and every subdomain, including per-account names like `mystorage.blob.core.azure.localhost.localstack.cloud`.
- `bind-interfaces` with your own `listen-address` keeps dnsmasq off every other address, so it can't clash with another resolver such as systemd-resolved on 127.0.0.53.
- `server=1.1.1.1` forwards every other lookup, so clients can use this server for everything.
- Give the dnsmasq node a static IP or a DHCP reservation. Every client points at `<DNS_NODE_IP>`, so it must not change.
- If the DNS node runs as an EVE Docker node, don't use the commands above: it has no systemd, and `bind-interfaces` with `listen-address` stops dnsmasq at boot because EVE attaches the interface only after the container starts. Build it from the `eve-kali-dns` image in [Lab DDI: DHCP, DNS and IP management for lab nodes (lab.internal)](#doc-lab-ddi-lab-internal) instead: dnsmasq starts on its own under s6, the config and the fixed 165.105.0.253 address survive wipes, and the same node can also serve DHCP.
- `local=/localhost.localstack.cloud/` keeps every question about those names inside the lab. Without it, IPv6 (AAAA) questions go to 1.1.1.1 and come back with the public zone’s CNAME and an `awsdns-hostmaster.amazon.com` SOA record, which looks like a wrong answer in `Resolve-DnsName`.

### Option B: Physical network router with `ip host` <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

> **Note:** This is the physical router on your LAN, not a router node inside EVE-NG. The commands below are Cisco IOS.

Turn on the router's DNS server, if it isn't already:

```
conf t
 ip domain lookup
 ip dns server
 ip name-server 1.1.1.1 8.8.8.8
```

The router answers from its own host table first and forwards every other lookup to the `ip name-server` addresses.

**Fixed names.** Add these once:

| Hostname | IP address |
| --- | --- |
| `localhost.localstack.cloud` | `<LS_IP>` |
| `azure.localhost.localstack.cloud` | `<LS_IP>` |

```
 ip host localhost.localstack.cloud <LS_IP>
 ip host azure.localhost.localstack.cloud <LS_IP>
end
write memory
```

These two are enough for `lstk setup azure` in step 5 to reach the emulator. After step 5, list every hostname the Azure CLI uses:

```bash
lstk az cloud show --query endpoints
```

Add an `ip host <name> <LS_IP>` line for each `*.localhost.localstack.cloud` name it returns that isn't in the table yet.

**Per-resource names.** Add these as you create resources. A storage account named `labstor01` needs four:

| Hostname | IP address |
| --- | --- |
| `labstor01.blob.core.azure.localhost.localstack.cloud` | `<LS_IP>` |
| `labstor01.queue.core.azure.localhost.localstack.cloud` | `<LS_IP>` |
| `labstor01.table.core.azure.localhost.localstack.cloud` | `<LS_IP>` |
| `labstor01.file.core.azure.localhost.localstack.cloud` | `<LS_IP>` |

```
 ip host labstor01.blob.core.azure.localhost.localstack.cloud <LS_IP>
 ip host labstor01.queue.core.azure.localhost.localstack.cloud <LS_IP>
 ip host labstor01.table.core.azure.localhost.localstack.cloud <LS_IP>
 ip host labstor01.file.core.azure.localhost.localstack.cloud <LS_IP>
```

To get the exact names for any resource, read the endpoint fields in its `create` or `show` output, such as `primaryEndpoints` for a storage account.

Check it: run `show hosts` on the router, then from Windows:

```powershell
Resolve-DnsName azure.localhost.localstack.cloud -Server <DNS_IP>
```

> **Note:** Every device that uses this router for DNS now gets `<LS_IP>` for `localhost.localstack.cloud` instead of 127.0.0.1. That only matters for a device that also runs LocalStack locally.

## Step 3: Point each client at the DNS server <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Use the `<DNS_IP>` from your step 2 option. If a client already gets that server as its DNS through DHCP, skip it. Check with `ipconfig /all` on Windows or `resolvectl status` on Linux.

### Windows <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

This NRPT rule sends only the LocalStack names to `<DNS_IP>`. Run it in an elevated PowerShell:

```powershell
Add-DnsClientNrptRule -Namespace ".localhost.localstack.cloud","localhost.localstack.cloud" -NameServers "<DNS_IP>"
Clear-DnsClientCache
Resolve-DnsName azure.localhost.localstack.cloud   # should return <LS_IP>
```

### WSL <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

First check whether WSL already follows the Windows rule:

```bash
getent hosts azure.localhost.localstack.cloud
```

If it still returns 127.0.0.1:

1. Add this to `/etc/wsl.conf`:

   ```ini
   [network]
   generateResolvConf = false
   ```
2. From Windows, run `wsl --shutdown`, then reopen WSL.
3. Replace `/etc/resolv.conf`:

   ```bash
   sudo rm -f /etc/resolv.conf
   echo "nameserver <DNS_IP>" | sudo tee /etc/resolv.conf
   ```

Both DNS options forward other lookups, so normal internet names keep working.

### Ubuntu node <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Set the nameserver to `<DNS_IP>` in the node's netplan file, then run `sudo netplan apply`. For a quick test without editing files:

```bash
sudo resolvectl dns <interface> <DNS_IP>
```

If the Ubuntu node is also the dnsmasq server (Option A), point it at its own `<DNS_NODE_IP>`.

### Kali node <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Set the DNS server to `<DNS_IP>` in NetworkManager, or if Kali doesn't use NetworkManager:

```bash
echo "nameserver <DNS_IP>" | sudo tee /etc/resolv.conf
```

If the Kali node is also the dnsmasq server (Option A), point it at its own `<DNS_NODE_IP>`.

### Test on every client <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

This checks DNS and the TLS certificate together, so leave out `-k`:

```bash
curl https://localhost.localstack.cloud:4566/_localstack/health
```

On Windows, use `curl.exe`. A JSON reply with no certificate error means the client is ready.

### Windows gets 127.0.0.1 from the lab DNS server <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

**Symptom:** `nslookup azure.localhost.localstack.cloud. <DNS_IP>` or `Resolve-DnsName azure.localhost.localstack.cloud` returns `127.0.0.1`, but the DNS server’s log shows no query from the Windows machine.

**Symptom:** plain `az` (for example `az group list -o table`) stops with `HTTPSConnectionPool(host='azure.localhost.localstack.cloud', port=4566): Max retries exceeded with url: /00000000-0000-0000-0000-000000000000/v2.0/.well-known/openid-configuration` and `[WinError 10061] No connection could be made because the target machine actively refused it`, while `Resolve-DnsName azure.localhost.localstack.cloud` returns `127.0.0.1` with the NRPT rule for `.localhost.localstack.cloud` still in place. Same cause: the answer comes from public DNS, so `az` connects to the Windows machine itself. The DNS protection feature can switch itself back on after an antivirus update, so this can appear in a setup that was working.

Security software on Windows is catching DNS queries and answering them itself. Antivirus suites call this a DNS protection or Real Site feature: a Windows Filtering Platform callout takes every outgoing DNS packet and resolves it through the vendor’s own servers, so the lab DNS server never sees it. Confirm it with Windows’ packet capture, in an administrator PowerShell:

```powershell
pktmon filter remove
pktmon filter add -p 53
pktmon start --capture --pkt-size 0 -f C:\dns.etl
nslookup azure.localhost.localstack.cloud. <DNS_IP>
pktmon stop
pktmon etl2txt C:\dns.etl -o C:\dns.txt
Select-String -Path C:\dns.txt -Pattern 'DropReason' | Select-Object -First 3
```

`DropReason Inspection absorb` confirms it. To see which product registered the filter:

```powershell
netsh wfp show state file=C:\wfpstate.xml
Select-String -Path C:\wfpstate.xml -Pattern '<name>[^<]*Callout[^<]*</name>' | Select-Object -First 10
```

Turn off the antivirus’s DNS protection (Real Site) feature, then test again:

```powershell
Clear-DnsClientCache
nslookup azure.localhost.localstack.cloud. <DNS_IP>     # <LS_IP>
```

If the feature has to stay on, use the hosts file instead (`C:\Windows\System32\drivers\etc\hosts`, edited as administrator). Windows reads it before any DNS query is sent, so the filter never gets involved. It takes no wildcards: add one line per name, including each storage account’s:

```
<LS_IP>  localhost.localstack.cloud
<LS_IP>  azure.localhost.localstack.cloud
```

## Step 4: Install the Azure CLI and lstk <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Every client needs two tools: the Azure CLI (`az`) and `lstk`, LocalStack's CLI. `lstk` replaces the older `azlocal` wrapper, which is deprecated. It installs through npm, so each client needs Node.js first.

### Windows <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

The Azure CLI is already installed. Install Node.js first:

```powershell
winget install OpenJS.NodeJS.LTS
```

A PowerShell window only knows the programs that were installed before it opened. Refresh its PATH (or open a new window), install lstk, then refresh once more so the window finds npm’s global folder, where `lstk` lands:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
npm install -g @localstack/lstk
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
lstk --version
```

**Symptom:** `npm : The term 'npm' is not recognized as the name of a cmdlet, function, script file, or operable program.` right after `winget install OpenJS.NodeJS.LTS`, or the same error for `lstk` after `npm install -g`. The window was opened before Node or lstk was installed, so its PATH is out of date. Run the `$env:Path = …` line above, or open a new PowerShell window, and repeat the command. If `lstk` is still not found in a new window, check where npm put it and add that folder to your user PATH, then open a new window:

```powershell
npm prefix -g                          # usually C:\Users\<you>\AppData\Roaming\npm
Get-ChildItem "$(npm prefix -g)\lstk*"  # lstk.cmd should be listed
[Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path','User') + ";$(npm prefix -g)", 'User')
```

### WSL (Ubuntu) and the Ubuntu node <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Ubuntu's own `nodejs` package is often old, so use NodeSource's LTS build:

```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt install -y nodejs
sudo npm install -g @localstack/lstk
lstk --version
```

### Kali node <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Kali's repo has a current Azure CLI and Node. Microsoft's install script expects Debian or Ubuntu release names and can fail on Kali, so use apt:

```bash
sudo apt update
sudo apt install -y azure-cli nodejs npm
sudo npm install -g @localstack/lstk
lstk --version
```

### Without Node

The [lstk GitHub Releases](https://github.com/localstack/lstk/releases) page has standalone binaries. Download the Windows or Linux amd64 archive and put the `lstk` executable on your PATH.

## Step 5: Point lstk at the remote emulator <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

`lstk` normally starts LocalStack itself in local Docker and expects it on 127.0.0.1. Your emulator runs on an EVE node, so each client needs three things before `lstk setup azure` works: an lstk config that says you use Azure, the emulator’s address, and `LOCALSTACK_HOST`.

### Tell lstk you use the Azure emulator <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Windows, in PowerShell:

```powershell
$cfg = "$env:APPDATA\lstk\config.toml"
New-Item -ItemType Directory -Force (Split-Path $cfg) | Out-Null
if (Test-Path $cfg) { Copy-Item $cfg "$cfg.bak" }
@'
[[containers]]
type = "azure"
port = "4566"
'@ | Set-Content -Encoding ascii $cfg
```

WSL, Ubuntu and Kali: put the same block in `.lstk/config.toml` in your home folder, and run `lstk` from there:

```bash
cd ~ && mkdir -p .lstk
printf '[[containers]]\ntype = "azure"\nport = "4566"\n' > .lstk/config.toml
```

### Point lstk at the EVE node <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

`LSTK_ENDPOINT_URL` sends lstk to the node instead of local Docker. `LOCALSTACK_HOST` tells it which host serves the Azure endpoints and skips its check that `*.localhost.localstack.cloud` resolves to 127.0.0.1, which is never true here.

Windows (`setx` affects new windows only, so the `$env:` lines set this window too):

```powershell
setx LSTK_ENDPOINT_URL "https://localhost.localstack.cloud:4566"
setx LOCALSTACK_HOST   "localhost.localstack.cloud:4566"
$env:LSTK_ENDPOINT_URL = "https://localhost.localstack.cloud:4566"
$env:LOCALSTACK_HOST   = "localhost.localstack.cloud:4566"
```

WSL, Ubuntu and Kali:

```bash
echo 'export LSTK_ENDPOINT_URL=https://localhost.localstack.cloud:4566' >> ~/.bashrc
echo 'export LOCALSTACK_HOST=localhost.localstack.cloud:4566' >> ~/.bashrc
source ~/.bashrc
```

### Set up the Azure CLI integration <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

```bash
lstk setup azure
```

It registers a `LocalStack` cloud in a separate Azure CLI settings folder, logs in with dummy credentials and ends with `Azure CLI integration ready`.

### Run Azure CLI commands <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

```bash
lstk az group list                     # []
lstk az cloud show --query endpoints   # *.localhost.localstack.cloud URLs
```

If `lstk az` refuses the emulator (see the symptoms below), run plain `az` with the settings folder `lstk setup azure` built. Windows:

```powershell
$env:AZURE_CONFIG_DIR = "$env:APPDATA\lstk\azure"
az cloud show --query name      # "LocalStack"
az group list                   # []
```

On Linux, find the folder with `find ~ -path '*lstk*' -name clouds.config`, then `export AZURE_CONFIG_DIR=<that folder>`. `AZURE_CONFIG_DIR` applies only to the window it is set in; without it, `az` talks to real Azure.

- **`lstk az <command>`** (tested, fails: lstk bug confirmed by LocalStack, fix pending): runs `az` with lstk’s own settings folder. Plain `az` keeps talking to real Azure.
- `**lstk az start-interception**` (fails the same way: lstk bug confirmed by LocalStack, fix pending): makes plain `az` talk to LocalStack in every terminal, so existing scripts run unmodified. Run `lstk az stop-interception` before you work in a real subscription.

### Troubleshooting step 5 <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

**Symptom:** `no azure emulator configured — run 'lstk start' and select the Azure emulator first`, then `Error: Azure CLI integration is not set up`. lstk has no config saying you use Azure, because you never run `lstk start`. Create the config file above and run `lstk setup azure` again.

**Symptom:** `could not resolve *.localhost.localstack.cloud to 127.0.0.1 — Azure setup requires DNS resolution because the Azure emulator serves endpoints under *.localhost.localstack.cloud; configure DNS or set LOCALSTACK_HOST`. Your DNS correctly sends those names to the EVE node, but lstk expects 127.0.0.1. Set `LOCALSTACK_HOST=localhost.localstack.cloud:4566` as above.

**Symptom:** `could not register 'LocalStack' cloud: az [cloud register …]: exit status 1: 'C:\Program' is not recognized as an internal or external command, operable program or batch file.` On Windows, lstk can’t start `az.cmd` from a folder with spaces when an argument holds quote marks. LocalStack tracks this as lstk#560; installing the Azure CLI in a folder without spaces also works. Give the Azure CLI folder a path without spaces with a directory junction, and put it first in PATH:

```powershell
New-Item -ItemType Junction -Path C:\AzCLI -Target "C:\Program Files\Microsoft SDKs\Azure\CLI2"
$env:Path = "C:\AzCLI\wbin;" + $env:Path
(Get-Command az).Source      # C:\AzCLI\wbin\az.cmd
lstk setup azure
```

To keep it for new windows, replace the entry in the system PATH, in an administrator PowerShell:

```powershell
$m = [Environment]::GetEnvironmentVariable('Path','Machine')
$m = $m.Replace('C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin', 'C:\AzCLI\wbin')
[Environment]::SetEnvironmentVariable('Path', $m, 'Machine')
```

**Symptom:** `Error: could not determine the emulator type running at https://localhost.localstack.cloud:4566 from its health response` from `lstk status` or `lstk az`. LocalStack has confirmed this is an lstk bug: with `LSTK_ENDPOINT_URL` set, lstk identifies the emulator from `/_localstack/health`, and recent Azure builds report a version and `Microsoft.*` services that lstk doesn’t recognise. A fix is pending; until it ships, `lstk status` and `lstk az` don’t work through `LSTK_ENDPOINT_URL`. Check the health page with `curl.exe -s https://localhost.localstack.cloud:4566/_localstack/health`. The integration from `lstk setup azure` still works: use plain `az` with `AZURE_CONFIG_DIR` as above.

**Symptom:** `lstk az requires the Azure emulator, but the endpoint at https://localhost.localstack.cloud:4566 is a LocalStack AWS Emulator`, and the health page lists AWS services (`s3`, `sqs`) with `"edition": "pro"`. The node is running an image that starts the AWS emulator, typically after `dc pull localstack/localstack-azure:latest` replaced the image the node was built from. Re-tag the previous image on the EVE host, then stop, **Wipe** and start the node:

```bash
dc images -a | grep localstack-azure                       # find the previous image ID
dc tag <previous-image-id> localstack/localstack-azure:latest
```

To stop a pull from replacing your node image again, save the image you build under a name of its own, such as `eve-localstack-azure:latest`, and point the EVE node at that name.

## Step 6: Build a first Azure environment <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

This creates a resource group, a virtual network with a subnet, a network security group and a storage account:

**Tested, not working:** the `lstk az` commands in this step fail with `could not determine the emulator type`. LocalStack has confirmed it is an lstk bug, and a fix is pending. Use plain `az`, under “If lstk az refuses the emulator” below.

```bash
lstk az group create -n rg-lab -l eastus
lstk az network vnet create -g rg-lab -n vnet-lab --address-prefix 10.50.0.0/16 --subnet-name snet-app --subnet-prefix 10.50.1.0/24
lstk az network nsg create -g rg-lab -n nsg-app
lstk az storage account create -g rg-lab -n labstor01 -l eastus
lstk az resource list -g rg-lab -o table
```

The storage account name is fixed on purpose. With Option B, add its four `ip host` lines from step 2 before you use its blob, queue, table or file endpoints.

To clean up:

```bash
lstk az group delete -n rg-lab --yes
```

### If lstk az refuses the emulator <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

**Symptom:** `lstk az` stops with `Error: could not determine the emulator type running at https://localhost.localstack.cloud:4566 from its health response` (see step 5). Run the same commands with plain `az`, in a window where `AZURE_CONFIG_DIR` points at the settings folder `lstk setup azure` built.

Windows, in PowerShell:

```powershell
$env:AZURE_CONFIG_DIR = "$env:APPDATA\lstk\azure"
az cloud show --query name      # "LocalStack": az is talking to the emulator

az group create -n rg-lab -l eastus
az network vnet create -g rg-lab -n vnet-lab --address-prefix 10.50.0.0/16 --subnet-name snet-app --subnet-prefix 10.50.1.0/24
az network nsg create -g rg-lab -n nsg-app
az storage account create -g rg-lab -n labstor01 -l eastus
az resource list -g rg-lab -o table
```

WSL, Ubuntu and Kali:

```bash
export AZURE_CONFIG_DIR="$(dirname "$(find ~ -path '*lstk*' -name clouds.config | head -1)")"
az cloud show --query name      # "LocalStack"
```

Then run the same `az` commands as above.

To clean up, and to send `az` back to real Azure:

```powershell
az group delete -n rg-lab --yes
Remove-Item Env:AZURE_CONFIG_DIR          # Linux: unset AZURE_CONFIG_DIR
```

Check that `az cloud show --query name` says `"LocalStack"` before you create anything. In a window without `AZURE_CONFIG_DIR`, plain `az` uses your real Azure subscription.

## LocalStack CloudOps Lab

Day-to-day commands for working with the emulator from a normal (not administrator) PowerShell window. `AZURE_CONFIG_DIR` decides where `az` goes: set, it talks to LocalStack; cleared, or in a new window, it talks to real Azure.

### Start a LocalStack session <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Run this in every new window before you work with LocalStack:

```powershell
$env:AZURE_CONFIG_DIR = "$env:APPDATA\lstk\azure"
az cloud show --query name      # "LocalStack"
```

On WSL, Ubuntu or Kali: `export AZURE_CONFIG_DIR="$(dirname "$(find ~ -path '*lstk*' -name clouds.config | head -1)")"`.

Keep it set for as long as you work with LocalStack. If `lstk az` works for you, use it instead and skip `AZURE_CONFIG_DIR`.

### Tear down the step 6 environment

Everything step 6 created sits in the `rg-lab` resource group, so deleting the group removes the vnet, subnet, NSG and storage account with it:

```powershell
az cloud show --query name      # must say "LocalStack" before you delete anything
az group delete -n rg-lab --yes
az group list -o table          # rg-lab is gone
```

With `lstk az`: `lstk az group delete -n rg-lab --yes`.

### Reset the whole emulator <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

To clear every resource rather than one group, stop the AZURE node in EVE, right-click → **Wipe**, then start it. It keeps its reserved address.

### Switch back to real Azure

Only when you have finished with LocalStack and want real Azure in the same window:

```powershell
Remove-Item Env:AZURE_CONFIG_DIR     # Linux: unset AZURE_CONFIG_DIR
az cloud show --query name           # "AzureCloud"
```

Closing the window does the same.

### If a storage account fails <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

**Symptom:** `(OperationFailed) Docker not available` from `az storage account create`, and `az resource list` shows the account stuck in `Creating`.

The emulator needs a Docker engine to create storage accounts. LocalStack’s own `docker run` example mounts the host’s Docker socket (`-v /var/run/docker.sock:/var/run/docker.sock`), but an EVE Docker node starts the container without it. Network resources (vnet, subnet, NSG) don’t need Docker, which is why they still work.

#### Confirm it on the EVE host <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

```bash
dc ps --format '{{.ID}}  {{.Image}}  {{.Names}}'      # find the AZURE container
CID=paste-the-id-here
dc exec $CID ls -l /var/run/docker.sock               # "No such file" confirms it
dc logs $CID 2>&1 | grep -i -m5 docker
```

#### Remove the stuck account

```powershell
az storage account delete -g <resource-group> -n <account> --yes
```

If that fails, delete the whole group with `az group delete`, or **Wipe** the AZURE node.

#### Fix: give the AZURE node its own Docker engine (Docker-in-Docker) <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

EVE Docker templates take a `sysbox` key (`1` creates the container with the Sysbox runtime, for Docker-in-Docker) and a `dock_args` key (extra `docker create` arguments). A node made from a Sysbox template runs its own `dockerd`, so the emulator starts its storage helper containers inside the node and reaches them there.

Don’t mount EVE’s own Docker socket through `dock_args` instead. The helper containers would start on the EVE host’s Docker network, which the lab subnet can’t reach, and the node would control the host’s container engine.

##### Check Sysbox and the token (EVE host) <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

```bash
dc info 2>/dev/null | grep -i -A3 runtimes                        # look for sysbox-runc
ls /opt/unetlab/html/templates/                                    # intel and/or amd
grep -l 'sysbox: 1' /opt/unetlab/html/templates/*/*.yml            # a ready-made DinD template?
dc inspect localstack/localstack-azure:latest --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -c AUTH_TOKEN
```

`Runtimes:` should list `sysbox-runc`. The last line prints `1` if the auth token is already inside the image, without showing it.

##### Make a DinD template (EVE host) <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

```bash
for d in intel amd; do
  cd /opt/unetlab/html/templates/$d
  cp docker.yml docker-dind.yml
  sed -i 's/^description:.*/description: Docker DinD (Sysbox)/' docker-dind.yml
  grep -q '^sysbox:' docker-dind.yml || echo 'sysbox: 1' >> docker-dind.yml
done
grep -H -E '^(type|description|sysbox):' /opt/unetlab/html/templates/*/docker-dind.yml
```

EVE reads templates when it starts. If **Docker DinD (Sysbox)** doesn’t appear under Add node, reboot the EVE host.

##### Build the emulator image with Docker inside (EVE host) <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

```bash
mkdir -p ~/eve-azure-dind && cd ~/eve-azure-dind
cat > dind-entrypoint.sh <<'EOF'
#!/bin/bash
dockerd > /var/log/dockerd.log 2>&1 &
for i in $(seq 1 30); do [ -S /var/run/docker.sock ] && break; sleep 1; done
exec /usr/local/bin/docker-entrypoint.sh "$@"
EOF
cat > Dockerfile <<'EOF'
FROM localstack/localstack-azure:latest
USER root
RUN apt-get update && apt-get install -y --no-install-recommends docker.io docker-cli iptables \
 && rm -rf /var/lib/apt/lists/*
COPY dind-entrypoint.sh /usr/local/bin/dind-entrypoint.sh
RUN chmod +x /usr/local/bin/dind-entrypoint.sh
ENTRYPOINT ["/usr/local/bin/dind-entrypoint.sh"]
EOF
dc build -t eve-azure-dind:latest .
```

It builds on the image that already works, so the emulator edition doesn’t change. If the token check printed `0`, add `ENV LOCALSTACK_AUTH_TOKEN=paste-token-here` under `USER root` before you build.

##### Replace the AZURE node <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

1. Stop and delete the old AZURE node.
2. Add a node from the **Docker DinD (Sysbox)** template with image `eve-azure-dind:latest`, connect it to the same lab network, and start it.

##### Move the address reservation to the new node (EVE host) <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

EVE derives a node’s MAC from its node number, so a new node usually has a new MAC (node 10 → `50:00:00:0a:00:00`). Take the IDs from `dc ps --format '{{.ID}}  {{.Image}}  {{.Names}}'`:

```bash
AZ=paste-new-azure-id
DNS=paste-dns-node-id
dc exec $AZ cat /sys/class/net/eth0/address                # the new MAC
NEWMAC=paste-new-mac
dc exec $DNS sed -i "s/^dhcp-host=.*,azure,165.105.0.30/dhcp-host=$NEWMAC,azure,165.105.0.30/" /etc/dnsmasq.d/lab.conf
dc exec $DNS sed -i '/ 165.105.0.30 /d' /var/lib/misc/dnsmasq.leases
dc exec $DNS s6-svc -r /run/service/custom-svc-dnsmasq
dc exec $DNS grep azure /etc/dnsmasq.d/lab.conf
```

Stop and start the new AZURE node so it requests its address again. Then make the change permanent in the DNS node’s build folder, so it survives a wipe:

```bash
cd ~/eve-kali-dns
cp lab.conf /root/lab.conf.host.bak
if grep -q ',azure,165.105.0.30' lab.conf; then
  sed -i "s/^dhcp-host=.*,azure,165.105.0.30/dhcp-host=$NEWMAC,azure,165.105.0.30/" lab.conf
else
  echo "dhcp-host=$NEWMAC,azure,165.105.0.30" >> lab.conf
fi
grep -q '^local=/localhost.localstack.cloud/' lab.conf || echo 'local=/localhost.localstack.cloud/' >> lab.conf
grep -E 'azure|localhost.localstack.cloud' lab.conf
dc build -t eve-kali-dns:latest .
```

##### Check the node and create the storage account <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

On the AZURE node’s console:

```bash
hostname -I                                              # 172.17.0.1 165.105.0.30
docker info --format '{{.ServerVersion}} {{.Driver}}'    # the node's own engine
ls -l /var/run/docker.sock
```

`172.17.0.1` is the bridge of the node’s own Docker engine. From Windows (the new emulator starts empty, so create the resource group again):

```powershell
$env:AZURE_CONFIG_DIR = "$env:APPDATA\lstk\azure"
az cloud show --query name                     # "LocalStack"
az group create -n rg-lab -l eastus
az storage account create -g rg-lab -n labstor01 -l eastus
az resource list -g rg-lab -o table            # labstor01: Succeeded
```

The first storage account can take a minute while the node downloads the helper image, so the node needs internet access through the lab router’s NAT. `docker ps` on the node shows the helper container.

**Symptom:** `Cannot connect to the Docker daemon` from `docker info` on the node. Read `tail -20 /var/log/dockerd.log` on the node.

**Symptom:** `bash-static: docker: command not found` on the node, while storage accounts still work. The image has the engine (`/usr/sbin/dockerd`) but not the client, because Debian ships the client in a separate `docker-cli` package. Install it on the running node with `apt-get update && apt-get install -y --no-install-recommends docker-cli`, and keep `docker-cli` in the Dockerfile so it survives a wipe.

##### Test the storage account end to end <img src="assets/badge-verified.svg" alt="Verified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Get the account key, create a blob container and list it back (Windows, normal PowerShell, `AZURE_CONFIG_DIR` set):

```powershell
$key = az storage account keys list -g rg-lab -n labstor01 --query "[0].value" -o tsv
if (-not $key) { "No key returned" } else {
  az storage container create --account-name labstor01 --account-key $key -n test
  az storage container list --account-name labstor01 --account-key $key -o table
}
```

The create returns `"created": true` and the list shows `test`. On the node, `docker ps` now shows the Azurite helper (`mcr.microsoft.com/azure-storage/azurite`, named `ls-storage-…`). The emulator passes storage requests from port 4566 to it, so clients never use Azurite’s own ports.

**Symptom:** `(ResourceNotFound) The Resource 'Microsoft.Storage/storageAccounts/labstor01' under resource group '<group>' was not found` from `az storage account keys list`, while `az resource list` shows the account as `Succeeded`. The first storage account in a fresh emulator starts Azurite, including a 316 MB image download, and the key request can arrive before it is ready. Wait a minute and run it again. Later accounts are quicker, because the image is already on the node.

**Symptom:** `argument --account-key: expected one argument`. `$key` is empty because the key request before it failed. Fix that request first; the `if` in the test block stops at `No key returned` instead.

##### If Sysbox isn’t installed <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

Leave out `sysbox: 1` and add this to the template’s `dock_args` (keep any arguments it already has):

```yaml
dock_args: --privileged -v /var/lib/eve-azure-docker:/var/lib/docker
```

The volume keeps the inner engine’s storage on the host disk, because Docker storage doesn’t work layered inside another container’s filesystem. A privileged container is less isolated than Sysbox, so use it only in the lab.

#### Alternative: run the emulator on an Ubuntu VM node with Docker <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

If you’d rather not use Sysbox, move the emulator to a QEMU Ubuntu Server node that runs its own Docker engine.

1. Add an Ubuntu Server VM node (4 GB RAM or more) on the same lab network as AZURE.
2. On the DNS node, replace AZURE’s `dhcp-host=` line with one for the VM’s MAC at the same address (`165.105.0.30`), restart dnsmasq, and stop the AZURE node. The DNS names and client settings stay the same.
3. On the VM, install Docker: `curl -fsSL https://get.docker.com | sudo sh`
4. Copy the image that works rather than pulling `latest`. On the EVE host: `dc save <image-id> | gzip > azure.tar.gz`. Copy the file to the VM, then: `gunzip -c azure.tar.gz | sudo docker load`
5. Start the emulator with the socket mounted:

```bash
export LOCALSTACK_AUTH_TOKEN='paste-token-here'
sudo docker run -d --name localstack-azure --restart unless-stopped \
  -p 4566:4566 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v /var/lib/localstack:/var/lib/localstack \
  -e LOCALSTACK_AUTH_TOKEN="$LOCALSTACK_AUTH_TOKEN" \
  <image-id>
```

Run `az storage account create` again. It should end with `"provisioningState": "Succeeded"`.

## Limitations and troubleshooting

### Limitations

- **No Docker on the node.** The EVE node has no Docker socket, so services that run containers (Functions, Web Apps, Container Instances) probably won't work. Networking, storage and Resource Manager do.
- **State doesn't last.** Only Blob, Queue and Table Storage data survive an emulator restart, and wiping the EVE node clears everything. Keep your build commands in scripts and re-run them.
- **Security settings aren't enforced.** The emulator stores settings like NSG rules but doesn't block traffic with them. Use it to practise building, not to test whether a rule works.
- **Tested on the Windows path.** Verified end to end from the external Windows machine: DNS through the EVE Docker DNS node (Option A), `lstk setup azure`, plain `az` with `AZURE_CONFIG_DIR`, the step 6 build, and storage on the Docker-in-Docker node, including a blob container. Untested: Option B (`ip host` on the router), the WSL, Ubuntu and Kali clients, running a second emulator, the Ubuntu VM alternative, and the fallback without Sysbox. lstk az and lstk status were tested and fail when LSTK_ENDPOINT_URL is set; LocalStack has confirmed this is an lstk bug, and a fix is pending.
- **One emulator per name.** The `address=` line sends every `*.localhost.localstack.cloud` name to one IP, so only one LocalStack node, AWS or Azure, can use the default names. Reach other nodes by their own DHCP names, such as `http://ip-165-105-0-31.lab.internal:4566`, or give each one a domain of its own with `LOCALSTACK_HOST`. Reserve the emulator’s address by MAC in DHCP (`dhcp-host=`) so the `address=` line stays right after a restart.

### Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| A name resolves to 127.0.0.1 | The client isn't using `<DNS_IP>` | Redo step 3 for that client; on Windows check `Get-DnsClientNrptRule` |
| Certificate error on `curl` | You're connecting by IP, not by name | Use `https://localhost.localstack.cloud:4566` |
| `Azure CLI integration is not set up` | `lstk setup azure` hasn't run | Run it after setting `LSTK_ENDPOINT_URL` |
| Storage, queue or table calls fail (Option B) | No `ip host` line for that account | Add its four hostnames from step 2 |
| Plain `az` creates things in real Azure | Interception is off | Use `lstk az`, or run `lstk az start-interception` |
| Plain `az` can't reach real Azure | Interception is still on | Run `lstk az stop-interception` |
| Node stops after a few seconds | No IP or no internet for the license check | Tick DHCP on eth0, wipe the node, check `dc logs` |

> **Note:** If you also run LocalStack in Docker Desktop on the Windows machine, remove the NRPT rule first with `Remove-DnsClientNrptRule`.

## Running a second LocalStack emulator <img src="assets/badge-unverified.svg" alt="Unverified" height="20" style="height:clamp(18px,0.9em,23px);width:auto;vertical-align:middle">

This applies to AWS and Azure LocalStack nodes alike: both serve their endpoints under `localhost.localstack.cloud`. A second node (LS2 below) boots fine in the same lab, but it can’t use the default names while the first node owns them. Run one emulator at a time (option A) unless you need both at the same moment (option B).

### What happens on its own

1. **LS2 gets an address and a name.** It takes a DHCP lease, for example `165.105.0.53`, and is registered as `ip-165-105-0-53.lab.internal`, plus `<hostname>.lab.internal` if it sends its hostname.
2. **The default names still go to the first node.** The `address=` line sends every `*.localhost.localstack.cloud` name to `<LS_IP>`. `lstk az` and `lstk aws` with `LSTK_ENDPOINT_URL=https://localhost.localstack.cloud:4566` always reach the first node.
3. **LS2’s own URLs point at the wrong node.** An Azure storage account created on LS2 gets endpoints like `labstor02.blob.core.azure.localhost.localstack.cloud`; an AWS bucket gets virtual-host URLs like `mybucket.s3.localhost.localstack.cloud`, and SQS queue URLs use the same domain. DNS sends all of them to the first node, which doesn’t know those resources, so the calls fail.
4. **Licensing.** Each running emulator activates the auth token when it starts. Check that your LocalStack plan allows two at once before building a second node.

### Option A: one active emulator at a time

Keep both nodes and move the default names to the one you are working with. Reserve LS2’s address first (step 1 of option B), then change the `address=` line on the DNS server to LS2’s address, `<LS2_IP>`, and restart dnsmasq:

```bash
# Kali or Ubuntu DNS node (option A of step 2)
sudo sed -i 's|^address=/localhost.localstack.cloud/.*|address=/localhost.localstack.cloud/<LS2_IP>|' /etc/dnsmasq.d/localstack.conf
sudo systemctl restart dnsmasq

# EVE Docker DNS node (lab.internal guide)
sed -i 's|^address=/localhost.localstack.cloud/.*|address=/localhost.localstack.cloud/<LS2_IP>|' /etc/dnsmasq.d/lab.conf
s6-svc -r /run/service/custom-svc-dnsmasq
```

On Windows, run `Clear-DnsClientCache`. Clients change nothing else: the names stay the same, so HTTPS and LocalStack’s certificate keep working. To switch back, put `<LS_IP>` in the line again.

### Option B: both at once, each with its own domain

LS2 gets a domain of its own, so its names never collide with the first node’s. LocalStack doesn’t document two emulators side by side in one lab, so treat this as an experiment.

#### Step 1: Reserve LS2’s address

Take LS2’s MAC from `ip link show eth0` on that node, then add a reservation on the DHCP server and restart dnsmasq:

```
dhcp-host=<LS2_MAC>,ls2,<LS2_IP>
```

Stop and start LS2 in EVE; `hostname -I` on it shows `<LS2_IP>`.

#### Step 2: Give LS2’s domain to it in DNS

This one line covers `ls2.lab.internal` and every name under it: Azure’s `azure.` and storage-account names, and AWS’s `s3.` and bucket names:

```
address=/ls2.lab.internal/<LS2_IP>
```

#### Step 3: Tell LS2 to use that domain

EVE Pro’s Docker dialog has no field for environment variables, so bake it into LS2’s image the way the auth token was added, with one more `--change` on the `dc commit`:

```
--change 'ENV LOCALSTACK_HOST=ls2.lab.internal:4566'
```

Then stop, **Wipe** and start LS2 so it runs from the new image.

#### Step 4: Point the clients at it

Use a separate shell or session for LS2, so the first emulator’s settings stay as they are.

Azure:

```bash
export LSTK_ENDPOINT_URL=http://ls2.lab.internal:4566
export LOCALSTACK_HOST=ls2.lab.internal:4566
lstk setup azure
lstk az group list
```

AWS:

```bash
export LSTK_ENDPOINT_URL=http://ls2.lab.internal:4566
lstk aws s3 ls
aws --endpoint-url http://ls2.lab.internal:4566 s3 ls     # the same with the AWS CLI alone
```

**Symptom:** certificate errors from `lstk`, `az`, `aws` or `curl` against `ls2.lab.internal`. LocalStack’s certificate covers `*.localhost.localstack.cloud`, not your lab domain, so HTTPS to LS2 fails verification. Use plain HTTP on 4566: the AWS commands above already do. If the Azure CLI still insists on HTTPS, turn off its certificate check for that session only with `AZURE_CLI_DISABLE_CONNECTION_VERIFICATION=1`; this is acceptable inside the lab and nowhere else.

## Supporting articles

- [Lab DDI: DHCP, DNS and IP management for lab nodes (lab.internal)](#doc-lab-ddi-lab-internal): builds the lab's DNS and DHCP server (DDI) as an EVE-NG Pro Docker node at 165.105.0.253. It gives every node in 165.105.0.0/24 an automatic `ip-a-b-c-d.lab.internal` name, answers `localhost.localstack.cloud` for the LocalStack node, hands out addresses with hostname registration and MAC reservations, and lists leases and DNS names with the `ddi` command. It also covers clients inside EVE and an external Windows machine. Use it for Option A in step 2 when the DNS server runs as a Docker node.

## References

- [LocalStack for Azure: Getting started](https://docs.localstack.cloud/azure/getting-started/): image name, auth token, Docker options
- [LocalStack for Azure: Quickstart](https://docs.localstack.cloud/azure/getting-started/quickstart/): `lstk az` interception and prefixed commands
- [lstk: Automation & CI](https://docs.localstack.cloud/azure/developer-tools/running-localstack/lstk/automation/): `--endpoint-url`, `LSTK_ENDPOINT_URL`, the `azure.` subdomain rule
- [lstk: Cloud & IaC commands](https://docs.localstack.cloud/aws/developer-tools/running-localstack/lstk/cloud-and-iac-commands/): how `lstk az` isolates its config and what interception changes
- [localstack/lstk#560](https://github.com/localstack/lstk/issues/560): on Windows, `az.cmd` under a path with spaces breaks `az cloud register`
- [lstk: FAQ & Troubleshooting](https://docs.localstack.cloud/azure/developer-tools/running-localstack/lstk/faq-and-troubleshooting/): DNS, persistence, `setup azure` errors
- [lstk installation](https://docs.localstack.cloud/aws/tooling/lstk/): npm package and binaries
- [InfoQ: LocalStack for Azure enters public preview](https://infoq.com/news/2026/10/localstack-azure-preview): security settings stored but not enforced
