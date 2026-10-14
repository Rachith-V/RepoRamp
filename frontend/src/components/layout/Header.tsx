import React, { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { api } from '../../services/api';

interface HeaderProps {
  title: string;
  subtitle?: string;
  onNewAnalysisClick: () => void;
}

export const Header: React.FC<HeaderProps> = ({ title, subtitle, onNewAnalysisClick }) => {
  const [backendOnline, setBackendOnline] = useState<boolean>(true);

  useEffect(() => {
    api.getHealth()
      .then(() => setBackendOnline(true))
      .catch(() => setBackendOnline(false));

    const interval = setInterval(() => {
      api.getHealth()
        .then(() => setBackendOnline(true))
        .catch(() => setBackendOnline(false));
    }, 15000);

    return () => clearInterval(interval);
  }, []);

  return (
    <header className="h-16 bg-[#161b22]/90 backdrop-blur border-b border-[#30363d] px-8 flex items-center justify-between sticky top-0 z-20">
      <div>
        <h1 className="text-lg font-semibold text-white tracking-tight leading-none mb-0.5">{title}</h1>
        {subtitle && <p className="text-xs text-gray-400">{subtitle}</p>}
      </div>

      <div className="flex items-center gap-3">
        {/* Backend health status pill */}
        <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#21262d] border border-[#30363d] text-xs font-mono">
          <span className={`w-2 h-2 rounded-full ${backendOnline ? 'bg-emerald-400 animate-pulse' : 'bg-rose-500'}`} />
          <span className="text-gray-300">{backendOnline ? 'FastAPI API Live' : 'API Offline'}</span>
        </div>

        <button
          onClick={onNewAnalysisClick}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition shadow-sm"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Analyze Repository</span>
        </button>
      </div>
    </header>
  );
};
