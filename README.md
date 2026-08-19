# The Momo Hub Backend

This backend serves the restaurant website’s live data and admin dashboard. It is built with Flask and MongoDB and exposes the APIs used by the frontend and admin panels.

## What is included

- Health check endpoint
- Menu CRUD API
- Gallery CRUD API
- Reviews CRUD API
- Order creation, tracking, status updates, and cancellation
- Chat message support for the website contact widget
- Admin login verification
- Static admin front-end served from the admin folder

## Requirements

- Python 3.10+
- MongoDB connection string
- Python dependencies from requirements.txt

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then configure your environment in `.env`:

```env
MONGOURL=mongodb+srv://<username>:<Password>@projectsatdev.do9c3gn.mongodb.net/appdb?retryWrites=true&w=majority
ADMIN_USER=admin
ADMIN_PASS=strong-password
PORT=5000
```

If `MONGOURL` is missing, the app still starts in a degraded mode but database-backed routes return a configuration error instead of crashing.

## Run the API

```bash
python app.py
```

The app runs on:

```text
http://localhost:5000
```

## Main API groups

### Health

- `GET /api/health`

### Orders

- `GET /api/orders`
- `POST /api/orders`
- `GET /api/orders/stats`
- `GET /api/orders/track`
- `GET /api/orders/<id>`
- `PATCH /api/orders/<id>/status`
- `PATCH /api/orders/<id>/cancel`
- `DELETE /api/orders/<id>`

### Menu

- `GET /api/menu`
- `POST /api/menu`
- `GET /api/menu/<id>`
- `PUT /api/menu/<id>`
- `DELETE /api/menu/<id>`

### Gallery

- `GET /api/gallery`
- `POST /api/gallery`
- `GET /api/gallery/<id>`
- `PUT /api/gallery/<id>`
- `DELETE /api/gallery/<id>`

### Reviews

- `GET /api/reviews`
- `POST /api/reviews`
- `GET /api/reviews/<id>`
- `PUT /api/reviews/<id>`
- `DELETE /api/reviews/<id>`

### Chat

- `GET /api/chat`
- `POST /api/chat`
- `GET /api/chat/<id>`
- `PATCH /api/chat/<id>/read`
- `DELETE /api/chat/<id>`

### Admin

- `POST /api/admin/login`
- `GET /admin` and `/admin/`

## Notes

- This project keeps only the runtime API and admin routes that are used by the website.
- One-off migration utilities and unused placeholder routes were removed during cleanup to keep the backend focused and predictable.
