import React, { useMemo } from 'react';
import { MapContainer, TileLayer, Marker, Popup, CircleMarker, GeoJSON, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import Legend from './Legend';
import HeatmapLayer from './HeatmapLayer';
import ProspectivityLayer from './ProspectivityLayer';

// Fix for default marker icons in Leaflet with Vite
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

// Component to update map view when data changes
function MapUpdater({ drillHoles }) {
  const map = useMap();
  
  React.useEffect(() => {
    if (drillHoles.length > 0) {
      const bounds = drillHoles.map(dh => [dh.latitude, dh.longitude]);
      if (bounds.length > 0) {
        map.fitBounds(bounds, { padding: [50, 50], maxZoom: 10 });
      }
    }
  }, [drillHoles, map]);
  
  return null;
}

function MapView({ drillHoles, prospectivityData, prospectivityLayersData = {}, layers, loading }) {
  const defaultCenter = [
    parseFloat(import.meta.env.VITE_DEFAULT_LAT) || -30.0,
    parseFloat(import.meta.env.VITE_DEFAULT_LNG) || 120.0
  ];
  const defaultZoom = parseInt(import.meta.env.VITE_DEFAULT_ZOOM) || 6;


  // Color coding for drill holes based on lithium grade
  const getMarkerColor = (grade_li) => {
    if (grade_li > 1.5) return '#dc2626'; // High grade - red
    if (grade_li > 1.0) return '#f59e0b'; // Medium grade - orange
    if (grade_li > 0.5) return '#eab308'; // Low-medium grade - yellow
    return '#3b82f6'; // Low grade - blue
  };

  const getMarkerRadius = (grade_li) => {
    return Math.max(4, Math.min(12, grade_li * 6));
  };

  // Memoize drill hole markers to prevent unnecessary re-renders
  const drillHoleMarkers = useMemo(() => {
    if (!layers.drillHoles || loading) return null;
    
    return drillHoles.map((dh) => (
      <CircleMarker
        key={dh.id}
        center={[dh.latitude, dh.longitude]}
        radius={getMarkerRadius(dh.grade_li)}
        pathOptions={{
          fillColor: getMarkerColor(dh.grade_li),
          fillOpacity: 0.7,
          color: '#fff',
          weight: 1
        }}
      >
        <Popup>
          <div className="text-[#ffff]">
            <h3 className="font-bold text-lg mb-2">{dh.id}</h3>
            <div className="space-y-1 text-sm">
              <p><strong>Commodity:</strong> {dh.commodity}</p>
              <p><strong>Operator:</strong> {dh.operator}</p>
              <p><strong>Lithium Grade:</strong> {dh.grade_li.toFixed(3)}%</p>
              <p><strong>Depth:</strong> {dh.depth.toFixed(1)}m</p>
              <p><strong>Status:</strong> {dh.status}</p>
              <p><strong>Date:</strong> {new Date(dh.date).toLocaleDateString()}</p>
            </div>
          </div>
        </Popup>
      </CircleMarker>
    ));
  }, [drillHoles, layers.drillHoles, loading]);

  return (
    <div className="relative w-full h-full">
      <MapContainer
        center={defaultCenter}
        zoom={defaultZoom}
        style={{ height: '100%', width: '100%' }}
        zoomControl={true}
      >
        {/* Base map layers */}
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          opacity={0.6}
        />
        
        {/* Terrain overlay for geological context */}
        <TileLayer
          url="https://stamen-tiles-{s}.a.ssl.fastly.net/terrain/{z}/{x}/{y}.jpg"
          attribution='Map tiles by <a href="http://stamen.com">Stamen Design</a>'
          opacity={0.3}
        />

        {/* Prospectivity heatmap */}
        {layers.prospectivity && prospectivityData.length > 0 && (
          <HeatmapLayer data={prospectivityData} />
        )}

        {/* ML Prospectivity Predictions */}
        {layers.prospectivityGridded && prospectivityLayersData.prospectivityGridded?.geojson && (
          <ProspectivityLayer 
            geojson={prospectivityLayersData.prospectivityGridded.geojson}
            layerType="gridded"
            visible={true}
          />
        )}
        
        {layers.prospectivityHeatmap && prospectivityLayersData.prospectivityHeatmap?.geojson && (
          <ProspectivityLayer 
            geojson={prospectivityLayersData.prospectivityHeatmap.geojson}
            layerType="heatmap"
            visible={true}
          />
        )}

        {/* Drill hole markers */}
        {drillHoleMarkers}

        {/* Auto-fit bounds when data loads */}
        <MapUpdater drillHoles={drillHoles} />
      </MapContainer>

      {/* Map legend */}
      <Legend layers={layers} />

      {/* Loading overlay */}
      {loading && (
        <div className="absolute inset-0 bg-slate-900/50 flex items-center justify-center z-[1000]">
          <div className="bg-slate-800 px-6 py-4 rounded-lg shadow-xl">
            <div className="flex items-center space-x-3">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
              <span className="text-lg font-medium">Loading map data...</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default MapView;
