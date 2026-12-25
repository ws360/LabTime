---
title: Azure Lifecycle — Overview
group: Azure Lifecycle
group_title: Microsoft Azure Lifecycle Manager: service status and retirement dates
order: 1
section: d'Forge
category: d'Forge
tags: [azure, lifecycle, retirement, end-of-support, migration]
summary: What Microsoft Azure Lifecycle Manager is: a searchable list of Azure services showing which are current, which are retiring and what to move to.
about: the Microsoft Azure Lifecycle Manager
created: 2026-12-24T06:00:00Z
updated: 2026-12-25T06:00:00Z
---

## What it is

Microsoft Azure Lifecycle Manager tracks more than 250 Azure services through their life: in preview, generally available, retiring or no longer supported. For each one that's ending, it shows the date, the days left and what to move to.

## What you get

- A dashboard with totals, the next deadlines, services by category and risk distribution. Click a number to see the services behind it.
- Search, categories and sorting across the whole list.
- For retiring services: the replacement, migration notes and steps, and a link to Microsoft's page.
- A view by end date, grouped by year.
- A timeline that shows each service from preview to end of support.
- The list you're looking at as a CSV file.

## Where the information comes from

Every service marked as retiring or no longer supported was checked in December 2026, mostly against Microsoft's own pages. Each entry shows the date it was last checked, or says that it hasn't been. Most launch and preview dates haven't been checked.

> **Note:** Confirm a date on Microsoft's page before you plan around it. This is an independent project, not a Microsoft product.

## How it stays current

Every Monday a job reads Microsoft's [Azure Updates](https://azure.microsoft.com/updates) feed. When Microsoft announces an exact retirement date for a whole service in the list, the app updates by itself. Notices about a single feature, version or region are listed for a person to review. New services are drafted from Microsoft's notice and added once a person approves them. The app's banner shows the date of the last check.
