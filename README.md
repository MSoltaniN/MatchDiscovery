# MatchDiscovery
Local-first tool for authorized opt-in introductions and relevant communities.
## Development
Python 3.11+, Node 22.
```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
python -m alembic upgrade head
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
API docs: http://127.0.0.1:8000/docs
Run tests: python -m pytest backend/tests
This milestone is an API foundation, not a complete discovery application.
Never commit personal data or API credentials. Only authorized sources and explicitly opted-in introductions may be processed. No sensitive inference or cross-site profiling.

Configure MATCH_MODEL_NAME and MATCH_MODEL_API_KEY in a local .env file. POST /api/model/test checks the configured provider using a synthetic prompt only.
For an existing development database created before Alembic, back it up and verify its schema before stamping revision 0001.

## Windows dashboard
Install Python 3.11+ and Node 22, copy .env.example to .env and configure your own local key and model name. Run `powershell -ExecutionPolicy Bypass -File start.ps1` from the repository, then open http://127.0.0.1:8000. The dashboard supports RSS discovery, title analysis, review notes, deletion and Excel export. GitHub Secrets are not available to local runs.
