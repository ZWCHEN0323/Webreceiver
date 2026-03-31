# Webhook Inspector

A self-hosted webhook inspector built with FastAPI, SQLAlchemy, SQLite, and vanilla JavaScript.

## Features

- Create unique webhook endpoints
- Capture incoming GET/POST/PUT/DELETE/PATCH requests
- Persist request data in SQLite
- Inspect captured requests via API and web UI
- Live updates over WebSocket
- Retention limit of last 100 requests per endpoint

## Project Structure

```text
app/
  main.py
  models.py
  database.py
  schemas.py
  routes/
    webhook.py
    inspect.py
  services/
    storage.py
  websocket/
    manager.py
frontend/
  index.html
  inspect.html
  app.js
requirements.txt
run.sh
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

or:

```bash
./run.sh
```

Open [http://localhost:8000](http://localhost:8000).

## API

### Create endpoint

`POST /api/create`

Example response:

```json
{
  "endpoint_id": "abc123",
  "url": "http://localhost:8000/webhook/abc123"
}
```

### Inspect requests

`GET /api/inspect/{endpoint_id}`

Returns captured requests sorted newest first.

### Delete endpoint data

`DELETE /api/endpoint/{endpoint_id}`

Deletes all stored requests for the endpoint.

## Example curl test

1. Create an endpoint from the UI (or API).
2. Send a request:

```bash
curl -X POST http://localhost:8000/webhook/abc123 \
  -H "Content-Type: application/json" \
  -d "{\"hello\": \"world\"}"
```

3. Open the inspect page and watch the request appear instantly.
