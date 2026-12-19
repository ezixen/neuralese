using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;

/// <summary>
/// Loads and parses the phylogenetic tree data from JSON
/// </summary>
public class PhylogeneticTreeLoader : MonoBehaviour
{
    [Header("Data Source")]
    [Tooltip("Path to the phylogenetic tree JSON file relative to StreamingAssets folder")]
    public string treeDataPath = "phylogenetic_tree.json";
    
    [Header("Visualization Settings")]
    public float nodeScale = 0.5f;
    public float edgeWidth = 0.02f;
    public float nodeSpacing = 2.0f;
    public float layerHeight = 3.0f;
    
    [Header("Visual Settings")]
    public Material nodeMaterial;
    public Material edgeMaterial;
    public Material highlightedNodeMaterial;
    public Material highlightedEdgeMaterial;
    public Gradient depthColorGradient;
    
    [Header("Camera Settings")]
    public Camera mainCamera;
    public float cameraDistance = 50f;
    public float cameraSpeed = 10f;
    public float zoomSpeed = 5f;
    
    private PhylogeneticTreeData treeData;
    private Dictionary<string, GameObject> nodeObjects = new Dictionary<string, GameObject>();
    private Dictionary<string, LineRenderer> edgeRenderers = new Dictionary<string, LineRenderer>();
    private Dictionary<string, TreeNodeData> nodeDataMap = new Dictionary<string, TreeNodeData>();
    
    // Camera control
    private float currentDistance;
    private Vector3 targetPosition;
    private Quaternion targetRotation;
    private bool isDragging = false;
    private Vector3 lastMousePosition;
    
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
    
    void Start()
    {
        LoadTreeData();
        BuildTreeVisualization();
        SetupCamera();
    }
    
    void Update()
    {
        HandleCameraControls();
        UpdateNodeHighlighting();
    }
    
    void LoadTreeData()
    {
        string fullPath = Path.Combine(Application.streamingAssetsPath, treeDataPath);
        
        if (!File.Exists(fullPath))
        {
            Debug.LogError($"Tree data file not found at: {fullPath}");
            CreateSampleData();
            return;
        }
        
        string json = File.ReadAllText(fullPath);
        treeData = JsonUtility.FromJson<PhylogeneticTreeData>(json);
        
        // Build node lookup map
        foreach (var node in treeData.nodes)
        {
            nodeDataMap[node.symbol_id] = node;
        }
        
        Debug.Log($"Loaded phylogenetic tree with {treeData.nodes.Count} nodes and {treeData.edges.Count} edges");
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
    }
    
    void BuildTreeVisualization()
    {
        if (treeData == null) return;
        
        // Clear existing objects
        ClearVisualization();
        
        // Calculate positions for all nodes
        CalculateNodePositions();
        
        // Create node objects
        CreateNodeObjects();
        
        // Create edges
        CreateEdges();
        
        // Center camera on tree
        CenterCameraOnTree();
    }
    
    void CalculateNodePositions()
    {
        // Use a hierarchical layout algorithm
        // Group nodes by depth
        Dictionary<int, List<TreeNodeData>> nodesByDepth = new Dictionary<int, List<TreeNodeData>>();
        int maxDepth = 0;
        
        foreach (var node in treeData.nodes)
        {
            if (!nodeDataMap.ContainsKey(node.symbol_id))
                nodeDataMap[node.symbol_id] = node;
            
            if (!nodeDataMap.ContainsKey(node.symbol_id))
                nodeDataMap[node.symbol_id] = node;
                
            if (!nodesByDepth.ContainsKey(node.depth))
                nodesByDepth[node.depth] = new List<TreeNodeData>();
            
            nodesByDepth[node.depth].Add(node);
            maxDepth = Mathf.Max(maxDepth, node.depth);
        }
        
        // Position nodes in a radial layout around the root
        float angleStep = 360f / Mathf.Max(1, treeData.nodes.Count);
        
        foreach (var depthPair in nodesByDepth)
        {
            int depth = depthPair.Key;
            List<TreeNodeData> nodesAtDepth = depthPair.Value;
            float radius = depth * nodeSpacing * 2f;
            float y = -depth * layerHeight;
            
            for (int i = 0; i < nodesAtDepth.Count; i++)
            {
                float angle = (360f / nodesAtDepth.Count) * i * Mathf.Deg2Rad;
                float x = radius * Mathf.Cos(angle);
                float z = radius * Mathf.Sin(angle);
                
                TreeNodeData node = nodesAtDepth[i];
                nodeDataMap[node.symbol_id].depth = depth;
                // Store calculated position in a temporary field or use a separate dictionary
            }
        }
    }
    
