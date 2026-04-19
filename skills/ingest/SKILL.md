---
name: mopedbrain:ingest
description: "Ingest a raw source into the mopedbrain wiki. Use when: user says 'ingest this', 'add this to the brain', provides a file path, or when pending files exist. Copies source to brain/raw/, then reads, analyzes, updates existing wiki pages, and creates new ones."
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, WebSearch
---

# mopedbrain:ingest

Ingest one or more raw sources into the wiki at `brain/compiled/`.

> **Brain directory:** All paths below use your configured brain dir. Get it with:
> ```bash
> BRAIN_DIR=$(mopedbrain config get brain_dir)
> ```
> Replace `brain/` in all paths below with `$BRAIN_DIR/`.

## Mode Detection

**Interactive mode**: User invoked this skill directly (via `/mopedbrain:ingest` or conversation).
**Batch mode**: Invoked via `mopedbrain ingest --batch` CLI or CronCreate scheduled agent.

In batch mode: skip Steps 4 (interactive overview) and all user prompts. Process everything automatically.

## Step 1 — Identify Source(s)

**If a file or directory path was provided:**
- Check if it's already inside `$BRAIN_DIR/raw/`. If yes, use it directly.
- If outside `$BRAIN_DIR/raw/`: copy it there.
  - Directory → `cp -r <src> $BRAIN_DIR/raw/<dirname>`
  - File → `cp <src> $BRAIN_DIR/raw/`
- Confirm the destination path and proceed.

**If no path was provided:**
- Use the `get_pending_files` MCP tool to list all unprocessed files.
- If no pending files: report "No pending files found." and stop.
- Process all pending files, one at a time, following the steps below for each.

## Step 2 — Infer Topic Context

- If the file lives in `$BRAIN_DIR/raw/<topic>/`: use `<topic>` as the domain context for this ingest.
- If the file lives directly in `$BRAIN_DIR/raw/`: read the first 200 lines and infer the overarching topic from the content (e.g. "machine learning", "personal finance", "travel"). State your inference before proceeding.

## Step 3 — Read Full Source

Read the entire file. Note:
- All named entities (people, places, organizations, technologies, concepts)
- Key claims and data points
- Approximate date/recency of the information
- Source type (research paper, article, transcript, report, journal entry, etc.)

## Step 4 — Interactive Overview *(interactive mode only)*

Present a concise overview to the user:

```
Source: <filename> (topic: <inferred topic>)
Type: <source type>

Key entities found: <comma-separated list>
Main claims:
  - <claim 1>
  - <claim 2>
  - <claim 3>

Existing wiki pages likely affected: <list from quick index scan>
```

Then ask once: **"Anything you want me to focus on, skip, or treat differently before I proceed?"**

Wait for one round of input. Then proceed regardless of response.

## Step 5 — Search Existing Wiki

For each key entity and main concept identified in Step 3:
1. Call the `search` MCP tool with the entity/concept name.
2. Also read `$BRAIN_DIR/compiled/index.md` for a broad first-pass.
3. Build a list of related existing pages.

## Step 6 — Update Existing Pages

For each related existing page, read it fully, then classify the relationship:

**Extend**: The new source adds new data or claims not yet in the page.
→ Add the new information to the relevant section. Add `[[new-source-slug]]` citation. Update `sources:` count in frontmatter. Update `updated:` date.

**Strengthen**: The new source corroborates an existing claim.
→ Add inline mention: "Corroborated by [[new-source-slug]]."

**Supersede**: The new source makes an existing claim stale (newer data, corrected fact).
→ Update the claim. Add a note: "Updated by [[new-source-slug]] (YYYY-MM-DD): [what changed]."

**Contradict**: The new source directly conflicts with an existing claim.
→ DO NOT silently overwrite. Instead:
1. Add a `[!warning]` callout to the page at the conflicting claim:
   ```
   > [!warning]
   > Conflict: [[existing-source-slug]] states X, but [[new-source-slug]] states Y. See conflicts.md.
   ```
2. Append an entry to `$BRAIN_DIR/compiled/conflicts.md`:
   ```
   ## [YYYY-MM-DD] <existing-source> vs <new-source>
   - Claim A (existing-source): [exact claim]
   - Claim B (new-source): [exact claim]
   - Resolution attempt: [search for corroborating evidence now using WebSearch or search MCP tool]
   - Status: RESOLVED (if you resolved it) | PENDING-USER (if you could not)
   ```
3. Attempt to resolve autonomously: use `search` MCP tool and WebSearch. If you find corroborating evidence that clearly supports one claim, mark RESOLVED and update the page.

## Step 7 — Create New Pages

For each entity or concept with no existing wiki page:
1. Read `$BRAIN_DIR/compiled/CLAUDE.md` to confirm the page template to use.
2. Read `$BRAIN_DIR/wiki-preferences.yaml` via `get_preferences` MCP tool.
3. Create `$BRAIN_DIR/compiled/pages/<slug>.md` using the Entity/Concept template.
4. For the source itself, always create a Source Summary page: `$BRAIN_DIR/compiled/pages/<source-slug>.md`.

Page slug rules: lowercase, hyphens only, no special chars. E.g. `domestic-cats`, `sleep-study-2024`.

## Step 8 — Update index.md

Edit `$BRAIN_DIR/compiled/index.md`:
- Add entries for all new pages under the correct section.
- Update the one-line summary for any page that was significantly modified.

Format: `- [[page-slug]] — one-line summary | tags: tag1, tag2 | sources: N`

## Step 9 — Append to log.md

Append one entry to `$BRAIN_DIR/compiled/log.md`:
```
## [YYYY-MM-DD] ingest | <topic>/<filename> | N pages created, M pages updated
```

## Step 10 — Mark Ingested

Call `mark_ingested_file` MCP tool:
```
path: "raw/<topic>/<filename>"  (relative to brain/)
pages_created: ["slug-1", "slug-2"]
pages_updated: ["slug-3"]
topic_inferred: "<topic>"
```

## Repeat

If processing multiple files (batch mode or no-path mode), repeat Steps 2–10 for each file.
