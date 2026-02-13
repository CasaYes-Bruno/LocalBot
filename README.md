# Local Authority Bot (MVP)

FastAPI backend that ingests INE indicators, stores historical values, generates bilingual content, and emails weekly digests to agents.

## Getting Started

1. **Install dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Environment variables**

   Copy `.env.example` to `.env` and fill in secrets (database URL, AWS SES sender, Cloudinary keys, OpenAI key, API token).

3. **Bootstrap database**

   ```bash
   python -m app.db.bootstrap
   ```

4. **Run API**

   ```bash
   uvicorn app.main:app --reload
   ```

## Containerized workflow

The repo ships with a Dockerfile and `docker-compose.yml` so you can run the stack without touching the default ports that may already be taken on the dev server.

1. Build the image

   ```bash
   docker compose build
   ```

2. Start Postgres on host port **5544** (maps to container 5432)

   ```bash
   docker compose up -d db
   ```

3. Bootstrap schema/seed data inside the container

   ```bash
   docker compose run --rm api python -m app.db.bootstrap
   ```

4. Launch the API/scheduler on host port **8111** (maps to container 8000)

   ```bash
   docker compose up api
   ```

Override the host port bindings by exporting `APP_PORT` or `DB_PORT` before running compose if you need different mappings:

```bash
APP_PORT=8125 DB_PORT=5555 docker compose up
```

## Tests

```bash
pytest
```

## Historical backfill

The INE JSON API exposes indicator+municipality+period cubes (e.g. `json_indicador/pindica.jsp?op=2&varcd=0010042&Dim1=MUNICIPIO&Dim2=PERIODO&Dim4=T`), so we can hydrate the last five years of history in one pass. Use the helper script:

```bash
python -m app.scripts.backfill --years 5
```

Pass `--indicator CODE` (repeat flag) to limit to specific indicators.
