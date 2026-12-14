# Running the Frontend

The frontend is a React 18 + TypeScript single-page app built with Vite, located in `frontend/`.

## Prerequisites

- Node.js 22 (the Docker image uses `node:22-alpine`) and npm
- A running backend API on `http://127.0.0.1:8000` (see [Running the Backend](Running-the-Backend.md))

## Development server

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies every `/api` request to `http://127.0.0.1:8000` (see `frontend/vite.config.ts`), so no CORS or base-URL configuration is needed. To use another backend address, edit the proxy target in `vite.config.ts`.

## Scripts

| Command | Purpose |
|---|---|
| `npm run dev` | Start the Vite dev server with hot reload |
| `npm run build` | Type-check (`tsc -b`) and create the production bundle in `dist/` |
| `npm test` | Run service-contract, API-error, and utility tests with the Node.js test runner (`tests/*.test.mjs`) |
| `npm run preview` | Serve the production build locally |

## Routes

| Route | Page |
|---|---|
| `/` | Dashboard |
| `/register` | Register Customer |
| `/pledges` | Pledge Records |
| `/pledges/:id` | Pledge Detail |
| `/identify` | Vision Match Engine |
| `/identify/results/:searchId` | Match Results |

## Source layout

See [Architecture](Architecture.md#frontend-structure). API calls live in `src/services/`, and request/response types in `src/types/`.

## Webcam capture

Camera access requires a secure context. `http://localhost` is accepted by browsers; any other host (for example a LAN IP) must use HTTPS, otherwise the Live Camera and webcam options will not work.

## Production build

```powershell
cd frontend
npm run build
```

In Docker, `frontend/Dockerfile` builds the app and serves `dist/` with Nginx, which forwards `/api/` to the `backend` service (`frontend/nginx.conf`). Uploads are limited to 11 MB by Nginx.

## Troubleshooting

| Symptom | Fix |
|---|---|
| API calls fail with 502/connection refused | Start the Django server on port 8000 |
| Camera does not start | Allow camera permission and use `localhost` or HTTPS |
| `npm run build` type errors | Run `npm install` to refresh dependencies, then fix the reported TypeScript errors |
| Matching returns an error | Start the ML service; see [Running the ML Service](Running-the-ML-Service.md) |
