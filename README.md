# family-law-mcp

MCP server with three tools: `list_acts`, `get_section`, `search`. It ships with HMA, HSA, HAMA, SMA, GWA and the Constitution, imported from the dataset bundled in `upstream/indian-legal-mcp/` (see its `SOURCE.md` and `THIRD_PARTY_LICENSE`). The text is not verified against official sources.

## Add the missing Hindu Minority and Guardianship Act

1. Save the official PDF as `pdfs/hmga.pdf` and fill in `as_on` in `pdfs/acts.json`.
2. Run `uv run family-law-ingest pdfs/acts.json`.

## Rebuild from the bundled dataset

Run `uv run family-law-import` (reads `upstream/indian-legal-mcp/` by default), then check sample sections against official text.

## Publish

Commit the project, including `src/family_law_mcp/data/sections.json`, to an internal Git repository.

## Add to CodeMie

Assistant > Tools > MCP Servers > Manual Setup > JSON:

```json
{
  "command": "uvx",
  "args": ["--from", "git+https://YOUR_GIT_HOST/YOUR_GROUP/family-law-mcp", "family-law-mcp"]
}
```

Set `allow_user_context` to false. The MCP Connect container must be able to reach and authenticate to your repository.
