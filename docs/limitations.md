# Limitations

- GitHub repository search returns a bounded sample and is subject to anonymous/authenticated rate limits, relevance ordering, and API availability.
- Each fresh search makes a small number of sequential repository search calls and retrieves bounded READMEs for up to 16 candidates. There is no exhaustive crawl.
- README content may be absent, stale, too large, truncated to 100 KB at the API boundary or 30,000 characters before ranking, or affected by Markdown/HTML cleanup.
- Tokenizer-aware chunks cap at 450 body tokens and the ranker keeps at most two README chunks plus one metadata passage per repository. Relevant content outside these chunks can be missed.
- The multilingual E5 model supports multilingual retrieval but quality can vary by language, topic, and low-resource phrasing.
- Semantic similarity is not a probability. The educational keyword bonus and relevance floor are simple heuristics, not learned/calibrated judgments.
- Stars, forks, and repository recency do not establish instructional quality, correctness, safety, or licensing status.
- The app displays untrusted README evidence as plain text and never executes repository code. Source repositories should still be reviewed before use.
- The app caches results only in process memory. Deploys and restarts clear the cache; concurrent users share bounded cache entries.
- CPU model download and first inference may be slow or constrained by Community Cloud memory/runtime limits.
- Unit tests use mocks. Live GitHub behavior and the hosted Cloud build require separate environment validation.
- The project source is licensed under MIT; see [LICENSE](../LICENSE). This does not change the licenses of external repository content, the model, or dependencies.
