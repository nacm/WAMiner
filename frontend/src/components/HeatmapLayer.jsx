import React, { useEffect } from 'react';
import { useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet.heat';

function HeatmapLayer({ data }) {
  const map = useMap();

  useEffect(() => {
    if (!data || data.length === 0) return;

    // Prepare data for heatmap: [lat, lng, intensity]
    const heatData = data.map(point => [
      point.latitude,
      point.longitude,
      point.score // Prospectivity score as intensity
    ]);

    // Create heatmap layer
    const heatLayer = L.heatLayer(heatData, {
      radius: 25,
      blur: 35,
      maxZoom: 10,
      max: 1.0,
      gradient: {
        0.0: '#3b82f6',  // Blue - low
        0.3: '#8b5cf6',  // Purple
        0.5: '#f59e0b',  // Orange
        0.7: '#ef4444',  // Red
        1.0: '#dc2626'   // Dark red - high
      }
    }).addTo(map);

    // Cleanup on unmount
    return () => {
      map.removeLayer(heatLayer);
    };
  }, [data, map]);

  return null;
}

export default HeatmapLayer;
