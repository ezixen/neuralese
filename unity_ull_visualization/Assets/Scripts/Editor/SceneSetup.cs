using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;

/// <summary>
/// Editor script to set up the main scene for the ULL Phylogenetic Tree Visualization
/// Run this from the Unity Editor menu: Tools/Neuralese/Setup Main Scene
/// </summary>
public class SceneSetup
{
    [MenuItem("Tools/Neuralese/Setup Main Scene")]
    public static void SetupMainScene()
    {
        // Create new scene
        Scene newScene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        
        // Set up the main camera
        Camera mainCamera = Camera.main;
        if (mainCamera == null)
        {
            GameObject cameraObj = new GameObject("Main Camera");
            mainCamera = cameraObj.AddComponent<Camera>();
            cameraObj.tag = "MainCamera";
        }
        
        // Add CameraController
        CameraController cameraController = Camera.main.gameObject.AddComponent<CameraController>();
        
        // Create GameObject for the tree loader
        GameObject treeLoaderObj = new GameObject("PhylogeneticTreeLoader");
        PhylogeneticDataLoader treeLoader = treeLoaderObj.AddComponent<PhylogeneticDataLoader>();
        treeLoader.treeDataPath = "phylogenetic_tree.json";
        
        // Create GameObject for main controller
        GameObject managerObj = new GameObject("ULLVisualizationManager");
        ULLVisualizationManager manager = managerObj.AddComponent<ULLVisualizationManager>();
        
        // Assign references
        ULLVisualizationManager managerInstance = ULLVisualizationManager.Instance;
        if (managerInstance != null)
        {
            // Use reflection to set private fields
            var treeLoaderField = typeof(ULLVisualizationManager).GetField("treeLoader", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
            if (treeLoaderField != null)
            {
                PhylogeneticDataLoader loader = FindObjectOfType<PhylogeneticDataLoader>();
                if (loader != null)
                {
                    treeLoaderField.SetValue(managerInstance, FindObjectOfType<PhylogeneticDataLoader>());
                }
                
                var cameraControllerField = typeof(ULLVisualizationManager).GetField("cameraController", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
                if (cameraControllerField != null)
                {
                    CameraController camController = Camera.main.GetComponent<CameraController>();
                    if (cameraControllerField != null)
                    {
                        cameraControllerField.SetValue(ULLVisualizationManager.Instance, Camera.main.GetComponent<CameraController>());
                    }
                }
                
                var nodeInfoPanelField = typeof(ULLVisualizationManager).GetField("nodeInfoPanel", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
                if (nodeInfoPanelField != null)
                {
                    NodeInfoPanel panel = FindObjectOfType<NodeInfoPanel>();
                    if (panel != null)
                    {
                        nodeInfoPanelField.SetValue(ULLVisualizationManager.Instance, FindObjectOfType<NodeInfoPanel>());
                    }
                }
            }
            
            // Create UI Canvas
            CreateUICanvas();
            
            // Save scene
            string scenePath = "Assets/Scenes/MainScene.unity";
            EditorSceneManager.SaveScene(SceneManager.GetActiveScene(), scenePath);
            
            Debug.Log("Main scene setup complete! Scene saved to: " + scenePath);
        }
    
    static void CreateUICanvas()
    {
        // Create Canvas
        GameObject canvasObj = new GameObject("Canvas");
        Canvas canvas = canvasObj.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvasObj.AddComponent<UnityEngine.UI.CanvasScaler>().uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        canvasObj.AddComponent<UnityEngine.UI.GraphicRaycaster>();
        
        // Create EventSystem if not exists
        if (FindObjectOfType<UnityEngine.EventSystems.EventSystem>() == null)
        {
            GameObject eventSystemObj = new GameObject("EventSystem");
            eventSystemObj.AddComponent<UnityEngine.EventSystems.EventSystem>();
            eventSystemObj.AddComponent<UnityEngine.EventSystems.StandaloneInputModule>();
        }
        
        // Create loading screen
        GameObject loadingScreen = new GameObject("LoadingScreen");
        loadingScreen.transform.SetParent(canvasObj.transform, false);
        RectTransform loadingRect = loadingScreen.AddComponent<RectTransform>();
        loadingRect.anchorMin = Vector2.zero;
        loadingRect.anchorMax = Vector2.one;
        loadingRect.offsetMin = Vector2.zero;
        loadingRect.offsetMax = Vector2.zero;
        
        UnityEngine.UI.Image loadingBg = loadingScreen.AddComponent<UnityEngine.UI.Image>();
        loadingBg.color = new Color(0, 0, 0, 0.8f);
        
        GameObject loadingTextObj = new GameObject("LoadingText");
        loadingTextObj.transform.SetParent(loadingScreen.transform, false);
        RectTransform textRect = loadingTextObj.AddComponent<RectTransform>();
        textRect.anchorMin = new Vector2(0.5f, 0.5f);
        textRect.anchorMax = new Vector2(0.5f, 0.5f);
        textRect.anchoredPosition = Vector2.zero;
        
        TMPro.TextMeshProUGUI loadingText = loadingTextObj.AddComponent<TMPro.TextMeshProUGUI>();
        loadingText.text = "Loading phylogenetic tree...";
        loadingText.fontSize = 36;
        loadingText.color = Color.white;
        loadingText.alignment = TMPro.TextAlignmentOptions.Center;
        
        GameObject progressBarObj = new GameObject("ProgressBar");
        progressBarObj.transform.SetParent(loadingScreen.transform, false);
        RectTransform progressRect = progressBarObj.AddComponent<RectTransform>();
        progressRect.anchorMin = new Vector2(0.25f, 0.4f);
        progressRect.anchorMax = new Vector2(0.75f, 0.45f);
        progressRect.anchoredPosition = Vector2.zero;
        
        UnityEngine.UI.Image progressBg = progressBarObj.AddComponent<UnityEngine.UI.Image>();
        progressBg.color = new Color(0.2f, 0.2f, 0.2f, 0.8f);
        
        GameObject progressFillObj = new GameObject("Fill");
        progressFillObj.transform.SetParent(progressBarObj.transform, false);
        RectTransform fillRect = progressFillObj.AddComponent<RectTransform>();
        fillRect.anchorMin = Vector2.zero;
        fillRect.anchorMax = Vector2.one;
        fillRect.offsetMin = Vector2.zero;
        fillRect.offsetMax = Vector2.zero;
        
        UnityEngine.UI.Image progressFill = progressFillObj.AddComponent<UnityEngine.UI.Image>();
        progressFill.color = new Color(0.2f, 0.6f, 1f, 1f);
        progressFill.type = UnityEngine.UI.Image.Type.Filled;
        progressFill.fillMethod = UnityEngine.UI.Image.FillMethod.Horizontal;
        progressFill.fillOrigin = 0;
        
        // Create main menu panel
        GameObject mainMenuPanel = new GameObject("MainMenuPanel");
        mainMenuPanel.transform.SetParent(canvasObj.transform, false);
        RectTransform menuRect = mainMenuPanel.AddComponent<RectTransform>();
        menuRect.anchorMin = new Vector2(0.5f, 0.5f);
        menuRect.anchorMax = new Vector2(0.5f, 0.5f);
        menuRect.anchoredPosition = Vector2.zero;
        menuRect.sizeDelta = new Vector2(400, 300);
        
        UnityEngine.UI.Image menuBg = mainMenuPanel.AddComponent<UnityEngine.UI.Image>();
        menuBg.color = new Color(0.1f, 0.1f, 0.15f, 0.95f);
        
        // Title
        GameObject titleObj = new GameObject("Title");
        titleObj.transform.SetParent(mainMenuPanel.transform, false);
        TMPro.TextMeshProUGUI titleText = titleObj.AddComponent<TMPro.TextMeshProUGUI>();
        titleText.text = "Neuralese ULL Explorer";
        titleText.fontSize = 36;
        titleText.color = Color.white;
        titleText.alignment = TMPro.TextAlignmentOptions.Center;
        RectTransform titleRect = titleObj.GetComponent<RectTransform>();
        titleRect.anchorMin = new Vector2(0.5f, 1f);
        titleRect.anchorMax = new Vector2(0.5f, 1f);
        titleRect.anchoredPosition = new Vector2(0, -40);
        
        // Buttons
        string[] buttonLabels = { "Explore Tree", "Search Symbols", "Compare Models", "Settings" };
        string[] buttonMethods = { "OnExploreClicked", "OnSearchClicked", "OnCompareClicked", "OnSettingsClicked" };
        
        for (int i = 0; i < buttonLabels.Length; i++)
        {
            GameObject btnObj = new GameObject($"Button_{buttonLabels[i]}");
            btnObj.transform.SetParent(mainMenuPanel.transform, false);
            UnityEngine.UI.Button btn = btnObj.AddComponent<UnityEngine.UI.Button>();
            UnityEngine.UI.Image btnImage = btnObj.GetComponent<UnityEngine.UI.Image>();
            btnImage.color = new Color(0.2f, 0.4f, 0.8f, 1f);
            
            GameObject textObj = new GameObject("Text");
            textObj.transform.SetParent(btnObj.transform, false);
            TMPro.TextMeshProUGUI btnText = textObj.AddComponent<TMPro.TextMeshProUGUI>();
            btnText.text = buttonLabels[i];
            btnText.fontSize = 24;
            btnText.color = Color.white;
            btnText.alignment = TMPro.TextAlignmentOptions.Center;
            RectTransform textRect = textObj.GetComponent<RectTransform>();
            textRect.anchorMin = Vector2.zero;
            textRect.anchorMax = Vector2.one;
            textRect.offsetMin = Vector2.zero;
            textRect.offsetMax = Vector2.zero;
            
            RectTransform btnRect = btnObj.GetComponent<RectTransform>();
            btnRect.anchorMin = new Vector2(0.5f, 0.5f);
            btnRect.anchorMax = new Vector2(0.5f, 0.5f);
            btnRect.anchoredPosition = new Vector2(0, 50 - i * 70);
            btnRect.sizeDelta = new Vector2(250, 50);
        }
        
        // Settings panel
        GameObject settingsPanel = new GameObject("SettingsPanel");
        settingsPanel.transform.SetParent(canvasObj.transform, false);
        RectTransform settingsRect = settingsPanel.AddComponent<RectTransform>();
        settingsRect.anchorMin = new Vector2(1f, 0f);
        settingsRect.anchorMax = new Vector2(1f, 1f);
        settingsRect.anchoredPosition = new Vector2(-200, 0);
        settingsRect.sizeDelta = new Vector2(300, 600);
        
        UnityEngine.UI.Image settingsBg = settingsPanel.AddComponent<UnityEngine.UI.Image>();
        settingsBg.color = new Color(0.1f, 0.1f, 0.15f, 0.95f);
        
        // Settings title
        GameObject settingsTitleObj = new GameObject("SettingsTitle");
        settingsTitleObj.transform.SetParent(settingsPanel.transform, false);
        TMPro.TextMeshProUGUI settingsTitle = settingsTitleObj.AddComponent<TMPro.TextMeshProUGUI>();
        settingsTitle.text = "Settings";
        settingsTitle.fontSize = 28;
        settingsTitle.color = Color.white;
        settingsTitle.alignment = TMPro.TextAlignmentOptions.Center;
        RectTransform settingsTitleRect = settingsTitleObj.GetComponent<RectTransform>();
        settingsTitleRect.anchorMin = new Vector2(0.5f, 1f);
        settingsTitleRect.anchorMax = new Vector2(0.5f, 1f);
        settingsTitleRect.anchoredPosition = new Vector2(0, -30);
        
        // Settings content placeholder
        GameObject settingsContent = new GameObject("SettingsContent");
        settingsContent.transform.SetParent(settingsPanel.transform, false);
        RectTransform contentRect = settingsContent.AddComponent<RectTransform>();
        contentRect.anchorMin = Vector2.zero;
        contentRect.anchorMax = Vector2.one;
        contentRect.offsetMin = new Vector2(20, 20);
        contentRect.offsetMax = new Vector2(-20, -60);
        
        // Add some placeholder settings
        string[] settingsLabels = { "Node Size", "Edge Width", "Color Scheme", "Show Labels", "Show Edges" };
        for (int i = 0; i < settingsLabels.Length; i++)
        {
            GameObject settingObj = new GameObject($"Setting_{settingsLabels[i]}");
            settingObj.transform.SetParent(settingsContent.transform, false);
            
            TMPro.TextMeshProUGUI label = settingObj.AddComponent<TMPro.TextMeshProUGUI>();
            label.text = settingsLabels[i];
            label.fontSize = 18;
            label.color = Color.white;
            
            RectTransform labelRect = label.GetComponent<RectTransform>();
            labelRect.anchorMin = new Vector2(0f, 1f - (i + 1) * 0.18f);
            labelRect.anchorMax = new Vector2(1f, 1f - i * 0.18f);
            labelRect.offsetMin = new Vector2(20, 0);
            labelRect.offsetMax = new Vector2(-20, 0);
        }
        
        // Initially hide settings panel
        settingsPanel.SetActive(false);
        
        // Create search bar at top
        GameObject searchBar = new GameObject("SearchBar");
        searchBar.transform.SetParent(canvasObj.transform, false);
        RectTransform searchRect = searchBar.AddComponent<RectTransform>();
        searchRect.anchorMin = new Vector2(0.5f, 1f);
        searchRect.anchorMax = new Vector2(0.5f, 1f);
        searchRect.anchoredPosition = new Vector2(0, -50);
        searchRect.sizeDelta = new Vector2(400, 40);
        
        UnityEngine.UI.Image searchBg = searchBar.AddComponent<UnityEngine.UI.Image>();
        searchBg.color = new Color(0.1f, 0.1f, 0.15f, 0.9f);
        
        TMPro.TMP_InputField searchInput = searchBar.AddComponent<TMPro.TMP_InputField>();
        searchInput.placeholder = new TMPro.TMP_InputField.Placeholder();
        GameObject placeholderObj = new GameObject("Placeholder");
        placeholderObj.transform.SetParent(searchBar.transform, false);
        TMPro.TextMeshProUGUI placeholderText = placeholderObj.AddComponent<TMPro.TextMeshProUGUI>();
        placeholderText.text = "Search symbols...";
        placeholderText.color = new Color(0.5f, 0.5f, 0.5f, 0.7f);
        placeholderText.fontSize = 20;
        searchInput.placeholder = placeholderText;
        searchInput.textComponent = searchBar.AddComponent<TMPro.TextMeshProUGUI>();
        searchInput.textComponent.fontSize = 20;
        searchInput.textComponent.color = Color.white;
        
        // Search button
        GameObject searchBtnObj = new GameObject("SearchButton");
        searchBtnObj.transform.SetParent(searchBar.transform, false);
        UnityEngine.UI.Button searchBtn = searchBtnObj.AddComponent<UnityEngine.UI.Button>();
        UnityEngine.UI.Image searchBtnImg = searchBtnObj.GetComponent<UnityEngine.UI.Image>();
        searchBtnImg.color = new Color(0.2f, 0.4f, 0.8f, 1f);
        RectTransform searchBtnRect = searchBtnObj.GetComponent<RectTransform>();
        searchBtnRect.anchorMin = new Vector2(1f, 0f);
        searchBtnRect.anchorMax = new Vector2(1f, 1f);
        searchBtnRect.anchoredPosition = new Vector2(-60, 0);
        searchBtnRect.sizeDelta = new Vector2(80, 40);
        
        GameObject searchBtnTextObj = new GameObject("Text");
        searchBtnTextObj.transform.SetParent(searchBtnObj.transform, false);
        TMPro.TextMeshProUGUI searchBtnText = searchBtnTextObj.AddComponent<TMPro.TextMeshProUGUI>();
        searchBtnText.text = "Search";
        searchBtnText.fontSize = 18;
        searchBtnText.color = Color.white;
        searchBtnText.alignment = TMPro.TextAlignmentOptions.Center;
        RectTransform searchTextRect = searchBtnTextObj.GetComponent<RectTransform>();
        searchTextRect.anchorMin = Vector2.zero;
        searchTextRect.anchorMax = Vector2.one;
        searchTextRect.offsetMin = Vector2.zero;
        searchTextRect.offsetMax = Vector2.zero;
        
        // Status bar at bottom
        GameObject statusBar = new GameObject("StatusBar");
        statusBar.transform.SetParent(canvasObj.transform, false);
        RectTransform statusRect = statusBar.AddComponent<RectTransform>();
        statusRect.anchorMin = new Vector2(0f, 0f);
        statusRect.anchorMax = new Vector2(1f, 0f);
        statusRect.anchoredPosition = new Vector2(0, 25);
        statusRect.sizeDelta = new Vector2(0, 50);
        
        UnityEngine.UI.Image statusBg = statusBar.AddComponent<UnityEngine.UI.Image>();
        statusBg.color = new Color(0.1f, 0.1f, 0.15f, 0.9f);
        
        TMPro.TextMeshProUGUI statusText = statusBar.AddComponent<TMPro.TextMeshProUGUI>();
        statusText.text = "Ready";
        statusText.fontSize = 16;
        statusText.color = Color.white;
        statusText.alignment = TMPro.TextAlignmentOptions.MidlineLeft;
        RectTransform statusTextRect = statusText.GetComponent<RectTransform>();
        statusTextRect.anchorMin = Vector2.zero;
        statusTextRect.anchorMax = Vector2.one;
        statusTextRect.offsetMin = new Vector2(20, 0);
        statusTextRect.offsetMax = new Vector2(-20, 0);
        
        // Node count text
        GameObject nodeCountObj = new GameObject("NodeCountText");
        nodeCountObj.transform.SetParent(statusBar.transform, false);
        TMPro.TextMeshProUGUI nodeCountText = nodeCountObj.AddComponent<TMPro.TextMeshProUGUI>();
        nodeCountText.text = "Nodes: 0";
        nodeCountText.fontSize = 16;
        nodeCountText.color = new Color(0.7f, 0.7f, 0.7f, 1f);
        nodeCountText.alignment = TMPro.TextAlignmentOptions.MidlineRight;
        RectTransform nodeCountRect = nodeCountObj.GetComponent<RectTransform>();
        nodeCountRect.anchorMin = new Vector2(1f, 0f);
        nodeCountRect.anchorMax = new Vector2(1f, 1f);
        nodeCountRect.anchoredPosition = new Vector2(-20, 0);
        nodeCountRect.sizeDelta = new Vector2(150, 50);
        
        // Edge count text
        GameObject edgeCountObj = new GameObject("EdgeCountText");
        edgeCountObj.transform.SetParent(statusBar.transform, false);
        TMPro.TextMeshProUGUI edgeCountText = edgeCountObj.AddComponent<TMPro.TextMeshProUGUI>();
        edgeCountText.text = "Edges: 0";
        edgeCountText.fontSize = 16;
        edgeCountText.color = new Color(0.7f, 0.7f, 0.7f, 1f);
        edgeCountText.alignment = TMPro.TextAlignmentOptions.MidlineRight;
        RectTransform edgeCountRect = edgeCountObj.GetComponent<RectTransform>();
        edgeCountRect.anchorMin = new Vector2(1f, 0f);
        edgeCountRect.anchorMax = new Vector2(1f, 1f);
        edgeCountRect.anchoredPosition = new Vector2(-180, 0);
        edgeCountRect.sizeDelta = new Vector2(150, 50);
    }
}