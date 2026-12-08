# On-Demand Lossless Source Resolution and Multimodal Source Bundles

Status: accepted

Ingestion (`paper-bridge add/batch`) stays lightweight—deduplicating metadata, supporting optional `OPENALEX_API_KEY` and `polite_email` credentials, and attaching only the primary PDF to Zotero—while lossless arXiv `.tex` source fetching (`/e-print/`) is deferred until `Source Bundle` construction. Every `Source Bundle` builds a unified multimodal manifest indexing sections, equations, appendices, high-resolution extracted figures (with captions and page bounding boxes), and sibling Zotero supplementary attachments (such as `.xlsx`/`.csv` schemas and archive inventories) without keeping third-party dependencies in the core daemon.

## Considered Options

- **Fetch `.tex` and extra OA packages eagerly during `Ingest`**: Simplifies offline bundle building later, but slows down bulk ingestion and clutters Zotero item attachment trees for papers that may never be close-read.
- **Text-only `Source Bundle` ignoring figures and supplementary attachments**: Simpler parser surface, but misses critical metrics buried in plots (e.g., SNR curves) and multi-sheet Excel supplements.
- **Lightweight `Ingest` + on-demand `.tex` resolution + multimodal `Source Bundle` manifest (chosen)**: Preserves fast, clean Zotero ingestion while giving close-reading tools lossless equations, cropped figures, and structured supplement access when needed.

## Consequences

- The core ingestion daemon and CLI remain stdlib-only (`dependencies = []`), isolating PDF/spreadsheet/MCP third-party packages behind explicit optional extras.
- Every `Source Bundle` records its exact source kind and cryptographic hash so Read Receipts disclose extraction fidelity honestly.
