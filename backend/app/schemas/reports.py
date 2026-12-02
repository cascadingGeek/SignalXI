from datetime import date
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, JsonValue, StringConstraints

from app.schemas.enums import Classification, Market, MarketSection, ReportVisibility

Bullet = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class PickDraft(BaseModel):
    """One validated pick of a report revision, as the pipeline hands it to `save_revision`."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    section: MarketSection
    market: Market
    classification: Classification
    reasoning_bullets: Annotated[list[Bullet], Field(min_length=1, max_length=3)]
    model_probability: Annotated[float, Field(ge=0, le=1)] | None
    is_primary: bool = False


class ReportDraft(BaseModel):
    """Everything `ReportRepository.save_revision` needs to write one report revision."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    fixture_id: UUID
    slate_date: date
    input_hash: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    prompt_version: str
    llm_model: str
    engine_snapshot: dict[str, JsonValue]
    model_inputs: dict[str, JsonValue] | None
    overall_classification: Classification
    avoid_tooltip: str | None
    visibility: ReportVisibility
    is_free_preview: bool
    picks: list[PickDraft]


class SavedRevision(BaseModel):
    """The current revision after `save_revision`; `created` is false when nothing was written."""

    model_config = ConfigDict(frozen=True)

    report_id: UUID
    revision: int
    created: bool
