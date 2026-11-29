"""Pydantic v2 contracts for LLM I/O. Tested: python c03_pydantic.py"""

import json
import os
from typing import Annotated, Literal

from pydantic import (BaseModel, Field, TypeAdapter, ValidationError,
                      field_validator, model_validator)
from pydantic_settings import BaseSettings, SettingsConfigDict


# region: model
class Ticket(BaseModel):
    title: str = Field(min_length=3, max_length=120,
                       description="One-line summary")
    priority: Literal["low", "medium", "high"]
    tags: list[str] = Field(default_factory=list)   # never `= []` habit
    confidence: float = Field(ge=0, le=1)

    @field_validator("tags")
    @classmethod
    def lower_tags(cls, v: list[str]) -> list[str]:
        return sorted({t.strip().lower() for t in v if t.strip()})
# endregion


# region: union
class TextPart(BaseModel):
    kind: Literal["text"] = "text"
    text: str


class ToolCallPart(BaseModel):
    kind: Literal["tool_call"] = "tool_call"
    name: str
    arguments: dict[str, object]


Part = Annotated[TextPart | ToolCallPart,
                 Field(discriminator="kind")]
part_adapter = TypeAdapter(Part)
# endregion


# region: crossfield
class DateRange(BaseModel):
    start: int
    end: int

    @model_validator(mode="after")
    def ordered(self) -> "DateRange":
        if self.end < self.start:
            raise ValueError("end must be >= start")
        return self
# endregion


# region: settings
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APP_", env_file=".env", extra="ignore")
    model_id: str = "small-model"
    api_key: str           # required: fail fast at start-up
    timeout_s: float = 30.0
# endregion


# region: repair
def ask_with_repair(llm, prompt: str, max_tries: int = 3) -> Ticket:
    """Validate the model's JSON; on failure, feed errors back."""
    messages = [{"role": "user", "content": prompt}]
    for _ in range(max_tries):
        raw = llm(messages)
        try:
            return Ticket.model_validate_json(raw)   # parse + validate
        except ValidationError as e:
            problems = "; ".join(
                f"{'.'.join(map(str, err['loc']))}: {err['msg']}"
                for err in e.errors())
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user",
                 "content": f"Invalid JSON ({problems}). Reply again."}]
    raise RuntimeError("model never produced a valid Ticket")
# endregion


def _tests() -> None:
    t = Ticket.model_validate_json(
        '{"title":"DB down","priority":"high","tags":[" DB","db","Ops"],'
        '"confidence":0.9}')
    assert t.tags == ["db", "ops"]
    schema = Ticket.model_json_schema()
    assert schema["properties"]["priority"]["enum"] == ["low", "medium", "high"]
    p = part_adapter.validate_json('{"kind":"tool_call","name":"f","arguments":{}}')
    assert isinstance(p, ToolCallPart)
    try:
        part_adapter.validate_python({"kind": "image"})
    except ValidationError:
        pass
    else:
        raise AssertionError
    try:
        DateRange(start=5, end=1)
    except ValidationError as e:
        assert "end must be" in str(e)
    os.environ["APP_API_KEY"] = "sk-x"
    assert Settings().api_key == "sk-x"
    replies = iter(['{"title":"x","priority":"urgent","confidence":2}',
                    json.dumps({"title": "Disk full", "priority": "high",
                                "confidence": 0.8})])
    seen: list[list[dict]] = []

    def fake_llm(msgs):
        seen.append(list(msgs))
        return next(replies)

    out = ask_with_repair(fake_llm, "make a ticket")
    assert out.title == "Disk full"
    assert "priority" in seen[1][-1]["content"]


if __name__ == "__main__":
    _tests()
    print("c03 ok")
