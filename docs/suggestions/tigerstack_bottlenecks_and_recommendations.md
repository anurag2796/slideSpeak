# Tiger Research Buddy (TigerStack) — Bottlenecks & Recommendations

_Generated: 2026-02-11 (America/New_York)_

This document lists likely **architecture + implementation bottlenecks** for TigerBrain 2.0 (Hybrid RAG: Vector DB + Knowledge Graph + Local LLM), plus **concrete mitigations** and **open-source repos/components** you can borrow.

## How to use this doc

- Treat each item as a checklist: **symptoms → root cause → fixes → repos**.
- The biggest wins usually come from: **(1) ingestion fidelity**, **(2) hybrid retrieval + reranking**, **(3) graph query scalability**, and **(4) eval/observability to prevent regressions**.


## A. Retrieval Quality & Hybrid Search


### 1. Weak precision on 'who works on X' / entity questions

**Root cause:** Vector-only similarity retrieval often misses exact-name matches, lab titles, affiliations, and multi-hop facts; embeddings blur entity identity.


**Recommendations:**

- Add **hybrid retrieval** (BM25 + vector) with **Reciprocal Rank Fusion (RRF)**; treat graph expansion as a second stage for entity queries.

- Add a **cross-encoder reranker** on top_k=50 (cheap CPU/ONNX options exist).

- Introduce a **query router**: entity-like query → graph-first; topical query → vector-first; ambiguous → parallel.

- Store **aliases** and **canonical ids** for entities; expand query with aliases.


**Useful repos / references:**

- LanceDB recipes / hybrid search patterns (vectordb-recipes)

- RAG-C (BM25 + RRF + reranking)

- AnswerDotAI/rerankers unified reranking API

- FlagEmbedding (bge rerankers)


### 2. Answer groundedness/citations drift (good retrieval, wrong synthesis)

**Root cause:** LLM may ignore evidence ordering; retrieved context includes mixed-quality chunks; no strict grounding constraints.


**Recommendations:**

- Structure the context: **(a) must-use evidence**, (b) optional evidence; place best evidence first (reranker).

- Require **quote-then-explain** internally: extract key lines → then synthesize.

- Add **citation-aware decoding**: refuse claims without retrieved support; show 'not found' gracefully.


**Useful repos / references:**

- Promptfoo (prompt + RAG tests)

- RAGAS / DeepEval for groundedness checks

- Langfuse for trace-level inspection


### 3. Query-time cost spikes (slow responses even for simple queries)

**Root cause:** Parallel graph+vector retrieval + reranking can create worst-case latency; large context windows inflate generation time.


**Recommendations:**

- Use **two-stage retrieval**: cheap stage (BM25/vector) → decide if graph expansion needed.

- Cap context by **adaptive chunk budgeting** (token budget per source; dedupe near-duplicates).

- Cache: query embeddings, rerank scores, and final answer for repeated questions.


**Useful repos / references:**

- rag-reranking-playground (reranking experiments)

- Langfuse (performance traces)


## B. Knowledge Graph Construction & Entity Resolution


### 1. Graph has many duplicates / synonyms ("Prof. Smith" vs "John Smith")

**Root cause:** Entity resolution is hard; naive string normalization is insufficient; LLM extraction adds variability.


**Recommendations:**

- Introduce a **canonical entity pipeline**: normalize → fuzzy match → LLM-assisted merge only for uncertain clusters.

- Keep **provenance** for merges (why two entities were merged).

- Use **blocking keys** (last name + org, email, DOI, lab URL) to avoid O(n²) matching.


**Useful repos / references:**

- neo4j-graphrag-python resolvers include fuzzy matching + spaCy matchers

- DerwenAI ER/KG masterclass material

- aimaster-dev/knowledge-graph-construction (SPO + entity standardization)


### 2. Taxonomy/ontology drift (concept hierarchy unstable across ingestions)

**Root cause:** LLM-refined concepts can change as corpus grows; taxonomy may not be versioned.


**Recommendations:**

- Version your **taxonomy snapshots**; maintain a stable concept-id mapping.

- Separate **schema** (types/relations) from **instance graph** (people/papers).

- Run periodic **community detection + summary regeneration** only on changed subgraphs.


**Useful repos / references:**

- Microsoft GraphRAG (community summaries, hierarchical clustering)


