# Categorized Benchmark Queries (Civil & Criminal)

Source for `easy` & `medium`: `benchmark_110_queries.json` (110 queries, unmodified).  
Source for `difficult`: Synthesized multi-PDF queries from `backend/data/PDF/CIVIL/` and `backend/data/PDF/CRIMINAL/`.

## Folder Structure

### `civil/`
- `easy.json` (**25 queries**) — Direct answer in a single Civil PDF passage (`source_pdf` included).
- `medium.json` (**44 queries**) — Summary/synthesis answer within a single Civil PDF (`source_pdf` included).
- `difficult.json` (**5 queries**) — Cross-judgment summary across multiple Civil PDFs (`source_pdfs` included).

### `criminal/`
- `easy.json` (**9 queries**) — Direct answer in a single Criminal PDF passage (`source_pdf` included).
- `medium.json` (**32 queries**) — Summary/synthesis answer within a single Criminal PDF (`source_pdf` included).
- `difficult.json` (**5 queries**) — Cross-judgment summary across multiple Criminal PDFs (`source_pdfs` included).

*(Top-level `easy.json` and `medium.json` are also preserved for convenience.)*
