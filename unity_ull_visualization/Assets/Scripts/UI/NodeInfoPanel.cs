using System.Collections.Generic;
using UnityEngine;
using TMPro;
using Cysharp.Threading.Tasks;

/// <summary>
/// UI panel for displaying detailed information about a ULL symbol/node
/// Uses modern Unity 6 patterns with async/await
/// </summary>
public class NodeInfoPanel : MonoBehaviour
{
    [Header("UI References")]
    [SerializeField] private GameObject panelRoot;
    [SerializeField] private TextMeshProUGUI symbolNameText;
    [SerializeField] private TextMeshProUGUI symbolIdText;
    [SerializeField] private TextMeshProUGUI versionText;
    [SerializeField] private TextMeshProUGUI treePathText;
    [SerializeField] private TextMeshProUGUI confidenceText;
    [SerializeField] private TextMeshProUGUI descriptionText;
    [SerializeField] private TextMeshProUGUI categoryText;
    [SerializeField] private TextMeshProUGUI statusText;
    [SerializeField] private TextMeshProUGUI prerequisitesText;
    [SerializeField] private TextMeshProUGUI dependentsText;
    [SerializeField] private TextMeshProUGUI formulaText;
    [SerializeField] private TextMeshProUGUI basisText;
    [SerializeField] private TextMeshProUGUI provenanceText;
    [SerializeField] private TextMeshProUGUI confidenceText;
    [SerializeField] private TextMeshProUGUI metadataText;
    
    [Header("Metadata Sections")]
    [SerializeField] private GameObject scientificBasisSection;
    [SerializeField] private TextMeshProUGUI theoryText;
    [SerializeField] private TextMeshProUGUI formulaText;
    [SerializeField] private TextMeshProUGUI referencesText;
    [SerializeField] private TextMeshProUGUI evidenceLevelText;
    [SerializeField] private TextMeshProUGUI domainText;
    [SerializeField] private TextMeshProUGUI assumptionsText;
    [SerializeField] private TextMeshProUGUI limitationsText;
    
    [SerializeField] private GameObject vectorSignatureSection;
    [SerializeField] private TextMeshProUGUI meanActivationText;
    [SerializeField] private TextMeshProUGUI stdActivationText;
    [SerializeField] private TextMeshProUGUI sparsityText;
    [SerializeField] private TextMeshProUGUI topDimensionsText;
    [SerializeField] private TextMeshProUGUI cosineSimilarityText;
    [SerializeField] private TextMeshProUGUI layerRangeText;
    [SerializeField] private TextMeshProUGUI positionPatternText;
    
    [SerializeField] private GameObject versionHistorySection;
    [SerializeField] private Transform versionHistoryContainer;
    [SerializeField] private GameObject versionHistoryEntryPrefab;
    
    [SerializeField] private GameObject dependenciesSection;
    [SerializeField] private TextMeshProUGUI dependenciesText;
    [SerializeField] private TextMeshProUGUI relatedSymbolsText;
    [SerializeField] private TextMeshProUGUI tagsText;
    
    [SerializeField] private GameObject versionHistoryContainer;
    [SerializeField] private GameObject versionEntryPrefab;
    
    private PhylogeneticDataLoader treeLoader;
    
    void Start()
    {
        // Find the tree loader in the scene
        treeLoader = FindObjectOfType<PhylogeneticDataLoader>();
        
        // Initially hide the panel
        if (panelRoot != null)
            panelRoot.SetActive(false);
    }
    