### 3. Graph expansion causes hallucinated or irrelevant hops

**Root cause:** Blind neighborhood expansion increases noise; weak edge weights/typed relations.


**Recommendations:**

- Score edges: weight by co-occurrence strength, citation count, recency, or extraction confidence.

- Use **typed traversal rules** per query intent (people↔lab↔paper; concept↔paper; etc.).

- Add a 'stop condition' and max frontier size (beam search over graph).


**Useful repos / references:**

- Microsoft GraphRAG (local/drift search patterns)

- neo4j-graphrag-python traversal retrievers


## C. Graph Scalability & Query Engine


### 1. NetworkX becomes a bottleneck (memory + speed) as graph grows

**Root cause:** NetworkX is great for prototyping but not optimized for large-scale multi-hop queries and concurrent access.


**Recommendations:**

- Consider migrating hot query paths to an embedded graph DB with indexes (vector + full-text).

- Precompute: entity neighborhoods, concept-to-paper mappings, or community summaries.


**Useful repos / references:**

- Kuzu (embedded graph DB with Cypher + vector + full-text)


### 2. Slow multi-hop queries / path explosion

**Root cause:** Graph fan-out increases exponentially; naive BFS adds noise and latency.


**Recommendations:**

- Use **cost-based traversal**: limit per-hop expansions; prefer high-confidence edges.

- Cache popular neighborhoods; materialize 'expertise subgraphs' per concept.


**Useful repos / references:**

- GraphRAG docs (local/drift search)


## D. Ingestion: PDF Parsing, Chunking, and Metadata


### 1. PDF parsing fidelity issues (tables, headers/footers, missing equations)

**Root cause:** Research PDFs are messy; extraction errors poison chunk embeddings and entity extraction.


**Recommendations:**

- Adopt a stronger PDF→Markdown/JSON converter; keep page anchors and bounding boxes if possible.

- Detect and remove headers/footers; keep figure captions + references.

- Special handling for tables: store as structured JSON + renderable markdown.


**Useful repos / references:**

- datalab-to/marker (PDF→md/json, table handling)

- docling-project/docling (advanced document parsing)


### 2. Chunking breaks semantics (citations split, definitions separated from terms)

**Root cause:** Fixed-size chunking ignores document structure and rhetorical units.


**Recommendations:**

- Chunk by **section hierarchy** (H1/H2), figure/table blocks, and paragraph boundaries.

- Maintain **overlap** only around citations/definitions; avoid blanket overlap.

- Store multiple views: (a) small chunks for recall, (b) larger parent sections for synthesis.


**Useful repos / references:**

- Marker structured extraction / chunk outputs

- GraphRAG 'TextUnits' + community summaries conceptually


### 3. Missing metadata (authors, year, venue, lab) reduces expert queries accuracy

**Root cause:** Without reliable metadata, 'who works on X' becomes fuzzy.


**Recommendations:**

- Extract metadata explicitly (title/authors/affiliations/keywords) and index it separately.

- Create 'paper' nodes with stable ids (DOI/arXiv) and link authors ↔ affiliations ↔ concepts.


**Useful repos / references:**

- Docling + Marker for structured extraction


## E. LLM Inference, Context, and Cost Controls (Local)


### 1. 15–45s response latency on local models

**Root cause:** Local inference + large contexts + reranking can dominate end-to-end time.


**Recommendations:**

- Quantize models (4-bit), enable streaming, and shorten context via adaptive budgeting.

- Use a smaller **router model** for intent classification and query rewriting.

- Consider specialized small reranker models on CPU; keep LLM for synthesis only.


**Useful repos / references:**

- (General) Use of cross-encoders / rerankers like bge-reranker via FlagEmbedding

- AnswerDotAI/rerankers (FlashRank + ONNX options)


### 2. Context window overflow / truncation hides key evidence

**Root cause:** Hybrid retrieval can fetch too much; truncation is silent failure.


**Recommendations:**

- Implement **token-aware packing** with priorities: metadata → best chunks → graph facts.

- Detect overflow and re-run retrieval with tighter filters.


**Useful repos / references:**

- Langfuse traces help detect truncation + prompt iteration


## F. Evaluation, Regression Testing, and Observability


### 1. You can’t tell if changes actually improved the system