    void CreateNodeObjects()
    {
        foreach (var node in treeData.nodes)
        {
            GameObject nodeObj = CreateNodeObject(node);
            nodeObjects[node.symbol_id] = nodeObj;
        }
    }
    
    GameObject CreateNodeObject(TreeNodeData node)
    {
        GameObject nodeObj = new GameObject($"Node_{node.symbol_id}");
        nodeObj.transform.parent = transform;
        
        // Position will be set by layout algorithm
        nodeObj.transform.localPosition = CalculateNodePosition(node);
        
        // Create visual representation
        GameObject sphere = GameObject.CreatePrimitive(PrimitiveType.Sphere);
        sphere.transform.SetParent(nodeObj.transform);
        sphere.transform.localScale = Vector3.one * nodeScale;
        sphere.transform.localPosition = Vector3.zero;
        
        // Set material based on depth/category
        Renderer renderer = sphere.GetComponent<Renderer>();
        if (nodeMaterial != null)
        {
            Material mat = new Material(nodeMaterial);
            // Color by depth using gradient
            if (depthColorGradient != null)
            {
                float t = Mathf.Clamp01((float)treeData.nodes.Find(n => n.symbol_id == node.symbol_id).depth / 10f);
                mat.color = depthColorGradient.Evaluate(t);
            }
            renderer.material = mat;
        }
        
        // Add label
        GameObject labelObj = new GameObject("Label");
        labelObj.transform.SetParent(nodeObj.transform);
        labelObj.transform.localPosition = new Vector3(0, nodeScale * 1.5f, 0);
        
        TextMesh textMesh = labelObj.AddComponent<TextMesh>();
        textMesh.text = node.name;
        textMesh.fontSize = 24;
        textMesh.color = Color.white;
        textMesh.alignment = TextAlignment.Center;
        textMesh.anchor = TextAnchor.MiddleCenter;
        textMesh.characterSize = 0.1f;
        
        // Add click handler
        NodeClickHandler clickHandler = nodeObj.AddComponent<NodeClickHandler>();
        clickHandler.nodeId = node.symbol_id;
        clickHandler.treeLoader = this;
        
        // Add collider for clicking
        SphereCollider collider = sphere.AddComponent<SphereCollider>();
        collider.isTrigger = true;
        
        return nodeObj;
    }
    
    Vector3 CalculateNodePosition(TreeNodeData node)
    {
        // Simple radial layout based on depth and index
        int depth = node.depth;
        float radius = node.depth * nodeSpacing * 2f;
        float y = -node.depth * layerHeight;
        
        // Find index among siblings
        int siblingIndex = 0;
        int siblingCount = 1;
        
        // Find siblings (nodes with same prerequisites)
        var siblings = treeData.nodes.FindAll(n => 
            n.prerequisites.SequenceEqual(treeData.nodes.Find(n => n.symbol_id == treeData.nodes.Find(n => n.symbol_id == "LOGIC").symbol_id).prerequisites));
        
        // Simplified: just use a hash of the symbol_id for consistent positioning
        int hash = node.symbol_id.GetHashCode();
        float angle = (hash % 360) * Mathf.Deg2Rad;
        float radius = node.depth * nodeSpacing * 2f;
        
        float x = radius * Mathf.Cos(angle);
        float z = radius * Mathf.Sin(angle);
        float y = -node.depth * layerHeight;
        
        return new Vector3(x, y, 0);
    }
    
    void CreateEdges()
    {
        foreach (var edge in treeData.edges)
        {
            if (nodeObjects.ContainsKey(edge.source) && nodeObjects.ContainsKey(edge.target))
            {
                CreateEdge(edge);
            }
        }
    }
    
    void CreateEdge(TreeEdgeData edge)
    {
        GameObject sourceObj = nodeObjects[edge.source];
        GameObject targetObj = nodeObjects[edge.target];
        
        GameObject edgeObj = new GameObject($"Edge_{edge.source}_to_{edge.target}");
        edgeObj.transform.parent = transform;
        
        LineRenderer lineRenderer = edgeObj.AddComponent<LineRenderer>();
        lineRenderer.material = edgeMaterial != null ? edgeMaterial : new Material(Shader.Find("Sprites/Default"));
        lineRenderer.startWidth = edgeWidth;
        lineRenderer.endWidth = edgeWidth;
        lineRenderer.positionCount = 2;
        
        Vector3 startPos = nodeObjects[edge.source].transform.position;
        Vector3 endPos = nodeObjects[edge.target].transform.position;
        
        lineRenderer.SetPosition(0, startPos);
        lineRenderer.SetPosition(1, endPos);
        
        // Color by relation type
        Color edgeColor = GetRelationColor(edge.relation_type);
        lineRenderer.startColor = edgeColor;
        lineRenderer.endColor = edgeColor;
        
        edgeRenderers[$"{edge.source}->{edge.target}"] = lineRenderer;
        
        // Add edge info component
        EdgeInfo edgeInfo = edgeObj.AddComponent<EdgeInfo>();
        edgeInfo.edgeData = edge;
    }
    
