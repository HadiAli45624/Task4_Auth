# Task4_Auth — Supabase Auth with FastAPI

A minimal authentication system built with **FastAPI** and **Supabase Auth**, demonstrating signup, login, logout, and a reusable dependency-based guard for protecting routes.

## Features

- User signup and login via Supabase Auth (email/password)
- JWT-based access tokens + refresh tokens
- A single reusable `get_user` dependency that verifies the token and protects any route it's applied to
- Protected profile route
- Protected logout route
- Swagger UI integration via `HTTPBearer`, with an **Authorize** button for testing directly from `/docs`

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [supabase-py](https://github.com/supabase-community/supabase-py) — Python client for Supabase
- [Uvicorn](https://www.uvicorn.org/) — ASGI server
- [python-dotenv](https://pypi.org/project/python-dotenv/) — environment variable loading
- [Pydantic](https://docs.pydantic.dev/) — request validation

## Setup

### 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd Task4_Auth
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn supabase python-dotenv
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-public-key
```

Use the **anon/public** key here, not the `service_role` key — this project runs client-facing auth flows, and the anon key is safe to use with Row Level Security enabled on your Supabase project.

### 3. Run the server

```bash
python app.py
```

The API will be available at `http://127.0.0.1:3000`.
Interactive API docs (Swagger UI) are available at `http://127.0.0.1:3000/docs`.

## How Auth Works Here

Supabase Auth is a hosted service — this app doesn't run its own auth server, it just makes HTTP calls to Supabase via `supabase-py`.

1. **Signup / Login** issue a short-lived **access token** (JWT, ~1hr) and a longer-lived **refresh token**.
2. Every request to a protected route must include the access token in the `Authorization` header:
   ```
   Authorization: Bearer <access_token>
   ```
3. A single dependency function (`get_user`) verifies that token against Supabase on every protected request, and returns the authenticated user — this is the "one guard" pattern: written once, applied to any route via `Depends(get_user)`.
4. Because JWTs are stateless, `/auth/logout` primarily revokes the refresh token server-side. The current access token remains technically valid until it naturally expires — a known tradeoff of JWT-based auth.

## API Endpoints

| Method | Route | Auth required | Description |
|---|---|---|---|
| POST | `/auth/signup` | No | Create a new user account |
| POST | `/auth/login` | No | Log in, returns access & refresh tokens |
| POST | `/protected/logout` | Yes | Signs the user out |
| GET | `/protected/profile` | Yes | Returns the authenticated user's profile |
| GET | `/public/info` | No | Public route, no auth required |

### Example: Signup

```bash
curl -i -X POST http://127.0.0.1:3000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "supersecret123"}'
```

### Example: Login

```bash
curl -i -X POST http://127.0.0.1:3000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "supersecret123"}'
```

Response includes `access_token` and `refresh_token` — save the `access_token` for subsequent requests.

### Example: Get profile (protected)

```bash
curl -i http://127.0.0.1:3000/protected/profile \
  -H "Authorization: Bearer <access_token>"
```

### Example: Logout (protected)

```bash
curl -i -X POST http://127.0.0.1:3000/protected/logout \
  -H "Authorization: Bearer <access_token>"
```

Returns `204 No Content` on success.

## Testing with Swagger UI

1. Go to `http://127.0.0.1:3000/docs`
2. Click **Authorize** (top right)
3. Paste your access token (no need to type `Bearer` — it's added automatically)
4. Try any protected route directly from the docs page

## Testing with Postman

1. Set method + URL for the route you're testing
2. For `/auth/signup` and `/auth/login`: Body → raw → JSON, with your email/password payload
3. For protected routes: Headers tab → add `Authorization: Bearer <access_token>`
4. Optionally, save the token to a Postman environment variable so it's reused automatically across requests

## Known Limitations

- **Access tokens can't be revoked mid-lifetime.** Since JWTs are self-contained and verified by signature/expiry alone, a token remains valid until it naturally expires, even after logout. Only the refresh token is invalidated on logout — meaning no *new* access token can be issued afterward, but the current one still works for up to ~1 hour.
- No token refresh endpoint is currently implemented — once an access token expires, the user must log in again.
- Email confirmation may be required before login, depending on your Supabase project's Auth settings (Dashboard → Authentication → Providers → Email).

## Possible Next Steps

- Add a `/auth/refresh` endpoint using `supabase.auth.refresh_session()`
- Add a token denylist (e.g. Redis-backed) to support real-time logout revocation
- Wire up Row Level Security (RLS) policies in Supabase so the database itself enforces per-user data access based on `auth.uid()`