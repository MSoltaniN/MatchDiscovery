# MatchDiscovery
Local-first tool for authorized opt-in introductions and relevant communities.
## Development
Python 3.11+, Node 22.
```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
API docs: http://127.0.0.1:8000/docs
Run tests: python -m pytest backend/tests
This milestone is an API foundation, not a complete discovery application.
Never commit personal data or API credentials. Only authorized sources and explicitly opted-in introductions may be processed. No sensitive inference or cross-site profiling.
