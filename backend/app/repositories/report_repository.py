from decimal import Decimal

import structlog
from sqlalchemy import func, select, text, update
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession
from structlog.typing import FilteringBoundLogger

from app.core.errors import InvalidReportError, ReportLockedError
from app.models.fixture import Fixture
from app.models.fixture_report import FixtureReport
from app.models.prediction_pick import PredictionPick
from app.schemas.reports import ReportDraft, SavedRevision

_LOCKED = "SX001"
_INVALID = {"SX003", "23514", "23505"}

logger = structlog.get_logger(__name__)


def _sqlstate(exc: DBAPIError) -> str | None:
    for err in (exc.orig, exc.orig.__cause__ if exc.orig else None):
        code = getattr(err, "sqlstate", None)
        if isinstance(code, str):
            return code
    return None


class ReportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save_revision(self, draft: ReportDraft) -> SavedRevision:
        """Write a new report revision only when `input_hash` changed (spec _root 0005)."""
        log = logger.bind(fixture_id=str(draft.fixture_id), slate_date=draft.slate_date.isoformat())
        try:
            return await self._save(draft, log)
        except DBAPIError as exc:
            code = _sqlstate(exc)
            if code == _LOCKED:
                raise ReportLockedError(f"report for fixture {draft.fixture_id} is locked") from exc
            if code in _INVALID:
                raise InvalidReportError(f"report refused by the database ({code})") from exc
            raise

    async def _save(self, draft: ReportDraft, log: FilteringBoundLogger) -> SavedRevision:
        locked = await self._session.scalar(
            select(Fixture.id).where(Fixture.id == draft.fixture_id).with_for_update()
        )
        if locked is None:
            raise InvalidReportError(f"unknown fixture {draft.fixture_id}")

        current = await self._session.scalar(
            select(FixtureReport).where(
                FixtureReport.fixture_id == draft.fixture_id,
                FixtureReport.slate_date == draft.slate_date,
                FixtureReport.superseded_at.is_(None),
            )
        )
        if current is not None and current.input_hash == draft.input_hash:
            log.info("report_revision_unchanged", revision=current.revision)
            return SavedRevision(report_id=current.id, revision=current.revision, created=False)

        if current is not None:
            await self._session.execute(
                update(FixtureReport)
                .where(FixtureReport.id == current.id)
                .values(superseded_at=func.now())
            )

        report = FixtureReport(
            fixture_id=draft.fixture_id,
            slate_date=draft.slate_date,
            revision=1 if current is None else current.revision + 1,
            visibility=draft.visibility if current is None else current.visibility,
            is_free_preview=draft.is_free_preview if current is None else current.is_free_preview,
            overall_classification=draft.overall_classification,
            avoid_tooltip=draft.avoid_tooltip,
            input_hash=draft.input_hash,
            prompt_version=draft.prompt_version,
            llm_model=draft.llm_model,
            engine_snapshot=draft.engine_snapshot,
            model_inputs=draft.model_inputs,
        )
        self._session.add(report)
        await self._session.flush()
        self._session.add_all(
            PredictionPick(
                report_id=report.id,
                is_primary=pick.is_primary,
                section=pick.section,
                market=pick.market,
                classification=pick.classification,
                reasoning_bullets=list(pick.reasoning_bullets),
                model_probability=None
                if pick.model_probability is None
                else Decimal(str(pick.model_probability)),
            )
            for pick in draft.picks
        )
        await self._session.flush()
        await self._session.execute(text("set constraints all immediate"))
        log.info("report_revision_saved", revision=report.revision)
        return SavedRevision(report_id=report.id, revision=report.revision, created=True)
