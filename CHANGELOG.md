# Changelog

All notable changes are recorded here. This file follows a simple
Keep-a-Changelog style; versioning and release tags require team approval.

## Unreleased

### Completed

- Implemented FR-1 similar-video discovery and FR-2 similar-channel discovery
  with bounded candidate search, metadata ranking, explanations, and quota
  preflight/ledger.
- Implemented FR-3 personalized recommendations, FR-4 engagement analysis,
  FR-5 playlist preview and confirmed creation, FR-6 metadata-only summaries,
  and FR-7 playlist/video analysis.
- Added the local browser UI and MCP Streamable HTTP bridge for the integrated
  tools, with playlist writes guarded by a reviewable preview and explicit
  confirmation.
- Added unit, integration, MCP system, and isolated PostgreSQL quota-ledger
  tests. The PostgreSQL cases cover reservation/settlement, atomic quota
  rejection, and concurrent reservations.
- Added test, traceability, defect, architecture, skill-evaluation, development,
  and release documentation; completed the Stage 3 review and LaTeX SE report.
- Added Second Brain workflow skills and local-check guidance, plus repository
  validation for skills, Brain notes, ADR citations, and design artifacts.
- Configured CI to run Ruff, automated tests, secret scanning, documentation
  validation, and the PostgreSQL tests against a dedicated service.

### Verification

- Full suite with the isolated PostgreSQL database: 130 passed, 5 opt-in
  YouTube live tests skipped. The 4 system tests and 3 PostgreSQL tests passed.
- Default suite: 127 passed, 8 skipped (5 opt-in YouTube live tests and 3
  opt-in PostgreSQL tests).
- Ruff, repository documentation validation, Compose configuration parsing,
  and `git diff --check` passed. The SE report compiled in the desktop LaTeX
  editor.
- The user verified the local UI and confirmed that it works.

### Remaining before release

- Complete and evaluate the full SK-1 video-to-playlist end-to-end workflow.
- Confirm the PostgreSQL CI run and run the package build in a configured
  network-enabled environment.
- Complete the security, OAuth, and YouTube API policy reviews, then obtain
  team acceptance before release.
- Evaluate FR-2 ranking quality against a representative set of channels.
