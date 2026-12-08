# Tool-Enforced Read Ledger, Dual-Track Anchors, and Optional Entailment Audit

Status: accepted

To prevent AI agents from stopping at abstracts while claiming deep comprehension—or citing real passages that fail to support normalized claims—the reading runtime replaces monolithic full-text dumps with targeted reading tools backed by a server-side Read Ledger and dual-track Anchor verification, incurring zero extra LLM API cost by default. Every Anchor pairs verbatim source evidence (plus table row anchors and normalized `[0, 1]` page bounding boxes or spreadsheet cell coordinates) with the note's claim or normalized value, while leaving an explicit opt-in stage for semantic Entailment Audit (`supported`, `unsupported`, or `inconclusive`).

## Considered Options

- **Prompt/Skill conventions only**: Lightweight, but cannot prevent shallow reading, silent truncation, or ungrounded unit conversions.
- **Mandatory built-in LLM-as-a-judge verifier on every read**: Catches semantic leaps automatically, but violates the zero-mandatory-external-LLM-call rule and adds API key setup, cost, latency, and non-determinism.
- **Deterministic Read Ledger + dual-track coordinate Anchors by default, with opt-in Entailment Audit (chosen)**: Reproducible and zero-LLM-cost by default, produces exact bounding-box coordinates for human inspection, and supports targeted semantic checks when requested.

## Consequences

- Reading interfaces expose multimodal outline inspection, targeted section/equation/appendix/figure/supplement reads, and page rendering rather than dumping 100+ KB full-text blobs.
- Read Receipts state their exact verification boundary transparently: whether only deterministic coverage and coordinate-grounded anchor checks ran, or whether an optional Entailment Audit was also completed.
