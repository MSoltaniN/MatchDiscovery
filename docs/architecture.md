# Architecture baseline
Approved: modular monolith, FastAPI, React, SQLAlchemy ORM, SQLite initially, PostgreSQL migration path, independent lightweight worker.
Use environment-backed configuration; add local settings UI and configurable Gemini-compatible gateway in next milestone.
Separate discovery, policy, extraction, persistence and review. Require source authorization before collection. Community discovery uses community descriptions only. Individual records require explicit opt-in for processing; no inferred sensitive attributes or cross-source identity aggregation.
Pending: Alembic, worker checkpoints, connectors, evidence validation, UI, export and integration tests.
