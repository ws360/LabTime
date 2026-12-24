---
title: Linux-Flags — How to use it
group: Linux-Flags
order: 2
section: d'Forge
category: d'Forge
tags: [rsync, tar, cp, scp, ssh, backup, restore, cli]
summary: Build an rsync, tar, cp or scp command in lɪnʊksForge, step by step.
created: 2026-12-02T07:30:00Z
updated: 2026-12-13T04:30:00Z
---

## 1. Choose rsync, tar, cp or scp

Use the switch at the top of the app. Each command keeps its own flags and paths.

## 2. Pick flags

Pick up to ten flags from the **Flags** list. Search, or filter by category. Your picks appear under **Selected flags**; click × to remove one. tar takes one operation (`-c`, `-x`, `-t` and so on), so picking another swaps it out.

## 3. Fill in the paths

Fill in **Source-Directory**, **Destination-Directory** and **Target File or Folder**. For rsync, tar and scp, add **REMOTE** (`user@host`) to copy to or from another machine over SSH. For scp, pick **Send to REMOTE** (from this machine to REMOTE) or **Get from REMOTE** (from REMOTE to this machine); the fields that are on REMOTE are marked. cp only copies on this machine, so it has no REMOTE field.

## 4. Monitor progress (optional)

Turn on **Monitor progress** for a live progress line (rsync, overall or per file), a progress bar with `pv` (tar), the `progress` tool following cp, or scp's built-in meter (turning it off adds `-q`). It doesn't use any of your ten flags.

## 5. Copy the command

Click **Copy**. Switch between **Short flags** and **Long flags** to change the style (scp only has short flags, so the switch is off there). Under the command, lɪnʊksForge gives the matching restore command (rsync, cp and scp) or unpack command (tar), and a command to check what's inside first.
