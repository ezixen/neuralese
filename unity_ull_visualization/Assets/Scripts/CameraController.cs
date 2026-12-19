using UnityEngine;

/// <summary>
/// Camera controller for the phylogenetic tree visualization
/// Handles orbit, pan, zoom, and focus operations
/// </summary>
public class CameraController : MonoBehaviour
{
    [Header("Target Settings")]
    public Transform target;
    public Vector3 targetOffset = Vector3.zero;
    
    [Header("Orbit Settings")]
    public float distance = 50f;
    public float minDistance = 5f;
    public float maxDistance = 200f;
    public float zoomSpeed = 10f;
    public float rotationSpeed = 5f;
    public float panSpeed = 10f;
    
    [Header("Limits")]
    public float minYAngle = -80f;
    public float maxYAngle = 80f;
    public float minDistance = 5f;
    public float maxDistance = 200f;
    
    [Header("Smoothing")]
    public float positionSmoothTime = 0.2f;
    public float rotationSmoothTime = 0.1f;
    public float zoomSmoothTime = 0.1f;
    
    [Header("Input Settings")]
    public bool invertX = false;
    public bool invertY = false;
    public float mouseSensitivity = 1f;
    public float zoomSensitivity = 1f;
    public float panSensitivity = 1f;
    
    // Private variables
    private float currentDistance;
    private float targetDistance;
    private float currentXRotation;
    private float targetXRotation;
    private float currentYRotation;
    private float targetYRotation;
    private Vector3 currentTargetPosition;
    private Vector3 targetPosition;
    private Vector3 velocityPosition;
    private float velocityDistance;
    private float velocityXRotation;
    private float velocityYRotation;
    
    private bool isRotating = false;
    private bool isPanning = false;
    private Vector3 lastMousePosition;
    
    // Components
    private Camera mainCamera;
    private Transform cameraTransform;
    
    void Awake()
    {
        mainCamera = Camera.main;
        if (mainCamera == null)
            mainCamera = Camera.main;
            
        cameraTransform = mainCamera.transform;
        
        // Initialize values
        currentDistance = distance;
        targetDistance = distance;
        currentXRotation = cameraTransform.eulerAngles.x;
        targetXRotation = cameraTransform.eulerAngles.x;
        currentYRotation = cameraTransform.eulerAngles.y;
        targetYRotation = cameraTransform.eulerAngles.y;
        currentTargetPosition = target != null ? target.position + targetOffset : Vector3.zero;
        targetPosition = currentTargetPosition;
    }
    
    void LateUpdate()
    {
        HandleInput();
        UpdateCamera();
    }
    
    void HandleInput()
    {
        // Rotation - Right mouse button
        if (Input.GetMouseButtonDown(1))
        {
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }
        else if (Input.GetMouseButtonUp(1))
        {
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }
        
        if (Input.GetMouseButton(1))
        {
            float mouseX = Input.GetAxis("Mouse X") * (invertX ? -1 : 1);
            float mouseY = Input.GetAxis("Mouse Y") * (invertY ? -1 : 1);
            
            targetYRotation += Input.GetAxis("Mouse X") * rotationSpeed * (invertX ? -1 : 1);
            targetXRotation -= Input.GetAxis("Mouse Y") * rotationSpeed * (invertY ? -1 : 1);
            
            // Clamp vertical rotation
            targetXRotation = Mathf.Clamp(targetXRotation, minYAngle, maxYAngle);
        }
        
        // Pan - Middle mouse button or Shift + Right click
        if (Input.GetMouseButton(2) || (Input.GetKey(KeyCode.LeftShift) && Input.GetMouseButton(1)))
        {
            float panX = Input.GetAxis("Mouse X") * panSensitivity * (invertX ? -1 : 1);
            float panY = Input.GetAxis("Mouse Y") * panSensitivity * (invertY ? -1 : 1);
            
            Vector3 panDirection = (cameraTransform.right * -panX + cameraTransform.up * panY) * panSensitivity;
            targetPosition += panDirection * (currentDistance / 50f);
        }
        
        // Zoom - Scroll wheel
        float scroll = Input.GetAxis("Mouse ScrollWheel");
        if (Mathf.Abs(scroll) > 0.01f)
        {
            targetDistance -= Input.GetAxis("Mouse ScrollWheel") * zoomSpeed * zoomSensitivity;
            targetDistance = Mathf.Clamp(targetDistance, minDistance, maxDistance);
        }
        
        // Focus on object - F key
        if (Input.GetKeyDown(KeyCode.F))
        {
            FocusOnTarget();
        }
        
        // Reset view - R key
        if (Input.GetKeyDown(KeyCode.R))
        {
            ResetView();
        }
    }
    
