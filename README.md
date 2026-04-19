# mopedbrain

A Claude Code plugin that converts raw knowledge into a maintained, Obsidian-compatible wiki. Ingest sources, query your knowledge base, resolve contradictions, and keep everything current.

## What it does

- **Ingest** — drop files (markdown, text, PDF, HTML) into your brain and Claude processes them into structured wiki pages
- **Query** — BM25 search + semantic synthesis across your wiki
- **Lint** — health-check: find contradictions, stale claims, orphaned pages, missing cross-references
- **Init** — one-time setup: creates directory structure, Obsidian config, scheduled batch ingest

## Installation

### Requirements

- Python 3.11+
- [Claude Code](https://claude.ai/code) CLI

### Install the plugin

```bash
# From GitHub
claude plugin add https://github.com/nitinjaglan/mopedbrain

# Or from local clone
git clone https://github.com/nitinjaglan/mopedbrain
claude plugin add ./mopedbrain
```

### Install the Python package (required for CLI + MCP server)

```bash
pip install mopedbrain
# or for development
pip install -e ./mopedbrain
```

### Initialize your wiki

In Claude Code:
```
/mopedbrain:init
```

This will ask where you want your brain directory (default: `~/brain/`), create the directory structure, and optionally set up scheduled batch ingest.

## Usage

All commands are available as Claude Code slash commands:

| Command | What it does |
|---------|-------------|
| `/mopedbrain:init` | One-time setup |
| `/mopedbrain:ingest` | Ingest a source file into the wiki |
| `/mopedbrain:query` | Query your knowledge base |
| `/mopedbrain:lint` | Health-check and repair |

## CLI

The `mopedbrain` CLI is available after `pip install`:

```bash
# Show status
mopedbrain status

# Copy a file to raw/ for ingestion
mopedbrain ingest path/to/file.md

# List pending files
mopedbrain ingest --pending

# BM25 search
mopedbrain search "quantum computing"

# Configure brain directory
mopedbrain config set-brain-dir ~/my-brain

# Show current brain dir
mopedbrain config get brain_dir
```

## Directory structure

After `/mopedbrain:init`, your brain directory looks like:

```
~/brain/
├── raw/                    # Drop source files here
├── compiled/
│   ├── CLAUDE.md           # Wiki schema (read before every write)
│   ├── index.md            # Master index of all pages
│   ├── log.md              # Append-only ingest log
│   ├── conflicts.md        # Contradiction tracking
│   └── pages/              # Your wiki pages live here
├── wiki-preferences.yaml   # Formatting & presentation prefs
├── .mopedbrain/            # Ingest manifest (internal)
└── .obsidian/              # Obsidian vault config
```

## Wiki page types

- **Entity/Concept pages** — people, places, things, ideas
- **Source Summary pages** — what a document said
- **Synthesis pages** — cross-source conclusions with citations

## Configuration

Brain directory is stored in `~/.config/mopedbrain/config.yaml`:

```yaml
brain_dir: ~/brain
```

Wiki formatting preferences live in `~/brain/wiki-preferences.yaml`:

```yaml
formatting:
  mermaid_diagrams: auto   # auto | always | never
  max_paragraph_lines: 5
  prefer_tables: true
presentation:
  theme: minimal
```

## MCP Server

The plugin exposes a FastMCP server with 6 tools used by Claude during skill execution:

- `search` — BM25 search over wiki pages
- `get_pending_files` — list unprocessed raw files
- `get_conflicts` — read conflicts.md
- `mark_ingested_file` — record processed files
- `get_preferences` — read wiki preferences
- `update_preferences` — update a preference

## License

MIT
