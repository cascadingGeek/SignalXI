from datetime import datetime
from enum import StrEnum
from typing import Any, ClassVar

from sqlalchemy import DateTime, Enum
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Models mirror `supabase/migrations`; every relationship uses `lazy="raise"`."""

    type_annotation_map: ClassVar[dict[Any, Any]] = {datetime: DateTime(timezone=True)}


def text_enum[E: StrEnum](enum_cls: type[E]) -> Enum:
    """Map a `text` column with a `CHECK (… IN (…))` list to its `StrEnum` by value."""
    return Enum(
        enum_cls,
        native_enum=False,
        create_constraint=False,
        validate_strings=True,
        values_callable=lambda members: [m.value for m in members],
    )
