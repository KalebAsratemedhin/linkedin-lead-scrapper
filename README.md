# linkedin-lead-scrapper

Standalone **Django + CLI** app that scrapes LinkedIn post engagement and profile contact info (cookies + Selenium) to create/update leads in Postgres, with CSV export.

## Quickstart (Docker)

1. Copy env file:

```bash
cp .env.example .env
```

2. Start Postgres + app:

```bash
docker compose up --build
```

3. Open another terminal and run commands inside the container:

```bash
docker compose exec app python manage.py linkedin_refresh_session --no-headless
docker compose exec app python manage.py linkedin_sync_post "https://www.linkedin.com/feed/update/urn:li:activity:123/"
docker compose exec app python manage.py leads_export_csv --out /app/data/leads.csv
```

The session cookie file is persisted at `data/linkedin_session.json`.

## Local dev (no Docker)

```bash
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py linkedin_refresh_session
python manage.py linkedin_sync_post <post_url_or_id>
python manage.py leads_export_csv --out leads.csv
```

## API (versioned)

- **LinkedIn sync**
  - `POST /api/v1/linkedin/sync/posts/`
  - `POST /api/v1/linkedin/sync/profile/`
- **Leads**
  - `GET /api/v1/leads/export.csv`

## CLI wrapper

If you prefer not to type `python manage.py`, use:

```bash
chmod +x bin/linkedin-leads
./bin/linkedin-leads check
./bin/linkedin-leads linkedin_sync_post <post_url_or_id>
```