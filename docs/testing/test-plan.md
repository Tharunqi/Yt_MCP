# Test and Acceptance Plan

This plan maps TQ-1–TQ-8 and SEC-T to verification evidence. CI must stay
independent of live YouTube. Live tests are opt-in and supplemental.

| Requirement | Verification approach | Current evidence | Remaining |
|---|---|---|---|
| TQ-1 unit | Deterministic unit tests for feature logic, validators, ranking, quota, planner, OAuth, and tools | Unit tests span FR-1–FR-7; see the current result below | Extend as new requirements or defects are addressed |
| TQ-2 integration | Fakes/fixtures across provider and feature boundaries | `tests/integration/` covers discovery, recommendations, and metadata summary; FR-4/FR-5 behavior is covered at unit/service boundaries | Add MCP integration coverage for account and playlist tools where it improves confidence |
| TQ-3 system/E2E | Exercise the assembled MCP surface and complete product flows | `tests/system/test_mcp_system.py` covers FR-4/5 calls plus FR-1–FR-5 registration; FR-1/2/3 calls are covered in integration tests; no complete FR-1–FR-7/SK-1 flow has run | Add a Streamable HTTP/Docker end-to-end workflow and local UI system check |
| Local UI | Open the Compose UI, invoke each feature through its forms, and confirm playlist creation remains gated by the reviewed preview | UI service and MCP client bridge are implemented; browser-to-tool smoke has not yet been recorded | Smoke the Compose UI and verify read-only and confirmation-gated paths |
| TQ-4 negative | Invalid/unavailable IDs, missing metadata, quota, expired OAuth, API errors | Existing FR-1 and playlist negatives | Complete error matrix for each feature/provider |
| TQ-5 CI isolation | Run mocks/fixtures without live API credentials | CI runs pytest with live tests skipped unless opted in | Keep live tests out of required CI path |
| TQ-6 quota preflight | Assert insufficient quota rejects before any provider call | FR-1 through FR-5 unit/MCP checks; SQLite unit tests; all 3 opt-in PostgreSQL reservation/settlement/atomicity/concurrency tests passed locally | Confirm the PostgreSQL CI service run and retain broader deployment evidence |
| TQ-7 skill evaluation | Manual/automated scenarios before each stage submission | [skill evaluations](skill-evaluations.md) | Repeat and attach evidence for future stage PRs |
| TQ-8 regression | For each significant defect, add a regression test and preserve suite | [Defect log](../defects.md) links resolved defects to regression tests; repository validator checks those references | Add a regression test for each confirmed defect |
| SEC-T security | Scope, token storage, no secret/log leakage, validation, metadata isolation, consent paths | OAuth scope/token tests, fail-closed quota cases, playlist confirmation and partial-write tests; Gitleaks CI step | Complete team security and YouTube policy review |

## Local result — 2026-11-27

- Ruff: passed.
- Brain/skill validator: passed (6 skills; 26 notes; two intentional empty
  member placeholders excluded).
- Automated suite: 68 passed, 5 opt-in live tests skipped.
- Live MCP discovery test for `8vRhCUPB6Jk`: after prioritizing focused
  channel-topic queries, YouTube returned ten FR-1 candidates and nine FR-2
  channels; the test passed. Some channel scores are low and still need
  representative quality review.
- An earlier sandboxed provider-live attempt was blocked by DNS resolution for
  `youtube.googleapis.com`; the later MCP test reached the API.
- Package build: not run because `build` is not installed in this local venv.
- Docker Compose startup and MCP read-only fetch: blocked because Docker Desktop's
  daemon was not running; no containers were started.

The later verification also confirmed `docker compose config --quiet` and
`git diff --check` passed. After FR-2 implementation, Ruff and the repository
documentation validator passed again. The exact package build and secret scan
remain CI checks and have not yet completed in this local environment.

## Repository and skill audit — 2026-12-04

- Ruff: passed.
- Automated suite: 119 passed, 5 opt-in live tests skipped. Five repository
  documentation/skill regression tests are now part of the unit suite.
- Skill/Brain/ADR validator: passed (6 canonical skills, 36 Brain notes); the
  validator checks required workflow paths, ADR distilled-note citations,
  design artifacts, and the quota-ledger ER model.
- Compose configuration: passed. Docker service/UI smoke: blocked because the
  local Docker daemon is unavailable.
- Package build: blocked because the isolated build could not resolve PyPI; a
  no-isolation attempt confirmed `setuptools` is missing from the virtualenv.
- Live YouTube tests: skipped; they were not opted into and consume API quota.
- Local Gitleaks scan: unavailable because the CLI is not installed; CI retains
  the Gitleaks action.
- `git diff --check`: passed after the final tracked-file updates.

See [local-check](../../skills/local-check/SKILL.md),
[provider live check](../../skills/youtube-provider-live-check/SKILL.md), and
[skill evaluation records](skill-evaluations.md).

## System-smoke follow-up — 2026-12-04

- Added `tests/system/test_mcp_system.py`: verifies the assembled MCP server
  registers FR-1 through FR-5 tools and responds to `health_check` without
  YouTube or database access.
- This is an offline MCP system-surface smoke, not a networked container test
  or the complete FR-1–FR-7 / SK-1 end-to-end workflow.
- Combined suite: 125 passed, 5 opt-in live tests skipped; all 4 system tests
  passed.