    public async UniTaskVoid ShowNodeInfoAsync(string nodeId, PhylogeneticDataLoader loader = null)
    {
        if (loader == null) loader = treeLoader;
        if (loader == null) return;
        
        // Get node data from loader
        var nodeData = loader.GetNodeData(nodeId);
        if (nodeData == null) return;
        
        // Show panel
        if (panelRoot != null)
            panelRoot.SetActive(true);
        
        // Populate basic info
        if (symbolNameText) symbolNameText.text = nodeData.name;
        if (symbolIdText) symbolIdText.text = nodeData.symbol_id;
        if (versionText) versionText.text = nodeData.version;
        if (treePathText) treePathText.text = nodeData.tree_path;
        if (confidenceText) confidenceText.text = $"Confidence: {nodeData.confidence:P0}";
        if (descriptionText) descriptionText.text = nodeData.description;
        if (categoryText) categoryText.text = nodeData.category;
        if (statusText) statusText.text = nodeData.status;
        if (treePathText) treePathText.text = nodeData.tree_path;
        
        // Prerequisites
        if (prerequisitesText != null && nodeData.prerequisites != null)
        {
            prerequisitesText.text = string.Join(", ", nodeData.prerequisites);
        }
        
        // Dependents
        if (dependentsText != null && nodeData.dependents != null)
        {
            dependentsText.text = string.Join(", ", nodeData.dependents);
        }
        
        // Metadata
        if (nodeData.metadata != null)
        {
            var meta = nodeData.metadata;
            
            // Scientific basis
            if (scientificBasisSection != null && meta.scientific_basis != null)
            {
                scientificBasisSection.SetActive(true);
                if (theoryText) theoryText.text = meta.scientific_basis.theory;
                if (formulaText) formulaText.text = meta.scientific_basis.formula;
                if (referencesText) referencesText.text = string.Join("\n", meta.scientific_basis.references);
                if (evidenceLevelText) evidenceLevelText.text = meta.scientific_basis.evidence_level;
                if (domainText) domainText.text = meta.scientific_basis.domain;
                if (assumptionsText) assumptionsText.text = string.Join("\n", meta.scientific_basis.assumptions);
                if (limitationsText) limitationsText.text = string.Join("\n", meta.scientific_basis.limitations);
            }
            
            // Vector signature
            if (vectorSignatureSection != null && meta.vector_signature != null)
            {
                vectorSignatureSection.SetActive(true);
                if (meanActivationText) meanActivationText.text = meta.vector_signature.mean_activation.ToString("F3");
                if (stdActivationText) stdActivationText.text = meta.vector_signature.std_activation.ToString("F3");
                if (sparsityText) sparsityText.text = meta.vector_signature.sparsity.ToString("P2");
                if (topDimensionsText) topDimensionsText.text = string.Join(", ", meta.vector_signature.top_dimensions);
                if (cosineSimilarityText) cosineSimilarityText.text = string.Join(", ", meta.vector_signature.cosine_similarity_ref);
                if (layerRangeText) layerRangeText.text = $"[{meta.vector_signature.layer_range[0]}, {meta.vector_signature.layer_range[1]}]";
                if (positionPatternText) positionPatternText.text = meta.vector_signature.position_pattern;
            }
            
            // Version history
            if (versionHistoryContainer != null && versionEntryPrefab != null && nodeData.metadata.version_history != null)
            {
                // Clear existing entries
                foreach (Transform child in versionHistoryContainer.transform)
                {
                    Destroy(child.gameObject);
                }
                
                foreach (var entry in nodeData.metadata.version_history)
                {
                    GameObject entryObj = Instantiate(versionEntryPrefab, versionHistoryContainer.transform);
                    var texts = entryObj.GetComponentsInChildren<TMPro.TextMeshProUGUI>();
                    if (texts.Length >= 3)
                    {
                        texts[0].text = entry.version;
                        texts[1].text = entry.changes;
                        texts[2].text = $"{entry.author} - {entry.timestamp}";
                    }
                }
            }
            
            // Dependencies
            if (dependenciesSection != null)
            {
                if (dependenciesText) dependenciesText.text = string.Join(", ", meta.dependencies);
                if (relatedSymbolsText) relatedSymbolsText.text = string.Join(", ", meta.related_symbols);
                if (tagsText) tagsText.text = string.Join(", ", meta.tags);
            }
        }
    }
    
    public void Close()
    {
        if (panelRoot != null)
            panelRoot.SetActive(false);
    }
    
    public void SetPosition(Vector3 screenPosition)
    {
        if (panelRoot != null)
        {
            RectTransform rect = panelRoot.GetComponent<RectTransform>();
            if (rect != null)
            {
                rect.position = Input.mousePosition + new Vector3(20, -20, 0);
            }
        }
    }
}