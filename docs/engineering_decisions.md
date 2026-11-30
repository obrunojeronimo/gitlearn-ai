# Engineering decisions

## NumPy in production; FAISS experimental

Production retrieval uses normalized float32 vectors and a matrix-vector multiplication in NumPy. The historical local benchmark compared NumPy and FAISS on the collected corpus: 12 evaluated configurations, 100% overlap of returned IDs, maximum score delta 0.00000018, and lower median latency for NumPy in the evaluated cases. The corpus was small; the result supports the simpler V1 default and does not establish how larger corpora will behave. FAISS remains isolated in the optional benchmark dependency file.

## Dynamic GitHub discovery

The app searches GitHub on demand and does not require the historical SQL dataset or local embeddings. A small set of query variants adds educational terms while retaining the user topic. Search results are deduplicated by GitHub repository ID.

## Multilingual E5

The app prefixes query and passage inputs as required by the model's retrieval recipe, uses CPU inference, and normalizes embeddings before dot product. The model context is 512 tokens; passage chunks are capped below that so prefixes and tokenizer special tokens fit. One metadata passage and at most two README passages are encoded per repository to bound work and reduce long-README dominance.

## Ranking behavior

The score blends repository metadata and the top README passage evidence, then adds a small transparent educational-material heuristic. It is a ranking signal, not a calibrated probability. Star counts are displayed as popularity context, not quality labels. A low relevance floor allows returning fewer results where scores are weak.

## Cache and resource limits

The model is loaded once in `st.cache_resource`. Search and result data use one-hour `st.cache_data` TTLs with entry caps. API calls are sequential, timed out, bounded by query/candidate/README limits, and cached. No persistent database or vector store is required for the hosted app.

## Licensing

The project source is licensed under MIT; see [LICENSE](../LICENSE). This project license does not replace the terms of the model or dependencies. The model card labels `intfloat/multilingual-e5-small` MIT; PyTorch and NumPy are BSD-family/Apache-annotated distributions, Sentence Transformers is Apache-2.0, Streamlit is Apache-2.0, HTTPX is BSD-3-Clause, and FAISS CPU is MIT. Verify all package metadata and transitive notices for a release. This list is informational and not legal advice.
