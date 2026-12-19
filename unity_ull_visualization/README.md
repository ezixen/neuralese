# Neuralese ULL Phylogenetic Tree - Unity 3D Visualization

An interactive 3D visualization of the **Unified Logic Layer (ULL) Phylogenetic Vector Map** - a hierarchical tree of all human knowledge organized by logical dependencies.

## 🎯 Overview

This Unity project provides an interactive 3D visualization of the **Unified Logic Layer (ULL) Phylogenetic Vector Map** - a hierarchical tree of all human knowledge organized by logical dependencies, from foundational logic/mathematics through physics, chemistry, biology, computer science, and all the way to arts and humanities.

## 🎮 Features

- **Interactive 3D Phylogenetic Tree** - Explore the complete tree of human knowledge organized by logical dependencies
- **Interactive Node Exploration** - Click any node to see detailed metadata, scientific basis, formulas, provenance, and relationships
- **Relation Graph** - Visualize connections between concepts (causal, compositional, analogical, hierarchical)
- **Symbol Explorer** - Search and browse all ULL symbols with full metadata
- **Cross-Model Comparison** - Compare how different AI models represent the same concepts
- **Phylogenetic Tree Visualization** - Interactive, zoomable, searchable tree with gap highlighting
- **Symbol Explorer** - Detailed metadata view with scientific basis, formulas, provenance
- **Relation Graph** - Interactive network of concept relationships
- **Statistics Dashboard** - Tree coverage, logical consistency, cross-model alignment metrics

## 🏗️ Architecture

