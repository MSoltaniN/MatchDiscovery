# Local development
Stop the old server once, then run from the repository root:
```powershell
powershell -ExecutionPolicy Bypass -File dev.ps1
```
Open http://127.0.0.1:5173 (not port 8000). Keep this terminal open. In a second terminal run git pull origin main. Vite updates the frontend and Uvicorn reloads Python changes. Changes to dependencies, database migrations, environment settings or the launcher itself may require restarting development mode. The original start.ps1 remains available for the built dashboard.
