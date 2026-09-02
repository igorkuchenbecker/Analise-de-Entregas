from __future__ import annotations

import io
import mimetypes
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse

from .analytics import build_dashboard, filtered_frame, prepare_dataset, read_excel
from .models import DashboardResponse, FilterRequest
from .store import DatasetStore

ROOT = Path(__file__).resolve().parents[2]
SAMPLE_FILE = ROOT / "dados" / "base_entregas.xlsx"
FRONTEND_DIST = ROOT / "frontend" / "dist"
MAX_FILE_BYTES = 25 * 1024 * 1024

app = FastAPI(
    title="Análise de Entregas API",
    description="API para interpretar planilhas e gerar dashboards automaticamente.",
    version="2.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"] ,
    allow_headers=["*"],
)
store = DatasetStore()


def _create_dataset(content: bytes, filename: str, sheet: str | None = None) -> DashboardResponse:
    try:
        frame, selected, sheets = read_excel(content, filename, sheet)
        prepared = prepare_dataset(frame, filename, selected, sheets)
        item = store.put(prepared.frame, prepared.info)
        return build_dashboard(item.frame, item.info, FilterRequest())
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=422, detail="Não foi possível ler a planilha. Verifique se o arquivo está íntegro e possui cabeçalhos.") from error


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "version": app.version}


@app.post("/api/datasets", response_model=DashboardResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    sheet: str | None = Form(default=None),
) -> DashboardResponse:
    content = await file.read(MAX_FILE_BYTES + 1)
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="A planilha excede o limite de 25 MB.")
    if not content:
        raise HTTPException(status_code=422, detail="O arquivo enviado está vazio.")
    return _create_dataset(content, file.filename or "planilha.xlsx", sheet)


@app.post("/api/datasets/sample", response_model=DashboardResponse)
async def load_sample() -> DashboardResponse:
    if not SAMPLE_FILE.exists():
        raise HTTPException(status_code=404, detail="A planilha de demonstração não está disponível.")
    return _create_dataset(SAMPLE_FILE.read_bytes(), SAMPLE_FILE.name)


@app.post("/api/datasets/{dataset_id}/analysis", response_model=DashboardResponse)
async def analyze_dataset(dataset_id: str, filters: FilterRequest) -> DashboardResponse:
    item = store.get(dataset_id)
    if not item:
        raise HTTPException(status_code=404, detail="A análise expirou. Envie a planilha novamente.")
    return build_dashboard(item.frame, item.info, filters)


@app.post("/api/datasets/{dataset_id}/export")
async def export_dataset(dataset_id: str, filters: FilterRequest) -> StreamingResponse:
    item = store.get(dataset_id)
    if not item:
        raise HTTPException(status_code=404, detail="A análise expirou. Envie a planilha novamente.")
    frame = filtered_frame(item.frame, item.info, filters).copy()
    for column in frame.select_dtypes(include=["object", "string"]).columns:
        frame[column] = frame[column].map(
            lambda value: f"'{value}" if isinstance(value, str) and value.startswith(("=", "+", "-", "@")) else value
        )
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False)
    filename = Path(item.info.name).stem + "-filtrado.csv"
    return StreamingResponse(
        iter([buffer.getvalue().encode("utf-8-sig")]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@lru_cache(maxsize=32)
def _static_content(path: str) -> bytes:
    return (FRONTEND_DIST / path).read_bytes()


if FRONTEND_DIST.exists():
    @app.get("/assets/{path:path}", include_in_schema=False)
    async def asset(path: str) -> Response:
        candidate = (FRONTEND_DIST / "assets" / path).resolve()
        assets_root = (FRONTEND_DIST / "assets").resolve()
        if not candidate.is_file() or assets_root not in candidate.parents:
            raise HTTPException(status_code=404, detail="Arquivo não encontrado.")
        media_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        return Response(_static_content(f"assets/{path}"), media_type=media_type)

    @app.get("/{path:path}", include_in_schema=False)
    async def frontend(path: str) -> Response:
        candidate = FRONTEND_DIST / path
        if path and candidate.is_file():
            media_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
            return Response(_static_content(path), media_type=media_type)
        return Response(_static_content("index.html"), media_type="text/html")
