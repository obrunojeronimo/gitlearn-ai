# GitLearn AI

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://gitlearn-ai.streamlit.app/)

**Live app:** [gitlearn-ai.streamlit.app](https://gitlearn-ai.streamlit.app/)

Discover public GitHub repositories that can help you learn a subject. Search in Portuguese or English, add a learning goal, and explore repositories ranked from their metadata and README content.

> V1.0.0. Search results are automated suggestions, not certifications of educational quality.

## Why

Finding a useful starting point across GitHub takes time. GitLearn AI searches public repositories for any learning topic, retrieves a bounded amount of README text, and uses multilingual semantic similarity to surface potentially useful learning materials.

## Features

- Dynamic GitHub REST API search for general learning topics, not a static SQL catalog.
- Small bilingual query expansion and candidate deduplication.
- Multilingual E5 embeddings with query/passage prefixes and normalized vectors.
- CPU semantic ranking in NumPy, evidence snippets, and a light educational-material heuristic.
- Bounded inputs, timeouts, candidate count, README bytes, and Streamlit caches.
- Optional GitHub token; the app works without one subject to GitHub's lower anonymous API limits.
- BM25/RRF and FAISS experiments remain available outside the production search path.

## Architecture

```text
Streamlit form
    -> GitHub repository search (3 small query variants)
    -> ID deduplication and bounded README retrieval
    -> Markdown/HTML cleanup and tokenizer-aware chunks
    -> Multilingual E5 (query: / passage:)
    -> NumPy cosine similarity and per-repository aggregation
    -> Evidence-backed result cards
```

See [architecture](docs/architecture.md), [engineering decisions](docs/engineering_decisions.md), and [limitations](docs/limitations.md).

## Technology

Python 3.14, Streamlit, HTTPX, python-dotenv, PyTorch CPU, Sentence Transformers, `intfloat/multilingual-e5-small`, and NumPy. FAISS is isolated in `requirements-benchmark.txt` and is not imported by the app.

## Local setup

Python 3.14 is the configured runtime. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Optionally set `GITHUB_TOKEN` in `.env` to increase GitHub API rate limits. Use a fine-grained token with no repository permissions; public repository search does not need write access. Never commit `.env` or Streamlit secrets.

Run the app:

```powershell
python -m streamlit run app.py
```

On first search, Sentence Transformers downloads the model from Hugging Face into its runtime cache. No local model path or Hugging Face token is required for this public model. The first inference can take longer while the model loads.

## Tests and checks

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pip check
python -m compileall -q app.py main.py src experiments
```

Unit tests mock GitHub HTTP and embeddings; they do not download models or require external API access. See [deployment instructions](docs/deployment.md).

## Experiments and engineering decisions

Historical experiments produced 822 chunks and 822 normalized 384-dimensional embeddings from the initial 30-repository collection. The text processing experiment identified 23 chunks over the model token limit; the current app uses tokenizer-aware chunks. Earlier processing took 50.15 seconds. These are historical local experiments, not current production benchmarks.

The NumPy/FAISS benchmark covered 12 configurations and reported 100% ID overlap, a maximum score difference of 0.00000018, and lower NumPy median latency in each evaluated configuration. No claim is made that those results predict performance for larger corpora. NumPy remains the production implementation because the tested corpus was small and did not benefit from FAISS's extra dependency. Details: [benchmark notes](docs/benchmark_results.md).

The semantic score is a ranking signal, not a probability or accuracy percentage. Stars represent popularity, not educational quality. Full decisions are in [docs/engineering_decisions.md](docs/engineering_decisions.md).

## Limitations

- GitHub Search samples a small, rate-limited subset of public repositories.
- Search and README availability depend on GitHub API availability and rate limits.
- Similarity can miss exact keywords, favor broad topical matches, or reflect incomplete/truncated README text.
- A small educational heuristic may mislabel material. Repository stars are not treated as quality labels.
- Results are not manually evaluated and should be checked at the source.
- README content is external and its license remains with its author; the app stores it only in short-lived runtime cache.

See [docs/limitations.md](docs/limitations.md) for details.

## Roadmap

- Collect user feedback on topic coverage and result usefulness.
- Improve resilience to GitHub rate limits and model cold starts using deployment evidence.
- Add broader, opt-in evaluation only when labeled data can be licensed and curated responsibly.

## License

This project is licensed under the [MIT License](LICENSE). Model and dependency terms are listed in the deployment notes.

## Author

**Bruno Jeronimo** · [GitHub](https://github.com/obrunojeronimo) · [LinkedIn](https://www.linkedin.com/in/brunojeronimo/)

## References

- Wang et al., [Multilingual E5 Text Embeddings](https://arxiv.org/abs/2402.05672), 2024.
- [Multilingual E5 Small model card](https://huggingface.co/intfloat/multilingual-e5-small).
- [Sentence Transformers documentation](https://sbert.net/).
- [GitHub REST API: Search repositories](https://docs.github.com/en/rest/search/search#search-repositories).
- [NumPy documentation](https://numpy.org/doc/).
- [FAISS documentation](https://github.com/facebookresearch/faiss).
- [Streamlit Community Cloud deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app).
