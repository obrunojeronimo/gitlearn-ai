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

1. Push the prepared source to a GitHub repository with the MIT `LICENSE` included.
2. In Streamlit Community Cloud, create an app from the repository and choose `app.py` as the main file.
3. Choose Python **3.14** in the advanced settings to match `.python-version` and the tested local runtime.
4. In the app's Secrets settings, optionally add `GITHUB_TOKEN = "..."` if the anonymous Search API limit is too restrictive. The app reads this key with `st.secrets`; the token is optional and must not be placed in source or a committed file. The setting must be checked in the Community Cloud dashboard after app creation; this repository cannot show whether a Cloud secret is configured.
5. Deploy. On first use, allow time for the CPU PyTorch and model caches to initialize. Review the app logs for deployment failures, without copying secrets into issue reports.

The Cloud service is external to this repository; no deployed URL is known or claimed here. Community Cloud controls available resources and may affect model cold-start latency.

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