    Color GetRelationColor(string relationType)
    {
        switch (relationType)
        {
            case "IS_A": return Color.blue;
            case "PART_OF": return Color.green;
            case "REQUIRES": return Color.red;
            case "ENABLES": return Color.cyan;
            case "COMPOSED_OF": return Color.magenta;
            case "HAS_COMPONENT": return Color.yellow;
            case "INVERSE_OF": return Color.gray;
            case "PROPORTIONAL_TO": return Color.orange;
            case "INVERSE_SQUARE": return Color.red;
            case "ANALOGOUS_TO": return Color.magenta;
            case "ISOMORPHIC_TO": return Color.blue;
            case "ALIGNMENT": return Color.green;
            case "VERSION_MISMATCH": return Color.red;
            case "CONFLICT": return Color.red;
            case "PRECEDES": return Color.blue;
            case "EVOLVES_INTO": return Color.green;
            case "SUPERSEDES": return Color.red;
            case "SPECULATIVE_LINK": return Color.gray;
            default: return Color.white;
        }
    }
    
    void CenterCameraOnTree()
    {
        if (mainCamera == null) mainCamera = Camera.main;
        if (mainCamera == null) return;
        
        // Calculate bounds of all nodes
        Bounds bounds = new Bounds();
        bool first = true;
        
        foreach (var nodeObj in nodeObjects.Values)
        {
            Renderer renderer = nodeObj.GetComponentInChildren<Renderer>();
            if (renderer != null)
            {
                if (first)
                {
                    bounds = renderer.bounds;
                    first = false;
                }
                else
                {
                    bounds.Encapsulate(renderer.bounds);
                }
            }
        }
        
        if (!first)
        {
            Vector3 center = bounds.center;
            float maxSize = Mathf.Max(bounds.size.x, bounds.size.y, bounds.size.z);
            currentDistance = maxSize * 1.5f;
            targetPosition = center;
            targetRotation = Quaternion.LookRotation(Vector3.forward, Vector3.up);
            
            mainCamera.transform.position = targetPosition - mainCamera.transform.forward * currentDistance;
            mainCamera.transform.rotation = targetRotation;
        }
    }
    
    void HandleCameraControls()
    {
        if (mainCamera == null) return;
        
        // Mouse drag to rotate
        if (Input.GetMouseButtonDown(0))
        {
            isDragging = true;
            lastMousePosition = Input.mousePosition;
        }
        else if (Input.GetMouseButtonUp(0))
        {
            isDragging = false;
        }
        
        if (isDragging)
        {
            Vector3 delta = Input.mousePosition - lastMousePosition;
            float rotationX = delta.y * 0.5f;
            float rotationY = -delta.x * 0.5f;
            
            targetRotation *= Quaternion.Euler(rotationX, rotationY, 0);
            lastMousePosition = Input.mousePosition;
        }
        
        // Scroll to zoom
        float scroll = Input.GetAxis("Mouse ScrollWheel");
        if (scroll != 0)
        {
            currentDistance = Mathf.Clamp(currentDistance - scroll * zoomSpeed, 5f, 200f);
        }
        
        // Smooth camera movement
        mainCamera.transform.position = Vector3.Lerp(mainCamera.transform.position, targetPosition - mainCamera.transform.forward * currentDistance, Time.deltaTime * cameraSpeed);
        mainCamera.transform.rotation = Quaternion.Slerp(mainCamera.transform.rotation, targetRotation, Time.deltaTime * cameraSpeed);
    }
    
    void UpdateNodeHighlighting()
    {
        // Highlight node under mouse
        if (mainCamera == null) return;
        
        Ray ray = mainCamera.ScreenPointToRay(Input.mousePosition);
        RaycastHit hit;
        
        if (Physics.Raycast(ray, out hit, 1000f))
        {
            NodeClickHandler handler = hit.collider.GetComponent<NodeClickHandler>();
            if (handler != null)
            {
                HighlightNode(handler.nodeId);
            }
        }
    }
    
