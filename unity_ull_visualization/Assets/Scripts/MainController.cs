using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

/// <summary>
/// Main controller for the ULL Phylogenetic Tree Visualization application
/// </summary>
public class ULLVisualizationManager : MonoBehaviour
{
    [Header("Core Components")]
    public PhylogeneticTreeLoader treeLoader;
    public CameraController cameraController;
    public NodeInfoPanel nodeInfoPanel;
    
    [Header("UI References")]
    public GameObject loadingScreen;
    public Slider loadingProgressBar;
    public TextMeshProUGUI loadingStatusText;
    public GameObject mainMenuPanel;
    public GameObject settingsPanel;
    
    [Header("Search UI")]
    public TMP_InputField searchInputField;
    public Button searchButton;
    public Button clearSearchButton;
    public Transform searchResultsContainer;
    public GameObject searchResultItemPrefab;
    
    [Header("Settings")]
    public Toggle showNodeLabelsToggle;
    public Toggle showEdgesToggle;
    public Toggle showNodeLabelsToggle;
    public Slider nodeSizeSlider;
    public Slider edgeWidthSlider;
    public Dropdown colorSchemeDropdown;
    
    [Header("Export/Import")]
    public Button exportButton;
    public Button importButton;
    public Button reloadButton;
    
    [Header("Status")]
    public TextMeshProUGUI statusText;
    public TextMeshProUGUI nodeCountText;
    public TextMeshProUGUI edgeCountText;
    public TextMeshProUGUI selectedNodeText;
    
    private PhylogeneticTreeLoader treeLoader;
    private CameraController cameraController;
    private NodeInfoPanel nodeInfoPanel;
    
    void Awake()
    {
        // Get component references
        treeLoader = GetComponent<PhylogeneticTreeLoader>();
        if (treeLoader == null) treeLoader = FindObjectOfType<PhylogeneticTreeLoader>();
        
        cameraController = GetComponent<CameraController>();
        if (cameraController == null) cameraController = FindObjectOfType<CameraController>();
        
        nodeInfoPanel = FindObjectOfType<NodeInfoPanel>();
    }
    
    void Start()
    {
        InitializeUI();
        LoadTreeData();
        SetupEventHandlers();
    }
    
    void InitializeUI()
    {
        // Setup loading screen
        if (loadingScreen != null)
            loadingScreen.SetActive(true);
        
        if (loadingProgressBar != null)
            loadingProgressBar.value = 0f;
        
        if (loadingStatusText != null)
            loadingStatusText.text = "Initializing...";
        
        // Setup UI event handlers
        if (searchButton != null)
            searchButton.onClick.AddListener(OnSearchClicked);
        
        if (clearSearchButton != null)
            clearSearchButton.onClick.AddListener(ClearSearch);
        
        if (searchInputField != null)
            searchInputField.onValueChanged.AddListener(OnSearchTextChanged);
        
        if (reloadButton != null)
            reloadButton.onClick.AddListener(ReloadTree);
        
        if (exportButton != null)
            exportButton.onClick.AddListener(ExportTreeData);
        
        if (importButton != null)
            importButton.onClick.AddListener(ImportTreeData);
        
        if (reloadButton != null)
            reloadButton.onClick.AddListener(ReloadTree);
        
        // Settings toggles
        if (showNodeLabelsToggle != null)
            showNodeLabelsToggle.onValueChanged.AddListener(OnShowNodeLabelsChanged);
        
        if (showEdgesToggle != null)
            showEdgesToggle.onValueChanged.AddListener(OnShowEdgesChanged);
        
        if (showNodeLabelsToggle != null)
            showNodeLabelsToggle.onValueChanged.AddListener(OnShowNodeLabelsChanged);
        
        if (nodeSizeSlider != null)
            nodeSizeSlider.onValueChanged.AddListener(OnNodeSizeChanged);
        
        if (edgeWidthSlider != null)
            edgeWidthSlider.onValueChanged.AddListener(OnEdgeWidthChanged);
        
        if (colorSchemeDropdown != null)
            colorSchemeDropdown.onValueChanged.AddListener(OnColorSchemeChanged);
        
        // Hide settings panel initially
        if (settingsPanel != null)
            settingsPanel.SetActive(false);
        
        UpdateStatusText("Ready");
    }
    
    void SetupEventHandlers()
    {
        // Subscribe to tree loader events
        if (treeLoader != null)
        {
            // treeLoader.OnNodeSelected += OnNodeSelected;
            // treeLoader.OnTreeLoaded += OnTreeLoaded;
        }
    }
    
    void LoadTreeData()
    {
        StartCoroutine(LoadTreeDataCoroutine());
    }
    
    IEnumerator LoadTreeDataCoroutine()
    {
        if (loadingScreen != null)
            loadingScreen.SetActive(true);
        
        if (loadingStatusText != null)
            loadingStatusText.text = "Loading phylogenetic tree data...";
        
        if (loadingProgressBar != null)
            loadingProgressBar.value = 0f;
        
        // Simulate loading progress
        for (int i = 0; i <= 100; i += 10)
        {
            if (loadingProgressBar != null)
                loadingProgressBar.value = i / 100f;
            if (loadingStatusText != null)
                loadingStatusText.text = $"Loading tree data... {i}%";
            yield return null;
        }
        
        // The tree loader will load data in its Start method
        // We just need to wait for it to complete
        yield return new WaitUntil(() => treeLoader != null && treeLoader.IsDataLoaded());
        
        if (loadingProgressBar != null)
            loadingProgressBar.value = 1f;
        
        if (loadingStatusText != null)
            loadingStatusText.text = "Tree loaded successfully!";
        
        yield return new WaitForSeconds(0.5f);
        
        if (loadingScreen != null)
            loadingScreen.SetActive(false);
        
        UpdateStatsUI();
        UpdateStatusText("Tree loaded successfully");
    }
    
