---
title: eve-ng — Overview
overview: true
headline: Fixes for a bare-metal EVE-NG Pro lab
lede: Getting nodes to start, connecting them, and fixing what breaks. Every guide starts from a real failure and ends with commands that work.
section: eve-ng
category: eve-ng
tags: [eve-ng, eve-ng-pro, lab]
summary: Guides for the EVE-NG Pro lab, and the lab they're tested on.
created: 2026-12-03T06:15:00Z
updated: 2026-12-03T06:15:00Z
---

## What eve-ng covers

Guides for the EVE-NG Pro lab: getting nodes to start, connecting them, and fixing what breaks. Each one starts from a real failure and ends with commands that work, tested on the lab below.

## The lab

- **Host:** EVE-NG Pro on bare metal, running Docker and QEMU nodes.
- **Workstation:** Windows with WSL and the Azure CLI, using the EVE-NG web UI and SSH to the host.
- **Network:** Cisco, for the LAN and internet uplink. Nodes that need the internet sit on an EVE cloud network (Cloud0) bridged to the LAN.
- **Nodes:** LocalStack (AWS, Azure, Snowflake), Ubuntu and Kali Linux.

## How each guide is laid out

Every guide follows the same shape, so you can jump straight to the part you need:

- **Overview**: what fails, and every reason it fails.
- **Prerequisites**: the access, accounts and licenses you need first.
- **Steps**: numbered commands, manual and scripted.
- **Verify**: what a passing result looks like.
- **Troubleshooting**: symptom, where it shows, cause and fix.
- **Limitations**: what still won't work, and upkeep.
