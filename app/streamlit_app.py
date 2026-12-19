"""Streamlit app for interactive ULL exploration and phylogenetic tree visualization."""

import streamlit as st
import json
import networkx as nx
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from locales.i18n import t
from src.ull.phylogenetic import build_core_phylogenetic_tree, PhylogeneticTree
from src.ull.symbol import Symbol, SymbolVersion, SymbolCategory
from src.ull.relations import RelationGraph, build_core_graph


st.set_page_config(
    page_title=t("neuralese.1"),
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_resource
def load_phylogenetic_tree():
    """Load the phylogenetic tree."""
    return build_core_phylogenetic_tree()


@st.cache_resource
def load_symbols():
    """Load ULL symbols from data/ull_vocabulary.jsonl."""
    from src.ull.symbol import Symbol, SymbolVersion, SymbolCategory

    vocab_path = Path(__file__).parent.parent / "data" / "ull_vocabulary.jsonl"
    symbols = {}
    with open(vocab_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            entry = json.loads(line)
            symbol = Symbol(
                id=entry["id"],
                name=entry["name"],
                version=SymbolVersion.parse(entry["version"]),
                category=SymbolCategory(entry["category"]),
                description=entry["description"],
                composition=entry.get("composition", []),
                aliases=entry.get("aliases", []),
                confidence=entry.get("confidence", 1.0),
                provenance=entry.get("provenance", ""),
                tags=entry.get("tags", []),
                tree_path=entry.get("tree_path", ""),
                depth=entry.get("depth", 0),
            )
            symbols[symbol.id] = symbol
    return symbols


@st.cache_resource
def load_relation_graph():
    """Load the relation graph."""
    return build_core_graph()


def render_tree_visualization(tree: PhylogeneticTree, highlight_path: str | None = None):
    """Render phylogenetic tree as interactive Plotly graph."""
    G = nx.DiGraph()
    
    # Add nodes
    for node_id, node in tree.nodes.items():
        G.add_node(node_id, label=node.name, depth=node.depth, path=node.tree_path)
    
    # Add edges
    for node_id, node in tree.nodes.items():
        for prereq in node.prerequisites:
            if prereq in tree.nodes:
                G.add_edge(prereq, node_id)
    
    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # Create edge traces
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='none',
        mode='lines'
    )
    
    # Create node traces
    node_x = []
    node_y = []
    node_text = []
    node_color = []
    node_size = []
    
    for node_id in G.nodes():
        x, y = pos[node_id]
        node_x.append(x)
        node_y.append(y)
        node = tree.nodes[node_id]
        node_text.append(f"{node.name} ({node_id})")
        node_color.append(node.depth)
        node_size.append(20 + node.depth * 5)
    
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=[tree.nodes[n].name for n in G.nodes()],
        textposition="top center",
        hovertext=[f"{tree.nodes[n].name}\nPath: {tree.nodes[n].tree_path}\nDepth: {tree.nodes[n].depth}" for n in G.nodes()],
        marker=dict(
            showscale=True,
            colorscale='Viridis',
            size=[20 + tree.nodes[n].depth * 5 for n in G.nodes()],
            color=[tree.nodes[n].depth for n in G.nodes()],
            colorbar=dict(
                thickness=15,
                title='Tree Depth',
                xanchor='left',
                titleside='right'
            ),
            line_width=2
        )
    )
    
    # Highlight path if provided
    if highlight_path and highlight_path in tree.nodes:
        hx, hy = pos[highlight_path]
        highlight_trace = go.Scatter(
            x=[hx], y=[hy],
            mode='markers+text',
            marker=dict(size=30, color='red', line=dict(width=3, color='white')),
            text=[tree.nodes[highlight_path].name],
            textposition="top center",
            name=f"Highlighted: {highlight_path}"
        )
        
        fig = go.Figure(data=[edge_trace, node_trace, highlight_trace])
    else:
        fig = go.Figure(data=[edge_trace, node_trace])
    
    fig.update_layout(
        title="Phylogenetic Vector Map - Interactive Tree",
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=40),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=700
    )
    
    return fig