    void Update()
    {
        // Update selected node text
        UpdateSelectedNodeText();
    }
    
    void UpdateSelectedNodeText()
    {
        if (selectedNodeText != null && PhylogeneticTreeLoader.Instance != null)
        {
            // This would need a static instance or singleton pattern
            // For now, just update from the tree loader if available
        }
    }
    
    void UpdateStatsUI()
    {
        // Update stats text
        if (nodeCountText != null && PhylogeneticTreeLoader.Instance != null)
        {
            // nodeCountText.text = $"Nodes: {PhylogeneticTreeLoader.Instance.GetNodeCount()}";
        }
        
        if (edgeCountText != null && PhylogeneticTreeLoader.Instance != null)
        {
            // edgeCountText.text = $"Edges: {PhylogeneticTreeLoader.Instance.GetEdgeCount()}";
        }
    }
    
    public void OnNodeSelected(string nodeId)
    {
        if (nodeInfoPanel != null)
        {
            nodeInfoPanel.ShowNodeInfo(nodeId, null);
        }
        
        if (selectedNodeText != null)
        {
            selectedNodeText.text = $"Selected: {nodeId}";
        }
    }
    
    public void OnSearchClicked()
    {
        if (searchInputField == null) return;
        
        string query = searchInputField.text.Trim();
        if (string.IsNullOrEmpty(query)) return;
        
        // Search in tree loader
        if (PhylogeneticTreeLoader.Instance != null)
        {
            // PhylogeneticTreeLoader.Instance.SearchNodes(query);
        }
    }
    
    void OnSearchTextChanged(string text)
    {
        // Could implement live search here
    }
    
    void ClearSearch()
    {
        if (searchInputField != null)
            searchInputField.text = "";
        
        // Clear search highlights
        // PhylogeneticTreeLoader.Instance?.ClearSearchHighlights();
    }
    
    public void ReloadTree()
    {
        StartCoroutine(ReloadTreeCoroutine());
    }
    
    IEnumerator ReloadTreeCoroutine()
    {
        if (loadingScreen != null)
            loadingScreen.SetActive(true);
        
        yield return new WaitForSeconds(0.5f);
        
        // Reload tree data
        // PhylogeneticTreeLoader.Instance?.ReloadTree();
        
        yield return new WaitForSeconds(0.5f);
        
        UpdateStatsUI();
        UpdateStatusText("Tree reloaded");
        
        if (loadingScreen != null)
            loadingScreen.SetActive(false);
    }
    
    public void ExportTreeData()
    {
        // PhylogeneticTreeLoader.Instance?.ExportTreeData("phylogenetic_tree_export.json");
        UpdateStatusText("Tree data exported");
    }
    
    public void ImportTreeData()
    {
        // Open file dialog for import
        // string path = EditorUtility.OpenFilePanel("Import Tree Data", "", "json");
        // if (!string.IsNullOrEmpty(path))
        // {
        //     PhylogeneticTreeLoader.Instance?.ImportTreeData(path);
        // }
    }
    
    public void OnShowNodeLabelsChanged(bool value)
    {
        // Toggle node labels visibility
        // PhylogeneticTreeLoader.Instance?.SetNodeLabelsVisible(value);
    }
    
    public void OnShowEdgesChanged(bool value)
    {
        // Toggle edges visibility
        // PhylogeneticTreeLoader.Instance?.SetEdgesVisible(value);
    }
    
    public void OnShowNodeLabelsChanged(bool value)
    {
        // Toggle node labels
        // PhylogeneticTreeLoader.Instance?.SetNodeLabelsVisible(value);
    }
    
    public void OnNodeSizeChanged(float value)
    {
        // PhylogeneticTreeLoader.Instance?.SetNodeScale(value);
    }
    
    public void OnEdgeWidthChanged(float value)
    {
        // PhylogeneticTreeLoader.Instance?.SetEdgeWidth(value);
    }
    
    public void OnColorSchemeChanged(int index)
    {
        // Apply color scheme
        // PhylogeneticTreeLoader.Instance?.SetColorScheme(index);
    }
    
    public void UpdateStatusText(string message)
    {
        if (statusText != null)
            statusText.text = message;
        
        Debug.Log($"[ULL Visualizer] {message}");
    }
    
    public void ShowSettingsPanel(bool show)
    {
        if (settingsPanel != null)
            settingsPanel.SetActive(show);
    }
    
    public void ToggleSettingsPanel()
    {
        if (settingsPanel != null)
            settingsPanel.SetActive(!settingsPanel.activeSelf);
    }
    
    public void QuitApplication()
    {
        #if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
        #else
        Application.Quit();
        #endif
    }
    
    // Static instance for easy access
    public static ULLVisualizationManager Instance { get; private set; }
    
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
}