- Ruff, repository/skill/Brain/ADR validation (6 skills and 37 Brain notes),
  Compose configuration, and `git diff --check`: passed.
- Package build: blocked by missing local `setuptools` and unavailable PyPI
  DNS. Docker/UI smoke: blocked because the Docker daemon was not running.
- Gitleaks was not available locally; secret scanning remains a CI check. Live
  YouTube tests were skipped because they were not opted into.

## PostgreSQL ledger test addition — 2026-12-04

- Added three opt-in PostgreSQL integration tests for settlement, atomic
  two-bucket rejection, and concurrent reservations. They use a separate
  `db-test` Compose profile on port 5433 with ephemeral storage and restrict the
  test URL to localhost and the `youtube_mcp_test` database.
- The isolated PostgreSQL suite passed all 3 tests. The full suite with
  `RUN_POSTGRES_TESTS=1` passed 130 tests and skipped 5 opt-in YouTube tests.
- The database tests do not run in the default suite unless
  `RUN_POSTGRES_TESTS=1` is set. Unit coverage remains SQLite-based; CI is
  configured to start its own PostgreSQL service and run the opt-in suite.

## FR-3 stage check — 2026-11-28

- Added deterministic service tests for bounded inputs, interaction exclusions,
  missing channels, quota estimates/settlement, and provider failures.
- Added MCP integration tests for tool registration, successful results,
  authorization denial, and quota rejection before OAuth.
- Fixed subscribed-channel sampling so no more than five channel lookups are
  attempted, even when some channel IDs are unavailable.
- Local Python tests, Ruff, package build, and documentation validation could
  not run because this Windows environment has no installed Python interpreter.
  `git diff --check` passed. CI remains the execution gate for the added tests.

- Follow-up: GitHub CI passed on commit `23a4d59` (89 passed, 5 opt-in live
  tests skipped). Ruff, package build, repository-doc validation, and secret
  scanning also passed. The PR remains a draft pending maintainer review.

- The follow-up main sync merged FR-7 and the FR-3 branch; GitHub CI passed on
  merged branch `ba3e2bb`. The PR has no remaining merge conflicts.

## FR-3 ranking and filtering review — 2026-11-29

- Added regression coverage proving duplicate candidate IDs resolve to the
  strongest metadata representation independently of provider result order.
- Added sparse-metadata and empty-candidate tests. Existing cases cover signal
  ranking, exclusions, stable ties, creator diversity, and result explanations.
- Local Python and pytest are unavailable in this Windows environment; the
  Python launcher reports no installed Python versions. `git diff --check`
  passed. CI must run the updated tests after this commit is pushed.

## Session 5 review — 2026-11-29

- Fetched and merged the current `origin/main` (`be6488b`) into the feature
  branch. GitHub confirms PR #11 was merged on 2026-11-29 and its two checks
  passed.
- Reviewed FR-3 against FR-3.1–FR-3.7: read-only account inputs, explicitly
  selected playlists, bounded candidates, request-time profile, liked/saved
  exclusions, multi-signal rank/diversity, and explanations are present.
- Reviewed FR-6 against FR-6.1–FR-6.3: available video metadata is returned,
  the result is labeled metadata-based, and it explicitly disclaims spoken-
  content summarization.
- The feature diff contains source, tests, project documentation, and Viraj's
  own Brain notes; it does not include credentials, OAuth files, `.env`, or
  real account data. `git diff --check` passed.
- This host has no installed Python, Ruff, Docker, or Gitleaks command, so local
  test/build/lint/secret-scan execution is unavailable. [PR #12](https://github.com/Tharunqi/Yt_MCP/pull/12)
  now reports two successful GitHub checks.

## Final Tharun FR checks — 2026-11-28

- Full automated suite: 105 passed, 5 opt-in live checks skipped.
- Ruff, repository docs/Brain validation, and `git diff --check`: passed.
- Docker image build and local MCP service startup: passed.
- FR-4: live account analysis with two equal-length periods and a selected playlist returned both analysis and comparison results. Full account results were not saved in project notes.
- FR-5: live constrained preview returned a private preview. A no-confirmation create request returned `confirmation_required` and made no changes. The user confirmed that a prior preview was explicitly approved and the playlist was created in their account.
- FR-7: live playlist and single-video analyses returned metadata through MCP. Derived results were not saved.
- The standalone local `python -m build` command is unavailable because `build` is not installed on the host. The Docker image built and packaged the current code. The existing CI workflow runs the full package build on PRs.
- PR #10 delivered the merged FR-7 implementation; broader SK-1 acceptance
  remains open.

## Local MCP UI assembly — 2026-11-29

- Python syntax compilation, `docker compose config --quiet`, HTML parsing (8
  tool forms and 5 tabs), JavaScript syntax checking, repository documentation
  validation (6 skills and 35 Brain notes), and `git diff --check` passed.
- The first image-build attempt could not reach Docker Desktop. Sid later ran
  `docker compose up --build -d`; service status showed app/UI running and the
  database healthy. The UI reached playlist creation and Google returned the
  write-scope OAuth callback. The final playlist result was not confirmed.
- The host wheel build could not start because `setuptools.build_meta` is not
  installed in the host Python environment. The automated suite was not run;
  complete the local UI smoke item in the table above before treating all UI
  paths as verified.
