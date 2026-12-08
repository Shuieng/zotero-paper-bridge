# Unified Self-Owned MCP Server Replacing Third-Party `zotero-mcp`

Status: accepted

We are replacing the thin `zotero-mcp` wrapper (`zotero-mcp-paper-bridge`) with a self-owned unified MCP server over the existing private `zotero-read.sock` proxy (and authenticated helper channel for explicit archive/export actions). Relying on third-party `zotero-mcp` exposes only three tools and funnels agents into a monolithic `pdftotext`-backed `zotero_item_fulltext` dump that mangles equations, ignores figures and supplements, and silently truncates appendices.

## Considered Options

- **Run a second MCP server alongside `zotero-mcp`**: Avoids reimplementing basic search/metadata calls, but splits user configuration across two servers and leaves the legacy `zotero_item_fulltext` shortcut accessible to agents.
- **Continue monkey-patching `zotero-mcp` to inject reading tools**: Tightly couples our tool surface to upstream internal layouts that can break across releases.
- **Self-owned unified MCP server (chosen)**: Gives full control over library search, multimodal manifest inspection, targeted section/equation/figure/supplement reads, Read Ledger tracking, receipt verification, and Reading Note archiving while permanently removing the monolithic full-text trap.

## Consequences

- `zotero-mcp` and `pyzotero` are no longer required runtime dependencies for the MCP layer.
- Read-only Zotero queries continue to traverse `zotero-read.sock` (`GET`/`HEAD /api/*`), while mutating actions (such as archiving a verified Reading Note) stay explicitly gated through authenticated helper endpoints.
