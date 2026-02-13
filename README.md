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

## Tests

```bash
pytest
```
