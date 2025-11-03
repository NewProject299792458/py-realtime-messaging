# Real-time Messaging & Notifications — POC

FastAPI WebSocket chat + Redis Pub/Sub broadcast. Optional AWS **SQS/SNS** producers (requires AWS creds).
Includes Docker setup for Redis.

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d redis
uvicorn app.main:app --reload
```

WebSocket: `ws://localhost:8000/ws`  
HTTP: `POST /notify` → publishes to Redis and (optionally) SQS/SNS.

Docker:
```bash
docker compose up --build
```
