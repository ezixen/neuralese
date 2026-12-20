"""Pydantic models for the Neuralese ULL API."""

from typing import Any

from pydantic import BaseModel, Field


class Symbol(BaseModel):
    id: str = Field(..., description="Unique symbol ID")
    name: str = Field(..., description="Human-readable name")
    version: str = Field(..., description="Semantic version string")
    category: str = Field(..., description="Domain category")
    description: str = Field(..., description="Human description")
    composition: list[str] = Field(default_factory=list, description="Component symbol IDs")
    aliases: list[str] = Field(default_factory=list, description="Alternative names")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Mapping confidence (0-1)")
    provenance: str | None = Field(None, description="Source of mapping")
    tags: list[str] = Field(default_factory=list, description="Searchable tags")
    tree_path: str | None = Field(None, description="Phylogenetic tree path")
    depth: int | None = Field(None, description="Tree depth")


class PhylogeneticNode(BaseModel):
    symbol_id: str
    name: str
    prerequisites: list[str] = Field(default_factory=list)
    dependents: list[str] = Field(default_factory=list)
    status: str = "established"
    confidence: float = 1.0
    tree_path: str | None = None
    depth: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Relation(BaseModel):
    source: str
    target: str
    relation_type: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    evidence: str | None = None
    bidirectional: bool = False
    auto_reverse: bool = False


class MapNode(BaseModel):
    id: str
    name: str
    version: str | None = None
    category: str | None = None
    tree_path: str | None = None
    depth: int | None = None
    position: dict[str, float] | None = None
    color_domain: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class MapEdge(BaseModel):
    source: str
    target: str
    relation_type: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    is_optimal_backbone: bool = False


class MapModelOverlay(BaseModel):
    model_name: str
    version: str
    snapshot: dict[str, Any]


class ULLMap(BaseModel):
    name: str
    description: str | None = None
    symbols: list[Symbol] = Field(default_factory=list)
    nodes: list[PhylogeneticNode] = Field(default_factory=list)
    relations: list[Relation] = Field(default_factory=list)
    map_nodes: list[MapNode] = Field(default_factory=list, alias="nodes3d")
    map_edges: list[MapEdge] = Field(default_factory=list, alias="edges3d")
    model_overlays: list[MapModelOverlay] = Field(default_factory=list)
    created_at: str | None = None
    updated_at: str | None = None

    model_config = {"populate_by_name": True}


class ExtractRequest(BaseModel):
    text: str
    model_name: str | None = None
    layers: list[str] | None = None


class ExtractResponse(BaseModel):
    text: str
    model_name: str
    layers: dict[str, list[float]] = Field(default_factory=dict)
    feature_summary: dict[str, Any] = Field(default_factory=dict)


class TranslateRequest(BaseModel):
    activations: dict[str, list[float]]
    model_name: str | None = None
    use_llm: bool = False


class TranslateResponse(BaseModel):
    english: str
    confidence: float
    method: str = "rule-based"


class SteerRequest(BaseModel):
    symbol_id: str
    intervention: str
    strength: float = Field(default=1.0, ge=0.0, le=1.0)


class SteerResponse(BaseModel):
    applied: bool
    symbol_id: str
    effect: str | None = None


class Export3DRequest(BaseModel):
    map_name: str
    include_overlays: bool = False


class Export3DResponse(BaseModel):
    scene: dict[str, Any]
    export_path: str
