"""Phylogenetic Vector Map — The ideal neuralese structure.

A hierarchical tree of logical dependencies representing the ideal neuralese:
logical, compositional, universal, and grounded in human scientific knowledge.
Each node is a ULL symbol with metadata, versioned, and positioned by logical prerequisites.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from collections import defaultdict, deque
from enum import Enum
import json
import logging

logger = logging.getLogger(__name__)


class NodeStatus(Enum):
    """Status of a node in the phylogenetic tree."""
    ESTABLISHED = "established"      # Well-established science, high confidence
    CONSENSUS = "consensus"          # Scientific consensus
    THEORETICAL = "theoretical"      # Strong theory, limited direct evidence
    SPECULATIVE = "speculative"      # Hypothesis, not yet confirmed
    GAP = "gap"                      # Known missing piece
    DEPRECATED = "deprecated"        # Superseded by newer understanding


@dataclass
class PhylogeneticNode:
    """
    A node in the phylogenetic vector map.
    
    Each node represents a logical concept with:
    - ULL symbol ID
    - Logical prerequisites (parent nodes)
    - Logical dependents (child nodes)
    - Status and confidence
    - Tree path for navigation
    """
    symbol_id: str
    name: str
    prerequisites: list[str] = field(default_factory=list)  # Parent symbol IDs
    dependents: list[str] = field(default_factory=list)     # Child symbol IDs
    status: NodeStatus = NodeStatus.ESTABLISHED
    confidence: float = 1.0
    tree_path: str = ""           # e.g., "LOGIC/PHYSICS/CLASSICAL_MECHANICS/GRAVITY"
    depth: int = 0                # Distance from root
    metadata: dict = field(default_factory=dict)            # Additional data
    
    def __post_init__(self):
        if isinstance(self.status, str):
            self.status = NodeStatus(self.status)
    
    def is_leaf(self) -> bool:
        return len(self.dependents) == 0
    
    def is_root(self) -> bool:
        return len(self.prerequisites) == 0
    
    def to_dict(self) -> dict:
        return {
            "symbol_id": self.symbol_id,
            "name": self.name,
            "prerequisites": self.prerequisites,
            "dependents": self.dependents,
            "status": self.status.value,
            "confidence": self.confidence,
            "tree_path": self.tree_path,
            "depth": self.depth,
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "PhylogeneticNode":
        return cls(
            symbol_id=data["symbol_id"],
            name=data["name"],
            prerequisites=data.get("prerequisites", []),
            dependents=data.get("dependents", []),
            status=NodeStatus(data.get("status", "established")),
            confidence=data.get("confidence", 1.0),
            tree_path=data.get("tree_path", ""),
            depth=data.get("depth", 0),
            metadata=data.get("metadata", {}),
        )


class PhylogeneticTree:
    """
    The Phylogenetic Vector Map — a DAG of logical dependencies.
    
    Represents the ideal neuralese structure where each concept's position
    is determined by its logical prerequisites. Enables:
    - Gap detection (missing prerequisites)
    - Logical consistency validation (no cycles)
    - Cross-model alignment via shared tree structure
    - Targeted evolution (reshape vectors to match tree)
    """
    
    def __init__(self):
        self.nodes: dict[str, PhylogeneticNode] = {}
        self._roots: list[str] = []
    
    def add_node(self, node: PhylogeneticNode) -> None:
        """Add a node to the tree."""
        self.nodes[node.symbol_id] = node
        # Update dependents' prerequisite lists
        for prereq_id in node.prerequisites:
            if prereq_id in self.nodes:
                if node.symbol_id not in self.nodes[prereq_id].dependents:
                    self.nodes[prereq_id].dependents.append(node.symbol_id)
        # Update roots
        self._recompute_roots()
    
    def add_edge(self, parent_id: str, child_id: str) -> None:
        """Add a prerequisite relationship (parent -> child)."""
        if parent_id not in self.nodes or child_id not in self.nodes:
            raise ValueError(f"Both nodes must exist: {parent_id}, {child_id}")
        
        if child_id not in self.nodes[parent_id].dependents:
            self.nodes[parent_id].dependents.append(child_id)
        if parent_id not in self.nodes[child_id].prerequisites:
            self.nodes[child_id].prerequisites.append(parent_id)
        
        self._recompute_roots()
        self._recompute_depths_and_paths()
    
    def _recompute_roots(self) -> None:
        """Find all root nodes (no prerequisites)."""
        self._roots = [nid for nid, node in self.nodes.items() if node.is_root()]
    
    def _recompute_depths_and_paths(self) -> None:
        """Recompute depth and tree_path for all nodes via topological sort."""
        # First, check for missing prerequisites
        all_ids = set(self.nodes.keys())
        for node in self.nodes.values():
            for prereq in node.prerequisites:
                if prereq not in all_ids:
                    logger.warning("Missing prerequisite %s for %s", prereq, node.symbol_id)

        # Topological sort - only consider edges where both nodes exist
        in_degree: dict[str, int] = defaultdict(int)
        for node in self.nodes.values():
            for prereq in node.prerequisites:
                if prereq in self.nodes:  # Only count existing prerequisites
                    in_degree[node.symbol_id] += 1

        # Initialize queue with nodes that have no prerequisites (or only missing ones)
        queue: deque[str] = deque([nid for nid in self.nodes if in_degree[nid] == 0])
        topo_order = []

        while queue:
            nid = queue.popleft()
            topo_order.append(nid)
            for child_id in self.nodes[nid].dependents:
                if child_id in self.nodes and child_id in in_degree:
                    in_degree[child_id] -= 1
                    if in_degree[child_id] == 0:
                        queue.append(child_id)

        if len(topo_order) != len(self.nodes):
            # Debug: find the cycle
            remaining = set(self.nodes.keys()) - set(topo_order)
            logger.warning("Cycle detected! Remaining nodes: %s", remaining)
            for nid in remaining:
                node = self.nodes[nid]
                logger.warning("  %s: prereqs=%s, dependents=%s", nid, node.prerequisites, node.dependents)
            raise ValueError("Cycle detected in phylogenetic tree!")

        # Compute depths and paths using longest path from root
        for nid in topo_order:
            node = self.nodes[nid]
            if node.is_root():
                node.depth = 0
                node.tree_path = node.symbol_id
            else:
                # Find the deepest existing parent for deterministic depth/path
                existing_parents = [p for p in node.prerequisites if p in self.nodes]
                if existing_parents:
                    parent_id = max(existing_parents, key=lambda p: self.nodes[p].depth)
                    parent = self.nodes[parent_id]
                    node.depth = parent.depth + 1
                    node.tree_path = f"{parent.tree_path}/{node.symbol_id}"
                else:
                    node.depth = 0
                    node.tree_path = node.symbol_id
    
    def validate(self) -> list[str]:
        """Validate tree structure. Returns list of issues."""
        issues = []
        
        # Check for cycles
        try:
            self._recompute_depths_and_paths()
        except ValueError as e:
            issues.append(f"Cycle detected: {e}")
        
        # Check for missing prerequisites
        for node in self.nodes.values():
            for prereq_id in node.prerequisites:
                if prereq_id not in self.nodes:
                    issues.append(f"Missing prerequisite: {node.symbol_id} -> {prereq_id}")
        
        # Check for orphaned nodes (not connected to any root)
        connected: set[str] = set()
        for root_id in self._roots:
            self._collect_connected(root_id, connected)
        
        for nid in self.nodes:
            if nid not in connected:
                issues.append(f"Orphaned node (not connected to root): {nid}")
        
        return issues
    
    def _collect_connected(self, nid: str, connected: set) -> None:
        """Collect all nodes reachable from nid."""
        if nid in connected:
            return
        if nid not in self.nodes:
            return
        connected.add(nid)
        for child_id in self.nodes[nid].dependents:
            if child_id in self.nodes:
                self._collect_connected(child_id, connected)
    
    def get_gaps(self, target_symbol_id: str) -> list[str]:
        """Find missing prerequisites for a target symbol."""
        if target_symbol_id not in self.nodes:
            return [f"Target {target_symbol_id} not in tree"]
        
        gaps = []
        target = self.nodes[target_symbol_id]
        for prereq_id in target.prerequisites:
            if prereq_id not in self.nodes:
                gaps.append(prereq_id)
            else:
                prereq = self.nodes[prereq_id]
                if prereq.status == NodeStatus.GAP:
                    gaps.append(prereq_id)
        return gaps
    
    def get_missing_branches(self, model_symbols: set[str]) -> list[str]:
        """Find branches in the tree that a model is missing."""
        missing = []
        for node in self.nodes.values():
            if node.symbol_id not in model_symbols:
                # Check if any prerequisite is present (partial coverage)
                has_prereq = any(p in model_symbols for p in node.prerequisites)
                if has_prereq or node.is_root():
                    missing.append(node.symbol_id)
        return missing
    
    def get_subtree(self, root_id: str) -> "PhylogeneticTree":
        """Extract subtree rooted at root_id."""
        subtree = PhylogeneticTree()
        self._copy_subtree(root_id, subtree)
        subtree._recompute_roots()
        subtree._recompute_depths_and_paths()
        return subtree
    
    def _copy_subtree(self, nid: str, subtree: "PhylogeneticTree") -> None:
        if nid in subtree.nodes:
            return
        node = self.nodes[nid]
        subtree.add_node(PhylogeneticNode(
            symbol_id=node.symbol_id,
            name=node.name,
            prerequisites=node.prerequisites.copy(),
            dependents=node.dependents.copy(),
            status=node.status,
            confidence=node.confidence,
            tree_path=node.tree_path,
            depth=node.depth,
            metadata=node.metadata.copy(),
        ))
        for child_id in node.dependents:
            self._copy_subtree(child_id, subtree)
    
    def topological_order(self) -> list[str]:
        """Return nodes in topological order (prerequisites before dependents)."""
        in_degree: dict[str, int] = defaultdict(int)
        for node in self.nodes.values():
            for prereq in node.prerequisites:
                if prereq in self.nodes:  # Only count existing prerequisites
                    in_degree[node.symbol_id] += 1

        # Validate missing prerequisites explicitly
        missing_prereqs = []
        for node in self.nodes.values():
            for prereq in node.prerequisites:
                if prereq not in self.nodes:
                    missing_prereqs.append(f"{node.symbol_id} -> {prereq}")
        if missing_prereqs:
            logger.warning("Missing prerequisites: %s", ", ".join(missing_prereqs))

        queue: deque[str] = deque([nid for nid in self.nodes if in_degree[nid] == 0])
        order = []

        while queue:
            nid = queue.popleft()
            order.append(nid)
            for child_id in self.nodes[nid].dependents:
                if child_id in self.nodes and child_id in in_degree:
                    in_degree[child_id] -= 1
                    if in_degree[child_id] == 0:
                        queue.append(child_id)

        return order
    
    def to_dict(self) -> dict:
        return {
            "nodes": {nid: node.to_dict() for nid, node in self.nodes.items()},
            "roots": self._roots,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "PhylogeneticTree":
        tree = cls()
        for nid, node_data in data.get("nodes", {}).items():
            tree.add_node(PhylogeneticNode.from_dict(node_data))
        tree._roots = data.get("roots", [])
        tree._recompute_depths_and_paths()
        return tree
    
    def save(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load(cls, filepath: str) -> "PhylogeneticTree":
        with open(filepath, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))


def build_core_phylogenetic_tree() -> PhylogeneticTree:
    """Build a minimal, verified acyclic core phylogenetic tree.
    
    This is a minimal, verified DAG covering the essential concepts for ULL.
    More nodes can be added incrementally after validation.
    """
    tree = PhylogeneticTree()
    
    # Define a minimal, verified acyclic core (NO DUPLICATES)
    # Using a dict to ensure uniqueness
    core_nodes_dict = {
        # Root layer
        "LOGIC": ("Logic", [], "The foundation of all reasoning"),
        "SET_THEORY": ("Set Theory", ["LOGIC"], "Foundation of mathematics"),
        "TYPE_THEORY": ("Type Theory", ["LOGIC", "SET_THEORY"], "Foundation of programming languages"),
        "PROOF_THEORY": ("Proof Theory", ["LOGIC"], "Formal proofs and verification"),
        "COMPUTABILITY": ("Computability Theory", ["LOGIC", "PROOF_THEORY"], "What can be computed"),
        "COMPLEXITY_THEORY": ("Complexity Theory", ["COMPUTABILITY"], "Resource-bounded computation"),
        "INFORMATION_THEORY": ("Information Theory", ["LOGIC", "PROOF_THEORY"], "Entropy, compression, communication"),
        "ENTROPY": ("Entropy", ["INFORMATION_THEORY"], "Measure of uncertainty"),
        "COMPRESSION": ("Compression", ["INFORMATION_THEORY", "ENTROPY"], "Efficient representation"),
        
        # Mathematics
        "MATHEMATICS": ("Mathematics", ["LOGIC", "SET_THEORY"], "Abstract structures and patterns"),
        "ANALYSIS": ("Mathematical Analysis", ["MATHEMATICS", "SET_THEORY"], "Limits, continuity, convergence"),
        "CALCULUS": ("Calculus", ["MATHEMATICS", "ANALYSIS"], "Rates of change and accumulation"),
        "LINEAR_ALGEBRA": ("Linear Algebra", ["MATHEMATICS", "SET_THEORY"], "Vector spaces and linear maps"),
        "PROBABILITY_THEORY": ("Probability Theory", ["ANALYSIS", "SET_THEORY"], "Mathematical foundations of probability"),
        "STATISTICS": ("Statistics", ["PROBABILITY_THEORY", "MATHEMATICS"], "Data analysis and inference"),
        "OPTIMIZATION": ("Optimization", ["CALCULUS", "LINEAR_ALGEBRA"], "Finding optimal solutions"),

        # Physics
        "PHYSICS": ("Physics", ["LOGIC", "MATHEMATICS"], "Study of matter, energy, and forces"),
        "CLASSICAL_MECHANICS": ("Classical Mechanics", ["PHYSICS", "CALCULUS"], "Motion of macroscopic objects"),
        "NEWTONIAN_GRAVITY": ("Newtonian Gravity", ["CLASSICAL_MECHANICS"], "Universal gravitation as force"),
        "ORBITAL_MECHANICS": ("Orbital Mechanics", ["NEWTONIAN_GRAVITY", "CLASSICAL_MECHANICS"], "Motion under gravity"),
        "LAGRANGIAN_MECHANICS": ("Lagrangian Mechanics", ["CLASSICAL_MECHANICS", "CALCULUS"], "Variational principles"),
        "HAMILTONIAN_MECHANICS": ("Hamiltonian Mechanics", ["LAGRANGIAN_MECHANICS"], "Phase space formulation"),
        
        "ELECTROMAGNETISM": ("Electromagnetism", ["PHYSICS", "CALCULUS"], "Electric and magnetic fields"),
        "MAXWELL_EQUATIONS": ("Maxwell's Equations", ["ELECTROMAGNETISM"], "Foundation of electromagnetism"),
        "ELECTROSTATICS": ("Electrostatics", ["MAXWELL_EQUATIONS"], "Static electric fields"),
        "MAGNETOSTATICS": ("Magnetostatics", ["MAXWELL_EQUATIONS"], "Static magnetic fields"),
        "ELECTRODYNAMICS": ("Electrodynamics", ["MAXWELL_EQUATIONS"], "Time-varying fields"),
        
        "SPECIAL_RELATIVITY": ("Special Relativity", ["PHYSICS", "ELECTROMAGNETISM"], "Invariant spacetime interval"),
        "LORENTZ_TRANSFORMATIONS": ("Lorentz Transformations", ["SPECIAL_RELATIVITY"], "Spacetime coordinate changes"),
        "GENERAL_RELATIVITY": ("General Relativity", ["PHYSICS"], "Gravity as spacetime curvature"),
        "SPACETIME_CURVATURE": ("Spacetime Curvature", ["GENERAL_RELATIVITY"], "Geometric gravity"),
        "METRIC_TENSOR": ("Metric Tensor", ["GENERAL_RELATIVITY"], "Spacetime geometry"),
        "STRESS_ENERGY_TENSOR": ("Stress-Energy Tensor", ["GENERAL_RELATIVITY"], "Source of curvature"),
        "EINSTEIN_FIELD_EQUATIONS": ("Einstein Field Equations", ["GENERAL_RELATIVITY", "METRIC_TENSOR"], "G_μν = 8πG T_μν"),
        "BLACK_HOLES": ("Black Holes", ["GENERAL_RELATIVITY"], "Gravitational collapse"),
        "EVENT_HORIZON": ("Event Horizon", ["BLACK_HOLES"], "Boundary of no return"),
        "SINGULARITY": ("Singularity", ["BLACK_HOLES"], "Breakdown of physics"),
        
        "QUANTUM_MECHANICS": ("Quantum Mechanics", ["PHYSICS", "LINEAR_ALGEBRA"], "Quantum behavior of matter"),
        "WAVE_FUNCTION": ("Wave Function", ["QUANTUM_MECHANICS"], "Quantum state representation"),
        "SCHRODINGER_EQUATION": ("Schrödinger Equation", ["QUANTUM_MECHANICS"], "Time evolution of quantum states"),
        "QUANTUM_ENTANGLEMENT": ("Quantum Entanglement", ["QUANTUM_MECHANICS"], "Non-local correlations"),
        "BELL_INEQUALITIES": ("Bell Inequalities", ["QUANTUM_MECHANICS"], "Tests of local realism"),
        "QUANTUM_FIELD_THEORY": ("Quantum Field Theory", ["QUANTUM_MECHANICS", "SPECIAL_RELATIVITY"], "Relativistic quantum theory"),
        "STANDARD_MODEL": ("Standard Model", ["QUANTUM_FIELD_THEORY"], "Particle physics framework"),
        
        # Computer Science
        "COMPUTER_SCIENCE": ("Computer Science", ["LOGIC", "MATHEMATICS", "INFORMATION_THEORY"], "Computation and information"),
        "ALGORITHMS": ("Algorithms", ["COMPUTER_SCIENCE", "COMPLEXITY_THEORY"], "Step-by-step procedures"),
        "DATA_STRUCTURES": ("Data Structures", ["ALGORITHMS", "COMPUTER_SCIENCE"], "Organizing data"),
        
        "TYPE_SYSTEMS": ("Type Systems", ["COMPUTER_SCIENCE", "TYPE_THEORY", "LOGIC"], "Static program verification"),
        "PROGRAMMING_LANGUAGES": ("Programming Languages", ["TYPE_SYSTEMS"], "Formal languages for computation"),
        "COMPILERS": ("Compilers", ["PROGRAMMING_LANGUAGES", "ALGORITHMS"], "Translation to machine code"),
        
        "MACHINE_LEARNING": ("Machine Learning", ["COMPUTER_SCIENCE", "STATISTICS", "OPTIMIZATION"], "Learning from data"),
        "NEURAL_NETWORKS": ("Neural Networks", ["MACHINE_LEARNING", "LINEAR_ALGEBRA", "OPTIMIZATION"], "Distributed representations"),
        "ATTENTION_MECHANISM": ("Attention Mechanism", ["NEURAL_NETWORKS"], "Dynamic weighting"),
        "TRANSFORMERS": ("Transformers", ["NEURAL_NETWORKS", "ATTENTION_MECHANISM"], "Sequence modeling with attention"),
        "SUPERPOSITION": ("Superposition", ["NEURAL_NETWORKS"], "More features than neurons"),
        "POLYSEMANTICITY": ("Polysemanticity", ["SUPERPOSITION"], "One neuron, many concepts"),
        "MONOSEMANTICITY": ("Monosemanticity", ["INTERPRETABILITY"], "One feature, one concept"),
        "SPARSE_AUTOENCODERS": ("Sparse Autoencoders", ["MACHINE_LEARNING", "INTERPRETABILITY"], "Feature extraction"),
        "FEATURE_EXTRACTION": ("Feature Extraction", ["SPARSE_AUTOENCODERS"], "Monosemantic directions"),
        "INTERPRETABILITY": ("Interpretability", ["MACHINE_LEARNING"], "Understanding model internals"),
        "REPRESENTATION_ENGINEERING": ("Representation Engineering", ["INTERPRETABILITY"], "Top-down transparency"),
        "STEERING": ("Activation Steering", ["REPRESENTATION_ENGINEERING"], "Control model behavior"),
        "SAFETY": ("Safety", ["LOGIC", "COMPUTER_SCIENCE"], "AI safety, alignment, and control"),
        "ALIGNMENT": ("Alignment", ["MACHINE_LEARNING", "SAFETY"], "Model goals match human values"),
        
        # Neuralese-specific
        "NEURALESE": ("Neuralese", ["MACHINE_LEARNING", "TRANSFORMERS"], "Internal representation language"),
        "UNIFIED_LOGIC_LAYER": ("Unified Logic Layer", ["NEURALESE"], "Shared semantic layer"),
        "SYMBOL": ("ULL Symbol", ["UNIFIED_LOGIC_LAYER"], "Kanji-like concept representation"),
        "METADATA": ("ULL Metadata", ["UNIFIED_LOGIC_LAYER"], "Why/what layer"),
        "RELATION": ("ULL Relation", ["UNIFIED_LOGIC_LAYER"], "Links between symbols"),
        "PHYLOGENETIC_TREE": ("Phylogenetic Tree", ["UNIFIED_LOGIC_LAYER"], "Logical dependency tree"),
        "PHYLOGENETIC_VECTOR_MAP": ("Phylogenetic Vector Map", ["UNIFIED_LOGIC_LAYER", "PHYLOGENETIC_TREE"], "Ideal neuralese structure"),
    }
    
    # Add all nodes (dict ensures uniqueness)
    for symbol_id, (name, prereqs, desc) in core_nodes_dict.items():
        node = PhylogeneticNode(
            symbol_id=symbol_id,
            name=name,
            prerequisites=prereqs,
            dependents=[],  # Will be computed after all nodes added
            status=NodeStatus.ESTABLISHED,
            confidence=0.95,
            metadata={"description": desc},
        )
        tree.add_node(node)
    
    # Second pass: compute dependents for all nodes based on prerequisites
    for node in tree.nodes.values():
        for prereq_id in node.prerequisites:
            if prereq_id in tree.nodes:
                if node.symbol_id not in tree.nodes[prereq_id].dependents:
                    tree.nodes[prereq_id].dependents.append(node.symbol_id)
    
    # Recompute depths and paths
    tree._recompute_depths_and_paths()
    
    return tree


def save_phylogenetic_tree(tree: PhylogeneticTree, filepath: str) -> None:
    tree.save(filepath)


def load_phylogenetic_tree(filepath: str) -> PhylogeneticTree:
    return PhylogeneticTree.load(filepath)
