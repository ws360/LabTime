---
title: FlagForge — How to use it
group: FlagForge
order: 2
section: d'Forge
category: FlagForge
tags: [rsync, tar, backup, restore, cli]
summary: Build an rsync or tar command in FlagForge, step by step.
created: 2026-12-02T07:30:00Z
updated: 2026-12-02T07:55:00Z
---

## 1. Choose rsync or tar

Use the switch at the top of the app. Each command keeps its own flags and paths.

## 2. Pick flags

Pick up to ten flags from the **Flags** list. Search, or filter by category. Your picks appear under **Selected flags**; click × to remove one. tar takes one operation (`-c`, `-x`, `-t` and so on), so picking another swaps it out.

## 3. Fill in the paths

Fill in **Source-Directory**, **Destination-Directory** and **Target File or Folder**. Add **REMOTE** (`user@host`) to copy to or from another machine over SSH.

## 4. Monitor progress (optional)

Turn on **Monitor progress** for a live progress line (rsync, overall or per file) or a progress bar with `pv` (tar). It doesn't use any of your ten flags.

## 5. Copy the command

Click **Copy**. Switch between **Short flags** and **Long flags** to change the style. Under it, FlagForge gives the matching restore or unpack command, and a command to check what's inside first.
