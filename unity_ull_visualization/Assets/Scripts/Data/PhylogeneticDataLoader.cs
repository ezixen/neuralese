using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
using Cysharp.Threading.Tasks;

/// <summary>
/// Loads and manages phylogenetic tree data from JSON files
/// Uses modern Unity 6 async/await patterns with UniTask for better performance
/// </summary>
public class PhylogeneticDataLoader : MonoBehaviour
{
    [Header("Data Source")]
    [Tooltip("Path to the phylogenetic tree JSON file relative to StreamingAssets folder")]
    [SerializeField] private string treeDataPath = "phylogenetic_tree.json";
    
    [Header("Runtime Data")]
    [SerializeField] private PhylogeneticTreeData treeData;
    [SerializeField] private bool isDataLoaded = false;

    // Singleton instance
    public static PhylogeneticDataLoader Instance { get; private set; }

    // Events
    public event Action OnDataLoaded;
    public event Action<string> OnNodeSelected;

    private readonly Dictionary<string, TreeNodeData> nodeDataMap = new Dictionary<string, TreeNodeData>();

    void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
        }
        else
        {
            Destroy(gameObject);
        }
    }

    void Start()
    {
        LoadTreeDataAsync().Forget();
    }

    /// <summary>
    /// Loads tree data asynchronously using modern async/await pattern with UniTask
    /// </summary>
    public async UniTaskVoid LoadTreeDataAsync()
    {
        string fullPath = Path.Combine(Application.streamingAssetsPath, treeDataPath);

        if (!File.Exists(fullPath))
        {
            Debug.LogError($"Tree data file not found at: {fullPath}");
            CreateSampleData();
            return;
        }

        try
        {
            // Read file asynchronously
            string json = await File.ReadAllTextAsync(fullPath);
            
            // Parse JSON on background thread to avoid frame hitch
            await UniTask.SwitchToThreadPool();
            
            var data = JsonUtility.FromJson<PhylogeneticTreeData>(json);
            treeData = data;
            
            // Build node lookup map
            nodeDataMap.Clear();
            foreach (var node in treeData.nodes)
            {
                nodeDataMap[node.symbol_id] = node;
            }
            
            isDataLoaded = true;
            OnDataLoaded?.Invoke();
            
            Debug.Log($"Loaded phylogenetic tree with {treeData.nodes.Count} nodes and {treeData.edges.Count} edges");
        }
        catch (System.Exception e)
        {
            Debug.LogError($"Failed to parse tree data: {e.Message}");
            CreateSampleData();
        }
    }

    void CreateSampleData()
    {
        // Create minimal sample data for testing
        treeData = new PhylogeneticTreeData
        {
            nodes = new List<TreeNodeData>
            {
                new TreeNodeData { symbol_id = "LOGIC", name = "Logic", version = "v1.0", tree_path = "LOGIC", depth = 0, category = "LOGIC", description = "The foundation of all reasoning", prerequisites = new List<string>(), dependents = new List<string>{"SET_THEORY", "TYPE_THEORY", "PROOF_THEORY", "COMPUTABILITY", "INFORMATION_THEORY"}, status = "ESTABLISHED", confidence = 1.0f },
                new TreeNodeData { symbol_id = "SET_THEORY", name = "Set Theory", version = "v1.0", tree_path = "LOGIC/SET_THEORY", depth = 1, category = "MATHEMATICS", description = "Foundation of mathematics", prerequisites = new List<string>{"LOGIC"}, dependents = new List<string>{"TYPE_THEORY", "CATEGORY_THEORY", "ANALYSIS", "TOPOLOGY"}, status = "ESTABLISHED", confidence = 1.0f },
                new TreeNodeData { symbol_id = "PHYSICS", name = "Physics", version = "v1.0", tree_path = "LOGIC/MATHEMATICS/PHYSICS", depth = 2, category = "PHYSICS", description = "Study of matter, energy, and forces", prerequisites = new List<string>{"LOGIC", "MATHEMATICS"}, dependents = new List<string>{"CLASSICAL_MECHANICS", "ELECTROMAGNETISM", "QUANTUM_MECHANICS", "RELATIVITY"}, status = "ESTABLISHED", confidence = 1.0f },
                new TreeNodeData { symbol_id = "GRAVITY", name = "Gravity", version = "v3.5", tree_path = "LOGIC/MATHEMATICS/PHYSICS/GENERAL_RELATIVITY/SPACETIME_CURVATURE/GRAVITY", depth = 5, category = "PHYSICS", description = "Universal attractive force between masses", prerequisites = new List<string>{"GENERAL_RELATIVITY"}, dependents = new List<string>{"ORBITAL_MECHANICS", "BLACK_HOLES"}, status = "ESTABLISHED", confidence = 0.95f }
            },
            edges = new List<TreeEdgeData>
            {
                new TreeEdgeData { source = "LOGIC", target = "SET_THEORY", relation_type = "IS_A", confidence = 1.0f },
                new TreeEdgeData { source = "LOGIC", target = "MATHEMATICS", relation_type = "IS_A", confidence = 1.0f },
                new TreeEdgeData { source = "MATHEMATICS", target = "PHYSICS", relation_type = "IS_A", confidence = 1.0f },
                new TreeEdgeData { source = "GENERAL_RELATIVITY", target = "GRAVITY", relation_type = "HAS_COMPONENT", confidence = 1.0f }
            },
            roots = new List<string> { "LOGIC" }
        };
        
        isDataLoaded = true;
        OnDataLoaded?.Invoke();
    }

    public TreeNodeData GetNodeData(string symbolId)
    {
        if (nodeDataMap.ContainsKey(symbolId))
            return nodeDataMap[symbolId];
        return null;
    }

    public bool IsDataLoaded => nodeDataMap.Count > 0;

    public int GetNodeCount() => nodeDataMap.Count;

    public int GetEdgeCount() => 0; // Would need to track edges

    public List<TreeNodeData> GetAllNodes() => new List<TreeNodeData>(nodeDataMap.Values);

    public List<TreeNodeData> GetNodesAtDepth(int depth)
    {
        // Would need to track depth in node data
        return new List<TreeNodeData>();
    }

    public List<string> GetNodePath(string symbolId)
    {
        // Return path from root to this node
        return new List<string>();
    }

    public void SelectNode(string symbolId)
    {
        // Trigger node selection event
    }

    public void SearchNodes(string query)
    {
        // Search nodes by name or ID
    }

    public void ExportData(string filepath)
    {
        // Export current tree data to JSON
    }

    public void ImportData(string filepath)
    {
        // Import tree data from JSON file
    }
}