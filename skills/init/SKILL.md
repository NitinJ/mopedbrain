---
name: mopedbrain:init
description: "Initialize the mopedbrain wiki. Use when: user says 'set up mopedbrain', 'initialize the brain', or when brain/compiled/CLAUDE.md does not exist. Scaffolds brain/ directory structure, generates wiki schema, sets up Obsidian config, and configures scheduled batch ingest."
allowed-tools: Bash, Read, Write, Edit, Glob
---

# mopedbrain:init

One-time setup for the mopedbrain wiki. Safe to re-run — won't overwrite existing files.

## Step 1 — Create Directory Structure

```bash
mkdir -p brain/raw
mkdir -p brain/compiled/pages
mkdir -p brain/compiled/assets
mkdir -p brain/.mopedbrain
mkdir -p brain/.obsidian/snippets
```

## Step 2 — Generate Wiki Schema

Check if `brain/compiled/CLAUDE.md` exists. If not:

Copy `brain/brain_code/mopedbrain/templates/WIKI_CLAUDE.md` to `brain/compiled/CLAUDE.md`.

```bash
cp brain/brain_code/mopedbrain/templates/WIKI_CLAUDE.md brain/compiled/CLAUDE.md
```

## Step 3 — Initialize Wiki Files

For each file, create only if it does not already exist:

- `brain/compiled/index.md` — copy from `templates/index_template.md`
- `brain/compiled/log.md` — copy from `templates/log_template.md`
- `brain/compiled/conflicts.md` — copy from `templates/conflicts_template.md`

```bash
[ -f brain/compiled/index.md ] || cp brain/brain_code/mopedbrain/templates/index_template.md brain/compiled/index.md
[ -f brain/compiled/log.md ] || cp brain/brain_code/mopedbrain/templates/log_template.md brain/compiled/log.md
[ -f brain/compiled/conflicts.md ] || cp brain/brain_code/mopedbrain/templates/conflicts_template.md brain/compiled/conflicts.md
```

## Step 4 — Write Default Preferences

If `brain/wiki-preferences.yaml` does not exist:

```bash
[ -f brain/wiki-preferences.yaml ] || cp brain/brain_code/mopedbrain/templates/preferences_template.yaml brain/wiki-preferences.yaml
```

## Step 5 — Scaffold Obsidian Config

If `brain/.obsidian/appearance.json` does not exist:

```bash
[ -f brain/.obsidian/appearance.json ] || cp brain/brain_code/mopedbrain/templates/obsidian/appearance.json brain/.obsidian/appearance.json
[ -f brain/.obsidian/snippets/mopedbrain.css ] || cp brain/brain_code/mopedbrain/templates/obsidian/mopedbrain.css brain/.obsidian/snippets/mopedbrain.css
```

Tell the user: **Open `brain/` as your Obsidian vault (File → Open Folder). Install the Minimal theme and enable the Minimal Theme Settings, Style Settings, and Dataview community plugins. Enable the `mopedbrain` CSS snippet in Settings → Appearance → CSS snippets.**

## Step 6 — Set Up Scheduled Batch Ingest

Ask the user: **"What schedule should I use for automated batch ingest? Options: (a) daily at 10pm, (b) every 6 hours, (c) custom — or skip for now."**

Based on their answer, use the CronCreate tool to set up a scheduled agent:

For daily at 10pm:
```
Schedule: 0 22 * * *
Prompt: "Run /mopedbrain:ingest in batch mode. Process all pending files in brain/raw/ using the mopedbrain:ingest skill. No interactive prompts — process everything automatically and append results to brain/compiled/log.md."
```

For every 6 hours:
```
Schedule: 0 */6 * * *
Prompt: same as above
```

For skip: do nothing and note: "Batch ingest not scheduled. Run `mopedbrain ingest --batch` manually, or run /mopedbrain:ingest in Claude."

## Step 7 — Report Existing Raw Files

```bash
find brain/raw -type f | wc -l
```

Report the count. If > 0: ask **"Found N file(s) in brain/raw/. Ingest them now or later?"**

If "now": immediately invoke the mopedbrain:ingest skill (interactive mode).
If "later": note that the user can run `/mopedbrain:ingest` whenever ready.

## Completion Report

Summarize what was set up:
- Which directories were created
- Which files were generated
- Whether Obsidian config was written
- Cron schedule (or skipped)
- Pending files count
