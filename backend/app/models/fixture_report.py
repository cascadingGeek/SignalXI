from datetime import date, datetime
from typing import TYPE_CHECKING
from uuid import UUID

from pydantic import JsonValue
from sqlalchemy import FetchedValue, ForeignKey, SmallInteger, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, text_enum
from app.models.fixture import Fixture
from app.schemas.enums import Classification, ReportVisibility

if TYPE_CHECKING:
    from app.models.prediction_pick import PredictionPick


class FixtureReport(Base):
    __tablename__ = "fixture_reports"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("fixtures.id"))
    slate_date: Mapped[date]
    revision: Mapped[int] = mapped_column(SmallInteger)
    visibility: Mapped[ReportVisibility] = mapped_column(text_enum(ReportVisibility))
    is_free_preview: Mapped[bool] = mapped_column(server_default=text("false"))
    overall_classification: Mapped[Classification] = mapped_column(text_enum(Classification))
    avoid_tooltip: Mapped[str | None]
    input_hash: Mapped[str]
    prompt_version: Mapped[str]
    llm_model: Mapped[str]
    engine_snapshot: Mapped[dict[str, JsonValue]] = mapped_column(JSONB)
    model_inputs: Mapped[dict[str, JsonValue] | None] = mapped_column(JSONB)
    locks_at: Mapped[datetime] = mapped_column(server_default=FetchedValue())
    published_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
    superseded_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))

    fixture: Mapped[Fixture] = relationship(lazy="raise")
    picks: Mapped[list["PredictionPick"]] = relationship(back_populates="report", lazy="raise")
