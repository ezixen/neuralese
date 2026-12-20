import { useEffect, useMemo, useRef, useState } from "react";
import {
  api,
  type ULLMap,
  type MapNode,
  type MapEdge,
  type Symbol,
  type MapSummary,
} from "./lib/api";
import "./App.css";

type Pos = { x: number; y: number; z: number };

function randPos(i: number, n: number): Pos {
  const angle = (i / Math.max(n, 1)) * Math.PI * 2;
  const r = 220 + (i % 3) * 90;
  return { x: Math.cos(angle) * r, y: Math.sin(angle) * r, z: 0 };
}

function newNode(symbol?: Symbol, idx = 0): MapNode {
  const p = randPos(idx, 10);
  return {
    id: `node-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    name: symbol ? symbol.name : "New Node",
    version: symbol?.version,
    category: symbol?.category,
    tree_path: symbol?.tree_path,
    depth: symbol?.depth,
    position: p,
    color_domain: symbol?.category,
    metadata: symbol ? { description: symbol.description, confidence: symbol.confidence } : {},
  };
}

function emptyMap(name = "Untitled Map"): ULLMap {
  return {
    name,
    description: "",
    symbols: [],
    nodes: [],
    relations: [],
    map_nodes: [],
    map_edges: [],
    model_overlays: [],
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  };
}

export default function App() {
  const [apiOk, setApiOk] = useState<boolean | null>(null);
  const [maps, setMaps] = useState<MapSummary[]>([]);
  const [currentMap, setCurrentMap] = useState<ULLMap | null>(null);
  const [symbols, setSymbols] = useState<Symbol[]>([]);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [openSymbolPicker, setOpenSymbolPicker] = useState(false);
  const [newMapName, setNewMapName] = useState("");
  const [statusMsg, setStatusMsg] = useState("");
  const [connectMode, setConnectMode] = useState<{ source: string | null }>({ source: null });
  const [selfMapping, setSelfMapping] = useState<boolean>(false);
  const [selfMapResult, setSelfMapResult] = useState<any>(null);

  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    api.health().then(() => setApiOk(true)).catch(() => setApiOk(false));
    api.listSymbols().then(setSymbols).catch(() => {});
    api.listMaps().then(setMaps).catch(() => {});
  }, []);

  const refreshMaps = () => api.listMaps().then(setMaps).catch(() => {});

  const newMap = () => {
    const name = newMapName.trim() || `Map-${Date.now()}`;
    const m = emptyMap(name);
    api.saveMap(m)
      .then(() => refreshMaps())
      .then(() => setCurrentMap(m))
      .then(() => setSelectedNodeId(null))
      .catch((e) => setStatusMsg("Save failed: " + e.message));
  };

  const loadMap = (name: string) => {
    api.loadMap(name)
      .then((m) => setCurrentMap(m))
      .then(() => setSelectedNodeId(null))
      .catch((e) => setStatusMsg("Load failed: " + e.message));
  };

  const saveCurrent = () => {
    if (!currentMap) return;
    api.saveMap(currentMap)
      .then(() => refreshMaps())
      .then(() => setStatusMsg("Saved"))
      .catch((e) => setStatusMsg("Save failed: " + e.message));
  };

  const deleteCurrent = () => {
    if (!currentMap) return;
    if (!window.confirm(`Delete map "${currentMap.name}"?`)) return;
    api.deleteMap(currentMap.name)
      .then(() => {
        setCurrentMap(null);
        setSelectedNodeId(null);
        refreshMaps();
        setStatusMsg("Deleted");
      })
      .catch((e) => setStatusMsg("Delete failed: " + e.message));
  };

  const addNodeFromSymbol = (symbol: Symbol) => {
    if (!currentMap) return;
    const node = newNode(symbol, currentMap.map_nodes.length);
    const updated: ULLMap = {
      ...currentMap,
      map_nodes: [...currentMap.map_nodes, node],
      symbols: [...currentMap.symbols, symbol],
      updated_at: new Date().toISOString(),
    };
    setCurrentMap(updated);
    setSelectedNodeId(node.id);
    setOpenSymbolPicker(false);
    saveCurrent();
  };

  const updateNodePos = (id: string, pos: Pos) => {
    if (!currentMap) return;
    setCurrentMap((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        map_nodes: prev.map_nodes.map((n) =>
          n.id === id ? { ...n, position: pos } : n
        ),
        updated_at: new Date().toISOString(),
      };
    });
    clearTimeout((updateNodePos as any).timer);
    (updateNodePos as any).timer = setTimeout(saveCurrent, 800);
  };

  const addRelation = (sourceId: string, targetId: string) => {
    if (!currentMap || sourceId === targetId) return;
    const exists = currentMap.map_edges.some(
      (e) => e.source === sourceId && e.target === targetId
    );
    if (exists) return;
    const edge: MapEdge = {
      source: sourceId,
      target: targetId,
      relation_type: "related",
      confidence: 1,
      is_optimal_backbone: false,
    };
    setCurrentMap((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        map_edges: [...prev.map_edges, edge],
        updated_at: new Date().toISOString(),
      };
    });
    setConnectMode({ source: null });
    saveCurrent();
  };

  const removeEdge = (edge: MapEdge) => {
    if (!currentMap) return;
    setCurrentMap((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        map_edges: prev.map_edges.filter((e) => e !== edge),
        updated_at: new Date().toISOString(),
      };
    });
    saveCurrent();
  };

  const export3d = async () => {
    if (!currentMap) return;
    try {
      setStatusMsg("Exporting 3D scene...");
      const res = await api.export3d({ map_name: currentMap.name, include_overlays: true });
      setStatusMsg(`Exported to ${res.export_path}`);
      alert(`3D scene exported for Unity:\n${res.export_path}`);
    } catch (e: any) {
      setStatusMsg("Export failed: " + e.message);
    }
  };

  const translate = async () => {
    if (!currentMap) return;
    const activations: Record<string, number[]> = {};
    currentMap.map_nodes.forEach((n, i) => {
      activations[n.id] = [0.1 + (i % 5) * 0.1, 0.2, 0.05];
    });
    try {
      const res = await api.translate({ activations, model_name: "nemotron", use_llm: false });
      setStatusMsg(res.english);
    } catch (e: any) {
      setStatusMsg("Translate failed: " + e.message);
    }
  };

  const selfMapNemotron = async () => {
    setSelfMapping(true);
    setSelfMapResult(null);
    setStatusMsg("Asking Nemotron 3.5 Super to map itself…");
    try {
      const res = await api.selfMapNemotron({ map_name: "Nemotron 3.5 Super Self-Map" });
      setSelfMapResult(res);
      setCurrentMap(res.map);
      setSelectedNodeId(null);
      setStatusMsg(
        `Nemotron self-map complete — ${res.map.map_nodes.length} nodes, ${res.map.map_edges.length} edges (${res.latency_ms.toFixed(0)}ms)`
      );
      saveCurrent();
    } catch (e: any) {
      setStatusMsg("Self-map failed: " + e.message);
    } finally {
      setSelfMapping(false);
    }
  };

  const nodes = useMemo(() => currentMap?.map_nodes ?? [], [currentMap]);
  const edges = useMemo(() => currentMap?.map_edges ?? [], [currentMap]);
  const selectedNode = useMemo(() => nodes.find((n) => n.id === selectedNodeId), [nodes, selectedNodeId]);

  const center = useMemo(() => {
    const svg = svgRef.current;
    if (!svg) return { x: 0, y: 0 };
    const r = svg.getBoundingClientRect();
    return { x: r.width / 2, y: r.height / 2 };
  }, []);

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-title">Neuralese ULL Editor</div>
          <div className="sidebar-sub">Create & save phylogenetic vector maps</div>
        </div>
        <div className="sidebar-body">
          <div className="section">
            <div className="section-label">Maps</div>
            {maps.length === 0 ? (
              <div className="empty-state">No saved maps<br /><span className="canvas-hint">Create one to begin</span></div>
            ) : (
              maps.map((m) => (
                <div
                  key={m.name}
                  className={`map-card ${currentMap?.name === m.name ? "selected" : ""}`}
                  onClick={() => loadMap(m.name)}
                >
                  <div className="map-card-header">
                    <span className="map-name">{m.name}</span>
                    <div className="map-actions">
                      <button
                        className="btn small danger"
                        onClick={(ev) => { ev.stopPropagation(); api.deleteMap(m.name).then(() => { refreshMaps(); if (currentMap?.name === m.name) { setCurrentMap(null); setSelectedNodeId(null); } setStatusMsg("Deleted"); }).catch((e) => setStatusMsg("Delete failed: " + e.message)); }}
                        title="Delete"
                      >
                        🗑
                      </button>
                    </div>
                  </div>
                  <div className="map-meta">
                    {m.symbol_count} symbols • {m.node_count} nodes
                    {m.updated_at ? ` • updated ${new Date(m.updated_at).toLocaleString()}` : ""}
                  </div>
                </div>
              ))
            )}
          </div>

          <div className="section">
            <div className="section-label">Create new map</div>
            <input
              className=""
              value={newMapName}
              onChange={(e) => setNewMapName(e.target.value)}
              placeholder="Map name..."
            />
            <button className="btn primary" onClick={newMap}>Create map</button>
            {currentMap && (
              <>
                <button className="btn" onClick={saveCurrent}>Save current</button>
                <button className="btn small danger" onClick={deleteCurrent}>Delete current</button>
              </>
            )}
          </div>

          {currentMap && (
            <>
              <div className="section">
                <div className="section-label">Add symbol from library</div>
                <button className="btn" onClick={() => setOpenSymbolPicker(true)}>
                  {openSymbolPicker ? "Hide picker" : "Open symbol picker"}
                </button>
                {openSymbolPicker && (
                  <div
                    style={{
                      marginTop: 8,
                      maxHeight: 200,
                      overflowY: "auto",
                      border: "1px solid var(--panel-border)",
                      borderRadius: 6,
                      background: "#0b0e14",
                    }}
                  >
                    {symbols.slice(0, 40).map((s) => (
                      <button
                        key={s.id}
                        onClick={() => addNodeFromSymbol(s)}
                        style={{
                          width: "100%",
                          textAlign: "left",
                          padding: "6px 10px",
                          background: "none",
                          border: "none",
                          color: "var(--text)",
                          cursor: "pointer",
                          fontSize: "12px",
                          borderBottom: "1px solid #161e2e",
                        }}
                      >
                        <div style={{ fontWeight: 600, fontSize: 12 }}>{s.name}</div>
                        <div style={{ fontSize: 10, color: "var(--text-muted)" }}>
                          {s.id} · {s.category} · {s.version}
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </div>

              <div className="section">
                <div className="section-label">Actions</div>
                <button className="btn" onClick={export3d}>
                  Export 3D scene (Unity)
                </button>
                <button className="btn" onClick={translate}>
                  Translate neuralese → English
                </button>
                <button
                  className="btn"
                  onClick={selfMapNemotron}
                  disabled={selfMapping}
                >
                  {selfMapping ? "Mapping self…" : "Self-map via Nemotron"}
                </button>
                {selfMapResult && (
                  <div style={{ marginTop: 8, fontSize: 11, color: "var(--text-muted)" }}>
                    Model: {selfMapResult.model} • {selfMapResult.latency_ms.toFixed(0)}ms •{" "}
                    {selfMapResult.usage.total_tokens ?? "?"} tokens
                  </div>
                )}
              </div>
            </>
          )}

          <div className="section" style={{ marginTop: 12 }}>
            <div className="canvas-hint">
              • Drag nodes to reposition<br />
              • Click a node to connect two nodes<br />
              • Right panel: edit selected node
            </div>
          </div>
        </div>
      </aside>

      <main className="canvas">
        <svg
          ref={svgRef}
          className="w-full h-full"
          style={{ cursor: connectMode.source ? "crosshair" : "default" }}
          onPointerDown={(e) => {
            if (e.target === e.currentTarget) {
              setSelectedNodeId(null);
              setConnectMode({ source: null });
            }
          }}
        >
          <defs>
            <marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
              <path d="M0,0 L0,6 L6,3 z" fill="#64748b" />
            </marker>
          </defs>
          {edges.map((edge) => {
            const s = nodes.find((n) => n.id === edge.source);
            const t = nodes.find((n) => n.id === edge.target);
            if (!s || !t || !s.position || !t.position) return null;
            const sx = center.x + s.position.x;
            const sy = center.y + s.position.y;
            const tx = center.x + t.position.x;
            const ty = center.y + t.position.y;
            const isBackbone = edge.is_optimal_backbone;
            return (
              <line
                key={edge.source + "-" + edge.target}
                x1={sx}
                y1={sy}
                x2={tx}
                y2={ty}
                stroke={isBackbone ? "#38bdf8" : "#475569"}
                strokeWidth={isBackbone ? 2.5 : 1.2}
                strokeOpacity={isBackbone ? 0.9 : 0.45}
                markerEnd="url(#arrow)"
                pointerEvents="none"
              />
            );
          })}
          {nodes.map((node) => {
            const p: Pos = node.position ?? { x: 0, y: 0, z: 0 };
            const cx = center.x + p.x;
            const cy = center.y + p.y;
            const isSelected = selectedNodeId === node.id;
            const isSource = connectMode.source === node.id;
            return (
              <g
                key={node.id}
                onPointerDown={(e) => {
                  e.stopPropagation();
                  if (connectMode.source && connectMode.source !== node.id) {
                    addRelation(connectMode.source, node.id);
                  } else {
                    setConnectMode({ source: node.id });
                    setSelectedNodeId(node.id);
                  }
                }}
                style={{ cursor: "pointer" }}
              >
                <circle
                  cx={cx}
                  cy={cy}
                  r={18}
                  fill={isSelected ? "#38bdf8" : isSource ? "#818cf8" : "var(--node-bg)"}
                  stroke={isSelected ? "var(--selected-ring)" : "var(--node-border)"}
                  strokeWidth={isSelected ? 3 : 2}
                  pointerEvents="visiblePaint"
                />
                <text
                  x={cx}
                  y={cy + 26}
                  textAnchor="middle"
                  className="node-label"
                  fontSize={11}
                  fill="var(--text)"
                >
                  {node.name}
                </text>
                {node.category && (
                  <text
                    x={cx}
                    y={cy + 39}
                    textAnchor="middle"
                    className="node-desc"
                    fontSize={9}
                  >
                    {node.category}
                  </text>
                )}
              </g>
            );
          })}
        </svg>

        <div className="toolbar">
          <button className="btn" disabled={!currentMap} onClick={export3d}>
            📦 Export 3D (Unity)
          </button>
          <button className="btn" disabled={!currentMap} onClick={translate}>
            🔤 Translate
          </button>
          <button
            className="btn"
            onClick={refreshMaps}
            style={{ padding: "6px 10px" }}
            title="Refresh map list"
          >
            ↻
          </button>
          <div className="api-status">
            <span className={`api-dot ${apiOk ? "" : "off"}`}></span>
            <span>
              {apiOk === null ? "checking API…" : apiOk ? "API connected" : "API offline"}
            </span>
          </div>
        </div>

        <div className="status-bar">
          {currentMap
            ? `${currentMap.name} — ${nodes.length} nodes, ${edges.length} edges`
            : "No map loaded"}
          {statusMsg ? `  |  ${statusMsg}` : ""}
          {connectMode.source ? `  |  Connecting from node…` : ""}
        </div>
      </main>

      <aside className="inspector">
        <div className="inspector-header">
          <div className="inspector-title">{selectedNode ? "Node Inspector" : "Inspector"}</div>
          <button className="btn icon" onClick={() => setSelectedNodeId(null)} title="Deselect">
            ✕
          </button>
        </div>
        <div className="inspector-body">
          {!selectedNode ? (
            <div className="inspector-empty">
              Select a node on the canvas to inspect and edit it.
            </div>
          ) : (
            <>
              <div className="field">
                <label>Name</label>
                <input
                  className="field-input"
                  value={selectedNode.name}
                  onChange={(e) => {
                    setCurrentMap((prev) => {
                      if (!prev) return prev;
                      const n = prev.map_nodes.find((x) => x.id === selectedNodeId);
                      if (n) n.name = e.target.value;
                      return { ...prev, updated_at: new Date().toISOString() };
                    });
                    saveCurrent();
                  }}
                />
              </div>
              <div className="field">
                <label>Category</label>
                <input
                  className="field-input"
                  value={selectedNode.category ?? ""}
                  onChange={(e) => {
                    setCurrentMap((prev) => {
                      if (!prev) return prev;
                      const n = prev.map_nodes.find((x) => x.id === selectedNodeId);
                      if (n) n.category = e.target.value || undefined;
                      return { ...prev, updated_at: new Date().toISOString() };
                    });
                    saveCurrent();
                  }}
                />
              </div>
              <div className="field">
                <label>Tree path</label>
                <input
                  className="field-input"
                  value={selectedNode.tree_path ?? ""}
                  onChange={(e) => {
                    setCurrentMap((prev) => {
                      if (!prev) return prev;
                      const n = prev.map_nodes.find((x) => x.id === selectedNodeId);
                      if (n) n.tree_path = e.target.value || undefined;
                      return { ...prev, updated_at: new Date().toISOString() };
                    });
                    saveCurrent();
                  }}
                />
              </div>
              <div className="field">
                <label>Depth</label>
                <input
                  className="field-input"
                  value={String(selectedNode.depth ?? "")}
                  onChange={(e) => {
                    const v = e.target.value ? Number(e.target.value) : undefined;
                    setCurrentMap((prev) => {
                      if (!prev) return prev;
                      const n = prev.map_nodes.find((x) => x.id === selectedNodeId);
                      if (n) n.depth = v;
                      return { ...prev, updated_at: new Date().toISOString() };
                    });
                    saveCurrent();
                  }}
                />
              </div>
              <div className="field">
                <label>Position (x, y, z)</label>
                <div style={{ display: "flex", gap: 6 }}>
                  {["x", "y", "z"].map((axis) => (
                    <input
                      key={axis}
                      type="number"
                      step="1"
                      value={String(selectedNode.position?.[axis as keyof Pos] ?? 0)}
                      onChange={(e) => {
                        const val = Number(e.target.value);
                        setCurrentMap((prev) => {
                          if (!prev) return prev;
                          const n = prev.map_nodes.find((x) => x.id === selectedNodeId);
                          if (n) n.position = { x: 0, y: 0, z: 0, ...n.position, [axis]: val };
                          return { ...prev, updated_at: new Date().toISOString() };
                        });
                        saveCurrent();
                      }}
                      style={{ flex: 1 }}
                    />
                  ))}
                </div>
              </div>
              <div className="field">
                <label>Color domain</label>
                <input
                  className="field-input"
                  value={selectedNode.color_domain ?? ""}
                  onChange={(e) => {
                    setCurrentMap((prev) => {
                      if (!prev) return prev;
                      const n = prev.map_nodes.find((x) => x.id === selectedNodeId);
                      if (n) n.color_domain = e.target.value || undefined;
                      return { ...prev, updated_at: new Date().toISOString() };
                    });
                    saveCurrent();
                  }}
                />
              </div>
              <div className="hint">
                Relations touching this node:{" "}
                {edges.filter((e) => e.source === selectedNodeId || e.target === selectedNodeId).length}
              </div>
              {edges
                .filter((e) => e.source === selectedNodeId || e.target === selectedNodeId)
                .map((e) => (
                  <div
                    key={e.source + "-" + e.target}
                    style={{
                      marginTop: 6,
                      padding: 6,
                      background: "#0f1522",
                      border: "1px solid #1e2a3a",
                      borderRadius: 4,
                      fontSize: 11,
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                    }}
                  >
                    <div style={{ display: "flex", flexDirection: "column" }}>
                      <span
                        style={{
                          fontWeight: 600,
                          fontSize: 10,
                          textTransform: "uppercase",
                          letterSpacing: "0.05em",
                          color: "#94a3b8",
                        }}
                      >
                        {e.relation_type}
                      </span>
                      <span style={{ color: "#64748b", fontSize: 10 }}>
                        {e.source === selectedNodeId ? "→ " + e.target : e.target + " →"}
                      </span>
                    </div>
                    <button
                      className="btn small danger"
                      onClick={() => removeEdge(e)}
                      style={{ fontSize: 10, padding: "4px 6px" }}
                    >
                      Remove
                    </button>
                  </div>
                ))}
            </>
          )}
        </div>
      </aside>
    </div>
  );
}