def render_symbol_detail(symbol_id: str, symbols: dict, metadata: dict):
    """Render detailed view of a ULL symbol."""
    if symbol_id not in symbols:
        st.error(f"Symbol {symbol_id} not found")
        return
    
    symbol = symbols[symbol_id]
    meta = metadata.get(symbol_id, {})
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown(f"### {symbol.name}")
        st.markdown(f"**ID:** `{symbol.id}`")
        st.markdown(f"**Version:** `{symbol.version}`")
        st.markdown(f"**Category:** {symbol.category.value}")
        st.markdown(f"**{t('symbol_explorer.confidence')}:** {symbol.confidence:.2f}")
        st.markdown(f"**{t('symbol_explorer.tree_path')}:** `{symbol.tree_path}`")
        st.markdown(f"**{t('symbol_explorer.depth')}:** {symbol.depth}")
        
        if symbol.composition:
            st.markdown("**Composition:**")
            for comp in symbol.composition:
                st.markdown(f"- {comp}")
        
        if symbol.aliases:
            st.markdown("**Aliases:**")
            for alias in symbol.aliases:
                st.markdown(f"- {alias}")
    
    with col2:
        st.markdown("### Description")
        st.markdown(symbol.description)
        
        if meta:
            st.markdown("### Metadata")
            if hasattr(meta, 'scientific_basis') and meta.scientific_basis:
                st.markdown(f"**Scientific Basis:** {meta.scientific_basis.theory}")
                if meta.scientific_basis.formula:
                    st.markdown(f"**Formula:** `{meta.scientific_basis.formula}`")
            
            if hasattr(meta, 'vector_signature') and meta.vector_signature:
                st.markdown("**Vector Signature:**")
                st.json(meta.vector_signature.to_dict() if hasattr(meta.vector_signature, 'to_dict') else str(meta.vector_signature))
            
            if hasattr(meta, 'provenance') and meta.provenance:
                prov = meta.provenance.value if hasattr(meta.provenance, 'value') else meta.provenance
                st.markdown(f"**{t('symbol_explorer.provenance')}:** {prov}")
            
            if hasattr(meta, 'dependencies') and meta.dependencies:
                st.markdown("**Dependencies:**")
                for dep in meta.dependencies:
                    st.markdown(f"- {dep}")


def render_relation_graph(graph: RelationGraph, symbols: dict):
    """Render relation graph as interactive network."""
    G = nx.DiGraph()
    
    for node_id in graph.nodes:
        G.add_node(node_id, label=symbols.get(node_id, Symbol(id=node_id, name=node_id, version=SymbolVersion(1,0,0), category=SymbolCategory.UNKNOWN, description="")).name)
    
    for edge in graph.edges:
        G.add_edge(edge.source, edge.target, relation=edge.relation_type.value, confidence=edge.confidence)
    
    pos = nx.spring_layout(G, k=3, iterations=50, seed=42)
    
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='none',
        mode='lines'
    )
    
    node_x = []
    node_y = []
    node_text = []
    node_color = []
    
    for node_id in G.nodes():
        x, y = pos[node_id]
        node_x.append(x)
        node_y.append(y)
        node_text.append(f"{symbols.get(node_id, Symbol(id=node_id, name=node_id, version=SymbolVersion(1,0,0), category=SymbolCategory.UNKNOWN, description='')).name} ({node_id})")
        node_color.append(len(list(G.predecessors(node_id))) + len(list(G.successors(node_id))))
    
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=[symbols.get(n, Symbol(id=n, name=n, version=SymbolVersion(1,0,0), category=SymbolCategory.UNKNOWN, description="")).name for n in G.nodes()],
        textposition="top center",
        hovertext=[f"{symbols.get(n, Symbol(id=n, name=n, version=SymbolVersion(1,0,0), category=SymbolCategory.UNKNOWN, description='')).name}\nRelations: {len(list(G.predecessors(n))) + len(list(G.successors(n)))}" for n in G.nodes()],
        marker=dict(
            showscale=True,
            colorscale='Viridis',
            size=20,
            color=[len(list(G.predecessors(n))) + len(list(G.successors(n))) for n in G.nodes()],
            colorbar=dict(thickness=15, title='Connections'),
            line_width=2
        )
    )
    
    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title="ULL Relation Graph",
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=40),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=600
    )
    
    return fig


