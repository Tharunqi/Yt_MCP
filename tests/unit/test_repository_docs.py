"""Regression checks for repository skills and Second Brain deliverables."""

import importlib.util
from pathlib import Path

VALIDATOR_PATH = Path(__file__).resolve().parents[2] / "scripts" / "validate_repository_docs.py"
SPEC = importlib.util.spec_from_file_location("validate_repository_docs", VALIDATOR_PATH)
assert SPEC is not None and SPEC.loader is not None
docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(docs)


def test_repository_docs_and_skill_contracts_pass() -> None:
    """Run the same Brain/skill checks used by CI against this checkout."""
    assert docs.main() == 0


def test_brain_skills_use_requested_canonical_paths() -> None:
    """Keep Brain workflow skills grouped while old links remain compatible."""
    for relative in (
        "skills/brain/brain-refine/SKILL.md",
        "skills/brain/brain-query/SKILL.md",
    ):
        path = docs.ROOT / relative
        assert path.is_file()
        assert not path.is_symlink()

    assert (docs.ROOT / "skills/brain-refine/SKILL.md").resolve() == (
        docs.ROOT / "skills/brain/brain-refine/SKILL.md"
    )
    assert (docs.ROOT / "skills/brain-query/SKILL.md").resolve() == (
        docs.ROOT / "skills/brain/brain-query/SKILL.md"
    )


def test_each_adr_cites_a_distilled_brain_note() -> None:
    """Catch ADRs that lose the note grounding required by SB-3."""
    errors: list[str] = []

    docs.validate_adr_brain_citations(errors)

    assert errors == []


def test_local_check_covers_safe_local_verification() -> None:
    """Ensure the local workflow includes build, automated tests, and read-only smoke."""
    path = docs.ROOT / "skills/local-check/SKILL.md"
    text = path.read_text(encoding="utf-8").casefold()
    for command in (
        "python -m build",
        "ruff check src tests scripts",
        "pytest -p no:cacheprovider tests",
        "docker compose up --build -d",
    ):
        assert command in text
    assert "do not call `create_playlist_from_preview`" in text


def test_vault_has_stage_two_review_and_er_design() -> None:
    """Require Sid's stage reviews and the shared quota-ledger ER diagram."""
    assert (docs.ROOT / "brain/sid/projects/stage-2-review.md").is_file()
    assert (docs.ROOT / "brain/sid/projects/stage-3-review.md").is_file()
    architecture = (docs.ROOT / "docs/architecture/architecture.md").read_text(
        encoding="utf-8"
    )
    assert "erDiagram" in architecture
    assert "QUOTA_RESERVATION" in architecture


def test_testing_and_defect_entry_points_exist() -> None:
    """Ensure requested testing, defects, and traceability entry points exist."""
    assert (docs.ROOT / "docs/testing.md").is_file()
    assert (docs.ROOT / "docs/defects.md").is_file()
    assert (docs.ROOT / "docs/traceability.md").is_file()
    assert (docs.ROOT / "tests/system/test_mcp_system.py").is_file()


def test_defect_log_regression_references_resolve() -> None:
    """Catch stale test references in the canonical defect log."""
    errors: list[str] = []

    docs.validate_defect_regression_links(errors)

    assert errors == []


def test_postgres_tests_are_opt_in_and_use_the_isolated_compose_service() -> None:
    """Protect the app database from local integration-test writes."""
    test_file = docs.ROOT / "tests/integration/test_quota_ledger_postgres.py"
    source = test_file.read_text(encoding="utf-8")
    compose = (docs.ROOT / "docker-compose.yml").read_text(encoding="utf-8")

    assert 'os.getenv("RUN_POSTGRES_TESTS") != "1"' in source
    assert 'parsed_url.hostname not in {"localhost", "127.0.0.1"}' in source
    assert 'parsed_url.path.removeprefix("/") != "youtube_mcp_test"' in source
    assert "db-test:" in compose
    assert "profiles: [test]" in compose
    assert '"127.0.0.1:5433:5432"' in compose
    assert "/var/lib/postgresql/data" in compose


def test_ci_runs_the_postgres_tests_against_its_database_service() -> None:
    """Keep the real-PostgreSQL integration tests in the CI test job."""
    workflow = (docs.ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")

    assert "image: postgres:17" in workflow
    assert 'RUN_POSTGRES_TESTS: "1"' in workflow
    assert "YOUTUBE_TEST_DATABASE_URL:" in workflow
