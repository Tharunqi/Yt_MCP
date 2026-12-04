# Defect and Regression Log

This is the canonical defect log. Confirmed product defects link to regression
tests; environment blockers and open verification gaps are listed separately.
No issue identifiers are invented.

## Product defects

| Ref | Finding | Status | Regression evidence |
|---|---|---|---|
| DEF-001 | FR-2 built overly branded search queries that returned no useful candidate channels for a tested seed. Query construction was changed to retain channel topics while filtering seed-brand phrases. | Resolved | `tests/unit/discovery/test_similar_channels.py::test_build_channel_search_queries_filters_brand_tags_and_keeps_topic_terms`; opt-in live case in `tests/live/test_youtube_provider_live.py`. |
| DEF-002 | FR-3 duplicate candidate selection could depend on provider result order and keep weaker metadata. | Resolved | `tests/unit/recommendations/test_personalized.py::test_rank_selects_the_best_duplicate_independent_of_input_order`. |
| DEF-003 | The UI's long header and error-response lines failed Ruff in CI. | Resolved | `ruff check src tests scripts`; current line-length gate is in CI. |

No new confirmed product defect was found during the 2026-12-04 repository
verification.

## Environment blockers and verification gaps

| Ref | Observation | Status | Follow-up |
|---|---|---|---|
| ENV-001 | A prior live provider run could not resolve `youtube.googleapis.com`. | Historical network blocker; later owner-reported/live MCP runs succeeded for selected seeds. | Re-run only when live API quota use is intended; do not infer general result quality from one seed. |
| ENV-002 | Docker daemon was unavailable during local verification, so this session could not run the app/database/UI containers. | Blocked on 2026-12-04; `docker compose config --quiet` passed. | Start Docker Desktop and run the read-only local smoke workflow. |
| ENV-003 | Isolated package build could not download build requirements from PyPI; no-isolation build found `setuptools` absent. | Blocked by local environment/network. | Run `python -m build` in CI or a network-enabled environment. |
| RISK-001 | Quota-ledger unit tests use SQLite; PostgreSQL-specific row-lock behavior requires a live database. | Resolved for local verification: all 3 PostgreSQL integration cases passed on 2026-12-04; CI is configured with a PostgreSQL service, but its PR run is pending. | Confirm the CI service run; use broader load/stress evidence before production deployment. |
| GAP-001 | Full SK-1 flow and complete FR-1–FR-7 system E2E have not been run. | Open acceptance gap. `tests/system/` currently verifies FR-1–FR-5 tool assembly and health only. | Run the complete workflow through MCP/UI with reviewed confirmation, then record the result. |
| GAP-002 | Gitleaks is not installed locally; policy/security review is incomplete. | CI secret scan exists; local scan and team security review were not part of this run. | Confirm CI scan and complete the release security/policy review. |

The former `docs/testing/defect-log.md` is retained as a pointer to this file.
