import pako from 'pako';

/**
 * Configuration for ML Prospectivity layers
 */
export const PROSPECTIVITY_LAYERS = {
  prospectivityGridded: {
    file: 'prospectivity_gridded.geojson',
    label: 'Prospectivity Predictions (Gridded)',
    description: 'ML model prospectivity scores aggregated to grid cells',
    type: 'polygon'
  },
  prospectivityHeatmap: {
    file: 'prospectivity_heatmap.geojson',
    label: 'Prospectivity Predictions (Heatmap)',
    description: 'ML model prospectivity scores at pixel level',
    type: 'point'
  }
};

/**
 * Load prospectivity layer
 * @param {string} layerKey - Key from PROSPECTIVITY_LAYERS ('prospectivityGridded' or 'prospectivityHeatmap')
 * @returns {Promise<Object>} GeoJSON data with layer config
 */
export async function loadProspectivityLayer(layerKey) {
  const config = PROSPECTIVITY_LAYERS[layerKey];
  
  if (!config) {
    throw new Error(`Unknown prospectivity layer: ${layerKey}`);
  }
  
  try {
    const response = await fetch(`/local-data/${config.file}`);
    
    if (!response.ok) {
      // File not found - predictions haven't been generated yet
      console.warn(`Prospectivity data not available: ${config.file} (run 'make ml-predict' to generate)`);
      return null;
    }
    
    const contentType = response.headers.get('content-type');
    
    // Check if we got HTML instead of JSON (404 page)
    if (contentType && contentType.includes('text/html')) {
      console.warn(`Prospectivity data not available: ${config.file} (run 'make ml-predict' to generate)`);
      return null;
    }
    
    const geojson = await response.json();
    
    console.log(`Loaded prospectivity layer ${layerKey}: ${geojson.features?.length || 0} features`);
    
    return {
      geojson,
      config
    };
  } catch (error) {
    console.warn(`Could not load prospectivity layer ${layerKey}:`, error.message);
    // Don't throw - return null to allow app to continue
    return null;
  }
}

/**
 * Get all available prospectivity layer keys
 * @returns {string[]} Array of layer keys
 */
export function getAvailableProspectivityLayers() {
  return Object.keys(PROSPECTIVITY_LAYERS);
}
