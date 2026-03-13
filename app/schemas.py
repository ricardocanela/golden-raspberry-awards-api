"""Pydantic schemas for API request/response."""
from pydantic import BaseModel


class ProducerIntervalItem(BaseModel):
    producer: str
    interval: int
    previousWin: int
    followingWin: int


class ProducerIntervalsResponse(BaseModel):
    min: list[ProducerIntervalItem]
    max: list[ProducerIntervalItem]
