# GitLearn AI 1.0.0 — pre-release audit

**Audit date:** 2026-11-30
**Scope:** final source preparation; no commit, tag, push, or deployment was performed.

## Verdict

**Ready for code publication after final human review of the staged file list. Not validated for production.** The MIT license is present, the documented local setup uses `python -m venv .venv` and preserves an existing `.env`, and the requested local checks passed. GitHub Actions is configured for Ubuntu and Python 3.14. Its remote run has not been observed. Streamlit Community Cloud secrets and deployment status cannot be verified from this repository.

## Changes prepared

- Added the official MIT license text with `Copyright (c) 2026 Bruno Jeronimo`.
- Updated English and Portuguese README license notices and local setup instructions.
- Updated deployment guidance and this audit to remove stale license and Python Launcher instructions.
- Recorded the 1.0.0 changelog entry.
- Kept the app's search path dynamic; it uses the GitHub API and runtime model rather than local SQL fixtures or generated embedding files.

## Verification performed

| Check | Result |
| --- | --- |
| `python -m pytest -q` | **Passed:** 14 tests |
| `python -m pip check` | **Passed:** no broken requirements |
| `git diff --check` | **Passed:** no whitespace errors; Git emitted only LF-to-CRLF notices |
| Streamlit `AppTest` startup (`timeout=20`) | **Passed:** app rendered without exceptions |
| GitHub Actions configuration review | **Configured:** `ubuntu-latest`, Python `3.14`, dependency install, `pip check`, and pytest; workflow was not run on GitHub |
| Local data independence review | **Confirmed by source inspection:** `app.py` calls the GitHub client, embedding wrapper, and ranker; it does not load the ignored SQL/JSON fixtures or generated vector store. Unit tests exercise ranking with mocked embeddings. AppTest covered startup only, not a live search. |
| Streamlit secrets review | **Configured in code/docs:** app reads optional `GITHUB_TOKEN` via `st.secrets`; `.streamlit/config.toml` contains UI/server settings only and no local `secrets.toml` exists. The Community Cloud dashboard value cannot be inspected here. |
| Hosted deployment / production behavior | **Not tested:** no deploy was performed, and no production validation is claimed. |

## Publication hygiene review

- The local `.env` is ignored and was not read, staged, or copied into this report. `.streamlit/secrets.toml`, virtual environments, Python caches, generated datasets, embeddings, and model weights are excluded by `.gitignore`.
- A scan of nonignored repository files found no common GitHub token or private-key patterns. This does not cover every possible credential format.
- Ignored local items observed include `.env`, `.venv`, cached Python files, experimental repository JSON, generated chunks, and vector-store files. They are not intended for publication.
- Review the staged file list before committing. In particular, historical experiment scripts and documentation are source files; any input data under `data/` remains ignored.
- This review does not establish that a remote Cloud secret exists or that all transitive dependency license obligations have been audited.

## Remaining risks

- GitHub Actions has not run remotely; Python 3.14/Linux dependency installation remains to be confirmed by CI.
- Community Cloud build, resource limits, model cold start, and app behavior after deployment remain unverified.
- `GITHUB_TOKEN` is optional; anonymous GitHub API rate limits may constrain searches. If needed, add it only in the Community Cloud Secrets dashboard.
- Search quality is heuristic and has not been broadly evaluated. Third-party repository README content remains under its authors' licenses.
- No commit, tag, push, or deployment was made during this audit.
