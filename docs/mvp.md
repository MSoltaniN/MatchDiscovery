# MVP scope
Personal local-only experiment. First slice: manually supplied authorized RSS community directory, keyword matching, deduplication, SQLite storage and results API. Do not use personal post feeds. No automated personal profiling.
Next: minimal browser UI, explicit opt-in introduction sources, configurable model extraction, export and simple scheduled worker.
No microservices, queues, vector database or production deployment. Keep API bound to loopback. Current RSS input is trusted local operator input; do not expose this endpoint to other users or networks.
