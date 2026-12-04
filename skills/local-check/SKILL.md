---
name: local-check
description: Build, test, run, and smoke-check the YouTube MCP service locally.
---

# Local check

Use this workflow before requesting review. See the distilled project and safety
constraints in [[brain/sid/resources/youtube-mcp-requirements]] and the repository
conventions in [[brain/sid/resources/second-brain-conventions]].

## Checks

Run from the repository root. If the virtual environment does not exist, create
it with `python3 -m venv .venv`; then activate it with `source .venv/bin/activate`.
Report each result as **passed**, **failed**, **skipped**, or **blocked**. Do not
describe a blocked network check as a pass.

1. Install the project and development tools: `python -m pip install -e ".[dev]"`.
2. Build distributions: `python -m build`.
3. Check formatting and lint: `ruff check src tests scripts`.
4. Run automated tests: `pytest -p no:cacheprovider tests`.
5. Validate Compose configuration with `docker compose config --quiet`.
6. Run PostgreSQL ledger integration tests against the isolated test database
   when Docker is available: start `docker compose --profile test up -d db-test`,
   then run `RUN_POSTGRES_TESTS=1 YOUTUBE_TEST_DATABASE_URL=postgresql+psycopg://youtube_test:youtube_test_only@127.0.0.1:5433/youtube_mcp_test pytest -m postgres -v tests/integration/test_quota_ledger_postgres.py`.
   Stop only this service with `docker compose --profile test stop db-test`.
   These tests never target the app database.
7. If Docker is available, start PostgreSQL and MCP services with
   `docker compose up --build -d`. Check health with `docker compose ps` and
   inspect app, UI, and database logs with
   `docker compose logs --tail=100 app ui db`. If Docker is unavailable, mark
   container checks blocked; do not report them as passed.
8. Call `health_check`, then use the read-only `find_similar_videos` tool with
   a public video URL and `find_similar_channels` with a public channel URL or
   handle, using the browser UI or an MCP client at `http://localhost:8000/mcp`.
   Do not call `create_playlist_from_preview` during this smoke check.
9. Live YouTube tests are opt-in because they make real requests and use API
   quota. Run `RUN_YOUTUBE_LIVE_TESTS=1 pytest -m live -v` only when the
   developer explicitly intends to spend quota and a local API key is set.
10. Stop services started for this check with `docker compose down`. Preserve
   database state unless the user asks to remove it; do not use `-v` by default.

The live YouTube request requires `YOUTUBE_API_KEY` in the ignored local `.env`.
Never print, paste, or record the key. If external network access is unavailable,
mark the read-only fetch as blocked and include the safe error category only.

After a significant run, add the date, command, outcome, what worked, what did
not, and the next action to your own `brain/<contributor>/log.md` as described by
[[brain/sid/resources/second-brain-conventions]]. Do not author another member's
review note.
