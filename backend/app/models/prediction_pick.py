from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import ARRAY, ForeignKey, Numeric, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, text_enum
from app.models.fixture_report import FixtureReport
from app.schemas.enums import Classification, Market, MarketSection, SettlementStatus


class PredictionPick(Base):
    __tablename__ = "prediction_picks"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    report_id: Mapped[UUID] = mapped_column(ForeignKey("fixture_reports.id"))
    is_primary: Mapped[bool]
    section: Mapped[MarketSection] = mapped_column(text_enum(MarketSection))
    market: Mapped[Market] = mapped_column(text_enum(Market))
    classification: Mapped[Classification] = mapped_column(text_enum(Classification))
    reasoning_bullets: Mapped[list[str]] = mapped_column(ARRAY(Text))
    model_probability: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    settlement_status: Mapped[SettlementStatus] = mapped_column(
        text_enum(SettlementStatus), server_default=text("'PENDING'")
    )
    settled_at: Mapped[datetime | None]
    first_settled_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))

    report: Mapped[FixtureReport] = relationship(back_populates="picks", lazy="raise")
