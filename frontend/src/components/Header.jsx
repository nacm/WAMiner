import React from 'react';
import { MapPin } from 'lucide-react';

function Header() {
  return (
    <header className="bg-slate-900 border-b border-slate-700 px-6 py-4 shadow-lg">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="bg-gradient-to-br from-blue-500 to-purple-600 p-2 rounded-lg">
            <MapPin className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold gradient-text">
              MineExplorer
            </h1>
            <p className="text-sm text-slate-400">
              WA Critical Minerals Prospectivity Platform
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-4">
          <div className="text-right">
            <p className="text-xs text-slate-400">Data Source</p>
            <p className="text-sm font-semibold text-blue-400">
              Geoscience Australia + WA DMIRS
            </p>
          </div>
          
          <div className="h-10 w-px bg-slate-700"></div>
          
          <button className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg text-sm font-medium transition-colors">
            Export Map
          </button>
        </div>
      </div>
    </header>
  );
}

export default Header;
