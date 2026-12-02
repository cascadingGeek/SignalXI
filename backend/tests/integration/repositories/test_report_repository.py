import asyncio
import hashlib
from datetime import UTC, date, datetime, timedelta
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.errors import InvalidReportError, ReportLockedError
from app.repositories.unit_of_work import UowFactory
from app.schemas.enums import Classification, Market, MarketSection, ReportVisibility
from app.schemas.reports import PickDraft, ReportDraft, SavedRevision
from tests.integration.conftest import MakeFixture

SLATE = date(2026, 12, 5)


def _hash(seed: str) -> str:
    return hashlib.sha256(seed.encode()).hexdigest()


def _pick(market: Market, section: MarketSection, *, primary: bool = False) -> PickDraft:
    return PickDraft(
        section=section,
        market=market,
        classification=Classification.STRONG,
        reasoning_bullets=["Home side unbeaten in 9", "Away side lost 4 of 5 away"],
        model_probability=0.6123,
        is_primary=primary,
    )


def _draft(fixture_id: UUID, seed: str = "a", **changes: object) -> ReportDraft:
    fields: dict[str, object] = {
        "fixture_id": fixture_id,
        "slate_date": SLATE,
        "input_hash": _hash(seed),
        "prompt_version": "v1",
        "llm_model": "test/model",
        "engine_snapshot": {"home_xg": 1.4},
        "model_inputs": None,
        "overall_classification": Classification.STRONG,
        "avoid_tooltip": None,
        "visibility": ReportVisibility.PUBLISHED,
        "is_free_preview": False,
        "picks": [
            _pick(Market.HOME_WIN_1, MarketSection.MAIN, primary=True),
            _pick(Market.OVER_1_5_GOALS, MarketSection.GOALS),
        ],
    }
    return ReportDraft.model_validate(fields | changes)


async def _save(uow_factory: UowFactory, draft: ReportDraft) -> SavedRevision:
    async with uow_factory() as uow:
        return await uow.reports.save_revision(draft)


async def _count(admin: AsyncEngine, sql: str, **params: object) -> int:
    async with admin.connect() as conn:
        return int((await conn.execute(text(sql), params)).scalar_one())


def _sqlstate(exc: DBAPIError) -> str | None:
    cause = exc.orig.__cause__ if exc.orig else None
    return getattr(cause, "sqlstate", None)


def _soon(minutes: int = 60) -> datetime:
    return datetime.now(UTC) + timedelta(minutes=minutes)


async def test_same_hash_writes_nothing(
    uow_factory: UowFactory, make_fixture: MakeFixture, admin: AsyncEngine
) -> None:
    fixture_id = await make_fixture(_soon())

    first = await _save(uow_factory, _draft(fixture_id))
    again = await _save(uow_factory, _draft(fixture_id))

    assert first.created
    assert first.revision == 1
    assert not again.created
    assert again.report_id == first.report_id
    assert await _count(admin, "select count(*) from public.fixture_reports") == 1
    assert await _count(admin, "select count(*) from public.prediction_picks") == 2


async def test_new_hash_supersedes_and_copies_visibility(
    uow_factory: UowFactory, make_fixture: MakeFixture, admin: AsyncEngine
) -> None:
    fixture_id = await make_fixture(_soon())
    await _save(uow_factory, _draft(fixture_id, "a", is_free_preview=True))

    second = await _save(
        uow_factory,
        _draft(fixture_id, "b", visibility=ReportVisibility.SHADOW, is_free_preview=False),
    )

    assert second.created
    assert second.revision == 2
    async with admin.connect() as conn:
        rows = (
            await conn.execute(
                text(
                    "select revision, visibility, is_free_preview, superseded_at is null,"
                    " locks_at = (select kickoff_at from public.fixtures where id = :f)"
                    " from public.fixture_reports order by revision"
                ),
                {"f": fixture_id},
            )
        ).all()
    assert [tuple(r) for r in rows] == [
        (1, "PUBLISHED", True, False, True),
        (2, "PUBLISHED", True, True, True),
    ]


