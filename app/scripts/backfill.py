from __future__ import annotations

import argparse
from datetime import date

from dateutil.relativedelta import relativedelta
import structlog

from app.db.session import get_db_session
from app.services.ine_ingestion import INEIngestionService

logger = structlog.get_logger(__name__)
DEFAULT_INDICATORS = ["0010042", "0011116", "0010041"]


def run_backfill(years: int, indicators: list[str] | None = None) -> None:
    start_date = date.today() - relativedelta(years=years)
    indicator_list = indicators or DEFAULT_INDICATORS
    with get_db_session() as session:
        service = INEIngestionService(session)
        for code in indicator_list:
            logger.info("historical_backfill_start", indicator_code=code, start_date=start_date.isoformat())
            service.ingest_indicator(code, start_date=start_date)
            logger.info("historical_backfill_complete", indicator_code=code)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Backfill INE indicators for the last N years")
    parser.add_argument("--years", type=int, default=5, help="Number of years to backfill (default: 5)")
    parser.add_argument(
        "--indicator",
        action="append",
        help="Indicator code to backfill (repeat flag for multiple codes). Defaults to MVP indicators.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run_backfill(years=args.years, indicators=args.indicator)


if __name__ == "__main__":
    main()
