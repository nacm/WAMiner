import React, { useState, useEffect } from 'react';
import { GeoJSON, CircleMarker, Popup } from 'react-leaflet';
import L from 'leaflet';

/**
 * ProspectivityLayer Component
 * 
 * Renders ML prospectivity predictions on the map with color-coded confidence levels.
 * Supports both gridded polygon and heatmap point representations.
 */
function ProspectivityLayer({ geojson, layerType, visible }) {
  const [style, setStyle] = useState({});
  const [pointRadius, setPointRadius] = useState(4);
  
  // Get color based on confidence score
  const getConfidenceColor = (confidence) => {
    // Red: >0.8 (very high), Orange: >0.6, Yellow: >0.4, Light green: >0.2, Gray: <=0.2
    if (confidence > 0.8) return '#dc2626'; // Red
    if (confidence > 0.6) return '#f97316'; // Orange
    if (confidence > 0.4) return '#eab308'; // Yellow
    if (confidence > 0.2) return '#84cc16'; // Light green
    return '#9ca3af'; // Gray
  };
  
  // Get opacity based on confidence
  const getConfidenceOpacity = (confidence) => {
    return Math.min(0.95, 0.3 + confidence * 0.65);
  };
  
  // Style for gridded polygons
  const polygonStyle = (feature) => {
    const confidence = feature.properties.confidence;
    return {
      fillColor: getConfidenceColor(confidence),
      fillOpacity: getConfidenceOpacity(confidence),
      color: getConfidenceColor(confidence),
      weight: 1,
      opacity: 0.8
    };
  };
  
  // Popup content for features
  const onEachFeature = (feature, layer) => {
    const { confidence, min, max, std } = feature.properties;
    
    let popupContent = `<div style="font-size: 12px; font-family: monospace;">`;
    popupContent += `<strong>Prospectivity Score</strong><br/>`;
    popupContent += `Mean: ${(confidence * 100).toFixed(1)}%<br/>`;
    
    if (min !== undefined && max !== undefined) {
      popupContent += `Min: ${(min * 100).toFixed(1)}%<br/>`;
      popupContent += `Max: ${(max * 100).toFixed(1)}%<br/>`;
      if (std !== undefined) {
        popupContent += `Std Dev: ${(std * 100).toFixed(2)}%<br/>`;
      }
    }
    
    popupContent += `</div>`;
    
    layer.bindPopup(popupContent);
  };
  
  if (!visible || !geojson) {
    return null;
  }
  
  // For gridded layer (polygons)
  if (layerType === 'gridded') {
    return (
      <GeoJSON
        data={geojson}
        style={polygonStyle}
        onEachFeature={onEachFeature}
      />
    );
  }
  
  // For heatmap layer (points)
  if (layerType === 'heatmap') {
    return (
      <div>
        {geojson?.features?.map((feature, idx) => {
          const { confidence } = feature.properties;
          const [lng, lat] = feature.geometry.coordinates;
          
          return (
            <CircleMarker
              key={idx}
              center={[lat, lng]}
              radius={getPointRadius(confidence)}
              fillColor={getConfidenceColor(confidence)}
              fillOpacity={getConfidenceOpacity(confidence)}
              color={getConfidenceColor(confidence)}
              weight={0.5}
              opacity={0.8}
            >
              <Popup>
                <div style={{ fontSize: '12px', fontFamily: 'monospace' }}>
                  <strong>Prospectivity Score</strong><br/>
                  Confidence: {(confidence * 100).toFixed(1)}%
                </div>
              </Popup>
            </CircleMarker>
          );
        })}
      </div>
    );
  }
  
  return null;
}

/**
 * Get point radius based on confidence
 */
function getPointRadius(confidence) {
  return Math.max(2, Math.min(8, confidence * 10));
}

export default ProspectivityLayer;
