import React, { useState } from 'react';
import { 
  Layers, 
  Filter, 
  ChevronDown, 
  ChevronRight,
  Eye,
  EyeOff,
  BarChart3
} from 'lucide-react';

function Sidebar({ layers, onLayerToggle, filters, onFilterChange, drillHoleCount }) {
  const [expandedSections, setExpandedSections] = useState({
    layers: true,
    prospectivityLayers: false,
    filters: true,
    stats: true,
  });

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const layerConfig = [
    { key: 'drillHoles', label: 'Drill Holes', color: '#3b82f6', description: 'Mineral exploration drill sites' },
    { key: 'prospectivity', label: 'Prospectivity Heatmap', color: '#8b5cf6', description: 'ML-predicted target zones' },
    { key: 'faults', label: 'Geological Faults', color: '#ef4444', description: 'GSWA fault lines' },
    { key: 'tenements', label: 'Mining Tenements', color: '#f59e0b', description: 'Active mining leases' },
    { key: 'geology', label: 'Bedrock Geology', color: '#10b981', description: 'Lithology units' },
    { key: 'geophysics', label: 'Geophysical Data', color: '#06b6d4', description: 'Magnetic & gravity' },
  ];

  const prospectivityLayerConfig = [
    { key: 'prospectivityGridded', label: 'Prospectivity Grid (ML)', color: '#dc2626', description: 'Gridded ML prospectivity predictions aggregated to cells' },
    { key: 'prospectivityHeatmap', label: 'Prospectivity Heatmap (ML)', color: '#f97316', description: 'Pixel-level ML prospectivity scores' },
  ];

  const commodityOptions = [
    'Lithium',
    'Rare Earth Elements',
    'Gold',
    'Copper',
    'Nickel',
    'Tantalum',
    'Iron Ore'
  ];

  const handleCommodityToggle = (commodity) => {
    const current = filters.commodities || [];
    const updated = current.includes(commodity)
      ? current.filter(c => c !== commodity)
      : [...current, commodity];
    
    onFilterChange({ ...filters, commodities: updated });
  };

  return (
    <aside className="w-80 bg-slate-900 border-r border-slate-700 overflow-y-auto">
      {/* Layers Section */}
      <div className="border-b border-slate-700">
        <button
          onClick={() => toggleSection('layers')}
          className="w-full px-4 py-3 flex items-center justify-between hover:bg-slate-800 transition-colors"
        >
          <div className="flex items-center space-x-2">
            <Layers className="w-5 h-5 text-blue-400" />
            <span className="font-semibold">Data Layers</span>
          </div>
          {expandedSections.layers ? (
            <ChevronDown className="w-4 h-4 text-slate-400" />
          ) : (
            <ChevronRight className="w-4 h-4 text-slate-400" />
          )}
        </button>
        
        {expandedSections.layers && (
          <div className="px-4 py-3 space-y-2">
            {layerConfig.map(layer => (
              <div
                key={layer.key}
                className="p-3 rounded-lg bg-slate-800 hover:bg-slate-750 transition-colors"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <div
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: layer.color }}
                    />
                    <span className="text-sm font-medium">{layer.label}</span>
                  </div>
                  <button
                    onClick={() => onLayerToggle(layer.key)}
                    className="p-1 hover:bg-slate-700 rounded"
                  >
                    {layers[layer.key] ? (
                      <Eye className="w-4 h-4 text-green-400" />
                    ) : (
                      <EyeOff className="w-4 h-4 text-slate-500" />
                    )}
                  </button>
                </div>
                <p className="text-xs text-slate-400">{layer.description}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* ML Prospectivity Predictions Section */}
      <div className="border-b border-slate-700">
        <button
          onClick={() => toggleSection('prospectivityLayers')}
          className="w-full px-4 py-3 flex items-center justify-between hover:bg-slate-800 transition-colors"
        >
          <div className="flex items-center space-x-2">
            <BarChart3 className="w-5 h-5 text-red-400" />
            <span className="font-semibold">ML Predictions</span>
            <span className="text-xs bg-red-500/20 text-red-400 px-2 py-0.5 rounded">ML</span>
          </div>
          {expandedSections.prospectivityLayers ? (
            <ChevronDown className="w-4 h-4 text-slate-400" />
          ) : (
            <ChevronRight className="w-4 h-4 text-slate-400" />
          )}
        </button>
        
        {expandedSections.prospectivityLayers && (
          <div className="px-4 py-3 space-y-2">
            {prospectivityLayerConfig.map(layer => (
              <div
                key={layer.key}
                className="p-3 rounded-lg bg-slate-800 hover:bg-slate-750 transition-colors"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <div
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: layer.color }}
                    />
                    <span className="text-sm font-medium">{layer.label}</span>
                  </div>
                  <button
                    onClick={() => onLayerToggle(layer.key)}
                    className="p-1 hover:bg-slate-700 rounded"
                  >
                    {layers[layer.key] ? (
                      <Eye className="w-4 h-4 text-green-400" />
                    ) : (
                      <EyeOff className="w-4 h-4 text-slate-500" />
                    )}
                  </button>
                </div>
                <p className="text-xs text-slate-400">{layer.description}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Filters Section */}
      <div className="border-b border-slate-700">
        <button
          onClick={() => toggleSection('filters')}
          className="w-full px-4 py-3 flex items-center justify-between hover:bg-slate-800 transition-colors"
        >
          <div className="flex items-center space-x-2">
            <Filter className="w-5 h-5 text-purple-400" />
            <span className="font-semibold">Filters</span>
          </div>
          {expandedSections.filters ? (
            <ChevronDown className="w-4 h-4 text-slate-400" />
          ) : (
            <ChevronRight className="w-4 h-4 text-slate-400" />
          )}
        </button>
        
        {expandedSections.filters && (
          <div className="px-4 py-3 space-y-4">
            {/* Grade Range */}
            <div>
              <label className="text-sm font-medium text-slate-300 mb-2 block">
                Lithium Grade (%)
              </label>
              <div className="flex items-center space-x-3">
                <input
                  type="number"
                  placeholder="Min"
                  value={filters.minGrade}
                  onChange={(e) => onFilterChange({ ...filters, minGrade: parseFloat(e.target.value) })}
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded text-sm"
                  step="0.1"
                />
                <span className="text-slate-500">-</span>
                <input
                  type="number"
                  placeholder="Max"
                  value={filters.maxGrade}
                  onChange={(e) => onFilterChange({ ...filters, maxGrade: parseFloat(e.target.value) })}
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded text-sm"
                  step="0.1"
                />
              </div>
            </div>

            {/* Commodities */}
            <div>
              <label className="text-sm font-medium text-slate-300 mb-2 block">
                Target Commodities
              </label>
              <div className="space-y-2">
                {commodityOptions.map(commodity => (
                  <label
                    key={commodity}
                    className="flex items-center space-x-2 cursor-pointer hover:bg-slate-800 p-2 rounded"
                  >
                    <input
                      type="checkbox"
                      checked={(filters.commodities || []).includes(commodity)}
                      onChange={() => handleCommodityToggle(commodity)}
                      className="rounded border-slate-600 text-blue-600 focus:ring-blue-500"
                    />
                    <span className="text-sm">{commodity}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Statistics Section */}
      <div>
        <button
          onClick={() => toggleSection('stats')}
          className="w-full px-4 py-3 flex items-center justify-between hover:bg-slate-800 transition-colors"
        >
          <div className="flex items-center space-x-2">
            <BarChart3 className="w-5 h-5 text-green-400" />
            <span className="font-semibold">Statistics</span>
          </div>
          {expandedSections.stats ? (
            <ChevronDown className="w-4 h-4 text-slate-400" />
          ) : (
            <ChevronRight className="w-4 h-4 text-slate-400" />
          )}
        </button>
        
        {expandedSections.stats && (
          <div className="px-4 py-3 space-y-3">
            <div className="p-3 bg-slate-800 rounded-lg">
              <p className="text-xs text-slate-400 mb-1">Total Drill Holes</p>
              <p className="text-2xl font-bold text-blue-400">{drillHoleCount.toLocaleString()}</p>
            </div>
            
            <div className="p-3 bg-slate-800 rounded-lg">
              <p className="text-xs text-slate-400 mb-1">Active Layers</p>
              <p className="text-2xl font-bold text-purple-400">
                {Object.values(layers).filter(Boolean).length}
              </p>
            </div>

            <div className="p-3 bg-slate-800 rounded-lg">
              <p className="text-xs text-slate-400 mb-1">Data Coverage</p>
              <p className="text-2xl font-bold text-green-400">Western Australia</p>
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}

export default Sidebar;