def main():
    st.title(t("neuralese.1"))
    st.markdown(t("neuralese.2"))
    
    # Load data
    tree = load_phylogenetic_tree()
    symbols = load_symbols()
    graph = load_relation_graph()
    
    # Sidebar
    st.sidebar.title("🧠 ULL Explorer")
    page = st.sidebar.radio(
        "Navigation",
        ["🏠 Overview", "🌳 Phylogenetic Tree", "🔗 Relation Graph", "🔍 Symbol Explorer", "📊 Statistics"]
    )
    
    if page == "🏠 Overview":
        st.header(t("overview.title"))
        st.markdown("""
        This interactive explorer lets you explore the **Unified Logic Layer (ULL)** and the **Phylogenetic Vector Map** — 
        a structured representation of the ideal neuralese (internal representation language of neural networks).
        
        ### Key Concepts
        - **ULL Symbols**: Kanji-like representations of logical concepts with metadata
        - **Phylogenetic Tree**: Hierarchical tree of logical dependencies
        - **Relation Graph**: Network of causal, compositional, and analogical relations
        - **Metadata**: Scientific basis, formulas, provenance, and confidence scores
        
        ### Navigation
        Use the sidebar to explore different views of the ULL.
        """)
        
        # Quick stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(t("overview.symbols"), len(symbols))
        with col2:
            st.metric(t("overview.tree_nodes"), len(tree.nodes))
        with col3:
            st.metric(t("overview.relations"), len(graph.edges))
        with col4:
            st.metric("Tree Depth", max([n.depth for n in tree.nodes.values()]) if tree.nodes else 0)
    
    elif page == "🌳 Phylogenetic Tree":
        st.header(t("tree.title"))
        st.markdown("Interactive visualization of the phylogenetic tree of logical concepts.")
        
        tree = load_phylogenetic_tree()
        
        # Highlight selector
        highlight_options = ["None"] + sorted(tree.nodes.keys())
        highlight = st.selectbox("Highlight path:", highlight_options)
        
        highlight_path = None if highlight == "None" else highlight
        
        fig = render_tree_visualization(tree, highlight_path)
        st.plotly_chart(fig, use_container_width=True)
        
        # Tree stats
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(t("tree.node_count"), len(tree.nodes))
        with col2:
            st.metric("Max Depth", max(n.depth for n in tree.nodes.values()))
        with col3:
            st.metric("Root Nodes", len(tree._roots))
        
        # Show tree structure
        with st.expander("Tree Structure (Text)"):
            for root in tree._roots:
                st.text(f"🌱 {root}")
                def print_subtree(node_id, indent=2):
                    node = tree.nodes[node_id]
                    for child in node.dependents:
                        st.text(" " * indent + f"└─ {child}")
                        print_subtree(child, indent + 2)
                print_subtree(root)
    
    elif page == "🔗 Relation Graph":
        st.header("🔗 ULL Relation Graph")
        st.markdown("Interactive network of relations between ULL symbols.")
        
        graph = load_relation_graph()
        symbols = load_symbols()

        fig = render_relation_graph(graph, symbols)
        st.plotly_chart(fig, use_container_width=True)
        
        # Relation stats
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Nodes", len(graph.nodes))
        with col2:
            st.metric("Edges", len(graph.edges))
        with col3:
            relation_types = set(e.relation_type.value for e in graph.edges)
            st.metric("Relation Types", len(relation_types))
        
        with st.expander("Relation Types"):
            for rt in sorted(set(e.relation_type.value for e in graph.edges)):
                count = sum(1 for e in graph.edges if e.relation_type.value == rt)
                st.markdown(f"- **{rt}**: {count} edges")
    
    elif page == "🔍 Symbol Explorer":
        st.header(t("symbol_explorer.title"))
        st.markdown("Explore individual ULL symbols and their metadata.")
        
        symbols = load_symbols()
        
        # Symbol selector
        symbol_ids = sorted(symbols.keys())
        selected = st.selectbox("Select symbol:", symbol_ids)
        
        if selected:
            # Build metadata dict from symbol descriptions
            meta_dict = {sid: {"description": s.description} for sid, s in symbols.items()}
            render_symbol_detail(selected, symbols, meta_dict)
            
            # Show relations
            graph = load_relation_graph()
            st.markdown("### Relations")
            
            outgoing = [e for e in graph.edges if e.source == selected]
            incoming = [e for e in graph.edges if e.target == selected]
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Outgoing Relations**")
                for e in outgoing:
                    target = symbols.get(e.target, type('obj', (object,), {'name': e.target})())
                    st.markdown(f"- **{e.relation_type.value}** → {target.name} ({e.target}) [{e.confidence:.2f}]")
            
            with col2:
                st.markdown("**Incoming Relations**")
                for e in incoming:
                    source = symbols.get(e.source, type('obj', (object,), {'name': e.source})())
                    st.markdown(f"- **{e.relation_type.value}** ← {source.name} ({e.source}) [{e.confidence:.2f}]")
    
    elif page == "📊 Statistics":
        st.header("📊 ULL Statistics")
        
        tree = load_phylogenetic_tree()
        symbols = load_symbols()
        graph = load_relation_graph()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(t("overview.symbols"), len(symbols))
        with col2:
            st.metric(t("overview.tree_nodes"), len(tree.nodes))
        with col3:
            st.metric(t("overview.relations"), len(graph.edges))
        with col4:
            st.metric("Max Depth", max(n.depth for n in tree.nodes.values()))
        
        # Category distribution
        st.subheader("Symbols by Category")
        category_counts = {}
        for s in symbols.values():
            cat = s.category.value
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        fig = go.Figure(data=[go.Bar(
            x=list(category_counts.keys()),
            y=list(category_counts.values()),
            marker_color='lightblue'
        )])
        fig.update_layout(title="Symbols by Category", xaxis_title="Category", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)
        
        # Depth distribution
        st.subheader("Tree Depth Distribution")
        depth_counts = {}
        for n in tree.nodes.values():
            d = n.depth
            depth_counts[d] = depth_counts.get(d, 0) + 1
        
        fig = go.Figure(data=[go.Bar(
            x=sorted(depth_counts.keys()),
            y=[depth_counts[k] for k in sorted(depth_counts.keys())],
            marker_color='lightgreen'
        )])
        fig.update_layout(title="Nodes by Tree Depth", xaxis_title="Depth", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)
        
        # Relation type distribution
        st.subheader("Relation Types")
        rel_counts = {}
        for e in graph.edges:
            rt = e.relation_type.value
            rel_counts[rt] = rel_counts.get(rt, 0) + 1
        
        fig = go.Figure(data=[go.Pie(
            labels=list(rel_counts.keys()),
            values=list(rel_counts.values()),
            hole=0.3
        )])
        fig.update_layout(title="Relation Type Distribution")
        st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()