    public void HighlightNode(string nodeId)
    {
        // Reset all nodes
        foreach (var kvp in nodeObjects)
        {
            Renderer renderer = kvp.Value.GetComponentInChildren<Renderer>();
            if (renderer != null && kvp.Key != "LOGIC") // Don't unhighlight root
            {
                renderer.material = nodeMaterial;
            }
        }
        
        // Highlight selected node
        if (nodeObjects.ContainsKey(nodeId))
        {
            Renderer renderer = nodeObjects[nodeId].GetComponentInChildren<Renderer>();
            if (renderer != null && highlightedNodeMaterial != null)
            {
                renderer.material = highlightedNodeMaterial;
            }
            
            // Show node info in UI
            ShowNodeInfo(nodeId);
        }
    }
    
    void ShowNodeInfo(string nodeId)
    {
        if (!nodeDataMap.ContainsKey(nodeId)) return;
        
        TreeNodeData node = nodeDataMap[nodeId];
        
        // Update UI panel with node info
        // This would update a UI panel with symbol details
        Debug.Log($"Node selected: {node.symbol_id} - {node.name}");
    }
    
    public void ShowNodeDetails(string nodeId)
    {
        if (!nodeDataMap.ContainsKey(nodeId)) return;
        
        TreeNodeData node = nodeDataMap[nodeId];
        
        // This would open a detailed panel
        Debug.Log($"Showing details for {node.symbol_id}: {node.name}");
    }
    
    public void HighlightPath(string fromNodeId, string toNodeId)
    {
        // Highlight path between two nodes
        // Find path in tree and highlight edges
    }
    
    public void SearchNodes(string query)
    {
        // Search nodes by name or ID
        foreach (var node in treeData.nodes)
        {
            if (node.symbol_id.Contains(query, System.StringComparison.OrdinalIgnoreCase) ||
                node.name.Contains(query, System.StringComparison.OrdinalIgnoreCase))
            {
                HighlightNode(node.symbol_id);
            }
        }
    }
    
    void ClearVisualization()
    {
        foreach (var obj in nodeObjects.Values)
        {
            if (obj != null) Destroy(obj);
        }
        nodeObjects.Clear();
        
        foreach (var renderer in edgeRenderers.Values)
        {
            if (renderer != null) Destroy(renderer.gameObject);
        }
        edgeRenderers.Clear();
    }
    
    public void ReloadTree()
    {
        ClearVisualization();
        LoadTreeData();
        BuildTreeVisualization();
    }
    
    public void ExportTreeData(string outputPath)
    {
        string json = JsonUtility.ToJson(treeData, true);
        File.WriteAllText(outputPath, json);
        Debug.Log($"Tree data exported to {outputPath}");
    }
    
    public void ImportTreeData(string inputPath)
    {
        string json = File.ReadAllText(inputPath);
        treeData = JsonUtility.FromJson<PhylogeneticTreeData>(json);
        RebuildVisualization();
    }
    
    void RebuildVisualization()
    {
        ClearVisualization();
        BuildTreeVisualization();
    }
    
    void OnDrawGizmos()
    {
        if (treeData == null) return;
        
        Gizmos.color = Color.green;
        foreach (var node in treeData.nodes)
        {
            if (nodeObjects.ContainsKey(node.symbol_id))
            {
                Gizmos.DrawWireSphere(nodeObjects[node.symbol_id].transform.position, nodeScale * 1.5f);
            }
        }
    }
}

// Helper components
public class NodeClickHandler : MonoBehaviour
{
    public string nodeId;
    public PhylogeneticTreeLoader treeLoader;
    
    void OnMouseEnter()
    {
        if (treeLoader != null)
        {
            treeLoader.HighlightNode(nodeId);
        }
    }
    
    void OnMouseDown()
    {
        if (treeLoader != null)
        {
            treeLoader.ShowNodeDetails(nodeId);
        }
    }
}

public class EdgeInfo : MonoBehaviour
{
    public PhylogeneticTreeLoader.TreeEdgeData edgeData;
}

public class NodeInfoPanel : MonoBehaviour
{
    public TMPro.TextMeshProUGUI symbolNameText;
    public TMPro.TextMeshProUGUI symbolIdText;
    public TMPro.TextMeshProUGUI versionText;
    public TMPro.TextMeshProUGUI descriptionText;
    public TMPro.TextMeshProUGUI treePathText;
    public TMPro.TextMeshProUGUI confidenceText;
    public TMPro.TextMeshProUGUI prerequisitesText;
    public TMPro.TextMeshProUGUI dependentsText;
    public TMPro.TextMeshProUGUI metadataText;
    
    public void ShowNodeInfo(string nodeId, PhylogeneticTreeLoader loader)
    {
        // Implementation for showing detailed node info in UI panel
    }
}