**Root cause:** Lack of benchmarks, gold datasets, and regression gates leads to 'it feels better' iteration.


**Recommendations:**

- Create an eval set: 100–300 questions across query types (entity, multi-hop, summary, comparison).

- Run evals on every PR: retrieval metrics + groundedness + latency budgets.

- Add 'failure taxonomy' tags (bad parse, bad retrieval, bad graph, bad synthesis).


**Useful repos / references:**

- RAGAS (RAG eval toolkit)

- DeepEval (unit-test style eval)

- Promptfoo (prompt + RAG evals, red teaming)


### 2. Hard to debug errors end-to-end (no traces per stage)

**Root cause:** Pipeline has many stages (parse → chunk → embed → retrieve → graph → rerank → generate). Without traces, root-cause is guesswork.


**Recommendations:**

- Add trace IDs through the whole pipeline; log per-stage timings and top evidence.

- Store 'retrieval dossier' for each answer (what was retrieved + scores + why chosen).

- Use local/self-hosted observability.


**Useful repos / references:**

- Langfuse (open-source LLM observability / prompt mgmt)


## G. Deployment & Ops (Local/On-Prem)


### 1. Resource contention (GPU/CPU/RAM) during ingestion and querying

**Root cause:** Ingestion jobs can starve query-time latency; embedding + parsing are heavy.


**Recommendations:**

- Separate ingestion into a queued worker; throttle CPU/GPU usage; allow 'interactive mode' to pause ingestion.

- Use incremental indexing; only re-embed changed docs.


**Useful repos / references:**

- (General) pattern; no specific repo needed


### 2. Index corruption / version mismatch across upgrades

**Root cause:** Schema and embedding model upgrades invalidate indexes.


**Recommendations:**

- Version all indexes with (embedding_model, chunker_version, parser_version).

- Provide migration scripts or forced re-index triggers when versions change.


**Useful repos / references:**

- GraphRAG repo notes versioning / re-init patterns (conceptually)


## H. UX & Product Behavior


### 1. User doesn’t trust answers (no clear provenance)

**Root cause:** Research assistants must show where claims came from.


**Recommendations:**

- Always show citations + source snippets; allow 'open evidence' view.

- Offer 'answer modes': strict (only cited), balanced, creative.


**Useful repos / references:**

- (General best practice)


### 2. Poor follow-up handling (conversation loses constraints)

**Root cause:** Without conversation state, follow-ups become under-specified.


**Recommendations:**

- Maintain a compact **conversation memory**: entities mentioned, chosen papers, last retrieval set.

- Allow user to pin sources ('use these papers only').


**Useful repos / references:**

- (General best practice)


## I. Security & Privacy (Local-first)


### 1. Accidental data leakage via logs/traces

**Root cause:** Traces may store sensitive PDFs or PII.


**Recommendations:**

- Redact by default; store hashes; make trace retention configurable.

- Make 'no telemetry' a first-class config toggle.


**Useful repos / references:**

- Langfuse supports self-hosting; pay attention to telemetry settings


## Appendix: Additional repos to borrow from (by subsystem)

### GraphRAG / Graph-centric retrieval
- microsoft/graphrag — GraphRAG index + query patterns (global/local/drift)
- neo4j/neo4j-graphrag-python — retrievers + KG builder pipelines

### Retrieval + Reranking
- AnswerDotAI/rerankers — unified reranker API (FlashRank/ONNX/RankLLM)
- FlagOpen/FlagEmbedding — BGE rerankers + embeddings

### Document parsing
- datalab-to/marker — PDF → markdown/json/chunks
- docling-project/docling — doc parsing and genAI integrations

### Eval / testing / LLMOps
- vibrantlabsai/ragas — evaluation toolkit
- confident-ai/deepeval — LLM/RAG tests
- promptfoo/promptfoo — evals + red teaming
- langfuse/langfuse — tracing/observability + prompt mgmt (self-host)


## Suggested next sprint plan (high ROI)

1) **Ingestion hardening**: adopt Marker/Docling; add metadata extraction; store page anchors.

2) **Hybrid retrieval**: BM25+vector + RRF; add reranking; implement query routing.

3) **Graph scaling**: cap neighborhood expansion; add edge weights; evaluate Kuzu for hot paths.

4) **Eval + traces**: assemble a 200-question suite; add Langfuse; gate changes in CI.
