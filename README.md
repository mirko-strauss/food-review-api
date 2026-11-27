# FoodReview API (Flask + PostgreSQL)

A REST API where users can register, log in, add restaurants and write reviews. For every restaurant the API returns the number of reviews and the average rating, calculated directly in SQL.

Built as part of the *Software Engineering & AI* program at WBS Coding School (module: Web Development with Flask). The code has detailed comments (in German) explaining each step.

![FoodReview API: request and response](docs/images/api-demo.jpg)

## Features

- **User registration and login** (`/auth/register`, `/auth/login`)
- **API key authentication:** the `@require_auth` decorator checks the `X-API-Key` header on every protected route
- **Restaurants:** create and list them, including review count and average rating (`LEFT JOIN`, `COUNT`, `AVG`, `COALESCE`, `GROUP BY`)
- **Reviews:** rate a restaurant from 1 to 5 and list all reviews with the reviewer's name (`JOIN`)
- Correct HTTP status codes: 200, 201, 400, 401, 404, 409, 500
- Input validation and parameterised SQL queries (protection against SQL injection)

## Endpoints

| Method | Route | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | – | Create a user (`username`, `email`, `password`) |
| POST | `/auth/login` | – | Returns an `X-API-Key` |
| POST | `/restaurants/` | ✓ | Create a restaurant (`name`, `description`) |
| GET | `/restaurants/` | ✓ | All restaurants with `total_reviews`, `average_rating`, `reviews_url` |
| POST | `/restaurants/<id>/reviews` | ✓ | Add a review (`rating` 1–5, `comment`) |
| GET | `/restaurants/<id>/reviews` | ✓ | All reviews of one restaurant, newest first |

## Example

```bash
# Register
curl -X POST http://127.0.0.1:8080/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "anna", "email": "anna@example.com", "password": "test123"}'

# Log in -> {"X-API-Key": "MQ=="}
curl -X POST http://127.0.0.1:8080/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "anna@example.com", "password": "test123"}'

# Create a restaurant
curl -X POST http://127.0.0.1:8080/restaurants/ \
  -H "Content-Type: application/json" -H "X-API-Key: MQ==" \
  -d '{"name": "Pizzeria Roma", "description": "Wood-fired pizza"}'

# Review it
curl -X POST http://127.0.0.1:8080/restaurants/1/reviews \
  -H "Content-Type: application/json" -H "X-API-Key: MQ==" \
  -d '{"rating": 5, "comment": "Great!"}'

# List restaurants with average rating
curl http://127.0.0.1:8080/restaurants/ -H "X-API-Key: MQ=="
```

## Tech stack

Python 3.13 · Flask 3 (blueprints, application factory, custom decorator) · PostgreSQL on Neon · psycopg2 · raw SQL

## Project structure

```
foodreview/
├── __init__.py          # create_app(): registers the blueprints
├── config.py            # PG_URI from an environment variable
├── db.py                # get_connection()
├── routes/
│   ├── auth.py          # register, login
│   └── restaurants.py   # restaurants + reviews
└── utils/
    └── auth_utils.py    # @require_auth decorator
schema.sql               # tables to create in the database
```

## Run it locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run schema.sql in your PostgreSQL database (e.g. Neon SQL editor), then:
export PG_URI="postgresql://..."   # your connection string, never commit it
flask --app foodreview run --debug --port 8080
```

## Known limitations (course scope)

This project follows the course exercise and is meant for learning, not for production:

- Passwords are stored in **plain text**. A real app would hash them (e.g. `werkzeug.security`, as in my [personal website project](https://github.com/mirko-strauss)).
- The API key is just the user id in base64, so it can be guessed. A real app would use signed tokens (e.g. JWT) with an expiry time.

## Author

**Mirko Strauss**, Junior Software Engineer (Python & AI), coming from 15 years in retail.
[Portfolio](https://mirko-strauss.github.io) · [GitHub](https://github.com/mirko-strauss) · [LinkedIn](https://www.linkedin.com/in/mirko-strauss-dev)
