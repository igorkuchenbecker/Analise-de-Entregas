from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class FilterRequest(BaseModel):
    date_start: str | None = None
    date_end: str | None = None
    selections: dict[str, list[str]] = Field(default_factory=dict)
    search: str = ""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=25, ge=10, le=100)


class Metric(BaseModel):
    id: str
    label: str
    value: float | int | None
    formatted: str
    helper: str | None = None
    tone: Literal["neutral", "positive", "warning", "negative"] = "neutral"


class ChartSeries(BaseModel):
    key: str
    label: str
    color: str
    format: Literal["number", "percent", "currency", "decimal"] = "number"


class Chart(BaseModel):
    id: str
    title: str
    description: str
    type: Literal["line", "bar", "horizontal_bar", "donut", "scatter", "area"]
    category_key: str
    series: list[ChartSeries]
    data: list[dict[str, Any]]


class Insight(BaseModel):
    title: str
    description: str
    tone: Literal["neutral", "positive", "warning", "negative"] = "neutral"


class ColumnProfile(BaseModel):
    key: str
    label: str
    kind: Literal["date", "number", "category", "text", "boolean"]
    missing_percent: float
    unique_count: int


class MappingDetail(BaseModel):
    field: str
    source_column: str
    method: str
    confidence: float


class FilterOption(BaseModel):
    field: str
    label: str
    values: list[str]


class DatasetInfo(BaseModel):
    id: str
    name: str
    sheet: str
    sheets: list[str]
    mode: Literal["logistics", "generic"]
    total_rows: int
    total_columns: int
    date_column: str | None
    date_min: str | None
    date_max: str | None
    columns: list[ColumnProfile]
    mappings: list[MappingDetail]
    warnings: list[str]


class DataTable(BaseModel):
    columns: list[ColumnProfile]
    rows: list[dict[str, Any]]
    total: int
    page: int
    page_size: int


class DashboardResponse(BaseModel):
    dataset: DatasetInfo
    visible_rows: int
    filters: list[FilterOption]
    metrics: list[Metric]
    charts: list[Chart]
    insights: list[Insight]
    table: DataTable

