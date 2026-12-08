# Zotero Plugin (Antigravity)

Bundles the Zotero 7 read-only MCP server (`zotero_library`) with `paper-bridge` local literature ingestion.

## Installation

Run `./scripts/install-server.sh --with-antigravity` from the repository root. It links the plugin into `~/.gemini/config/plugins/zotero/` and writes the resolved path to `zotero-mcp-paper-bridge` in `mcp_config.json`.
