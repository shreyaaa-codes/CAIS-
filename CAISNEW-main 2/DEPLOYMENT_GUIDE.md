# CAIS deployment guide

This repository contains a React frontend (`frontend/`) and FastAPI backend (`backend/`). The Expo app in `cais-mobile/` is separate and is not deployed by the web steps below.

## 1. Backend on Render

1. Create a Render Web Service from this GitHub repository (or use the included `render.yaml` Blueprint).
2. If configuring manually, set Root Directory to `backend`, Build Command to `pip install -r requirements.txt`, and Start Command to `bash render-start.sh`.
3. After the service is created, copy its public URL, e.g. `https://cais-api.onrender.com`.
4. Set the backend environment variable `FRONTEND_URL` to the Vercel frontend origin once the frontend is deployed (for example `https://your-cais.vercel.app`).
5. Check `https://YOUR-BACKEND-URL/` and `/docs`.

## 2. Frontend on Vercel

1. Import the same GitHub repository into Vercel.
2. Set Root Directory to `frontend`.
3. Framework preset: Create React App. Build command: `npm run build`. Output directory: `build`.
4. Add environment variable `REACT_APP_API_URL` with the backend public URL only, without a trailing `/api` (for example `https://cais-api.onrender.com`).
5. Deploy. Then update Render's `FRONTEND_URL` to the deployed Vercel origin and redeploy/restart the backend.

## Important database note

The current app uses SQLite. A default Render filesystem is ephemeral, so complaint data can be lost when the service restarts or redeploys. This setup is suitable for a temporary demo only. Before using real complaint data, migrate to managed PostgreSQL or configure persistent storage and backups. Do not put real personal or sensitive complaint data into a demo deployment.

## Important security note

Review authentication, default/demo accounts, password handling, secret management, and authorization before public use. Do not expose test credentials or real user data.