async def test_superseded_at_is_set_once(
    uow_factory: UowFactory, make_fixture: MakeFixture, admin: AsyncEngine
) -> None:
    fixture_id = await make_fixture(_soon())
    await _save(uow_factory, _draft(fixture_id, "a"))
    await _save(uow_factory, _draft(fixture_id, "b"))

    with pytest.raises(DBAPIError) as exc:
        async with admin.begin() as conn:
            await conn.execute(
                text("update public.fixture_reports set superseded_at = now() where revision = 1")
            )
    assert _sqlstate(exc.value) == "SX003"


async def test_concurrent_saves_write_one_revision(
    uow_factory: UowFactory, make_fixture: MakeFixture, admin: AsyncEngine
) -> None:
    fixture_id = await make_fixture(_soon())

    results = await asyncio.gather(
        _save(uow_factory, _draft(fixture_id)), _save(uow_factory, _draft(fixture_id))
    )

    assert sorted(r.created for r in results) == [False, True]
    assert await _count(admin, "select count(*) from public.fixture_reports") == 1


async def test_report_after_kickoff_is_refused(
    uow_factory: UowFactory, make_fixture: MakeFixture, admin: AsyncEngine
) -> None:
    started = await make_fixture(datetime.now(UTC) - timedelta(minutes=1))
    with pytest.raises(ReportLockedError):
        await _save(uow_factory, _draft(started))

    fixture_id = await make_fixture(_soon())
    await _save(uow_factory, _draft(fixture_id, "a"))
    async with admin.begin() as conn:
        await conn.execute(
            text("update public.fixtures set kickoff_at = now() - interval '1 min' where id = :f"),
            {"f": fixture_id},
        )
    with pytest.raises(ReportLockedError):
        await _save(uow_factory, _draft(fixture_id, "b"))
    assert await _count(admin, "select count(*) from public.fixture_reports") == 1


async def test_later_kickoff_never_reopens_but_a_new_slate_date_can_report(
    uow_factory: UowFactory, make_fixture: MakeFixture, admin: AsyncEngine
) -> None:
    fixture_id = await make_fixture(datetime.now(UTC) + timedelta(seconds=2))
    await _save(uow_factory, _draft(fixture_id, "a"))
    await asyncio.sleep(2.5)
    async with admin.begin() as conn:
        await conn.execute(
            text("update public.fixtures set kickoff_at = now() + interval '1 day' where id = :f"),
            {"f": fixture_id},
        )

    with pytest.raises(ReportLockedError):
        await _save(uow_factory, _draft(fixture_id, "b"))
    fresh = await _save(uow_factory, _draft(fixture_id, "b", slate_date=SLATE + timedelta(days=1)))

    assert fresh.created
    assert fresh.revision == 1


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"picks": [_pick(Market.HOME_WIN_1, MarketSection.MAIN)]}, id="no-primary"),
        pytest.param({"picks": []}, id="no-picks"),
        pytest.param(
            {
                "picks": [
                    _pick(Market.HOME_WIN_1, MarketSection.MAIN, primary=True),
                    _pick(Market.BTTS_YES, MarketSection.GOALS, primary=True),
                ]
            },
            id="two-primaries",
        ),
        pytest.param(
            {"picks": [_pick(Market.BTTS_YES, MarketSection.MAIN, primary=True)]},
            id="market-in-wrong-section",
        ),
        pytest.param(
            {
                "picks": [
                    _pick(Market.BTTS_YES, MarketSection.GOALS, primary=True),
                    _pick(Market.BTTS_YES, MarketSection.GOALS),
                ]
            },
            id="duplicate-market",
        ),
        pytest.param(
            {"overall_classification": Classification.HIGH_RISK_AVOID, "avoid_tooltip": "  "},
            id="avoid-without-tooltip",
        ),
        pytest.param(
            {"visibility": ReportVisibility.SHADOW, "is_free_preview": True},
            id="shadow-free-preview",
        ),
    ],
)
async def test_invalid_shapes_are_refused_inside_the_call(
    changes: dict[str, object],
    uow_factory: UowFactory,
    make_fixture: MakeFixture,
    admin: AsyncEngine,
) -> None:
    fixture_id = await make_fixture(_soon())

    with pytest.raises(InvalidReportError):
        await _save(uow_factory, _draft(fixture_id, "a", **changes))
    assert await _count(admin, "select count(*) from public.fixture_reports") == 0


