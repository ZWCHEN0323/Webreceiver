# Webhook Inspector (Python) – Project Spec

## 🧠 Goal

Build a self-hosted webhook inspector similar to webhook.site.

The system should:

* Generate unique webhook URLs
* Capture all incoming HTTP requests
* Store requests persistently
* Provide API + UI to inspect requests
* Support real-time updates via WebSocket

---

## 🏗️ Tech Stack

### Backend

* Python 3.11+
* FastAPI
* SQLAlchemy
* SQLite (default, easy to switch to PostgreSQL)
* Uvicorn

### Frontend

* Simple HTML + Vanilla JS (NO framework)
* Use fetch API
* Use WebSocket for real-time updates

---

## 📁 Project Structure

```
webhook-inspector/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── schemas.py
│   ├── routes/
│   │   ├── webhook.py
│   │   └── inspect.py
│   ├── services/
│   │   └── storage.py
│   └── websocket/
│       └── manager.py
│
├── frontend/
│   ├── index.html
│   ├── inspect.html
│   └── app.js
│
├── requirements.txt
├── README.md
└── run.sh
```

---

## ⚙️ Functional Requirements

### 1. Create Webhook Endpoint

POST `/api/create`

Response:

```
{
  "endpoint_id": "abc123",
  "url": "http://localhost:8000/webhook/abc123"
}
```

---

### 2. Catch Incoming Requests

Route:

```
/webhook/{endpoint_id}
```

Must support:

* GET, POST, PUT, DELETE, PATCH

Captured data:

* method
* headers
* query params
* body (text + raw)
* timestamp
* client IP

---

### 3. Store Requests

Database table: `requests`

Fields:

* id (uuid)
* endpoint_id (string)
* method
* headers (JSON)
* query (JSON)
* body (TEXT)
* created_at (datetime)
* client_ip (string)

---

### 4. Get Requests

GET `/api/inspect/{endpoint_id}`

Return:

* list of requests sorted by newest first

---

### 5. Real-time Updates

WebSocket:

```
/ws/{endpoint_id}
```

When new request arrives:

* broadcast to connected clients

---

### 6. Frontend Pages

### index.html

* Button: "Create Endpoint"
* Show generated webhook URL
* Link to inspect page

---

### inspect.html

* Show list of requests
* Auto update via WebSocket
* Show:

  * method
  * time
  * headers
  * body

---

## 🔌 Backend Implementation Details

### FastAPI App

* Enable CORS (allow all for dev)
* Mount static frontend folder

---

### Database

Use SQLAlchemy ORM.

SQLite connection:

```
sqlite:///./webhooks.db
```

Auto-create tables on startup.

---

### WebSocket Manager

* Maintain connections per endpoint_id
* Broadcast new request events

---

### Storage Service

* Save request to DB
* Trigger WebSocket broadcast

---

## 🎨 Frontend Behavior

### index.html

* POST /api/create
* Display URL
* Redirect to inspect page

---

### inspect.html

* Fetch existing requests
* Connect WebSocket
* Append new requests dynamically

---

## 📦 requirements.txt

Must include:

```
fastapi
uvicorn
sqlalchemy
pydantic
python-multipart
```

---

## ▶️ run.sh

```
#!/bin/bash

uvicorn app.main:app --reload
```

---

## 📘 README.md

Include:

* setup instructions
* how to run
* example curl test

---

## 🧪 Example Test

```
curl -X POST http://localhost:8000/webhook/abc123 \
  -H "Content-Type: application/json" \
  -d '{"hello": "world"}'
```

---

## 🔥 Bonus Features (Optional but preferred)

* Limit stored requests per endpoint (e.g. last 100)
* Pretty JSON formatting in UI
* Copy button for request data
* Dark mode UI
* Delete endpoint API

---

## 🚨 Constraints

* Code must be clean and modular
* Use async where appropriate
* No external frontend frameworks
* No authentication required (MVP)
* Keep it simple but production-extensible

---

## ✅ Expected Outcome

After implementation, user should be able to:

1. Run server
2. Open browser at `/`
3. Create webhook URL
4. Send HTTP request to that URL
5. See request instantly appear in UI

---

END OF SPEC
