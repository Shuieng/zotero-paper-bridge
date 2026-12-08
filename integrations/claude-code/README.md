# Claude Code Integration

## 1. Install `zotero-paper-bridge` on your Linux host (with local Zotero 7)

```bash
./scripts/install-server.sh --no-antigravity
```

## 2. Register the private read-only Zotero MCP server

```bash
claude mcp add zotero -e ZOTERO_LOCAL=true -- "$HOME/.local/bin/zotero-mcp-paper-bridge"
```

Run `paper-bridge --help` for ingestion, batch, and offline queue commands.
