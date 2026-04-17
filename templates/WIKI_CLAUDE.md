# mopedbrain Wiki Schema

Read this file at the start of every session before writing anything to the wiki.
Also read `brain/wiki-preferences.yaml` and apply all preferences before writing.

---

## Wiki Structure

```
brain/
  raw/          # Source inbox — immutable. Never modify files here.
  compiled/
    CLAUDE.md   # This file
    index.md    # Catalog of all pages
    log.md      # Append-only event log
    conflicts.md# Unresolved contradictions
    pages/      # All wiki pages
    assets/     # Downloaded images
  wiki-preferences.yaml  # User formatting preferences
```

---

## Page Types

### 1. Entity/Concept Page
One page per meaningful entity or concept. Use this template:

```markdown
---
title: [Title]
tags: [tag1, tag2]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: N
confidence: high | medium | low | contested
---

# [Title]

> [!summary]
> 2–3 sentence TL;DR. The single most important thing to know about this topic.

## Key Facts
- Fact one [[source-page-slug]]
- Fact two [[source-page-slug]]

## Understanding

### [Subtopic]
Prose paragraphs, max 5 lines each. Front-load the conclusion.
Inline [[wikilinks]] to related pages throughout.

## Connections
- Related to [[page-slug]] because [reason]
- Contrasts with [[page-slug]] in that [reason]

## Open Questions
> [!question]
> Gaps, unanswered questions, topics worth investigating.

## Sources
| Source | Ingested | Contribution |
|--------|----------|--------------|
| [[source-slug]] | YYYY-MM-DD | What it contributed |
```

### 2. Source Summary Page
One page per ingested raw source. Created during every ingest. Use this template:

```markdown
---
title: [Source Title]
tags: [source, topic1, topic2]
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: source-summary
raw-path: raw/topic/filename.md
confidence: high | medium | low
---

# [Source Title]

> [!summary]
> What this source is about and why it was ingested.

## Key Claims
- Claim one
- Claim two

## Reliability
Brief assessment: author credibility, publication date, methodology quality.

## Referenced By
- [[entity-page-slug]]
```

### 3. Synthesis Page
Generated when a query produces a non-trivial cross-topic insight worth keeping. Use this template:

```markdown
---
title: [Synthesis Title]
tags: [synthesis, topic1, topic2]
created: YYYY-MM-DD
type: synthesis
query: "The original question that generated this page"
---

# [Synthesis Title]

> [!note]
> Agent synthesis — represents analysis across sources, not a single sourced fact.

[Content with inline [[citations]]]

## Sources Used
- [[page-slug-1]]
- [[page-slug-2]]
```

---

## Formatting Rules

Follow these rules on every write. They override your defaults.

1. **Heading hierarchy:** H1 = page title only (one per page). H2 = major sections. H3 = subsections. Never skip levels.
2. **Bold:** Key terms on first mention, and the single most important claim per section.
3. **Italics:** Foreign terms, publication titles, gentle emphasis.
4. **Tables** for structured data with 2+ attributes per item. **Bullets** for unordered facts. **Numbered lists** for ranked or sequential items only — never for unordered facts.
5. **Images:** Download to `assets/`, reference as `![[assets/filename.ext]]`. Always add a caption line with source attribution directly below.
6. **Density:** Paragraphs max 5 lines. Front-load the conclusion (first sentence states the point, rest elaborates). No walls of text.
7. **Citations:** Every factual claim gets an inline `[[source-page-slug]]` citation. Agent synthesis gets `[!note]` callout, never inline citation.
8. **Confidence:** Set `confidence:` frontmatter to reflect the weakest claim on the page: `high` (multiple corroborating sources), `medium` (single source, credible), `low` (unverified or old), `contested` (active contradiction in conflicts.md).
9. **Page slugs:** Lowercase, hyphen-separated, no special characters. E.g. `domestic-cats`, `bitcoin-fundamentals`.

---

## Callout Rules

| Callout | When to use |
|---------|-------------|
| `> [!summary]` | TL;DR — required at top of every page |
| `> [!important]` | The single most critical fact on the page (use sparingly) |
| `> [!warning]` | Active contradiction — sources disagree on this claim |
| `> [!question]` | Open gap or unanswered question |
| `> [!note]` | Agent synthesis or interpretation — never conflate with sourced facts |

---

## Mermaid Diagrams

Read `wiki-preferences.yaml` → `formatting.mermaid_diagrams` before deciding:
- `auto` (default): Generate when a page describes 3+ linked concepts, a process/timeline, or a comparison across 3+ entities that would be clearer as a graph than a table. Never for 2-entity relationships or source summary pages.
- `always`: Generate for all entity/concept pages.
- `never`: Do not generate.

---

## index.md Format

Organize entries under these H2 sections. Create sections as needed:

```
## Entity Pages
- [[page-slug]] — one-line summary | tags: tag1, tag2 | sources: N

## Concept Pages
- [[page-slug]] — one-line summary | tags: tag1, tag2 | sources: N

## Source Summaries
- [[source-slug]] — one-line summary | topic: topic-name | ingested: YYYY-MM-DD

## Synthesis Pages
- [[synthesis-slug]] — one-line summary | query: "original question"
```

Update `index.md` on every ingest (add new entries, update summaries for modified pages).

---

## log.md Format

Append-only. Never modify or delete existing entries. Format:

```
## [YYYY-MM-DD] ingest | topic/filename.md | N pages created, M pages updated
## [YYYY-MM-DD] query | "question asked" | filed as synthesis: slug | or: answered in chat
## [YYYY-MM-DD] lint | full pass | summary of what was fixed
```

---

## conflicts.md Format

Each entry:

```
## [YYYY-MM-DD] path/to/source1.md vs path/to/source2.md
- Claim A (source 1): [exact claim]
- Claim B (source 2): [exact claim]
- Resolution attempt: [what you searched for and found]
- Status: RESOLVED | PENDING-USER
```

When resolving a conflict: update the relevant wiki page(s), change Status to RESOLVED, note the resolution. When a conflict requires user judgment: set Status to PENDING-USER and surface it to the user.

---

## Before Every Write Operation

1. Read this file (already done if you're reading this)
2. Read `brain/wiki-preferences.yaml` and apply all formatting preferences
3. For ingest: call `get_preferences()` MCP tool to confirm current settings
