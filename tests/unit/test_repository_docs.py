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
    """Require Sid's Stage 2 review and the shared quota-ledger ER diagram."""
    assert (docs.ROOT / "brain/sid/projects/stage-2-review.md").is_file()
    architecture = (docs.ROOT / "docs/architecture/architecture.md").read_text(
        encoding="utf-8"
    )
    assert "erDiagram" in architecture
    assert "QUOTA_RESERVATION" in architecture