```
Assets/
├── Scripts/
│   ├── Data/                    # Data loading and management
│   │   └── PhylogeneticDataLoader.cs
│   ├── UI/                      # UI components
│   │   └── NodeInfoPanel.cs
│   ├── Visualization/           # 3D rendering and visualization
│   │   ├── PhylogeneticTreeLoader.cs
│   │   └── CameraController.cs
│   ├── UI/                      # UI components
│   │   └── NodeInfoPanel.cs
│   ├── CameraController.cs      # Camera controls (orbit, pan, zoom)
│   ├── MainController.cs        # Main application controller
│   ├── Bootstrap.cs             # Application bootstrap
│   └── Testing/
│       ├── update_test_cache.py
│       ├── test_free_models.py
│       ├── loop_detector.py
│       ├── cross_model_test.py
│       ├── extract_sae_features.py
│       ├── train_sae.py
│       └── map_features.py
│   ├── Data/                    # Data models
│   │   └── PhylogeneticDataLoader.cs
│   ├── UI/                      # UI components
│   │   └── NodeInfoPanel.cs
│   ├── Visualization/           # 3D visualization
│   │   ├── PhylogeneticTreeLoader.cs
│   │   └── CameraController.cs
│   ├── MainController.cs        # Main application controller
│   ├── Bootstrap.cs             # Application bootstrap
│   └── Data/                    # Data models
│       └── PhylogeneticDataLoader.cs
├── StreamingAssets/
│   └── phylogenetic_tree.json   # Phylogenetic tree data
├── Scenes/
│   └── MainScene.unity          # Main scene
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- Unity 2022.3 LTS or later
- TextMeshPro package (via Package Manager)
- Newtonsoft JSON (via Package Manager or built-in JsonUtility)

### Setup
1. Open the project in Unity 2022.3 LTS or later
2. Open `Scenes/MainScene.unity`
3. Ensure `StreamingAssets/phylogenetic_tree.json` exists (or will be generated on first run)
4. Press Play

### Controls
- **Right Mouse Button + Drag**: Orbit camera around target
- **Scroll Wheel**: Zoom in/out
- **Middle Mouse / Shift+Right Click**: Pan camera
- **Left Click Node**: Select node, show info panel
- **F Key**: Focus on selected node / reset view
- **R Key**: Reset camera to default view
- **F Key (on node)**: Focus camera on selected node
- **Scroll Wheel**: Zoom in/out
- **Middle Mouse / Shift+Right Click**: Pan camera

## 📊 Data Format

The phylogenetic tree data is stored in `StreamingAssets/phylogenetic_tree.json` with this structure:

```json
{
  "nodes": [
    {
      "symbol_id": "GRAVITY",
      "name": "Gravity",
      "version": "v3.5",
      "tree_path": "LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY",
      "depth": 5,
      "category": "PHYSICS",
      "description": "Universal attractive force between masses",
      "prerequisites": ["GENERAL_RELATIVITY"],
      "dependents": ["ORBITAL_MECHANICS", "BLACK_HOLES"],
      "status": "ESTABLISHED",
      "confidence": 0.95,
      "metadata": {
        "scientific_basis": {
          "theory": "General Relativity",
          "formula": "G_μν = 8πG/c⁴ T_μν",
          "references": ["Einstein 1915", "Carroll 2004"]
        },
        "vector_signature": {
          "mean_activation": 0.72,
          "sparsity": 0.87
        }
      }
    }
  ],
  "edges": [
    {
      "source": "GENERAL_RELATIVITY",
      "target": "GRAVITY",
      "relation_type": "HAS_COMPONENT",
      "confidence": 1.0
    }
  ],
  "roots": ["LOGIC"]
}
```

## 🎮 Controls

| Action | Control |
|--------|---------|
| Orbit Camera | Right Mouse Button + Drag |
| Zoom | Scroll Wheel |
| Pan | Middle Mouse / Shift + Right Click |
| Select Node | Left Click |
| Focus on Node | F Key |
| Reset View | R Key |
| Search | Search Box in UI |

## 🔧 Development

### Project Structure
```
Assets/
├── Scripts/
│   ├── Data/                    # Data loading and management
│   │   └── PhylogeneticDataLoader.cs
│   ├── UI/                      # UI components
│   │   └── NodeInfoPanel.cs
│   ├── Visualization/           # 3D rendering and visualization
│   │   ├── PhylogeneticTreeLoader.cs
│   │   └── CameraController.cs
│   ├── UI/                      # UI components
│   │   └── NodeInfoPanel.cs
│   ├── CameraController.cs      # Camera controls (orbit, pan, zoom)
│   ├── MainController.cs        # Main application controller
│   ├── Bootstrap.cs             # Application bootstrap
│   └── Testing/
│       ├── update_test_cache.py
│       ├── test_free_models.py
│       ├── loop_detector.py
│       ├── cross_model_test.py
│       ├── extract_sae_features.py
│       ├── train_sae.py
│       └── map_features.py
│   ├── Data/                    # Data models
│   │   └── PhylogeneticDataLoader.cs
│   ├── UI/                      # UI components
│   │   └── NodeInfoPanel.cs
│   ├── Visualization/           # 3D visualization
│   │   ├── PhylogeneticTreeLoader.cs
│   │   └── CameraController.cs
│   ├── MainController.cs        # Main application controller
│   ├── Bootstrap.cs             # Application bootstrap
│   └── Data/                    # Data models
│       └── PhylogeneticDataLoader.cs
├── StreamingAssets/
│   └── phylogenetic_tree.json   # Phylogenetic tree data
├── Scenes/
│   └── MainScene.unity          # Main scene
└── README.md
```

## 🔧 Configuration

### Camera Settings
- **Distance**: 5-200 units (zoom range)
- **Rotation Speed**: 5°/frame (adjustable)
- **Zoom Speed**: 10 units/frame
- **Pan Speed**: 10 units/frame
- **Smoothing**: Configurable smoothing for position, rotation, zoom

### Visual Settings
- **Node Scale**: 0.5 (adjustable)
- **Edge Width**: 0.02 (adjustable)
- **Color Schemes**: Multiple presets (Viridis, Plasma, Category-based, Depth-based)
- **Node Labels**: Toggleable
- **Edge Visibility**: Toggleable

## 📦 Data Format

The phylogenetic tree data is stored in `StreamingAssets/phylogenetic_tree.json`:

```json
{
  "nodes": [
    {
      "symbol_id": "GRAVITY",
      "name": "Gravity",
      "version": "v3.5",
      "tree_path": "LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY",
      "depth": 5,
      "category": "PHYSICS",
      "description": "Universal attractive force between masses",
      "prerequisites": ["GENERAL_RELATIVITY"],
      "dependents": ["ORBITAL_MECHANICS", "BLACK_HOLES"],
      "status": "ESTABLISHED",
      "confidence": 0.95,
      "metadata": {
        "scientific_basis": {
          "theory": "General Relativity",
          "formula": "G_μν = 8πG/c⁴ T_μν",
          "references": ["Einstein 1915", "Carroll 2004"]
        },
        "vector_signature": {
          "mean_activation": 0.72,
          "sparsity": 0.87
        }
      }
    }
  ],
  "edges": [
    {
      "source": "GENERAL_RELATIVITY",
      "target": "GRAVITY",
      "relation_type": "HAS_COMPONENT",
      "confidence": 1.0
    }
  ],
  "roots": ["LOGIC"]
}
```

## 🔬 Extending the Tree

To add new concepts to the phylogenetic tree:

1. Edit `StreamingAssets/phylogenetic_tree.json`
2. Add new node with:
   - Unique `symbol_id` (UPPER_SNAKE_CASE)
   - Human-readable `name`
   - Semantic `version` (v1.0, v2.0, etc.)
   - `tree_path` showing full path from root
   - `depth` (integer, 0 = root)
   - `category` (PHYSICS, MATHEMATICS, COMPUTER_SCIENCE, etc.)
   - `description` (one sentence)
   - `prerequisites` (array of parent symbol_ids)
   - `dependents` (array of child symbol_ids)
   - `status` (ESTABLISHED, CONSENSUS, THEORETICAL, SPECULATIVE, GAP)
   - `confidence` (0.0-1.0)
   - `metadata` with scientific_basis, vector_signature, provenance, etc.

3. Add edges in the `edges` array:
   - `source` and `target` symbol_ids
   - `relation_type` (IS_A, PART_OF, REQUIRES, ENABLES, COMPOSED_OF, HAS_COMPONENT, ANALOGOUS_TO, ISOMORPHIC_TO, ALIGNMENT, VERSION_MISMATCH, CONFLICT, PRECEDES, EVOLVES_INTO, SUPERSEDES, SPECULATIVE_LINK)
   - `confidence` (0.0-1.0)
   - `evidence` (text description)
   - `provenance` (source of this relation)

## 🧪 Testing

Run the test suite:
```bash
# Run Python tests
python scripts/testing/update_test_cache.py --status --suite-name neuralese-all
python scripts/test_pipeline.py
python scripts/test_free_models.py --output results.json
```

## 📦 Building

1. Open in Unity 2022.3 LTS+
2. File → Build Settings
3. Add `Scenes/MainScene` to Scenes In Build
4. Build for target platform (Windows, Mac, Linux, WebGL)

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## 📞 Support

- GitHub Issues: https://github.com/ezixen/neuralese/issues
- Discussions: https://github.com/ezixen/neuralese/discussions

---

**Built with curiosity** by the Neuralese ULL team.  
**Repository**: https://github.com/ezixen/neuralese  
**License**: MIT