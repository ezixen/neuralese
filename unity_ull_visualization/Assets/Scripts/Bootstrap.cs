using UnityEngine;

/// <summary>
/// Bootstrap script to initialize the ULL Visualization application
/// Attach this to an empty GameObject in the first scene
/// </summary>
public class Bootstrap : MonoBehaviour
{
    [Header("Prefabs")]
    [Tooltip("Main controller prefab")]
    public GameObject mainControllerPrefab;
    
    [Header("Settings")]
    public bool autoStart = true;
    public bool dontDestroyOnLoad = true;
    
    private static bool initialized = false;
    
    void Awake()
    {
        if (initialized)
        {
            Destroy(gameObject);
            return;
        }
        
        initialized = true;
        
        if (dontDestroyOnLoad)
        {
            DontDestroyOnLoad(gameObject);
        }
        
        if (autoStart && mainControllerPrefab != null)
        {
            Instantiate(mainControllerPrefab);
        }
        
        // Set application target frame rate
        Application.targetFrameRate = 60;
        
        // Set quality settings for better visuals
        QualitySettings.antiAliasing = 4;
        QualitySettings.vSyncCount = 1;
        
        Debug.Log("[Bootstrap] Neuralese ULL Visualization initialized");
    }
    
    void Start()
    {
        // Set application target frame rate
        Application.targetFrameRate = 60;
        
        // Ensure we have a camera
        if (Camera.main == null)
        {
            GameObject cameraObj = new GameObject("Main Camera");
            cameraObj.AddComponent<Camera>();
            cameraObj.tag = "MainCamera";
        }
    }
}