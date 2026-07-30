from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .predictor import ModelUnavailableError, analyze_image, demo_result

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = FastAPI(title="Chest X-ray Screening", version="1.0.0")
app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")
app.mount("/sample", StaticFiles(directory=PROJECT_ROOT / "data" / "sample"), name="sample")


class AnalyzeRequest(BaseModel):
    image_data_url: str = Field(min_length=32, max_length=15_000_000)
    confidence: float = Field(default=0.35, ge=0.1, le=0.9)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "chest-xray-screening"}


@app.get("/api/studies/sample")
def sample_study() -> dict[str, object]:
    return demo_result()


@app.post("/api/studies/analyze")
def analyze_study(payload: AnalyzeRequest) -> dict[str, object]:
    try:
        return analyze_image(payload.image_data_url, payload.confidence)
    except ModelUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/")
def home() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")
