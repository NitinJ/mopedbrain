---
name: mopedbrain:query
description: "Answer a question using the mopedbrain wiki. Use when: user asks a question about their knowledge base, says 'search the wiki', or asks what the wiki says about a topic. Reads index and pages, synthesizes answer with citations, optionally files result as new wiki page."
allowed-tools: Read, Glob, Write, Edit, WebSearch
---

# mopedbrain:query

Answer questions using the wiki at `brain/compiled/`.

> **Brain directory:** All paths below use your configured brain dir. Get it with:
> ```bash
> BRAIN_DIR=$(mopedbrain config get brain_dir)
> ```
> Replace `brain/` in all paths below with `$BRAIN_DIR/`.

## Step 1 — Read Index

Read `$BRAIN_DIR/compiled/index.md` in full. Identify all pages that might be relevant to the query.

## Step 2 — Search for Precision

Use the `search` MCP tool with the user's query. Cross-reference results with the index scan.

Build a final list of pages to read.

## Step 3 — Read Relevant Pages

Read each relevant page in `$BRAIN_DIR/compiled/pages/` fully.

## Step 4 — Synthesize Answer

Write the answer with `[[page-slug]]` citations inline for every claim. Be explicit about:
- What the wiki knows confidently (high/medium confidence pages)
- What is contested (pages with `[!warning]` callouts or `confidence: contested`)
- What the wiki does not yet cover (gaps)

## Step 5 — File Back (if non-trivial)

Assess: is this answer a synthesis across multiple sources that would be valuable to preserve?

If yes:
1. Write a Synthesis page to `$BRAIN_DIR/compiled/pages/<synthesis-slug>.md` using the Synthesis template from `$BRAIN_DIR/compiled/CLAUDE.md`.
2. Add an entry to `$BRAIN_DIR/compiled/index.md` under "## Synthesis Pages".
3. Append to `$BRAIN_DIR/compiled/log.md`:
   ```
   ## [YYYY-MM-DD] query | "<question>" | filed as synthesis: <slug>
   ```

If no: append to log anyway:
```
## [YYYY-MM-DD] query | "<question>" | answered in chat, not filed
```
