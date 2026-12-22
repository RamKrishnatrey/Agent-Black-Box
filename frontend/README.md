# Agent Black Box Dashboard

React + TypeScript + Vite dashboard for the local Agent Black Box API.

## Run locally

Keep the FastAPI backend running in a separate terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

The dashboard reads `GET /api/v1/traces` and `GET /api/v1/traces/{trace_id}` from `http://127.0.0.1:8000` by default. Set `VITE_API_URL` in a local `.env` file to override the API URL.

The interface is intentionally dark-only, with no light theme.
