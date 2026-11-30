# Architecture

The application is intentionally a single-process Streamlit app. `app.py` owns presentation, cached orchestration, and translating expected failures into user-facing messages. Domain logic is split into focused modules.

| Component | Responsibility |
| --- | --- |
| `src/ingestion/github_client.py` | Validated GitHub REST requests, optional token, timeouts, bounded README streaming |
| `src/processing/text_processor.py` | Plain-text cleanup and tokenizer-aware chunks |
| `src/embeddings/embedding_model.py` | CPU Sentence Transformers wrapper and E5 prefixes |
| `src/ranking/ranker.py` | Topic expansion, candidate deduplication, evidence selection, per-repository ranking |
| `src/retrieval/semantic_search.py` | Local generated-corpus semantic search used by historical experiments |
| `experiments/` | Reproducible local experiments; not imported by the Streamlit request path |

```mermaid
flowchart LR
  UI[Streamlit form] --> S[Three GitHub Search queries]
  S --> D[Deduplicate by repository ID]
  D --> R[Fetch bounded README text]
  R --> P[Clean and tokenize into chunks]
  P --> E[Multilingual E5 embeddings]
  E --> N[NumPy cosine similarity]
  N --> A[Aggregate metadata and passage evidence]
  A --> UI
```

The Hugging Face model is loaded once per Streamlit process with `st.cache_resource`; inference is protected by a lock. GitHub candidates and ranked responses use `st.cache_data` with one-hour TTLs and bounded entry counts. Generated local embeddings and collected READMEs are not needed to run the app.
