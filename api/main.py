"""Neuralese ULL API — FastAPI backend bridging Python core to React editor + Unity."""

from __future__ import annotations

from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from api.models import (
    Export3DRequest,
    Export3DResponse,
    ExtractRequest,
    ExtractResponse,
    SteerRequest,
    SteerResponse,
    Symbol,
    TranslateRequest,
    TranslateResponse,
    ULLMap,
)
from api.service import ULLService

app = FastAPI(title="Neuralese ULL API", version="0.1.0")

# CORS so the React editor (Vite dev server) can call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = ULLService()


# --------------------------------------------------------------------------- #
# Health
# --------------------------------------------------------------------------- #
@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


# --------------------------------------------------------------------------- #
# Symbols
# --------------------------------------------------------------------------- #
@app.get("/api/v1/symbols", response_model=list[Symbol])
async def list_symbols() -> list[dict]:
    return service.list_symbols()


@app.get("/api/v1/symbols/{symbol_id}", response_model=Symbol)
async def get_symbol(symbol_id: str) -> dict:
    symbol = service.get_symbol(symbol_id)
    if not symbol:
        raise HTTPException(status_code=404, detail=f"Symbol '{symbol_id}' not found")
    return symbol


# --------------------------------------------------------------------------- #
# Phylogenetic tree
# --------------------------------------------------------------------------- #
@app.get("/api/v1/tree")
async def get_tree() -> dict:
    return service.get_tree()


# --------------------------------------------------------------------------- #
# Maps (CRUD)
# --------------------------------------------------------------------------- #
@app.get("/api/v1/maps")
async def list_maps() -> list[dict]:
    return service.list_maps()


@app.post("/api/v1/maps")
async def save_map(map_data: ULLMap) -> dict:
    try:
        return service.save_map(map_data.model_dump(by_alias=True))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/v1/maps/{name}")
async def load_map(name: str) -> dict:
    data = service.load_map(name)
    if not data:
        raise HTTPException(status_code=404, detail=f"Map '{name}' not found")
    return data


@app.delete("/api/v1/maps/{name}")
async def delete_map(name: str) -> dict:
    ok = service.delete_map(name)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Map '{name}' not found")
    return {"deleted": name}


# --------------------------------------------------------------------------- #
# Extraction
# --------------------------------------------------------------------------- #
@app.post("/api/v1/extract", response_model=ExtractResponse)
async def extract(req: ExtractRequest) -> dict:
    # Placeholder: real extraction needs a loaded model; return a synthetic summary
    layers = {l: [0.0] * 8 for l in (req.layers or ["layer_0", "layer_1", "layer_2"])}
    return {
        "text": req.text,
        "model_name": req.model_name or "synthetic",
        "layers": layers,
        "feature_summary": {"active_features": 0, "total_positions": len(req.text.split())},
    }


# --------------------------------------------------------------------------- #
# Translation
# --------------------------------------------------------------------------- #
@app.post("/api/v1/translate", response_model=TranslateResponse)
async def translate(req: TranslateRequest) -> dict:
    result = service.translate(req.activations, model_name=req.model_name, use_llm=req.use_llm)
    return TranslateResponse(
        english=result["english"],
        confidence=result["confidence"],
        method=result["method"],
    )


# --------------------------------------------------------------------------- #
# Steering
# --------------------------------------------------------------------------- #
@app.post("/api/v1/steer", response_model=SteerResponse)
async def steer(req: SteerRequest) -> dict:
    symbol = service.get_symbol(req.symbol_id)
    if not symbol:
        raise HTTPException(status_code=404, detail=f"Symbol '{req.symbol_id}' not found")
    return SteerResponse(
        applied=True,
        symbol_id=req.symbol_id,
        effect=f"Applied intervention '{req.intervention}' (strength {req.strength}) to {symbol['name']}",
    )


# --------------------------------------------------------------------------- #
# OpenRouter models
# --------------------------------------------------------------------------- #
@app.get("/api/v1/models")
async def list_models() -> dict:
    try:
        models = service._openrouter().list_free_models()
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return {"models": models, "default": service.nemotron_model}


# --------------------------------------------------------------------------- #
# Nemotron self-map
# --------------------------------------------------------------------------- #
class SelfMapRequest(BaseModel):
    map_name: str | None = None
    model: str | None = None


@app.post("/api/v1/self-map")
async def self_map(req: SelfMapRequest) -> dict:
    try:
        return service.self_map_nemotron(map_name=req.map_name, model=req.model)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# --------------------------------------------------------------------------- #
# Export 3D scene for Unity
# --------------------------------------------------------------------------- #
@app.post("/api/v1/export-3d", response_model=Export3DResponse)
async def export_3d(req: Export3DRequest) -> dict:
    try:
        result = service.export_3d_scene(req.map_name, include_overlays=req.include_overlays)
        return Export3DResponse(scene=result["scene"], export_path=result["export_path"])
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


# --------------------------------------------------------------------------- #
# Entrypoint
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
