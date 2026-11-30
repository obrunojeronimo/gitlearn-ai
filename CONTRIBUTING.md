# Contributing

Contributions are welcome. For substantial changes, open an issue first to agree on scope.

## Development setup

Use Python 3.14 and PowerShell or a POSIX shell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
python -m pytest -q
```

Set `GITHUB_TOKEN` in `.env` for a higher GitHub API rate limit. Never commit credentials, generated repository data, downloaded model files, or benchmark artifacts.

Keep unit tests offline and mock GitHub HTTP calls. Production retrieval uses NumPy; FAISS and hybrid retrieval remain optional experiments. Do not add domain-specific (including SQL-only) behavior to the application.

## Pull requests

- Explain the user-visible change and any tradeoffs.
- Add or update focused tests.
- Run `python -m pytest -q` and `python -m pip check`.
- Keep external README text out of committed fixtures unless its license permits redistribution.
