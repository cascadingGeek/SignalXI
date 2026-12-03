import os
from collections.abc import AsyncIterator, Awaitable, Callable
from datetime import datetime
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.database import make_sessionmaker
from app.repositories.unit_of_work import UowFactory, make_uow_factory

# Local Supabase defaults; the worker password comes from supabase/seed.sql.
ADMIN_URL = os.environ.get(
    "INTEGRATION_ADMIN_URL", "postgresql+asyncpg://postgres:postgres@127.0.0.1:54322/postgres"
)
WORKER_URL = os.environ.get(
    "INTEGRATION_WORKER_URL",
    "postgresql+asyncpg://signalxi_worker:signalxi_worker_local@127.0.0.1:54322/postgres",
)
HERE = Path(__file__).parent

type MakeFixture = Callable[[datetime], Awaitable[UUID]]


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if HERE in Path(item.path).parents:
            item.add_marker(pytest.mark.integration)
            item.add_marker(pytest.mark.enable_socket)


@pytest.fixture
async def admin() -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(ADMIN_URL)
    async with engine.begin() as conn:
        await conn.execute(
            text(
                "truncate public.prediction_picks, public.fixture_reports, public.fixtures,"
                " public.teams, public.competitions cascade"
            )
        )
    yield engine
    await engine.dispose()


@pytest.fixture
async def worker() -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(WORKER_URL)
    yield engine
    await engine.dispose()


@pytest.fixture
def uow_factory(worker: AsyncEngine) -> UowFactory:
    return make_uow_factory(make_sessionmaker(worker))


@pytest.fixture
def make_fixture(admin: AsyncEngine) -> MakeFixture:
    counter = iter(range(1, 10_000))

    async def make(kickoff_at: datetime) -> UUID:
        n = next(counter)
        async with admin.begin() as conn:
            competition = (
                await conn.execute(
                    text(
                        "insert into public.competitions"
                        " (provider_league_id, name, country, type, phase, priority)"
                        " values (:n, 'League', 'England', 'LEAGUE', 1, 50)"
                        " on conflict (provider_league_id) do update set name = excluded.name"
                        " returning id"
                    ),
                    {"n": 39},
                )
            ).scalar_one()
            teams = []
            for side in (1, 2):
                result = await conn.execute(
                    text(
                        "insert into public.teams (provider_team_id, name)"
                        " values (:id, :name) returning id"
                    ),
                    {"id": n * 10 + side, "name": f"Team {n}{side}"},
                )
                teams.append(result.scalar_one())
            result = await conn.execute(
                text(
                    "insert into public.fixtures (provider_fixture_id, competition_id,"
                    " provider_season, home_team_id, away_team_id, kickoff_at)"
                    " values (:n, :c, 2026, :h, :a, :k) returning id"
                ),
                {"n": n, "c": competition, "h": teams[0], "a": teams[1], "k": kickoff_at},
            )
            fixture_id: UUID = result.scalar_one()
            return fixture_id

    return make