    void LateUpdate()
    {
        // Smooth distance
        currentDistance = Mathf.SmoothDamp(currentDistance, targetDistance, ref velocityDistance, zoomSmoothTime);
        
        // Smooth rotation
        currentXRotation = Mathf.SmoothDampAngle(currentXRotation, targetXRotation, ref velocityXRotation, rotationSmoothTime);
        currentYRotation = Mathf.SmoothDampAngle(currentYRotation, targetYRotation, ref velocityYRotation, rotationSmoothTime);
        
        // Clamp vertical rotation
        currentXRotation = Mathf.Clamp(currentXRotation, minYAngle, maxYAngle);
        
        // Smooth position
        currentTargetPosition = Vector3.SmoothDamp(currentTargetPosition, targetPosition, ref velocityPosition, positionSmoothTime);
        
        // Apply camera transform
        Quaternion rotation = Quaternion.Euler(currentXRotation, currentYRotation, 0);
        Vector3 direction = rotation * Vector3.forward;
        Vector3 position = currentTargetPosition - direction * currentDistance;
        
        transform.position = Vector3.SmoothDamp(transform.position, position, ref velocityPosition, positionSmoothTime);
        transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.Euler(currentXRotation, currentYRotation, 0), Time.deltaTime / rotationSmoothTime);
    }
    
    public void FocusOnTarget(Transform targetTransform = null)
    {
        if (targetTransform != null)
        {
            target = targetTransform;
        }
        
        if (target != null)
        {
            targetPosition = target.position + targetOffset;
            targetDistance = distance;
        }
    }
    
    public void FocusOnPosition(Vector3 position, float distance = -1)
    {
        targetPosition = position;
        if (distance > 0)
            targetDistance = distance;
    }
    
    public void ResetView()
    {
        targetPosition = target != null ? target.position + targetOffset : Vector3.zero;
        targetDistance = distance;
        targetXRotation = 30f;
        targetYRotation = 45f;
    }
    
    public void SetTarget(Transform newTarget)
    {
        target = newTarget;
        if (target != null)
        {
            targetPosition = target.position + targetOffset;
        }
    }
    
    public void SetDistance(float newDistance)
    {
        targetDistance = Mathf.Clamp(newDistance, minDistance, maxDistance);
    }
    
    public void SetRotation(float xRotation, float yRotation)
    {
        targetXRotation = Mathf.Clamp(xRotation, minYAngle, maxYAngle);
        targetYRotation = yRotation;
    }
    
    // Public properties for external control
    public float CurrentDistance => currentDistance;
    public float TargetDistance => targetDistance;
    public Vector3 CurrentTargetPosition => currentTargetPosition;
    public Vector3 TargetPosition => targetPosition;
    public float CurrentXRotation => currentXRotation;
    public float CurrentYRotation => currentYRotation;
    public float TargetXRotation => targetXRotation;
    public float TargetYRotation => targetYRotation;
    
    // For external scripts to focus on specific objects
    public void FocusOnGameObject(GameObject obj)
    {
        if (obj != null)
        {
            FocusOnTarget(obj.transform);
        }
    }
    
    public void FocusOnBounds(Bounds bounds)
    {
        Vector3 center = bounds.center;
        float maxSize = Mathf.Max(bounds.size.x, bounds.size.y, bounds.size.z);
        
        FocusOnPosition(center, maxSize * 1.5f);
    }
    
    // Get current camera state for saving/loading
    public CameraState GetCameraState()
    {
        return new CameraState
        {
            position = transform.position,
            rotation = transform.rotation,
            distance = currentDistance,
            targetPosition = currentTargetPosition,
            xRotation = currentXRotation,
            yRotation = currentYRotation
        };
    }
    
    public void LoadCameraState(CameraState state)
    {
        if (state == null) return;
        
        targetPosition = state.targetPosition;
        targetDistance = state.distance;
        targetXRotation = state.xRotation;
        targetYRotation = state.yRotation;
        
        // Immediate apply
        currentTargetPosition = state.targetPosition;
        currentDistance = state.distance;
        currentXRotation = state.xRotation;
        currentYRotation = state.yRotation;
        currentTargetPosition = state.targetPosition;
    }
    
    [System.Serializable]
    public struct CameraState
    {
        public Vector3 position;
        public Quaternion rotation;
        public float distance;
        public Vector3 targetPosition;
        public float xRotation;
        public float yRotation;
    }
    
    // Gizmos for debugging
    void OnDrawGizmosSelected()
    {
        if (target != null)
        {
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(target.position + targetOffset, 1f);
            Gizmos.DrawLine(transform.position, target.position + targetOffset);
        }
        
        // Draw distance sphere
        Gizmos.color = new Color(0, 1, 0, 0.2f);
        Gizmos.DrawWireSphere(targetPosition, currentDistance);
    }
}