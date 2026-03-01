import React, { useState, useEffect } from 'react';
import MapView from './components/MapView';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import { fetchDrillHoles, fetchProspectivity } from './utils/api';

function App() {
  const [drillHoles, setDrillHoles] = useState([]);
  const [prospectivityData, setProspectivityData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Layer visibility state
  const [layers, setLayers] = useState({
    drillHoles: true,
    prospectivity: false,
    faults: false,
    tenements: false,
    geology: false,
    geophysics: false,
  });

  // Filter state
  const [filters, setFilters] = useState({
    minGrade: 0,
    maxGrade: 100,
    commodities: ['Lithium', 'Rare Earth Elements'],
    dateRange: null,
  });

  useEffect(() => {
    loadData();
  }, [filters, layers.prospectivity]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      // Load drill holes data
      const drillData = await fetchDrillHoles(filters);
      setDrillHoles(drillData);
      
      // Load prospectivity if enabled
      if (layers.prospectivity) {
        const prospData = await fetchProspectivity();
        setProspectivityData(prospData);
      }
      
      setLoading(false);
    } catch (err) {
      console.error('Error loading data:', err);
      setError(err.message);
      setLoading(false);
    }
  };

  const handleLayerToggle = (layerName) => {
    setLayers(prev => ({
      ...prev,
      [layerName]: !prev[layerName]
    }));
  };

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
  };

  return (
    <div className="flex flex-col h-screen">
      <Header />
      
      <div className="flex flex-1 overflow-hidden">
        <Sidebar
          layers={layers}
          onLayerToggle={handleLayerToggle}
          filters={filters}
          onFilterChange={handleFilterChange}
          drillHoleCount={drillHoles.length}
        />
        
        <main className="flex-1 relative">
          {error && (
            <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-[1000] bg-red-600 text-white px-6 py-3 rounded-lg shadow-lg">
              Error: {error}
            </div>
          )}
          
          {loading && (
            <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-[1000]">
              <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500"></div>
            </div>
          )}
          
          <MapView
            drillHoles={drillHoles}
            prospectivityData={prospectivityData}
            layers={layers}
            loading={loading}
          />
        </main>
      </div>
    </div>
  );
}

export default App;
