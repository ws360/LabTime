<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/labtime-logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/labtime-logo.svg">
    <img src="assets/labtime-logo.svg" alt="LabTime" width="320">
  </picture>
</p>

# LabTime

Runbooks and fixes from an EVE-NG Pro home lab: what broke, why, and the exact commands that fixed it. Every guide is tested on real hardware, with the error messages written out so you can search for them.

**[Browse the guides on the site](https://ws360.github.io/LabTime/)** · [Add a guide](#add-a-guide)

**A Workstation360 product** · [LabTime](https://ws360.github.io/LabTime/) · [Linux-Flags](https://ws360.github.io/Linux-Flags/)

## The Workstation360 family

LabTime and Linux-Flags are both built and maintained by **Workstation360 (WS360)**. They share the same FlagForge app.

| Product | What it is | Site | Repo |
|---|---|---|---|
| **LabTime** | Workstation360's lab documentation hub: hands-on Linux and cloud lab guides (lɪnʊksCave, cloudCave), with FlagForge built in. | [ws360.github.io/LabTime](https://ws360.github.io/LabTime/) | [ws360/LabTime](https://github.com/ws360/LabTime) |
| **Linux-Flags** | FlagForge on its own: the rsync, tar, cp & scp command builder as a standalone app. | [ws360.github.io/Linux-Flags](https://ws360.github.io/Linux-Flags/) | [ws360/Linux-Flags](https://github.com/ws360/Linux-Flags) |

FlagForge is developed here in LabTime and published to Linux-Flags automatically (see [Publishing](#publishing)).

## Guides

<!-- guides:start -->
### d'Forge

[Overview](content/dforge-overview.md) · [Read on the site](https://ws360.github.io/LabTime/#doc-dforge-overview)

**d'Forge**

- [FlagForge: rsync, tar, cp & scp command builder](content/flagforge-overview.md) — What FlagForge is: an rsync, tar, cp and scp command builder that explains every flag as you pick it. · [Read on the site](https://ws360.github.io/LabTime/#doc-flagforge)  
  `rsync` `tar` `cp` `scp` `ssh` `backup` `restore` `cli`
  - [Overview](content/flagforge-overview.md) · [Read on the site](https://ws360.github.io/LabTime/#doc-flagforge-overview)
  - [How to use it](content/flagforge-how-to-use.md) · [Read on the site](https://ws360.github.io/LabTime/#doc-flagforge-how-to-use)
  - [Interactive app](content/flagforge-app.md) · [Read on the site](https://ws360.github.io/LabTime/#doc-flagforge-app)

### eve-ng

[Overview](content/eve-ng-overview.md) · [Read on the site](https://ws360.github.io/LabTime/#doc-eve-ng-overview)

**eve-ng**

- [Lab DDI: DHCP, DNS and IP management for lab nodes (lab.internal)](content/lab-ddi-lab-internal.md) — A dnsmasq Docker node for the EVE-NG Pro lab: automatic lab.internal names for every address, DHCP with hostname registration and MAC reservations, and the ddi command. · [Read on the site](https://ws360.github.io/LabTime/#doc-lab-ddi-lab-internal)  
  `dnsmasq` `dhcp` `dns` `ddi` `kali` `docker` `s6` `eve-ng-pro`
- [Deploying LocalStack in EVE-NG Pro](content/azure-localstack-eve-ng.md) — Drive a LocalStack for Azure node in EVE-NG Pro with the Azure CLI from Windows, WSL and lab nodes: lab DNS, lstk setup, and storage with Docker-in-Docker. · [Read on the site](https://ws360.github.io/LabTime/#doc-azure-localstack-eve-ng)  
  `localstack` `azure` `az-cli` `lstk` `dnsmasq` `docker` `sysbox` `eve-ng-pro`
- [Kali instance recovery : apt key, libc and dnsmasq fix](content/kali-instance-recovery.md) — Recover a 2020-era Kali VM on EVE-NG Pro: fix the apt signing key, a libc upgrade that broke sudo and Perl, and get dnsmasq running. · [Read on the site](https://ws360.github.io/LabTime/#doc-kali-instance-recovery)  
  `kali` `apt` `libc` `dnsmasq` `qemu` `eve-ng-pro`
- [Running LocalStack on EVE-NG Pro (Docker nodes)](content/localstack-on-eve-ng-pro.md) — Fix "Failed to start node (12)" and license exit code 55 so LocalStack images run as EVE-NG Pro Docker nodes. · [Read on the site](https://ws360.github.io/LabTime/#doc-localstack-on-eve-ng-pro)  
  `localstack` `docker` `eve-ng-pro` `aws` `azure` `snowflake`
<!-- guides:end -->

## Add a guide

1. Create `content/<short-name>.md` (lowercase letters, digits, hyphens). The file name becomes the guide's address on the site (`#doc-<short-name>`).

   ```markdown
   ---
   title: Running LocalStack on EVE-NG Pro (Docker nodes)
   section: EVE-NG        # platform: group heading on the site and in this README
   category: LocalStack   # topic: tab on the site, sub-heading in this README
   tags: [localstack, docker]
   summary: One line shown on the site and in this README.
   created: 2026-11-30T07:20:00Z
   updated: 2026-11-30T08:05:00Z
   ---

   ## First section
   ...
   ```

2. Commit and push to `main` (or add the file in GitHub's web editor). The workflow rebuilds the site **and this README's guide list** automatically.
3. Optional local preview: `python3 tools/build_docs.py`, then `python3 -m http.server` and open http://localhost:8000.

A guide written in the Claude editor moves over with **Copy as Markdown**: paste it into a new file, move the `# Title` line into the front matter, and add the other fields.

When a guide covers a new subject, also add it to the repo's **About** description and **Topics** (⚙️ next to About), so the repo shows up in GitHub searches for that subject.

## Layout

| Path | What it is |
| --- | --- |
| `index.html` | The whole site: welcome page (`#`), library (`#library`), guide view, editor. One self-contained page. |
| `content/*.md` | One guide per file. |
| `content/docs.json` | Generated from `content/*.md`; the site reads it when it runs outside claude.ai. |
| `tools/build_docs.py` | Builds `content/docs.json` and the guide list above. |
| `scripts/` | Scripts the guides use, e.g. `fix-localstack-images.sh`. |
| `assets/` | LabTime icon (SVG, 512px PNG) and logo: `labtime-logo.svg` (dark text, light backgrounds) and `labtime-logo-dark.svg` (white text, dark backgrounds); `labtime-social-preview.png` (1280×640, the repo's link preview image). |
| `labtime-1.png` | Illustration in the site's green band. |

## Publishing

`.github/workflows/pages.yml` runs on every push to `main`: it rebuilds `docs.json` and this README's guide list (committing them back if they changed), then deploys the site to GitHub Pages.

One-time setup: **Settings → Pages → Build and deployment → Source: GitHub Actions**. The site publishes at `https://ws360.github.io/LabTime/`.

`.github/workflows/sync-flagforge.yml` runs when `flagforge.html` or `content/flagforge-*.md` changes on `main`: it copies FlagForge to [Linux-Flags](https://github.com/ws360/Linux-Flags) (`index.html` and `docs/`). Edit FlagForge here, not in Linux-Flags. It needs the `LINUX_FLAGS_TOKEN` secret: a fine-grained token for ws360/Linux-Flags with **Contents: Read and write**.

## Secrets

This repo is public. Never commit an auth token, password or other credential. Guides and scripts use placeholders such as `ls-YOUR-TOKEN`, and scripts take real values as command-line arguments.

---

© Workstation360 (WS360) · [LabTime](https://ws360.github.io/LabTime/) · [Linux-Flags](https://ws360.github.io/Linux-Flags/)
