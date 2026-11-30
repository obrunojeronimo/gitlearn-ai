# Deployment

## Local run

Requirements are pinned for Python 3.14 and use the official PyTorch CPU wheel index. On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
# Optional: edit .env locally and set GITHUB_TOKEN to a least-privilege public-data token.
python -m streamlit run app.py
```

The model is downloaded on first use from Hugging Face and cached by the runtime. The app has no local absolute paths and needs no pre-generated dataset.

## Streamlit Community Cloud

**Production app:** [https://gitlearn-ai.streamlit.app/](https://gitlearn-ai.streamlit.app/). The V1.0.0 deployment was published successfully. The first production smoke test searched for `SQL com databricks` and returned seven results; this is the deployment result reported for this release, not a repeatable automated test.

To publish a later source update, push the release source to GitHub, then use the Streamlit Community Cloud app settings to deploy the selected branch and `app.py`. Keep any optional `GITHUB_TOKEN` in the Cloud Secrets settings; the app reads it with `st.secrets`. Never put the token in source or a committed file. On cold start, allow time for CPU PyTorch and model caches to initialize. Review app logs for deployment failures without copying secrets into issue reports.

Community Cloud controls available resources and may affect model cold-start latency. Deployment availability and behavior can change independently of this source repository.

## Dependency and model notes

- Production: HTTPX 0.29.0, python-dotenv 1.2.4, PyTorch 2.15.0 CPU, Sentence Transformers 6.3.0, NumPy 2.5.5, Streamlit 1.67.0.
- Development: production requirements plus Pytest 9.0.3 and setuptools 84.1.0.
- Experiments: production requirements plus FAISS CPU 1.16.0.
- PyTorch's official CPU wheel index lists Linux manylinux x86_64 CPU wheels for CPython 3.14; Streamlit Community Cloud builds on Linux. Versions were selected from the configured local environment and public wheel metadata.
- No CUDA wheel is requested. FAISS is not included in production.
- Model: `intfloat/multilingual-e5-small`, model card marked MIT; model download occurs at runtime.
- Notable licenses from package metadata: Sentence Transformers Apache-2.0, Streamlit Apache-2.0, HTTPX BSD-3-Clause, NumPy BSD-3-Clause family, PyTorch with multiple license expressions, FAISS CPU MIT. Check the complete installed dependency notices before release.

## Useful local checks

```powershell
python -m pip check
python -m pytest -q
python -m compileall -q app.py main.py src experiments
python -m streamlit run app.py --server.headless true
```
