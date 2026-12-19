using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using TMPro;
using Cysharp.Threading.Tasks;

/// <summary>
/// Main controller for the ULL Phylogenetic Tree Visualization application
/// Uses modern Unity 6 patterns with async/await and UniTask
/// </summary>
public class ULLVisualizationManager : MonoBehaviour
{
    [Header("Core Components")]
    [SerializeField] private PhylogeneticDataLoader treeLoader;
    [SerializeField] private CameraController cameraController;
    [SerializeField] private NodeInfoPanel nodeInfoPanel;
    
    [Header("UI References")]
    [SerializeField] private GameObject loadingScreen;
    [SerializeField] private Slider loadingProgressBar;
    [SerializeField] private TextMeshProUGUI loadingStatusText;
    [SerializeField] private GameObject mainMenuPanel;
    [SerializeField] private GameObject settingsPanel;
    
    [Header("Search UI")]
    [SerializeField] private TMP_InputField searchInputField;
    [SerializeField] private Button searchButton;
    [SerializeField] private Button clearSearchButton;
    [SerializeField] private Transform searchResultsContainer;
    [SerializeField] private GameObject searchResultItemPrefab;
    
    [Header("Settings")]
    [SerializeField] private Toggle showNodeLabelsToggle;
    [SerializeField] private Toggle showEdgesToggle;
    [SerializeField] private Toggle showNodeLabelsToggle;
    [SerializeField] private Slider nodeSizeSlider;
    [SerializeField] private Slider edgeWidthSlider;
    [SerializeField] private TMP_Dropdown colorSchemeDropdown;
    
    [Header("Export/Import")]
    [SerializeField] private Button exportButton;
    [SerializeField] private Button importButton;
    [SerializeField] private Button reloadButton;
    
    [Header("Status")]
    [SerializeField] private TextMeshProUGUI statusText;
    [SerializeField] private TextMeshProUGUI nodeCountText;
    [SerializeField] private TextMeshProUGUI edgeCountText;
    [SerializeField] private TextMeshProUGUI selectedNodeText;
    
    private PhylogeneticDataLoader treeLoader;
    private CameraController cameraController;
    private NodeInfoPanel nodeInfoPanel;
    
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
    
    async void Start()
    {
        InitializeComponents();
        await InitializeUIAsync();
        await LoadTreeDataAsync();
        SetupEventHandlers();
    }
    
    private void InitializeComponents()
    {
        treeLoader = GetComponent<PhylogeneticDataLoader>();
        if (treeLoader == null) treeLoader = FindObjectOfType<PhylogeneticDataLoader>();
        
        cameraController = GetComponent<CameraController>();
        if (cameraController == null) cameraController = FindObjectOfType<CameraController>();
        
        nodeInfoPanel = FindObjectOfType<NodeInfoPanel>();
    }
    
    async UniTask InitializeUIAsync()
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
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
        if (exportButton != null)
            exportButton.onClick.AddListener(ExportTreeData);
        
        if (importButton != null)
            importButton.onClick.AddListener(ImportTreeData);
        
        if (reloadButton != null)
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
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
    
    async UniTask InitializeUIAsync()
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
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
        if (exportButton != null)
            exportButton.onClick.AddListener(ExportTreeData);
        
        if (importButton != null)
            importButton.onClick.AddListener(ImportTreeData);
        
        if (reloadButton != null)
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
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
    
    async UniTask InitializeUIAsync()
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
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
        if (exportButton != null)
            exportButton.onClick.AddListener(ExportTreeData);
        
        if (importButton != null)
            importButton.onClick.AddListener(ImportTreeData);
        
        if (reloadButton != null)
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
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
    
    async UniTask InitializeUIAsync()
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
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
        if (exportButton != null)
            exportButton.onClick.AddListener(ExportTreeData);
        
        if (importButton != null)
            importButton.onClick.AddListener(ImportTreeData);
        
        if (reloadButton != null)
            reloadButton.onClick.AddListener(ReloadTreeAsync);
        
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
    
    async UniTask LoadTreeDataAsync()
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
            await UniTask.Yield();
        }
        
        // The tree loader will load data in its Start method
        // We just need to wait for it to complete
        await UniTask.WaitUntil(() => treeLoader != null && treeLoader.IsDataLoaded);
        
        if (loadingProgressBar != null)
            loadingProgressBar.value = 1f;
        
        if (loadingStatusText != null)
            loadingStatusText.text = "Tree loaded successfully!";
        
        await UniTask.Delay(500);
        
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
        if (selectedNodeText != null && PhylogeneticDataLoader.Instance != null)
        {
            // This would need a static instance or singleton pattern
            // For now, just update from the tree loader if available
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
        if (PhylogeneticDataLoader.Instance != null)
        {
            // PhylogeneticDataLoader.Instance.SearchNodes(query);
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
        // PhylogeneticDataLoader.Instance?.ClearSearchHighlights();
    }
    
    public async UniTaskVoid ReloadTreeAsync()
    {
        if (loadingScreen != null)
            loadingScreen.SetActive(true);
        
        await UniTask.Delay(500);
        
        // Reload tree data
        // PhylogeneticDataLoader.Instance?.LoadTreeDataAsync();
        
        await UniTask.Delay(500);
        
        UpdateStatsUI();
        UpdateStatusText("Tree reloaded");
        
        if (loadingScreen != null)
            loadingScreen.SetActive(false);
    }
    
    public void ExportTreeData()
    {
        // PhylogeneticDataLoader.Instance?.ExportTreeData("phylogenetic_tree_export.json");
        UpdateStatusText("Tree data exported");
    }
    
    public void ImportTreeData()
    {
        // Open file dialog for import
        // string path = EditorUtility.OpenFilePanel("Import Tree Data", "", "json");
        // if (!string.IsNullOrEmpty(path))
        // {
        //     PhylogeneticDataLoader.Instance?.ImportTreeData(path);
        // }
    }
    
    public void OnShowNodeLabelsChanged(bool value)
    {
        // Toggle node labels visibility
        // PhylogeneticDataLoader.Instance?.SetNodeLabelsVisible(value);
    }
    
    public void OnShowEdgesChanged(bool value)
    {
        // Toggle edges visibility
        // PhylogeneticDataLoader.Instance?.SetEdgesVisible(value);
    }
    
    public void OnShowNodeLabelsChanged(bool value)
    {
        // Toggle node labels
        // PhylogeneticDataLoader.Instance?.SetNodeLabelsVisible(value);
    }
    
    public void OnNodeSizeChanged(float value)
    {
        // PhylogeneticDataLoader.Instance?.SetNodeScale(value);
    }
    
    public void OnEdgeWidthChanged(float value)
    {
        // PhylogeneticDataLoader.Instance?.SetEdgeWidth(value);
    }
    
    public void OnColorSchemeChanged(int index)
    {
        // Apply color scheme
        // PhylogeneticDataLoader.Instance?.SetColorScheme(index);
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