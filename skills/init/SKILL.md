---
name: mopedbrain:init
description: "Initialize the mopedbrain wiki. Use when: user says 'set up mopedbrain', 'initialize the brain', or when brain/compiled/CLAUDE.md does not exist. Scaffolds brain/ directory structure, generates wiki schema, sets up Obsidian config, and configures scheduled batch ingest."
allowed-tools: Bash, Read, Write, Edit, Glob
---

# mopedbrain:init

One-time setup for the mopedbrain wiki. Safe to re-run — won't overwrite existing files.

## Step 0 — Configure Brain Directory

Ask the user: **"Where should your brain wiki be stored? [default: ~/brain]"**

If the user gives a custom path, run:
```bash
mopedbrain config set-brain-dir <their-path>
```

If they accept the default, skip this step — `~/brain` is the default.

Then set a shell variable for use in subsequent steps:
```bash
BRAIN_DIR=$(mopedbrain config get brain_dir)
echo "Brain directory: $BRAIN_DIR"
```

## Step 1 — Create Directory Structure

```bash
mkdir -p $BRAIN_DIR/raw
mkdir -p $BRAIN_DIR/compiled/pages
mkdir -p $BRAIN_DIR/compiled/assets
mkdir -p $BRAIN_DIR/.mopedbrain
mkdir -p $BRAIN_DIR/.obsidian/snippets
```

## Step 2 — Generate Wiki Schema

Check if `$BRAIN_DIR/compiled/CLAUDE.md` exists. If not:

Copy `$(mopedbrain templates-dir)/WIKI_CLAUDE.md` to `$BRAIN_DIR/compiled/CLAUDE.md`.

```bash
cp $(mopedbrain templates-dir)/WIKI_CLAUDE.md $BRAIN_DIR/compiled/CLAUDE.md
```

## Step 3 — Initialize Wiki Files

For each file, create only if it does not already exist:

- `$BRAIN_DIR/compiled/index.md` — copy from `templates/index_template.md`
- `$BRAIN_DIR/compiled/log.md` — copy from `templates/log_template.md`
- `$BRAIN_DIR/compiled/conflicts.md` — copy from `templates/conflicts_template.md`

```bash
[ -f $BRAIN_DIR/compiled/index.md ] || cp $(mopedbrain templates-dir)/index_template.md $BRAIN_DIR/compiled/index.md
[ -f $BRAIN_DIR/compiled/log.md ] || cp $(mopedbrain templates-dir)/log_template.md $BRAIN_DIR/compiled/log.md
[ -f $BRAIN_DIR/compiled/conflicts.md ] || cp $(mopedbrain templates-dir)/conflicts_template.md $BRAIN_DIR/compiled/conflicts.md
```

## Step 4 — Write Default Preferences

If `$BRAIN_DIR/wiki-preferences.yaml` does not exist:

```bash
[ -f $BRAIN_DIR/wiki-preferences.yaml ] || cp $(mopedbrain templates-dir)/preferences_template.yaml $BRAIN_DIR/wiki-preferences.yaml
```

## Step 5 — Scaffold Obsidian Config

If `$BRAIN_DIR/.obsidian/appearance.json` does not exist:

```bash
[ -f $BRAIN_DIR/.obsidian/appearance.json ] || cp $(mopedbrain templates-dir)/obsidian/appearance.json $BRAIN_DIR/.obsidian/appearance.json
[ -f $BRAIN_DIR/.obsidian/snippets/mopedbrain.css ] || cp $(mopedbrain templates-dir)/obsidian/mopedbrain.css $BRAIN_DIR/.obsidian/snippets/mopedbrain.css
```

Tell the user: **Open `$BRAIN_DIR/` as your Obsidian vault (File → Open Folder). Install the Minimal theme and enable the Minimal Theme Settings, Style Settings, and Dataview community plugins. Enable the `mopedbrain` CSS snippet in Settings → Appearance → CSS snippets.**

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
find $BRAIN_DIR/raw -type f | wc -l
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
