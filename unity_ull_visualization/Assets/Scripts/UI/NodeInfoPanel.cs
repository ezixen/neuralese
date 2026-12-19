using System.Collections.Generic;
using UnityEngine;
using TMPro;

/// <summary>
/// UI panel for displaying detailed information about a ULL symbol/node
/// </summary>
public class NodeInfoPanel : MonoBehaviour
{
    [Header("UI References")]
    public GameObject panelRoot;
    public TextMeshProUGUI symbolNameText;
    public TextMeshProUGUI symbolIdText;
    public TextMeshProUGUI versionText;
    public TextMeshProUGUI treePathText;
    public TextMeshProUGUI confidenceText;
    public TextMeshProUGUI descriptionText;
    public TextMeshProUGUI categoryText;
    public TextMeshProUGUI statusText;
    public TextMeshProUGUI prerequisitesText;
    public TextMeshProUGUI dependentsText;
    public TextMeshProUGUI formulaText;
    public TextMeshProUGUI basisText;
    public TextMeshProUGUI provenanceText;
    public TextMeshProUGUI confidenceText;
    public TextMeshProUGUI metadataText;
    
    [Header("Metadata Sections")]
    public GameObject scientificBasisSection;
    public TextMeshProUGUI theoryText;
    public TextMeshProUGUI formulaText;
    public TextMeshProUGUI referencesText;
    public TextMeshProUGUI evidenceLevelText;
    public TextMeshProUGUI domainText;
    public TextMeshProUGUI assumptionsText;
    public TextMeshProUGUI limitationsText;
    
    public GameObject vectorSignatureSection;
    public TextMeshProUGUI meanActivationText;
    public TextMeshProUGUI stdActivationText;
    public TextMeshProUGUI sparsityText;
    public TextMeshProUGUI topDimensionsText;
    public TextMeshProUGUI cosineSimilarityText;
    public TextMeshProUGUI layerRangeText;
    public TextMeshProUGUI positionPatternText;
    
    public GameObject versionHistorySection;
    public Transform versionHistoryContainer;
    public GameObject versionHistoryEntryPrefab;
    
    public GameObject dependenciesSection;
    public TextMeshProUGUI dependenciesText;
    public TextMeshProUGUI relatedSymbolsText;
    public TextMeshProUGUI tagsText;
    
    public GameObject versionHistoryContainer;
    public GameObject versionEntryPrefab;
    
    private PhylogeneticTreeLoader treeLoader;
    
    void Start()
    {
        // Find the tree loader in the scene
        treeLoader = FindObjectOfType<PhylogeneticTreeLoader>();
        
        // Initially hide the panel
        if (panelRoot != null)
            panelRoot.SetActive(false);
    }
    
    public void ShowNodeInfo(string nodeId, PhylogeneticTreeLoader loader)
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