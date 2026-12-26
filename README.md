<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/labtime-logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/labtime-logo.svg">
    <img src="assets/labtime-logo.svg" alt="LabTime" width="320">
  </picture>
</p>

# LabTime

Runbooks and fixes from an EVE-NG Pro home lab: what broke, why, and the exact commands that fixed it. Every guide is tested on real hardware, with the error messages written out so you can search for them.

**[Browse the guides on the site](https://labtime.workstation360.net/)** · [Add a guide](#add-a-guide)

**A Workstation360 project** · [LabTime](https://labtime.workstation360.net/) · [Linux-Flags](https://linux-flags.workstation360.net/) · [Technology Lifecycle](https://technology-lifecycle.workstation360.net/)

## The Workstation360 family

LabTime, Linux-Flags and Technology Lifecycle are all built and maintained by **Workstation360 (WS360)**. LabTime includes both apps, and the other two each publish one of them on its own.

| Project | What it is | Site | Repo |
|---|---|---|---|
| **LabTime** | Workstation360's lab documentation hub: hands-on Linux and cloud lab guides (lɪnʊksCave, cloudCave), with lɪnʊksForge and Microsoft Azure Lifecycle Manager built in. | [labtime.workstation360.net](https://labtime.workstation360.net/) | [ws360/LabTime](https://github.com/ws360/LabTime) |
| **Linux-Flags** | lɪnʊksForge on its own: the rsync, tar, cp & scp command builder as a standalone app. | [linux-flags.workstation360.net](https://linux-flags.workstation360.net/) | [ws360/Linux-Flags](https://github.com/ws360/Linux-Flags) |
| **Technology Lifecycle** | Microsoft Azure Lifecycle Manager on its own: which Azure services are retiring, when support ends and what to move to. | [technology-lifecycle.workstation360.net](https://technology-lifecycle.workstation360.net/) | [ws360/Technology-Lifecycle](https://github.com/ws360/Technology-Lifecycle) |

Both apps are developed here in LabTime. lɪnʊksForge is published to Linux-Flags and Microsoft Azure Lifecycle Manager to Technology Lifecycle automatically (see [Publishing](#publishing)).

## Guides

<!-- guides:start -->
### CloudCave

[Overview](content/cloudcave-overview.md) · [Read on the site](https://labtime.workstation360.net/#doc-cloudcave-overview)

**CloudCave**

- [LocalStack for Azure on EVE-NG Pro](content/azure-localstack-eve-ng.md) — Drive a LocalStack for Azure node in EVE-NG Pro with the Azure CLI from Windows, WSL and lab nodes: lab DNS, lstk setup, and storage with Docker-in-Docker. · [Read on the site](https://labtime.workstation360.net/#doc-azure-localstack-eve-ng)  
  `localstack` `azure` `az-cli` `lstk` `dnsmasq` `docker` `sysbox` `eve-ng-pro`

### d'Forge

[Overview](content/dforge-overview.md) · [Read on the site](https://labtime.workstation360.net/#doc-dforge-overview)

**d'Forge**

- [Microsoft Azure Lifecycle Manager: service status and retirement dates](content/azure-lifecycle-overview.md) — What Microsoft Azure Lifecycle Manager is: a searchable list of Azure services showing which are current, which are retiring and what to move to. · [Read on the site](https://labtime.workstation360.net/#doc-azure-lifecycle)  
  `azure` `lifecycle` `retirement` `end-of-support` `migration`
  - [Overview](content/azure-lifecycle-overview.md) · [Read on the site](https://labtime.workstation360.net/#doc-azure-lifecycle-overview)
  - [How to use it](content/azure-lifecycle-how-to-use.md) · [Read on the site](https://labtime.workstation360.net/#doc-azure-lifecycle-how-to-use)
  - [Interactive app](content/azure-lifecycle-app.md) · [Read on the site](https://labtime.workstation360.net/#doc-azure-lifecycle-app)
- [Linux-Flags: rsync, tar, cp & scp command builder](content/flagforge-overview.md) — What lɪnʊksForge is: an rsync, tar, cp and scp command builder that explains every flag as you pick it. · [Read on the site](https://labtime.workstation360.net/#doc-linux-flags)  
  `rsync` `tar` `cp` `scp` `ssh` `backup` `restore` `cli`
  - [Overview](content/flagforge-overview.md) · [Read on the site](https://labtime.workstation360.net/#doc-flagforge-overview)
  - [How to use it](content/flagforge-how-to-use.md) · [Read on the site](https://labtime.workstation360.net/#doc-flagforge-how-to-use)
  - [Interactive app](content/flagforge-app.md) · [Read on the site](https://labtime.workstation360.net/#doc-flagforge-app)

### eve-ng

[Overview](content/eve-ng-overview.md) · [Read on the site](https://labtime.workstation360.net/#doc-eve-ng-overview)

**eve-ng**

- [Lab DDI: DHCP, DNS and IP management for lab nodes (lab.internal)](content/lab-ddi-lab-internal.md) — A dnsmasq Docker node for the EVE-NG Pro lab: automatic lab.internal names for every address, DHCP with hostname registration and MAC reservations, and the ddi command. · [Read on the site](https://labtime.workstation360.net/#doc-lab-ddi-lab-internal)  
  `dnsmasq` `dhcp` `dns` `ddi` `kali` `docker` `s6` `eve-ng-pro`
- [Kali instance recovery : apt key, libc and dnsmasq fix](content/kali-instance-recovery.md) — Recover a 2020-era Kali VM on EVE-NG Pro: fix the apt signing key, a libc upgrade that broke sudo and Perl, and get dnsmasq running. · [Read on the site](https://labtime.workstation360.net/#doc-kali-instance-recovery)  
  `kali` `apt` `libc` `dnsmasq` `qemu` `eve-ng-pro`
- [Running LocalStack on EVE-NG Pro (Docker nodes)](content/localstack-on-eve-ng-pro.md) — Fix "Failed to start node (12)" and license exit code 55 so LocalStack images run as EVE-NG Pro Docker nodes. · [Read on the site](https://labtime.workstation360.net/#doc-localstack-on-eve-ng-pro)  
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
   about: LocalStack     # short label for the repo's About description
   created: 2026-11-30T07:20:00Z
   updated: 2026-11-30T08:05:00Z
   ---

   ## First section
   ...
   ```

2. Commit and push to `main` (or add the file in GitHub's web editor). The workflow rebuilds the site **and this README's guide list** automatically.

## Publishing

`.github/workflows/pages.yml` runs on every push to `main`: it rebuilds `docs.json` and this README's guide list (committing them back if they changed), then deploys the site to GitHub Pages.

One-time setup: **Settings → Pages → Build and deployment → Source: GitHub Actions**. The site publishes at `https://labtime.workstation360.net/`.

`.github/workflows/sync-flagforge.yml` runs when `flagforge.html` or `content/flagforge-*.md` changes on `main`: it copies lɪnʊksForge to [Linux-Flags](https://github.com/ws360/Linux-Flags) (`index.html` and `docs/`). The copy's footer links to its own repo. Edit lɪnʊksForge here, not in Linux-Flags. It needs the `LINUX_FLAGS_TOKEN` secret: a fine-grained token for ws360/Linux-Flags with **Contents: Read and write**.

`.github/workflows/check-azure-updates.yml` runs every Monday: it reads Microsoft's Azure Updates feed, updates [Microsoft Azure Lifecycle Manager](azure-lifecycle/README.md) and republishes the site, then starts the sync below. Notices that need a person are opened as an issue. It needs no secret.

`.github/workflows/sync-lifecycle.yml` runs when `azure-lifecycle.html` or `content/azure-lifecycle-*.md` changes on `main`, and after a weekly check that saved something: it copies Microsoft Azure Lifecycle Manager to [Technology Lifecycle](https://github.com/ws360/Technology-Lifecycle) (`index.html` and `docs/`). The copy's footer links to its own repo. Edit the app here, not in Technology Lifecycle. It needs the `LIFECYCLE_TOKEN` secret: a fine-grained token for ws360/Technology-Lifecycle with **Contents: Read and write**.

`.github/workflows/update-about.yml` runs when a guide changes on `main`: it rebuilds the repo's **About** description from each guide's `about:` label (`tools/build_about.py`) and updates it on GitHub if it changed. It needs the `LABTIME_ABOUT_TOKEN` secret: a fine-grained token for ws360/LabTime with **Administration: Read and write**.

## Secrets

This repo is public. Never commit an auth token, password or other credential. Guides and scripts use placeholders such as `ls-YOUR-TOKEN`, and scripts take real values as command-line arguments.

## License

Code is under the [MIT License](LICENSES/MIT.txt). Guides are under [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt): share them with credit, not commercially. Names, logos and most images are not licensed. Details: [LICENSE.md](LICENSE.md).

---

© Workstation360 (WS360) · [LabTime](https://labtime.workstation360.net/) · [Linux-Flags](https://linux-flags.workstation360.net/) · [Technology Lifecycle](https://technology-lifecycle.workstation360.net/)
