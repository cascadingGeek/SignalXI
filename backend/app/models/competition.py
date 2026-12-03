from datetime import datetime
from uuid import UUID

from sqlalchemy import SmallInteger, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, text_enum
from app.schemas.enums import CompetitionState, CompetitionType


class Competition(Base):
    __tablename__ = "competitions"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    provider_league_id: Mapped[int] = mapped_column(unique=True)
    name: Mapped[str]
    country: Mapped[str]
    type: Mapped[CompetitionType] = mapped_column(text_enum(CompetitionType))
    phase: Mapped[int] = mapped_column(SmallInteger)
    priority: Mapped[int] = mapped_column(SmallInteger)
    state: Mapped[CompetitionState] = mapped_column(
        text_enum(CompetitionState), server_default=text("'OFF'")
    )
    cup_start_rank: Mapped[int | None] = mapped_column(SmallInteger)
    shadow_days: Mapped[int] = mapped_column(SmallInteger, server_default=text("28"))
    min_shadow_picks: Mapped[int] = mapped_column(SmallInteger, server_default=text("30"))
    shadow_started_at: Mapped[datetime | None]
    live_since: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
    updated_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
