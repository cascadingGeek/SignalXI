from datetime import datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    provider_team_id: Mapped[int] = mapped_column(unique=True)
    name: Mapped[str]
    short_name: Mapped[str | None]
    country: Mapped[str | None]
    is_national: Mapped[bool] = mapped_column(server_default=text("false"))
    logo_url: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
    updated_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
