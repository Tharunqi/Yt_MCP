# Testing Guide and Results

This page is the entry point for automated tests, execution evidence, defect
tracking, and skill evaluations for the YouTube MCP project. The suite uses
fakes and fixtures for YouTube requests by default; live tests are opt-in and
consume API quota.

## Test layers

| Layer | Location | Purpose |
|---|---|---|
| Unit | `tests/unit/` | Pure feature logic, provider mapping, validation, ranking, quota, OAuth, and playlist behavior. |
| Integration | `tests/integration/` | MCP tool calls with fake providers and quota gates, including discovery, recommendations, and metadata summary. |
| System smoke | `tests/system/` | Offline MCP health, FR-4 engagement, and FR-5 preview/decline/confirmed-write flows with fakes; verifies FR-1 through FR-5 tool registration. FR-1/2/3 MCP invocations are covered in `tests/integration/`. |
| PostgreSQL integration | `tests/integration/test_quota_ledger_postgres.py` | Real PostgreSQL transactions for reservation/settlement, atomic bucket rejection, and concurrent reservations. Opt-in and isolated from the app database. |
| Live | `tests/live/` | Optional read-only public YouTube API checks. Skipped by default; require deliberate opt-in and a local API key. |

FR-1 through FR-5 behavior is covered across unit, integration, and system tests. Negative
cases include malformed/unavailable identifiers, insufficient quota, missing
authorization, missing metadata, declined playlist confirmation, missing account
channel, and partial playlist write failures. Security-relevant tests
cover OAuth token permissions and scope changes, fail-closed quota behavior,
and the server-side playlist confirmation gate. Gitleaks runs in CI.

The quota ledger is a YouTube API usage ledger. Its unit tests use in-memory
SQLite. PostgreSQL-specific row locking is covered by a separate opt-in suite
against a disposable local test database; it does not use the app database.
This repository is not the separate Financial Ledger project.

## Run locally

From the repository root with the project virtual environment activated:

```bash
ruff check src tests scripts
pytest -p no:cacheprovider tests
pytest -p no:cacheprovider tests/system
python scripts/validate_repository_docs.py
docker compose config --quiet
```

The packaged build is `python -m build`. Docker service checks require Docker
Desktop. Do not classify unavailable network, build dependencies, or Docker as
a pass. Run live tests only when real YouTube API quota use is intended:

```bash
RUN_YOUTUBE_LIVE_TESTS=1 pytest -m live -v tests/live/test_youtube_provider_live.py
```

## PostgreSQL ledger checks

Start the isolated test database. It uses a separate port and ephemeral storage,
so it cannot change the app database or consume YouTube quota:

```bash
docker compose --profile test up -d db-test
RUN_POSTGRES_TESTS=1 \
YOUTUBE_TEST_DATABASE_URL=postgresql+psycopg://youtube_test:youtube_test_only@127.0.0.1:5433/youtube_mcp_test \
pytest -m postgres -v tests/integration/test_quota_ledger_postgres.py
docker compose --profile test stop db-test
```

The PostgreSQL tests skip unless `RUN_POSTGRES_TESTS=1` is set. They accept only
the `youtube_mcp_test` database on `localhost` or `127.0.0.1`, and clear their
dedicated historical quota day before and after each case. CI runs the same
tests against its own PostgreSQL service.

## Plans, defects, and evaluations

- Detailed requirement cases and execution history: [test and acceptance plan](testing/test-plan.md).
- Confirmed defects, regression-test links, and verification risks: [defect log](defects.md).
- TQ-7 skill scenario results: [skill evaluations](testing/skill-evaluations.md).
- Requirement-to-code/test/skill mapping: [traceability matrix](traceability.md).
- Product skill under evaluation: [video-to-playlist](../skills/video-to-playlist/SKILL.md).

## Latest local result

On 2026-12-04, the full suite including PostgreSQL passed 130 tests; 5 opt-in
YouTube live tests skipped. All 4 system tests and all 3 PostgreSQL tests passed.
Ruff, repository validation, Compose configuration parsing, and whitespace
checks passed. Package build and Docker/UI runtime remain separate checks; live
API tests were not enabled. Full run details are in the [test plan](testing/test-plan.md).
