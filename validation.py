"""Схемы входных и выходных данных FastAPI."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Order(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(min_length=1, max_length=60)
    pickup_lat: float = Field(ge=-90, le=90, allow_inf_nan=False)
    pickup_lon: float = Field(ge=-180, le=180, allow_inf_nan=False)
    dropoff_lat: float = Field(ge=-90, le=90, allow_inf_nan=False)
    dropoff_lon: float = Field(ge=-180, le=180, allow_inf_nan=False)
    distance_km: float = Field(gt=0, le=200, allow_inf_nan=False)
    traffic_level: int = Field(ge=0, le=10)
    weather: Literal["clear", "rain", "snow"] = "clear"
    courier_experience_years: int = Field(ge=0, le=30)


class BatchRequest(BaseModel):
    orders: list[Order] = Field(min_length=1)


class Prediction(BaseModel):
    order_id: str
    predicted_minutes: float


class BatchPrediction(BaseModel):
    predictions: list[Prediction]
    count: int
