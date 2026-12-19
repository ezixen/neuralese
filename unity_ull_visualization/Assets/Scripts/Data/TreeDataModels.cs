using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Data models for the phylogenetic tree visualization
/// </summary>

[System.Serializable]
public class PhylogeneticTreeData
{
    public List<TreeNodeData> nodes = new List<TreeNodeData>();
    public List<TreeEdgeData> edges = new List<TreeEdgeData>();
    public List<string> roots = new List<string>();
}

[System.Serializable]
public class TreeNodeData
{
    public string symbol_id;
    public string name;
    public string version;
    public string tree_path;
    public int depth;
    public string category;
    public string description;
    public List<string> prerequisites = new List<string>();
    public List<string> dependents = new List<string>();
    public string status;
    public float confidence;
    public NodeMetadata metadata;
}

[System.Serializable]
public class NodeMetadata
{
    public string description;
    public ScientificBasis scientific_basis;
    public VectorSignature vector_signature;
    public string provenance;
    public float confidence;
    public List<string> dependencies;
    public List<string> related_symbols;
    public List<string> tags;
    public List<VersionHistoryEntry> version_history;
}

[System.Serializable]
public class ScientificBasis
{
    public string theory;
    public string formula;
    public List<string> references;
    public string evidence_level;
    public string domain;
    public List<string> assumptions;
    public List<string> limitations;
}

[System.Serializable]
public class VectorSignature
{
    public float mean_activation;
    public float std_activation;
    public float sparsity;
    public List<int> top_dimensions;
    public List<float> cosine_similarity_ref;
    public List<int> layer_range;
    public string position_pattern;
}

[System.Serializable]
public class VersionHistoryEntry
{
    public string version;
    public string changes;
    public string author;
    public string timestamp;
}

[System.Serializable]
public class TreeEdgeData
{
    public string source;
    public string target;
    public string relation_type;
    public float confidence;
    public string evidence;
    public string provenance;
    public bool bidirectional;
}

[System.Serializable]
public class PhylogeneticTreeData
{
    public List<TreeNodeData> nodes = new List<TreeNodeData>();
    public List<TreeEdgeData> edges = new List<TreeEdgeData>();
    public List<string> roots = new List<string>();
}

[System.Serializable]
public class TreeNodeData
{
    public string symbol_id;
    public string name;
    public string version;
    public string tree_path;
    public int depth;
    public string category;
    public string description;
    public List<string> prerequisites = new List<string>();
    public List<string> dependents = new List<string>();
    public string status;
    public float confidence;
    public NodeMetadata metadata;
}