@pytest.mark.parametrize("bullets", [[], ["a", "b", "c", "d"], [" "], ["ok", None]])
async def test_reasoning_bullets_check(
    bullets: list[str | None], make_fixture: MakeFixture, admin: AsyncEngine, worker: AsyncEngine
) -> None:
    fixture_id = await make_fixture(_soon())

    async with worker.connect() as conn, conn.begin():
        report = (
            await conn.execute(
                text(
                    "insert into public.fixture_reports (fixture_id, slate_date, revision,"
                    " visibility, overall_classification, input_hash, prompt_version,"
                    " llm_model, engine_snapshot)"
                    " values (:f, :d, 1, 'PUBLISHED', 'STRONG', :h, 'v1', 'm', '{}')"
                    " returning id"
                ),
                {"f": fixture_id, "d": SLATE, "h": _hash("x")},
            )
        ).scalar_one()
        with pytest.raises(DBAPIError) as exc:
            await conn.execute(
                text(
                    "insert into public.prediction_picks"
                    " (report_id, is_primary, section, market, classification, reasoning_bullets)"
                    " values (:r, true, 'main', 'HOME_WIN_1', 'STRONG', :b)"
                ),
                {"r": report, "b": bullets},
            )
        await conn.rollback()
    assert _sqlstate(exc.value) == "23514"


async def test_ingest_upserts_teams_by_provider_id_and_rejects_same_team_fixture(
    make_fixture: MakeFixture, worker: AsyncEngine
) -> None:
    await make_fixture(_soon())
    upsert = text(
        "insert into public.teams (provider_team_id, name) values (11, :name)"
        " on conflict (provider_team_id) do update set name = excluded.name returning name"
    )
    async with worker.begin() as conn:
        assert (await conn.execute(upsert, {"name": "Renamed FC"})).scalar_one() == "Renamed FC"
        teams = (await conn.execute(text("select count(*) from public.teams"))).scalar_one()
    assert teams == 2

    with pytest.raises(DBAPIError) as exc:
        async with worker.begin() as conn:
            await conn.execute(
                text(
                    "insert into public.fixtures (provider_fixture_id, competition_id,"
                    " provider_season, home_team_id, away_team_id, kickoff_at)"
                    " select 999, competition_id, 2026, home_team_id, home_team_id, kickoff_at"
                    " from public.fixtures limit 1"
                )
            )
    assert _sqlstate(exc.value) == "23514"


@pytest.mark.parametrize("role", ["anon", "authenticated", "service_role"])
async def test_client_roles_cannot_read_the_prediction_core(role: str, admin: AsyncEngine) -> None:
    async with admin.connect() as conn, conn.begin():
        await conn.execute(text(f"set local role {role}"))
        with pytest.raises(DBAPIError) as exc:
            await conn.execute(text("select 1 from public.fixture_reports limit 1"))
        await conn.rollback()
    assert _sqlstate(exc.value) == "42501"


async def test_worker_cannot_write_competitions(worker: AsyncEngine) -> None:
    with pytest.raises(DBAPIError) as exc:
        async with worker.begin() as conn:
            await conn.execute(text("update public.competitions set priority = 1"))
    assert _sqlstate(exc.value) == "42501"
