import React from 'react';

function Legend({ layers }) {
  if (!Object.values(layers).some(Boolean)) {
    return null;
  }

  return (
    <div className="absolute bottom-6 right-6 z-[1000] bg-slate-900/95 backdrop-blur-sm border border-slate-700 rounded-lg p-4 shadow-xl max-w-xs">
      <h3 className="font-bold text-sm mb-3 text-slate-200">Map Legend</h3>
      
      <div className="space-y-3">
        {layers.drillHoles && (
          <div>
            <p className="text-xs font-semibold text-slate-300 mb-2">Drill Holes (by Li Grade)</p>
            <div className="space-y-1">
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 rounded-full bg-red-600"></div>
                <span className="text-xs text-slate-400">&gt; 1.5% Li₂O</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 rounded-full bg-orange-500"></div>
                <span className="text-xs text-slate-400">1.0 - 1.5% Li₂O</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 rounded-full bg-yellow-500"></div>
                <span className="text-xs text-slate-400">0.5 - 1.0% Li₂O</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 rounded-full bg-blue-500"></div>
                <span className="text-xs text-slate-400">&lt; 0.5% Li₂O</span>
              </div>
            </div>
          </div>
        )}

        {layers.prospectivity && (
          <div>
            <p className="text-xs font-semibold text-slate-300 mb-2">Prospectivity Score</p>
            <div className="flex items-center space-x-1">
              <div className="w-8 h-4 bg-gradient-to-r from-blue-500 via-purple-500 to-red-500 rounded"></div>
              <span className="text-xs text-slate-400 ml-2">Low → High</span>
            </div>
          </div>
        )}

        {layers.faults && (
          <div className="flex items-center space-x-2">
            <div className="w-6 h-0.5 bg-red-500"></div>
            <span className="text-xs text-slate-400">Geological Faults</span>
          </div>
        )}

        {layers.tenements && (
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 border-2 border-amber-500"></div>
            <span className="text-xs text-slate-400">Mining Tenements</span>
          </div>
        )}

        {layers.geology && (
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-green-500 opacity-40"></div>
            <span className="text-xs text-slate-400">Lithology Units</span>
          </div>
        )}
      </div>

      <div className="mt-3 pt-3 border-t border-slate-700">
        <p className="text-xs text-slate-500">
          Data: Geoscience Australia, WA DMIRS
        </p>
      </div>
    </div>
  );
}

export default Legend;
