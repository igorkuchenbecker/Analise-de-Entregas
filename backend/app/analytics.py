from __future__ import annotations

import io
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from etl.inferencia import UF_POR_REGIAO, inferir_colunas, normalizar_nome, parsear_data

from .models import (
    Chart,
    ChartSeries,
    ColumnProfile,
    DashboardResponse,
    DataTable,
    DatasetInfo,
    FilterOption,
    FilterRequest,
    Insight,
    MappingDetail,
    Metric,
)

MAX_ROWS = 100_000
MAX_COLUMNS = 160
STATUS_DELIVERED = {"Entregue no prazo", "Entregue com atraso"}
STATUS_MAP = {
    "entregue no prazo": "Entregue no prazo",
    "entregue": "Entregue no prazo",
    "no prazo": "Entregue no prazo",
    "entregue dentro do prazo": "Entregue no prazo",
    "entregue com atraso": "Entregue com atraso",
    "com atraso": "Entregue com atraso",
    "atrasado": "Entregue com atraso",
    "atrasada": "Entregue com atraso",
    "em transito": "Em trânsito",
    "transito": "Em trânsito",
    "enviado": "Em trânsito",
    "pendente": "Em trânsito",
    "cancelado": "Cancelado",
    "cancelada": "Cancelado",
    "devolvido": "Devolvido",
    "devolvida": "Devolvido",
    "devolucao": "Devolvido",
}
PRIORITY_FILTERS = ["regiao", "tipo_veiculo", "status", "uf_destino", "destino", "motorista"]
DATE_TOKENS = ("data", "date", "dia", "mes", "month", "ano", "year", "saida", "entrega")
COLORS = ["#2058D2", "#0F9D8A", "#E05A47", "#D58B18", "#6C5CE7", "#60758A"]


@dataclass
class PreparedDataset:
    frame: pd.DataFrame
    info: DatasetInfo


def _label(key: str) -> str:
    special = {
        "id_entrega": "ID da entrega",
        "tipo_veiculo": "Tipo de veículo",
        "uf_destino": "UF de destino",
        "data_saida": "Data de saída",
        "data_prevista": "Data prevista",
        "data_entrega": "Data da entrega",
        "dias_atraso": "Dias de atraso",
        "custo_total": "Custo total",
        "custo_frete": "Custo do frete",
        "distancia_km": "Distância (km)",
        "peso_kg": "Peso (kg)",
    }
    return special.get(key, key.replace("_", " ").strip().capitalize())


def _ascii_key(value: Any) -> str:
    key = normalizar_nome(value)
    return key or "coluna"


def _unique_keys(columns: list[Any]) -> list[str]:
    used: dict[str, int] = {}
    output: list[str] = []
    for column in columns:
        base = _ascii_key(column)
        used[base] = used.get(base, 0) + 1
        output.append(base if used[base] == 1 else f"{base}_{used[base]}")
    return output


def read_excel(content: bytes, filename: str, requested_sheet: str | None = None) -> tuple[pd.DataFrame, str, list[str]]:
    suffix = Path(filename).suffix.lower()
    if suffix not in {".xlsx", ".xls"}:
        raise ValueError("Envie uma planilha no formato .xlsx ou .xls.")
    workbook = pd.ExcelFile(io.BytesIO(content))
    if not workbook.sheet_names:
        raise ValueError("A planilha não contém abas legíveis.")
    if requested_sheet and requested_sheet not in workbook.sheet_names:
        raise ValueError(f"A aba '{requested_sheet}' não existe na planilha.")
    candidates = [requested_sheet] if requested_sheet else workbook.sheet_names
    selected = candidates[0]
    frame = pd.DataFrame()
    for sheet in candidates:
        candidate = pd.read_excel(workbook, sheet_name=sheet)
        if not candidate.dropna(how="all").empty:
            frame = candidate
            selected = sheet
            break
    frame = frame.dropna(how="all").dropna(axis=1, how="all")
    if frame.empty:
        raise ValueError("A aba selecionada não contém dados.")
    if len(frame) > MAX_ROWS:
        raise ValueError(f"A planilha excede o limite de {MAX_ROWS:,} linhas.")
    if len(frame.columns) > MAX_COLUMNS:
        raise ValueError(f"A planilha excede o limite de {MAX_COLUMNS} colunas.")
    return frame, selected, workbook.sheet_names


