---
title: Kali instance recovery : apt key, libc and dnsmasq fix
section: eve-ng
category: eve-ng
tags: [kali, apt, libc, dnsmasq, qemu, eve-ng-pro]
summary: Recover a 2020-era Kali VM on EVE-NG Pro: fix the apt signing key, a libc upgrade that broke sudo and Perl, and get dnsmasq running.
about: Kali
created: 2026-12-11T19:45:00Z
updated: 2026-12-11T19:45:00Z
---

## Summary

Kali instance 1 now runs dnsmasq 2.93 as an enabled systemd service and resolves through 1.1.1.1 and 8.8.8.8. Getting there took six fixes, because the VM was a 2020-era Kali install and installing one current package pulled in a newer libc and Perl than the rest of the system expected.

The chain: an expired apt signing key blocked updates; the upgraded libc removed `libcrypt.so.1`, which broke Perl, `sudo` and logins; recovery needed a GRUB `init=/bin/bash` boot; then Perl, kali-menu and the old systemd-sysusers each failed on the newer packages. Two small workarounds remain in place until a full upgrade is done.

## Environment

| Item | Value |
| --- | --- |
| Host | Kali Rolling VM, user `epiol`, hostname `kali` |
| Platform | QEMU VM with SeaBIOS (legacy BIOS) in EVE-NG Pro |
| Init | systemd 244 (PID 1 = `systemd`) |
| Layout | merged `/usr` (already in place) |
| libc6 before / after | 2.29-3 / 2.43-8 |
| Perl before / after | 5.30.0 / 5.36+ |
| dnsmasq binary before / after | 2.80 (2018) / 2.93-3 |
| Upgradable packages remaining | about 1,630 |

The VM clock was about 14 hours ahead (it showed Saturday 00:28 at Friday 10:29 local time).

## Fix sequence

Each step below is listed in the order it was hit, with the symptom, the cause and the commands that fixed it.

### 1. apt refused the Kali repository

**Symptom:** `NO_PUBKEY ED65462EC8D5E4C5` and "The repository … is not signed."

