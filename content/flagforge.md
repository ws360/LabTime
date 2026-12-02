---
title: FlagForge: rsync & tar command builder
section: Linux
category: Linux
tags: [rsync, tar, backup, restore, cli]
summary: Build rsync and tar commands flag by flag, see what each one does, and get the matching restore command.
embed: flagforge.html
created: 2026-12-02T07:30:00Z
updated: 2026-12-02T07:30:00Z
---

## Overview

FlagForge builds `rsync` and `tar` commands one flag at a time. As you pick flags, it updates the full command, a plain-English summary of what it will do, and warnings for risky or conflicting choices.

## How to use it

1. Choose **rsync** or **tar** at the top.
2. Pick up to ten flags from the list on the right. Search or filter by category to find one.
3. Fill in **Source-Directory**, **Destination-Directory** and **Target File or Folder**. Add **REMOTE** (`user@host`) to copy to or from another machine over SSH.
4. Turn on **Monitor progress** for a live progress line (rsync) or a progress bar with `pv` (tar).
5. Copy the command. Under it, FlagForge gives the matching restore or unpack command.

Your choices are saved in this browser, so the tool opens where you left off.
