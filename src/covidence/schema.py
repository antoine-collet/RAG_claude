from typing import Optional
from pydantic import BaseModel, Field


class PICOField(BaseModel):
    spans: list[str] = Field(
        default_factory=list,
        description="Verbatim substrings from the abstract supporting this element.",
    )
    normalized: Optional[str] = Field(
        default=None,
        description="Free-text summary of the element. Null if not reported.",
    )


class PICOExtraction(BaseModel):
    population: PICOField
    intervention: PICOField
    comparator: PICOField
    outcome: PICOField


PICO_JSON_SCHEMA: dict = PICOExtraction.model_json_schema()
