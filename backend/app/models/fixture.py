from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, SmallInteger, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, text_enum
from app.models.competition import Competition
from app.models.team import Team
from app.schemas.enums import FixtureStatus


class Fixture(Base):
    __tablename__ = "fixtures"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    provider_fixture_id: Mapped[int] = mapped_column(unique=True)
    competition_id: Mapped[UUID] = mapped_column(ForeignKey("competitions.id"))
    provider_season: Mapped[int]
    provider_round: Mapped[str | None]
    home_team_id: Mapped[UUID] = mapped_column(ForeignKey("teams.id"))
    away_team_id: Mapped[UUID] = mapped_column(ForeignKey("teams.id"))
    kickoff_at: Mapped[datetime]
    status: Mapped[FixtureStatus] = mapped_column(
        text_enum(FixtureStatus), server_default=text("'SCHEDULED'")
    )
    ht_home_score: Mapped[int | None] = mapped_column(SmallInteger)
    ht_away_score: Mapped[int | None] = mapped_column(SmallInteger)
    ft_home_score: Mapped[int | None] = mapped_column(SmallInteger)
    ft_away_score: Mapped[int | None] = mapped_column(SmallInteger)
    live_updated_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
    updated_at: Mapped[datetime] = mapped_column(server_default=text("now()"))

    competition: Mapped[Competition] = relationship(lazy="raise")
    home_team: Mapped[Team] = relationship(foreign_keys=[home_team_id], lazy="raise")
    away_team: Mapped[Team] = relationship(foreign_keys=[away_team_id], lazy="raise")
