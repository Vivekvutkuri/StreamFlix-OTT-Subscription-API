# StreamFlix – OTT Subscription Management REST API

A learning project built with Python, FastAPI, MySQL, SQLAlchemy, Pydantic and JWT authentication.

## Features

- User registration and JWT login
- Customer and admin roles
- Movie and series CRUD (admin-only create/update/deactivate)
- Search and filter content
- Subscription plans (Basic, Standard, Premium are seeded automatically)
- Purchase, view and cancel subscriptions
- Demonstration-only simulated successful payment and transaction history
- User watchlist and watch progress history
- Admin user, subscription, payment and summary endpoints
- Interactive Swagger UI and ReDoc documentation

> This is a backend API project. It does not stream video files. Payments are simulated and must be replaced with a real payment gateway plus verified server-side callbacks before production use.

## 1. Requirements

- Python 3.10+
- MySQL Server
- VS Code (recommended)

## 2. Create the MySQL database

Open MySQL Workbench or MySQL command line and run:

```sql
CREATE DATABASE streamflix_db;
```

## 3. Configure the project

Open Command Prompt in the `streamflix_ott_api` folder.

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then edit the values. In particular, replace `YOUR_MYSQL_PASSWORD` with your MySQL password and set a private `SECRET_KEY`.

Install python-dotenv if you want the app to load `.env` automatically, then add `from dotenv import load_dotenv; load_dotenv()` at the top of `app/main.py` before importing database settings. Alternatively, set environment variables in Command Prompt before starting the server:

```bat
set DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost:3306/streamflix_db
set SECRET_KEY=replace_with_a_long_random_secret
set ADMIN_EMAIL=admin@example.com
set ADMIN_PASSWORD=ChangeThisAdminPassword123
set ADMIN_NAME=StreamFlix Admin
```

The optional ADMIN_EMAIL and ADMIN_PASSWORD variables create the initial admin account at startup. Do not use the sample password outside local practice.

## 4. Run the API

```bat
uvicorn app.main:app --reload
```

Open:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health: http://127.0.0.1:8000/health

The database tables and three sample plans are created automatically at startup.

## 5. First-time testing sequence

1. Register a customer using `POST /auth/register`.
2. Log in using `POST /auth/login`. OAuth2 form uses `username` for the email and `password` for the password.
3. Copy the returned access token.
4. Click **Authorize** in Swagger UI and enter the token (or `Bearer <token>` if prompted).
5. Call `GET /plans` to see seeded plans.
6. Call `POST /subscriptions` with a plan ID and payment method. This creates a demo-success payment and activates the subscription.
7. Try `GET /subscriptions/my` and `GET /subscriptions/my/payments`.
8. Add content to the catalogue as admin, then test watchlist and history as a customer.

To test admin endpoints, create the admin using the environment variables before the first startup, then log in with that admin email and password. If the database was already started without these variables, set them and restart; the admin account will be added.

Example content request (admin token required):

```json
{
  "title": "Sample Telugu Movie",
  "content_type": "movie",
  "genre": "Action",
  "language": "Telugu",
  "release_year": 2025,
  "duration_minutes": 140,
  "description": "A sample catalogue entry",
  "is_premium": true
}
```

Example subscription request (customer token required):

```json
{
  "plan_id": 1,
  "payment_method": "UPI"
}
```

Example watchlist request:

```json
{
  "content_id": 1
}
```

## 6. API endpoint summary

| Method | Endpoint | Access |
|---|---|---|
| POST | `/auth/register` | Public |
| POST | `/auth/login` | Public |
| GET | `/auth/me` | Customer/Admin |
| GET | `/content` | Public |
| GET | `/content/{content_id}` | Public |
| POST | `/content` | Admin |
| PUT | `/content/{content_id}` | Admin |
| DELETE | `/content/{content_id}` | Admin |
| GET | `/plans` | Public |
| POST | `/plans` | Admin |
| POST | `/subscriptions` | Customer |
| GET | `/subscriptions/my` | Customer |
| GET | `/subscriptions/my/payments` | Customer |
| PUT | `/subscriptions/{subscription_id}/cancel` | Owner |
| GET/POST | `/watchlist` | Customer |
| DELETE | `/watchlist/{content_id}` | Customer |
| GET/POST | `/history` | Customer |
| GET | `/admin/users` | Admin |
| GET | `/admin/subscriptions` | Admin |
| GET | `/admin/payments` | Admin |
| GET | `/admin/summary` | Admin |

## 7. Notes and next improvements

- Add Alembic migrations before evolving the database schema.
- Add refresh tokens, token revocation and rate limiting for production.
- Add stricter subscription entitlement checks before exposing premium playback.
- Validate payment status using a payment provider's signed webhook; never trust a client-supplied success flag.
- Add automated tests with pytest and a separate test database.
- Do not commit `.env`, database passwords or secret keys to GitHub.
