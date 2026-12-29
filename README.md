# Rate-limited job queue
 
FastAPI service that runs background jobs with Celery, Redis and PostgreSQL.
 
- At most 2 running jobs per client
- At most 10 submissions per client per minute (then `429`)
- Failed jobs retry up to 3 times, after 1, 2 and 4 seconds
 
## Option A: Docker only
 
Requires Docker.
 
```bash
docker compose -f docker-compose.yml -f docker-compose.app.yml up --build
```
 
Stop with Ctrl+C, then:
 
```bash
docker compose -f docker-compose.yml -f docker-compose.app.yml down
```
 
## Option B: Run locally
 
Requires Docker, [uv](https://docs.astral.sh/uv/) and Python 3.11+.
 
```bash
uv sync
cp .env.example .env        # PowerShell: copy .env.example .env
docker compose up -d --wait
uv run honcho start
```
 
`.env.example` should contain:
 
```
DATABASE_URL=postgresql+psycopg://jobs:jobs@localhost:5432/jobs
REDIS_URL=redis://localhost:6379/0
```
 
On Windows, the `worker` line in `Procfile` needs `--pool=threads`.
 
## API
 
Interactive docs: http://localhost:8000/docs
 
```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{"client_id":"a","payload":{"n":1}}'
 
curl http://localhost:8000/jobs/<id>
```
 
Status is one of `queued`, `running`, `done` or `failed`.
 
## Tests
 
Only PostgreSQL is needed. The tests empty the `jobs` table, so they use a separate database.
 
```bash
uv sync
docker compose up -d --wait postgres
docker compose exec postgres createdb -U jobs jobs_test   # first time only
uv run python -m pytest -v
```
 