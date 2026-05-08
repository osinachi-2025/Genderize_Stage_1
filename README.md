# Genderize Stage 1

A small Flask application that fetches name-based predictions from external APIs and stores profiles locally using SQLAlchemy.

## What this project does

- Serves a web UI at `/` to look up a name
- Calls three external APIs:
  - `https://api.genderize.io` for gender prediction
  - `https://api.agify.io` for age prediction
  - `https://api.nationalize.io` for nationality prediction
- Classifies age into age groups
- Stores profile results in a local database
- Provides REST endpoints for saved profiles
- Is configured for deployment on Railway

## Repository structure

- `app.py` - Main Flask application and API logic
- `models.py` - SQLAlchemy models and database setup
- `requirements.txt` - Python package dependencies
- `templates/index.html` - Frontend user interface
- `Procfile` - Railway / Gunicorn startup command
- `.env` - Local environment variables (not checked in)
- `README.md` - Project documentation

## Key features

- `GET /` - returns the web interface for searching names
- `GET /api/profile?name=<name>` - fetches gender, age, and nationality predictions
- `GET /api/profiles` - returns all saved profiles
- `GET /api/profiles/<id>` - returns a single profile by ID
- `DELETE /api/profiles/<id>` - deletes a profile by ID

## Local setup

1. Activate the virtual environment:
   - Windows PowerShell:
     ```powershell
     & "genderize_stage1\Scripts\Activate.ps1"
     ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the project root if you do not already have one.

4. Add any optional environment variables to `.env`:
   ```env
   SQLALCHEMY_DATABASE_URI=sqlite:///names.db
   SQLALCHEMY_TRACK_MODIFICATIONS=False
   DATABASE_URL=postgres://user:pass@host:port/dbname
   ```

5. Run the app locally:
   ```powershell
   python app.py
   ```

6. Open your browser to:
   ```text
   http://localhost:5000/
   ```

## Environment variables

The app supports two ways to configure the database:

- `DATABASE_URL` - primary value used for deployment on Railway or any PostgreSQL host
- `SQLALCHEMY_DATABASE_URI` - fallback for local SQLite or other databases

The app also supports:

- `SQLALCHEMY_TRACK_MODIFICATIONS` - can be `False`, `0`, `no`, or `off`
- `PORT` - Railway will provide this automatically if deployed

### Notes

- If `DATABASE_URL` starts with `postgres://`, the app rewrites it to `postgresql://` for SQLAlchemy compatibility.
- If no database URL is provided, the app uses `sqlite:///names.db`.

## Deployment on Railway

Railway can deploy this app directly from the repository.

1. Push the repo to GitHub (or use Railway Git integration).
2. Create a new Railway project and connect the repo.
3. Railway detects Python and uses `requirements.txt`.
4. `Procfile` tells Railway how to start the app:
   ```text
   web: gunicorn app:app --log-file -
   ```
5. Set any required environment variables in Railway:
   - `DATABASE_URL` for a hosted PostgreSQL database
   - Optional: `SQLALCHEMY_TRACK_MODIFICATIONS=False`
6. Deploy and open the generated URL.

## API usage

### Search profile

```http
GET /api/profile?name=John
```

Response structure:

```json
{
  "status": "success",
  "message": "Profile created successfully",
  "data": {
    "requested_name": "John",
    "timestamp": "...",
    "gender_prediction": {
      "gender": "male",
      "gender_probability": 1.0,
      "sample_size": 2692560
    },
    "age_prediction": {
      "age": 75,
      "age_group": "Senior",
      "sample_size": 277407
    },
    "nationality_prediction": {
      "countries": [ ... ],
      "top_country": {
        "country_id": "US",
        "probability": 0.0292
      }
    }
  }
}
```

### Get all profiles

```http
GET /api/profiles
```

### Get one profile by ID

```http
GET /api/profiles/1
```

### Delete a profile

```http
DELETE /api/profiles/1
```

## Frontend notes

- The UI lives in `templates/index.html`.
- It uses modern JavaScript `async/await` for fetching the API.
- It displays gender, age, and top nationality data in cards.

## Additional recommendations

- Add a `.gitignore` with `names.db`, `__pycache__/`, `*.pyc`, and `.env`.
- Use Railway environment variables rather than committing secrets.
- If you need a production database, use Railway Postgres and set `DATABASE_URL`.

## Troubleshooting

- If you see `RuntimeError: Either 'SQLALCHEMY_DATABASE_URI' or 'SQLALCHEMY_BINDS' must be set`, ensure your `.env` file is loaded and contains a valid DB URI.
- If external API requests fail, check your network and the remote API availability.
- Use `gunicorn` in production rather than `python app.py`.
