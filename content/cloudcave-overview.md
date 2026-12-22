---
title: CloudCave — Overview
overview: true
headline: Cloud in the Cave
lede: Cloud platforms emulated inside the lab. Build, break and rebuild cloud environments on EVE-NG Pro nodes, with the real cloud CLIs, no cloud bill and nothing exposed to the internet.
section: CloudCave
category: CloudCave
tags: [cloud, localstack, azure, aws, emulation]
summary: Cloud platforms emulated in the lab, driven with the real cloud CLIs.
created: 2026-12-22T01:45:00Z
updated: 2026-12-22T01:45:00Z
---

## What CloudCave covers

Guides for running cloud platforms as emulators inside the lab. Each one starts with an emulator on an EVE-NG Pro node and ends with the real cloud CLI working against it: resource groups, networks and storage, created and torn down locally.

## How it fits with eve-ng

CloudCave builds on the lab that the eve-ng guides set up. Node images, DNS and DHCP for lab nodes, and the network they sit on are covered there; CloudCave guides link to them where a step depends on them:

- [Running LocalStack on EVE-NG Pro (Docker nodes)](#doc-localstack-on-eve-ng-pro): a LocalStack image that starts cleanly as an EVE Docker node, with its auth token baked in.
- [Lab DDI: DHCP, DNS and IP management for lab nodes (lab.internal)](#doc-lab-ddi-lab-internal): the DNS server that sends the cloud endpoint names to the emulator.