def _normalize_text(value: Any) -> str:
    return normalizar_nome(value).replace("_", " ")


def _parse_number(value: Any) -> float | None:
    if pd.isna(value):
        return None
    if isinstance(value, (int, float, np.number)) and not isinstance(value, bool):
        number = float(value)
        return number if math.isfinite(number) else None
    text = str(value).strip()
    if not text:
        return None
    negative = text.startswith("(") and text.endswith(")")
    text = re.sub(r"[^0-9,.-]", "", text)
    if text.count(",") and text.count("."):
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif text.count(",") == 1:
        text = text.replace(",", ".")
    elif text.count(".") > 1:
        text = text.replace(".", "")
    try:
        result = float(text)
        return -result if negative else result
    except ValueError:
        return None


def _convert_column(series: pd.Series, key: str) -> tuple[pd.Series, str]:
    if pd.api.types.is_bool_dtype(series):
        return series.astype("boolean"), "boolean"
    if pd.api.types.is_datetime64_any_dtype(series):
        return pd.to_datetime(series, errors="coerce"), "date"
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce"), "number"

    non_null = series.dropna()
    if non_null.empty:
        return series.astype("string"), "text"

    should_try_date = key.startswith("data_") or any(token in key for token in DATE_TOKENS)
    if should_try_date:
        parsed = parsear_data(series)
        if float(parsed.notna().mean()) >= 0.6:
            return parsed, "date"

    parsed_numbers = series.map(_parse_number)
    if float(parsed_numbers.notna().sum() / len(non_null)) >= 0.85:
        return pd.to_numeric(parsed_numbers, errors="coerce"), "number"

    unique = int(non_null.astype(str).nunique())
    kind = "category" if unique <= min(80, max(12, len(non_null) // 3)) else "text"
    return series.astype("string").str.strip(), kind


def _normalize_status(series: pd.Series) -> tuple[pd.Series, list[str]]:
    unknown: set[str] = set()

    def convert(value: Any) -> Any:
        if pd.isna(value) or str(value).strip() == "":
            return pd.NA
        original = str(value).strip()
        normalized = STATUS_MAP.get(_normalize_text(original))
        if normalized:
            return normalized
        unknown.add(original)
        return original

    return series.map(convert).astype("string"), sorted(unknown)


def prepare_dataset(frame: pd.DataFrame, filename: str, sheet: str, sheets: list[str]) -> PreparedDataset:
    original_columns = [str(column) for column in frame.columns]
    frame = frame.copy()
    frame.columns = _unique_keys(original_columns)
    source_by_key = dict(zip(frame.columns, original_columns))

    inference_sample = frame if len(frame) <= 1_000 else frame.sample(1_000, random_state=42)
    inferred_map, details = inferir_colunas(inference_sample)
    inferred_targets = set(inferred_map.values())
    logistics_mode = "data_saida" in inferred_targets and bool(
        inferred_targets.intersection({"status", "destino", "regiao", "tipo_veiculo", "uf_destino"})
    )
    # Money and date shapes alone are not sufficient to call an arbitrary
    # business spreadsheet a delivery dataset.
    if not logistics_mode:
        inferred_map = {}
        details = {}
    rename_map: dict[str, str] = {}
    used = set(frame.columns) - set(inferred_map)
    mappings: list[MappingDetail] = []
    for source_key, target in inferred_map.items():
        if target in used:
            continue
        rename_map[source_key] = target
        used.add(target)
        detail = details.get(target, {})
        mappings.append(MappingDetail(
            field=target,
            source_column=source_by_key.get(source_key, source_key),
            method=str(detail.get("origem", "inferência")),
            confidence=float(detail.get("confianca", 0)),
        ))
    frame = frame.rename(columns=rename_map)
    source_by_key = {rename_map.get(key, key): value for key, value in source_by_key.items()}

    kinds: dict[str, str] = {}
    for key in frame.columns:
        frame[key], kinds[key] = _convert_column(frame[key], key)

    warnings: list[str] = []
    if "status" in frame:
        frame["status"], unknown_status = _normalize_status(frame["status"])
        kinds["status"] = "category"
        if unknown_status:
            warnings.append(
                "Status não padronizados foram preservados: " + ", ".join(unknown_status[:5])
            )
    if "uf_destino" in frame and "regiao" not in frame:
        frame["uf_destino"] = frame["uf_destino"].astype("string").str.upper().str.strip()
        frame["regiao"] = frame["uf_destino"].map(UF_POR_REGIAO).astype("string")
        kinds["regiao"] = "category"
        warnings.append("A região foi derivada automaticamente a partir da UF de destino.")
    if "custo_total" not in frame and ("custo_frete" in frame or "custo_combustivel" in frame):
        freight = frame["custo_frete"].fillna(0) if "custo_frete" in frame else 0
        fuel = frame["custo_combustivel"].fillna(0) if "custo_combustivel" in frame else 0
        frame["custo_total"] = freight + fuel
        kinds["custo_total"] = "number"
    if "dias_atraso" not in frame and {"data_entrega", "data_prevista"}.issubset(frame.columns):
        frame["dias_atraso"] = (frame["data_entrega"] - frame["data_prevista"]).dt.days
        kinds["dias_atraso"] = "number"
    if "status" in frame:
        frame["entregue_no_prazo"] = frame["status"].map(
            {"Entregue no prazo": True, "Entregue com atraso": False}
        ).astype("boolean")
        kinds["entregue_no_prazo"] = "boolean"
    if "data_saida" in frame:
        frame["mes_saida"] = frame["data_saida"].dt.to_period("M").astype("string")
        kinds["mes_saida"] = "category"

    mode = "logistics" if logistics_mode else "generic"
    date_columns = [key for key, kind in kinds.items() if kind == "date"]
    date_column = "data_saida" if "data_saida" in frame else (date_columns[0] if date_columns else None)
    if mode == "generic":
        warnings.append("Estrutura logística não identificada; o painel foi montado no modo analítico genérico.")

    profiles = []
    for key in frame.columns:
        kind = kinds.get(key, "text")
        profiles.append(ColumnProfile(
            key=key,
            label=_label(key),
            kind=kind,  # type: ignore[arg-type]
            missing_percent=round(float(frame[key].isna().mean() * 100), 1),
            unique_count=int(frame[key].nunique(dropna=True)),
        ))

    date_min = date_max = None
    if date_column and frame[date_column].notna().any():
        date_min = frame[date_column].min().date().isoformat()
        date_max = frame[date_column].max().date().isoformat()

    info = DatasetInfo(
        id="pending",
        name=filename,
        sheet=sheet,
        sheets=sheets,
        mode=mode,
        total_rows=len(frame),
        total_columns=len(frame.columns),
        date_column=date_column,
        date_min=date_min,
        date_max=date_max,
        columns=profiles,
        mappings=mappings,
        warnings=warnings,
    )
    return PreparedDataset(frame=frame, info=info)


def _apply_filters(frame: pd.DataFrame, info: DatasetInfo, request: FilterRequest) -> pd.DataFrame:
    filtered = frame.copy()
    if info.date_column and info.date_column in filtered:
        if request.date_start:
            filtered = filtered[filtered[info.date_column] >= pd.Timestamp(request.date_start)]
        if request.date_end:
            filtered = filtered[filtered[info.date_column] < pd.Timestamp(request.date_end) + pd.Timedelta(days=1)]
    for field, values in request.selections.items():
        if field in filtered and values:
            filtered = filtered[filtered[field].astype("string").isin(values)]
    if request.search.strip():
        query = request.search.strip().lower()
        searchable = [column for column in filtered.columns if not pd.api.types.is_datetime64_any_dtype(filtered[column])]
        if searchable:
            mask = filtered[searchable].astype("string").apply(
                lambda column: column.str.lower().str.contains(query, regex=False, na=False)
            ).any(axis=1)
            filtered = filtered[mask]
    return filtered


def _safe_value(value: Any) -> Any:
    if value is None or value is pd.NA:
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if isinstance(value, np.datetime64):
        return pd.Timestamp(value).isoformat()
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return None if not math.isfinite(float(value)) else float(value)
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if pd.isna(value):
        return None
    return str(value) if not isinstance(value, (str, int)) else value


def _records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    return [{key: _safe_value(value) for key, value in row.items()} for row in frame.to_dict("records")]


def _format_number(value: float | int) -> str:
    return f"{value:,.0f}".replace(",", ".")


def _format_currency(value: float) -> str:
    return (f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))


def _metric_set(frame: pd.DataFrame, info: DatasetInfo) -> list[Metric]:
    metrics = [Metric(id="records", label="Registros", value=len(frame), formatted=_format_number(len(frame)), helper="no recorte atual")]
    if info.mode == "logistics":
        if "status" in frame:
            delivered = frame[frame["status"].isin(STATUS_DELIVERED)]
            if not delivered.empty:
                on_time = float((delivered["status"] == "Entregue no prazo").mean() * 100)
                metrics.append(Metric(id="on-time", label="No prazo", value=round(on_time, 1), formatted=f"{on_time:.1f}%", helper=f"{len(delivered):,} entregas concluídas".replace(",", "."), tone="positive" if on_time >= 90 else "warning"))
        if "custo_total" in frame and frame["custo_total"].notna().any():
            total = float(frame["custo_total"].sum())
            metrics.append(Metric(id="cost", label="Custo total", value=round(total, 2), formatted=_format_currency(total), helper="soma do período"))
        if "dias_atraso" in frame:
            late = frame.loc[frame["dias_atraso"] > 0, "dias_atraso"].dropna()
            if not late.empty:
                average = float(late.mean())
                metrics.append(Metric(id="delay", label="Atraso médio", value=round(average, 1), formatted=f"{average:.1f} dias", helper=f"{len(late)} ocorrências", tone="negative" if average > 5 else "warning"))
    else:
        completeness = 100 - float(frame.isna().sum().sum() / max(1, frame.size) * 100)
        metrics.append(Metric(id="completeness", label="Completude", value=round(completeness, 1), formatted=f"{completeness:.1f}%", helper="células preenchidas", tone="positive" if completeness >= 95 else "warning"))
        numeric = [profile.key for profile in info.columns if profile.kind == "number" and profile.key in frame]
        if numeric:
            field = numeric[0]
            total = float(frame[field].sum())
            metrics.append(Metric(id="numeric-total", label=f"Total · {_label(field)}", value=round(total, 2), formatted=_format_number(total), helper="soma do recorte"))
        categories = [profile.key for profile in info.columns if profile.kind == "category" and profile.key in frame]
        if categories:
            metrics.append(Metric(id="categories", label="Categorias", value=int(frame[categories[0]].nunique()), formatted=_format_number(frame[categories[0]].nunique()), helper=_label(categories[0])))
    return metrics[:4]


def _series(key: str, label: str, color: str, fmt: str = "number") -> ChartSeries:
    return ChartSeries(key=key, label=label, color=color, format=fmt)  # type: ignore[arg-type]


def _logistics_charts(frame: pd.DataFrame) -> list[Chart]:
    charts: list[Chart] = []
    if {"status", "regiao"}.issubset(frame.columns):
        delivered = frame[frame["status"].isin(STATUS_DELIVERED)]
        if not delivered.empty:
            grouped = delivered.assign(on_time=delivered["status"].eq("Entregue no prazo")).groupby("regiao", dropna=False).agg(total=("status", "size"), on_time=("on_time", "sum")).reset_index()
            grouped["taxa"] = grouped["on_time"] / grouped["total"] * 100
            grouped = grouped.sort_values("taxa", ascending=True)
            charts.append(Chart(id="on-time-region", title="Pontualidade por região", description="Entregas no prazo entre as entregas concluídas.", type="horizontal_bar", category_key="regiao", series=[_series("taxa", "No prazo", COLORS[0], "percent")], data=_records(grouped[["regiao", "taxa", "total"]].round(1))))
    if "status" in frame:
        status = frame["status"].fillna("Não informado").value_counts().rename_axis("status").reset_index(name="entregas")
        charts.append(Chart(id="status", title="Situação das entregas", description="Composição do recorte pelos status encontrados na planilha.", type="donut", category_key="status", series=[_series("entregas", "Entregas", COLORS[1])], data=_records(status)))
    if "data_saida" in frame and frame["data_saida"].notna().any():
        monthly = frame.dropna(subset=["data_saida"]).set_index("data_saida").resample("MS").size().rename("entregas").reset_index()
        monthly["periodo"] = monthly["data_saida"].dt.strftime("%Y-%m")
        charts.append(Chart(id="monthly", title="Ritmo de expedição", description="Volume de entregas iniciado a cada mês.", type="area", category_key="periodo", series=[_series("entregas", "Entregas", COLORS[0])], data=_records(monthly[["periodo", "entregas"]])))
    if {"custo_total", "distancia_km", "tipo_veiculo"}.issubset(frame.columns):
        valid = frame[(frame["distancia_km"] > 0) & frame["custo_total"].notna()].copy()
        if not valid.empty:
            valid["custo_km"] = valid["custo_total"] / valid["distancia_km"]
            vehicle = valid.groupby("tipo_veiculo", dropna=False)["custo_km"].mean().sort_values(ascending=False).reset_index().round(2)
            charts.append(Chart(id="cost-km", title="Custo por quilômetro", description="Média de custo total por km para cada tipo de veículo.", type="bar", category_key="tipo_veiculo", series=[_series("custo_km", "R$/km", COLORS[3], "currency")], data=_records(vehicle)))
    if {"dias_atraso", "regiao"}.issubset(frame.columns):
        late = frame[frame["dias_atraso"] > 0]
        if not late.empty:
            delay = late.groupby("regiao", dropna=False)["dias_atraso"].mean().sort_values(ascending=False).reset_index().round(1)
            charts.append(Chart(id="delay-region", title="Pressão de atraso", description="Média de dias de atraso somente entre ocorrências atrasadas.", type="bar", category_key="regiao", series=[_series("dias_atraso", "Dias", COLORS[2], "decimal")], data=_records(delay)))
    return charts[:5]


def _generic_charts(frame: pd.DataFrame, info: DatasetInfo) -> list[Chart]:
    charts: list[Chart] = []
    numeric = [profile.key for profile in info.columns if profile.kind == "number" and profile.key in frame]
    categorical = [profile.key for profile in info.columns if profile.kind == "category" and profile.key in frame and 1 < frame[profile.key].nunique() <= 80]
    if info.date_column and info.date_column in frame and frame[info.date_column].notna().any():
        dated = frame.dropna(subset=[info.date_column]).set_index(info.date_column)
        frequency = "MS" if (dated.index.max() - dated.index.min()).days > 90 else "D"
        trend = dated.resample(frequency).size().rename("registros").reset_index()
        trend["periodo"] = trend[info.date_column].dt.strftime("%Y-%m" if frequency == "MS" else "%d/%m/%Y")
        charts.append(Chart(id="trend", title="Evolução dos registros", description=f"Contagem por {'mês' if frequency == 'MS' else 'dia'} usando {_label(info.date_column)}.", type="area", category_key="periodo", series=[_series("registros", "Registros", COLORS[0])], data=_records(trend[["periodo", "registros"]])))
    if categorical:
        field = categorical[0]
        values = frame[field].fillna("Não informado").value_counts().head(12).rename_axis(field).reset_index(name="registros")
        charts.append(Chart(id="categories", title=f"Distribuição por {_label(field)}", description="Principais categorias por quantidade de registros.", type="horizontal_bar", category_key=field, series=[_series("registros", "Registros", COLORS[1])], data=_records(values.sort_values("registros"))))
    if numeric:
        field = numeric[0]
        clean = frame[field].dropna().astype(float)
        if not clean.empty:
            counts, edges = np.histogram(clean, bins=min(12, max(5, int(math.sqrt(len(clean))))))
            histogram = pd.DataFrame({"faixa": [f"{edges[i]:,.1f}–{edges[i + 1]:,.1f}" for i in range(len(counts))], "registros": counts})
            charts.append(Chart(id="distribution", title=f"Distribuição de {_label(field)}", description="Frequência dos valores em faixas calculadas automaticamente.", type="bar", category_key="faixa", series=[_series("registros", "Registros", COLORS[3])], data=_records(histogram)))
    if len(numeric) >= 2:
        first, second = numeric[:2]
        scatter = frame[[first, second]].dropna().head(500)
        if not scatter.empty:
            charts.append(Chart(id="relationship", title=f"{_label(first)} × {_label(second)}", description="Relação entre as duas primeiras medidas numéricas detectadas.", type="scatter", category_key=first, series=[_series(second, _label(second), COLORS[4], "decimal")], data=_records(scatter)))
    return charts[:4]


def _insights(frame: pd.DataFrame, info: DatasetInfo) -> list[Insight]:
    insights: list[Insight] = []
    missing = float(frame.isna().sum().sum() / max(1, frame.size) * 100)
    duplicates = int(frame.duplicated().sum())
    insights.append(Insight(title="Qualidade da base", description=f"{100 - missing:.1f}% das células estão preenchidas; {duplicates} linha(s) duplicada(s) no recorte.", tone="positive" if missing < 5 and duplicates == 0 else "warning"))
    if info.mode == "logistics":
        if {"status", "regiao"}.issubset(frame.columns):
            delivered = frame[frame["status"].isin(STATUS_DELIVERED)].copy()
            if not delivered.empty:
                rates = delivered.assign(ok=delivered["status"].eq("Entregue no prazo")).groupby("regiao")["ok"].mean().dropna()
                if not rates.empty:
                    worst = rates.idxmin()
                    insights.append(Insight(title="Região para investigar", description=f"{worst} tem a menor taxa de pontualidade do recorte ({rates.min() * 100:.1f}%).", tone="negative" if rates.min() < 0.8 else "warning"))
        if {"status", "data_prevista"}.issubset(frame.columns):
            overdue = frame[(frame["status"] == "Em trânsito") & (frame["data_prevista"] < pd.Timestamp.now().normalize())]
            insights.append(Insight(title="Fila operacional", description=f"{len(overdue)} entrega(s) em trânsito já ultrapassaram a data prevista.", tone="negative" if len(overdue) else "positive"))
        if {"custo_total", "tipo_veiculo"}.issubset(frame.columns):
            costs = frame.groupby("tipo_veiculo")["custo_total"].mean().dropna()
            if not costs.empty:
                insights.append(Insight(title="Pressão de custo", description=f"{costs.idxmax()} apresenta o maior custo médio por entrega ({_format_currency(float(costs.max()))}).", tone="neutral"))
    else:
        high_missing = [profile.label for profile in info.columns if profile.missing_percent >= 20]
        if high_missing:
            insights.append(Insight(title="Campos incompletos", description=f"{', '.join(high_missing[:3])} têm pelo menos 20% de valores ausentes.", tone="warning"))
        numeric = [profile.key for profile in info.columns if profile.kind == "number" and profile.key in frame]
        if numeric:
            field = numeric[0]
            insights.append(Insight(title="Medida principal", description=f"{_label(field)} tem média de {frame[field].mean():,.1f} e mediana de {frame[field].median():,.1f}.", tone="neutral"))
    return insights[:4]


def _filter_options(frame: pd.DataFrame, info: DatasetInfo) -> list[FilterOption]:
    candidates = [profile.key for profile in info.columns if profile.kind == "category" and 1 < profile.unique_count <= 100]
    candidates.sort(key=lambda field: (PRIORITY_FILTERS.index(field) if field in PRIORITY_FILTERS else 100, field))
    options = []
    for field in candidates[:4]:
        values = sorted(str(value) for value in frame[field].dropna().unique())
        options.append(FilterOption(field=field, label=_label(field), values=values))
    return options


def build_dashboard(frame: pd.DataFrame, info: DatasetInfo, request: FilterRequest) -> DashboardResponse:
    filtered = _apply_filters(frame, info, request)
    charts = _logistics_charts(filtered) if info.mode == "logistics" else _generic_charts(filtered, info)
    start = (request.page - 1) * request.page_size
    table_frame = filtered.iloc[start:start + request.page_size]
    return DashboardResponse(
        dataset=info,
        visible_rows=len(filtered),
        filters=_filter_options(frame, info),
        metrics=_metric_set(filtered, info),
        charts=charts,
        insights=_insights(filtered, info),
        table=DataTable(columns=info.columns, rows=_records(table_frame), total=len(filtered), page=request.page, page_size=request.page_size),
    )


def filtered_frame(frame: pd.DataFrame, info: DatasetInfo, request: FilterRequest) -> pd.DataFrame:
    return _apply_filters(frame, info, request)
