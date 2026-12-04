"""PostgreSQL integration tests for the quota ledger's transaction behavior."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from urllib.parse import urlsplit

import pytest
from sqlalchemy import create_engine, delete
from sqlalchemy.exc import SQLAlchemyError

from youtube_mcp.database.models import QuotaBucketUsage, QuotaReservationRecord
from youtube_mcp.quota.ledger import (
    QuotaBudgetExceededError,
    SQLAlchemyQuotaLedger,
)
from youtube_mcp.quota.preflight import QuotaEstimate

pytestmark = pytest.mark.postgres
TEST_DAY = date(2000, 1, 1)
DEFAULT_TEST_URL = (
    "postgresql+psycopg://youtube_test:youtube_test_only@127.0.0.1:5433/"
    "youtube_mcp_test"
)


@pytest.fixture
def postgres_ledger_factory(monkeypatch: pytest.MonkeyPatch) -> Iterator[
    Callable[..., SQLAlchemyQuotaLedger]
]:
    """Use only the isolated localhost test database and clean the test day."""
    if os.getenv("RUN_POSTGRES_TESTS") != "1":
        pytest.skip("Set RUN_POSTGRES_TESTS=1 to run PostgreSQL integration tests.")

    database_url = os.getenv("YOUTUBE_TEST_DATABASE_URL", DEFAULT_TEST_URL)
    parsed_url = urlsplit(database_url.replace("postgresql+psycopg://", "postgresql://", 1))
    if parsed_url.hostname not in {"localhost", "127.0.0.1"}:
        pytest.fail("PostgreSQL tests require a localhost-only test database.")
    if parsed_url.path.removeprefix("/") != "youtube_mcp_test":
        pytest.fail("PostgreSQL tests require the isolated youtube_mcp_test database.")

    engine = create_engine(database_url, pool_pre_ping=True)
    try:
        with engine.connect():
            pass
    except SQLAlchemyError:
        engine.dispose()
        pytest.fail(
            "Cannot connect to the PostgreSQL test database. Start the isolated "
            "db-test service and check YOUTUBE_TEST_DATABASE_URL."
        )

    def make_ledger(
        *, standard_daily_limit: int = 10_000, search_daily_limit: int = 100
    ) -> SQLAlchemyQuotaLedger:
        ledger = SQLAlchemyQuotaLedger(
            engine,
            standard_daily_limit=standard_daily_limit,
            search_daily_limit=search_daily_limit,
        )
        monkeypatch.setattr(ledger, "_quota_day", lambda: TEST_DAY)
        return ledger

    make_ledger()

    def clean_test_day() -> None:
        with engine.begin() as connection:
            connection.execute(
                delete(QuotaReservationRecord).where(
                    QuotaReservationRecord.quota_day == TEST_DAY
                )
            )
            connection.execute(
                delete(QuotaBucketUsage).where(QuotaBucketUsage.quota_day == TEST_DAY)
            )

    clean_test_day()
    try:
        yield make_ledger
    finally:
        clean_test_day()
        engine.dispose()


def test_postgres_reservation_settlement_records_actual_usage(
    postgres_ledger_factory: Callable[..., SQLAlchemyQuotaLedger],
) -> None:
    ledger = postgres_ledger_factory()

    reservation = ledger.check_and_reserve(QuotaEstimate(8, 2))
    reserved = ledger.remaining_today()
    reservation.settle(QuotaEstimate(5, 1))
    settled = ledger.remaining_today()

    assert reserved["standard"].reserved == 8
    assert reserved["search"].reserved == 2
    assert settled["standard"].consumed == 5
    assert settled["standard"].reserved == 0
    assert settled["search"].consumed == 1
    assert settled["search"].reserved == 0


def test_postgres_rejected_two_bucket_reservation_is_atomic(
    postgres_ledger_factory: Callable[..., SQLAlchemyQuotaLedger],
) -> None:
    ledger = postgres_ledger_factory(standard_daily_limit=1, search_daily_limit=2)
    used_standard = ledger.check_and_reserve(QuotaEstimate(1, 0))
    used_standard.settle(QuotaEstimate(1, 0))

    with pytest.raises(QuotaBudgetExceededError):
        ledger.check_and_reserve(QuotaEstimate(1, 1))

    remaining = ledger.remaining_today()
    assert remaining["standard"].consumed == 1
    assert remaining["standard"].reserved == 0
    assert remaining["search"].consumed == 0
    assert remaining["search"].reserved == 0


def test_postgres_concurrent_reservations_never_exceed_daily_limit(
    postgres_ledger_factory: Callable[..., SQLAlchemyQuotaLedger],
) -> None:
    ledger = postgres_ledger_factory(standard_daily_limit=2, search_daily_limit=10)

    def reserve_one(_: int):
        try:
            return ledger.check_and_reserve(QuotaEstimate(1, 0))
        except QuotaBudgetExceededError:
            return None

    with ThreadPoolExecutor(max_workers=8) as executor:
        reservations = list(executor.map(reserve_one, range(8)))

    accepted = [reservation for reservation in reservations if reservation is not None]
    rejected = [reservation for reservation in reservations if reservation is None]
    during_settlement = ledger.remaining_today()

    assert len(accepted) == 2
    assert len(rejected) == 6
    assert during_settlement["standard"].reserved == 2
    assert during_settlement["standard"].consumed == 0

    for reservation in accepted:
        reservation.settle(QuotaEstimate(1, 0))

    after_settlement = ledger.remaining_today()
    assert after_settlement["standard"].consumed == 2
    assert after_settlement["standard"].reserved == 0
