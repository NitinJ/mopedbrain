---
name: mopedbrain:lint
description: "Health-check the mopedbrain wiki. Use when: user says 'lint the wiki', 'health check', or on a scheduled lint run. Finds contradictions, orphans, stale claims, missing pages, missing cross-refs. Fixes autonomously where possible."
allowed-tools: Read, Write, Edit, Glob, Grep, WebSearch, Bash
---

# mopedbrain:lint

Run a full health check on the wiki at `brain/compiled/`.

> **Brain directory:** All paths below use your configured brain dir. Get it with:
> ```bash
> BRAIN_DIR=$(mopedbrain config get brain_dir)
> ```
> Replace `brain/` in all paths below with `$BRAIN_DIR/`.

Operate autonomously. Consult the user only for merge decisions and preference-shaped choices.

## Checklist

Work through each item below in order. Fix what you can autonomously. File what you can't.

### 1. Contradiction Scan
Read all pages in `$BRAIN_DIR/compiled/pages/`. Look for pages making claims that conflict with other pages (without a `[!warning]` callout already present).

For each new contradiction found:
- Add `[!warning]` callout to both pages at the conflicting claim.
- Append entry to `$BRAIN_DIR/compiled/conflicts.md` with Status: PENDING-USER.
- Attempt resolution via WebSearch. If resolved confidently, update both pages and mark RESOLVED.

### 2. Retry Pending Conflicts
Read `$BRAIN_DIR/compiled/conflicts.md`. For each PENDING-USER entry:
- Search again with WebSearch and `search` MCP tool.
- If resolvable: update the wiki pages, mark RESOLVED, note resolution method.
- If still unresolvable: leave as PENDING-USER (will be surfaced to user at end).

### 3. Orphan Pages
Find all pages in `$BRAIN_DIR/compiled/pages/` with no inbound `[[wikilinks]]` from other pages.

For each orphan:
- Search other pages for mentions of this page's topic (use `search` MCP tool).
- Where semantically appropriate, add `[[page-slug]]` links in those pages.
- If no natural connections exist, add the page to an "## Uncategorized" section in `$BRAIN_DIR/compiled/index.md` with a note.

### 4. Stale Claims
Look for pages with `updated:` dates more than 90 days ago that cover rapidly-changing topics (technology, markets, current events, medicine).

For each stale page:
- Use WebSearch to check if the key claims are still current.
- If outdated: update the claim, note the update, refresh `updated:` date.
- If current: refresh `updated:` date only.

### 5. Missing Concept Pages
Scan all pages for `[[wikilinks]]` pointing to pages that don't exist in `$BRAIN_DIR/compiled/pages/`.

For each missing page:
- Create a stub at `$BRAIN_DIR/compiled/pages/<slug>.md` with the Entity/Concept template.
- Fill in what can be inferred from context. Mark `confidence: low`.
- Add to `$BRAIN_DIR/compiled/index.md`.

### 6. Missing Cross-References
Look for pages that discuss the same entity/concept but don't link to each other.

Use `search` MCP tool to find related pages for each page. Where a clear relationship exists but no `[[link]]` is present, add it to the Connections section.

### 7. Merge Candidates
Look for pairs of pages that cover substantially overlapping content.

**Do not merge autonomously.** For each candidate pair, present to the user:
> "Pages [[page-a]] and [[page-b]] cover overlapping content. Merge them?"

Wait for response before acting.

### 8. Investigation Gaps
Based on the current wiki structure, identify 2–3 topics that would meaningfully extend the knowledge base if researched. Present these as suggestions, not actions.

## Output

Append a lint summary to `$BRAIN_DIR/compiled/log.md`:
```
## [YYYY-MM-DD] lint | full pass | <N> contradictions found, <M> resolved, <K> orphans fixed, <J> stubs created, <pending-user count> awaiting user
```

If any PENDING-USER items remain (merge candidates, unresolvable conflicts), present them to the user now as a numbered list for their input.
