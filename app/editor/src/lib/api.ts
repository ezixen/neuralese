const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

async function request<T = any>(path: string, opts: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...opts.headers },
    ...opts,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${text || res.statusText}`);
  }
  return res.json() as T;
}

export const api = {
  health: () => request<{ status: string }>("/health"),
  listSymbols: () => request<Symbol[]>("/api/v1/symbols"),
  getSymbol: (id: string) => request<Symbol>(`/api/v1/symbols/${encodeURIComponent(id)}`),
  getTree: () => request<Tree>("/api/v1/tree"),
  listMaps: () => request<MapSummary[]>("/api/v1/maps"),
  saveMap: (map: ULLMap) =>
    request<{ name: string; file: string; path: string; updated_at: string }>(
      "/api/v1/maps",
      { method: "POST", body: JSON.stringify(map) }
    ),
  loadMap: (name: string) => request<ULLMap>(`/api/v1/maps/${encodeURIComponent(name)}`),
  deleteMap: (name: string) =>
    request<{ deleted: string }>(`/api/v1/maps/${encodeURIComponent(name)}`, {
      method: "DELETE",
    }),
  translate: (body: {
    activations: Record<string, number[]>;
    model_name?: string;
    use_llm?: boolean;
  }) => request<TranslateResult>("/api/v1/translate", {
    method: "POST",
    body: JSON.stringify(body),
  }),
  steer: (body: { symbol_id: string; intervention: string; strength: number }) =>
    request<SteerResult>("/api/v1/steer", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  export3d: (body: { map_name: string; include_overlays?: boolean }) =>
    request<{ scene: Scene3D; export_path: string }>("/api/v1/export-3d", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  selfMapNemotron: (body: { map_name?: string }) =>
    request<{
      map: any;
      saved: any;
      latency_ms: number;
      usage: any;
      model: string;
    }>("/api/v1/self-map", {
      method: "POST",
      body: JSON.stringify(body),
    }),
};

// Types mirroring the Python pydantic models
export interface Symbol {
  id: string;
  name: string;
  version: string;
  category: string;
  description: string;
  composition: string[];
  aliases: string[];
  confidence: number;
  provenance?: string;
  tags: string[];
  tree_path?: string;
  depth?: number;
}

export interface PhylogeneticNode {
  symbol_id: string;
  name: string;
  prerequisites: string[];
  dependents: string[];
  status: string;
  confidence: number;
  tree_path?: string;
  depth?: number;
  metadata: Record<string, any>;
}

export interface Relation {
  source: string;
  target: string;
  relation_type: string;
  confidence: number;
  evidence?: string;
  bidirectional?: boolean;
  auto_reverse?: boolean;
}

export interface MapNode {
  id: string;
  name: string;
  version?: string;
  category?: string;
  tree_path?: string;
  depth?: number;
  position?: { x: number; y: number; z: number };
  color_domain?: string;
  metadata: Record<string, any>;
}

export interface MapEdge {
  source: string;
  target: string;
  relation_type: string;
  confidence: number;
  is_optimal_backbone: boolean;
}

export interface MapModelOverlay {
  model_name: string;
  version: string;
  snapshot: Record<string, any>;
}

export interface ULLMap {
  name: string;
  description?: string;
  symbols: Symbol[];
  nodes: PhylogeneticNode[];
  relations: Relation[];
  map_nodes: MapNode[];
  map_edges: MapEdge[];
  model_overlays: MapModelOverlay[];
  created_at?: string;
  updated_at?: string;
}

export interface MapSummary {
  name: string;
  description?: string;
  file: string;
  created_at?: string;
  updated_at?: string;
  symbol_count: number;
  node_count: number;
}

export interface Tree {
  nodes: Record<string, PhylogeneticNode>;
  roots: string[];
}

export interface TranslateResult {
  english: string;
  confidence: number;
  method: string;
}

export interface SteerResult {
  applied: boolean;
  symbol_id: string;
  effect: string;
}

export interface Scene3D {
  map_name: string;
  description?: string;
  nodes: Array<MapNode & { position: { x: number; y: number; z: number } }>;
  edges: MapEdge[];
  model_overlays: MapModelOverlay[];
  exported_at: string;
}
