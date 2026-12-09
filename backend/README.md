# Khoj backend

FastAPI claim-analysis service (Python 3.12).

## Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

## Run

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

`GET /health` (liveness), `POST /api/v1/analyze` (mock), `GET /docs` (OpenAPI).

`text` is required (max 5000 chars). Verdict is chosen by keywords; `score` is credibility (0 = certainly false/scam, 100 = certainly real).

## Curl examples

```bash
# likely_scam (scam_flag: true)
curl.exe -s -X POST localhost:8000/api/v1/analyze -H "Content-Type: application/json" -d '{"text": "Pay with eSewa, claim your prize", "lang": "ne"}'
# uncertain
curl.exe -s -X POST localhost:8000/api/v1/analyze -H "Content-Type: application/json" -d '{"text": "BREAKING: bridge collapses", "lang": "ne"}'
# likely_false
curl.exe -s -X POST localhost:8000/api/v1/analyze -H "Content-Type: application/json" -d '{"text": "This viral claim is fake", "lang": "ne"}'
# likely_real
curl.exe -s -X POST localhost:8000/api/v1/analyze -H "Content-Type: application/json" -d '{"text": "Light rain in Kathmandu today", "lang": "ne"}'
# UI states: ?delay=<0-10>s simulates slowness, ?fail=1 returns HTTP 500
curl.exe -s -X POST "localhost:8000/api/v1/analyze?delay=2&fail=1" -H "Content-Type: application/json" -d '{"text": "test"}'
```