**Cause:** Kali lost its old archive signing key (ED444FF07D8D0BF6) in 2025 and signs the repository with a new one. Installs older than that lack it. ([Kali announcement](https://www.kali.org/blog/new-kali-archive-signing-key/))

```bash
sudo wget https://archive.kali.org/archive-keyring.gpg -O /usr/share/keyrings/kali-archive-keyring.gpg
sha1sum /usr/share/keyrings/kali-archive-keyring.gpg   # 603374c107a90a69d983dbcb4d31e0d6eedfc325
sudo apt update
```

### 2. Slow mirror and a sources typo

**Symptom:** downloads from `mirrors.aliyun.com` at about 240 kB/s, then "doesn't have the component 'non-free-firware'" warnings.

**Fix:** point apt at Kali's redirector, which picks a nearby mirror, and spell the components correctly.

```bash
echo "deb http://http.kali.org/kali kali-rolling main contrib non-free non-free-firmware" | sudo tee /etc/apt/sources.list
sudo apt update
```

Speed stayed near 200 kB/s, so the bottleneck is the lab's network, not the mirror.

### 3. dnsmasq stayed at version 2.80

**Symptom:** `apt install dnsmasq` installed 2.93, but `dnsmasq --version` still printed 2.80.

**Cause:** the `dnsmasq` package holds only config and service files. The binary is in `dnsmasq-base`, which was already installed and not upgraded. Version 2.80 also predates the 2021 DNSpooq fixes in 2.83.

```bash
sudo apt install -y dnsmasq-base
```

This pulled in libc6 2.43 and about 25 related packages, which caused step 4.

### 4. libc upgrade removed libcrypt.so.1 (Perl, sudo and logins broken)

**Symptom:** `libc6` setup failed with `/usr/bin/perl: … libcrypt.so.1: cannot open shared object file`. Afterwards `sudo -i` returned "account validation failure, is your account locked?"

**Cause:** libc6 2.29 shipped `libcrypt.so.1`. Newer libc6 moved it to the separate `libcrypt1` package, which this system did not have. Unpacking the new libc deleted the library; Perl and PAM (used by `sudo`, `su` and logins) depend on it.

**Fix:** stage the library as the normal user, then copy it into place from a root shell that needs no password.

1. As `epiol`, no root needed:

```bash
cd ~
apt download libcrypt1
dpkg-deb -x libcrypt1_*.deb ~/libcrypt
find ~/libcrypt -name 'libcrypt.so.1*'   # libcrypt.so.1.1.0 and the libcrypt.so.1 link
```

2. Reboot the VM. On SeaBIOS, hold **Shift** to get the GRUB menu (Esc opens the SeaBIOS boot menu instead). Press **e** on the Kali entry, add `init=/bin/bash` (with a space before it) to the end of the `linux` line, and boot with **Ctrl+X**.
3. At the root prompt:

```bash
mount -o remount,rw /
cp -av /home/epiol/libcrypt/usr/lib/x86_64-linux-gnu/libcrypt.so.1* /lib/x86_64-linux-gnu/
ldconfig
sync
reboot -f
```

4. After a normal boot, `sudo` works again:

```bash
sudo dpkg --configure -a
sudo apt -f install -y
```

### 5. kali-menu failed on the old Perl

**Symptom:** `Perl v5.36.0 required--this is only v5.30.0, stopped at /usr/share/perl5/Dpkg/ErrorHandling.pm` while processing the kali-menu trigger.

**Cause:** the upgrade brought in a new `libdpkg-perl` that needs Perl 5.36; the system Perl was still 5.30.

```bash
sudo apt install -y perl
sudo dpkg --configure -a
sudo apt -f install -y
sudo apt install -y dnsmasq-base     # dnsmasq --version now reports 2.93
```

Fallback if apt refuses to upgrade Perl: skip kali-menu's script, which only rebuilds desktop menus, with `sudo sed -i '1a exit 0' /var/lib/dpkg/info/kali-menu.postinst`.

### 6. dnsmasq-base stuck half-configured (old systemd-sysusers)

**Symptom:** `dpkg --audit` listed `dnsmasq-base` as half-configured. Configuring it failed first with `Unknown modifier 'u!'`, then with `Failed to parse GID: '-:nogroup'`.

**Cause:** the package creates its `dnsmasq` user from `/usr/lib/sysusers.d/dnsmasq-base.conf`, whose line `u! dnsmasq -:nogroup dnsmasq /var/lib/misc` uses syntax that systemd 244's `systemd-sysusers` can't parse. The user already existed from the old 2.80 package (`uid=112(dnsmasq) gid=65534(nogroup)`).

```bash
id dnsmasq                                            # confirm the user exists
sudo sed -i 's/^u/#u/' /usr/lib/sysusers.d/dnsmasq-base.conf   # comment out the line
sudo dpkg --configure dnsmasq-base
sudo dpkg --audit                                     # prints nothing when clean
```

## dnsmasq configuration and verification

The lab settings live in a drop-in file, so the stock `/etc/dnsmasq.conf` stays untouched. Kali's dnsmasq service reads every file in `/etc/dnsmasq.d/`.

`/etc/dnsmasq.d/lab.conf`:

```conf
no-resolv
server=1.1.1.1
server=8.8.8.8
cache-size=1000
log-queries
address=/lab.local/10.0.0.10
```

The `lab.local` line is a placeholder test record (10.0.0.10 is not a real host). Replace it with real names such as `host-record=nas.home.arpa,<ip>`, or delete it. Prefer `home.arpa` or `.lan` over `.local`, which is reserved for mDNS.

Start and enable:

```bash
sudo dnsmasq --test
sudo systemctl enable --now dnsmasq
```

The first start failed at `ExecStartPre=/usr/share/dnsmasq/systemd-helper checkconfig`. That run predated the step 6 fix; the same check passed by hand, and `sudo systemctl restart dnsmasq` started the service cleanly.

Verified state:

- `systemctl status dnsmasq`: `active (running)`, enabled at boot
- Journal: `started, version 2.93 cachesize 1000`, `DNS service limited to local subnets`, upstreams 1.1.1.1 and 8.8.8.8
- `dig @127.0.0.1 lab.local +short` returns 10.0.0.10; `dig @127.0.0.1 kali.org +short` returns public addresses

"Limited to local subnets" (Kali's `--local-service` default) means the VM answers only clients on its own networks, not an open resolver.

## Workarounds to revert and follow-ups

Two package files were edited to get past the old systemd and Perl. Both are restored by reinstalling the packages after a full upgrade.

| Workaround | File | Reverted by |
| --- | --- | --- |
| sysusers line commented out | `/usr/lib/sysusers.d/dnsmasq-base.conf` | `sudo apt install --reinstall -y dnsmasq-base` |
| kali-menu script skipped (only if the step 5 fallback was used) | `/var/lib/dpkg/info/kali-menu.postinst` | `sudo apt install --reinstall -y kali-menu` |

Follow-ups, in order:

- [ ] Take a VM snapshot in EVE-NG before upgrading.
- [ ] Fix the clock: `sudo timedatectl set-ntp true`, then check `timedatectl`.
- [ ] Run the full upgrade inside `tmux` so a dropped session doesn't interrupt it:

```bash
sudo apt clean
sudo apt install -y tmux && tmux new -s upgrade
sudo apt update
sudo apt full-upgrade --download-only -y
sudo DEBIAN_FRONTEND=noninteractive apt full-upgrade -y \
  -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" 2>&1 | tee ~/upgrade.log
sudo dpkg --audit
sudo apt autoremove -y
```

- [ ] Reboot only if `dpkg --audit` prints nothing; otherwise check `tail -40 ~/upgrade.log` first.
- [ ] After the reboot, reinstall `dnsmasq-base` and `kali-menu` (table above) and re-run the verification checks above.
- [ ] Replace the `lab.local` placeholder with real host records.
- [ ] EVE-NG: commit the fixed disk into the node's base image, so new nodes start from the repaired system. On the EVE-NG host, with the node stopped:

```bash
cd /opt/unetlab/tmp/0/<Lab-ID>/<node-ID>/
qemu-img commit virtioa.qcow2
```

Example:

```bash
cd /opt/unetlab/tmp/0/72b1903b-4885-4a1c-b9e2-aed46032583a/1/
qemu-img commit virtioa.qcow2
```

The commit changes the base image that every node using this template is built on. Wipe any other existing nodes that use the same image afterwards, since their saved disks were built on the old base.

## Prevention checklist for other old Kali instances

On any Kali install older than mid-2025, check these before installing a single package:

1. **Snapshot or back up first.** VM: an EVE-NG snapshot. Docker node: `dc commit <container> <name>-backup` on the EVE host.
2. **Install the new signing key** (step 1) before the first `apt update`.
3. **Check libcrypt:** `dpkg-query -W libc6 libcrypt1`. If libc6 is older than 2.31 and `libcrypt1` is missing, run `sudo apt install -y libcrypt1` before anything else. That alone avoids step 4.
4. **Check the /usr layout:** `ls -ld /bin /lib /sbin`. Current libc refuses to install unless these are links into `/usr`. Docker containers on overlayfs cannot be converted in place, so rebuild them from a current image instead.
5. **Prefer one full upgrade over single installs.** On an old rolling release, installing one package upgrades its dependencies out of step with the rest of the system.
6. **Keep a root shell open** (`sudo -i`) during core library upgrades, so a PAM breakage can be fixed without a reboot.

# The full update and upgrade as a single command:

```bash
sudo apt update && sudo apt full-upgrade -y && sudo apt autoremove -y
```
