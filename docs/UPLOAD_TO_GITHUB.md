# Publish empire-ai-company-os to GitHub

Prerequisites: install Git and GitHub CLI (`gh`), then authenticate with `gh auth login`. Extract this archive and open a terminal in the extracted `empire-ai-company-os` folder. Review the files and run tests first:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
```

Create a **new private repository** under the authenticated GitHub account and push the initial branch:

```powershell
gh repo create empire-ai-company-os --private --source . --remote origin --push
```

If you prefer a public repository, replace `--private` with `--public` only after reviewing secrets, licensing, and repository contents. Do not upload `.env`, credentials, local databases, or private customer data. This package is not deployed by publishing it to GitHub; CI will run tests after the push.
