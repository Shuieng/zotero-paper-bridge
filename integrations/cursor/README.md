# Cursor Integration

## 1. Install `zotero-paper-bridge` on your Linux host (with local Zotero 7)

```bash
./scripts/install-server.sh --no-antigravity
```

## 2. Add the Zotero MCP server in `.cursor/mcp.json` (or global `~/.cursor/mcp.json`)

Replace `<YOUR_HOME>` with your home directory:

```json
{
  "mcpServers": {
    "zotero": {
      "command": "<YOUR_HOME>/.local/bin/zotero-mcp-paper-bridge",
      "env": {
        "ZOTERO_LOCAL": "true"
      }
    }
  }
}
```

Run `paper-bridge --help` for ingestion, batch, and offline queue commands.
