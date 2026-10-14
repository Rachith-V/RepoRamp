import React, { useEffect, useState } from 'react';
import {
  Compass,
  Search,
  FolderGit2,
  PlaySquare,
  Settings,
  ShieldCheck,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Terminal,
} from 'lucide-react';
import { api } from '../../services/api';
import { CompatibilityReport } from '../../types';

interface SidebarProps {
  currentTab: string;
  setCurrentTab: (tab: string) => void;
  selectedRepoId: string | null;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentTab, setCurrentTab, selectedRepoId }) => {
  const [preflight, setPreflight] = useState<CompatibilityReport['host_environment'] | null>(null);

  useEffect(() => {
    api.getHostPreflight().then(setPreflight).catch(() => {});
  }, []);

  const navItems = [
    { id: 'overview', label: 'Overview', icon: Compass },
    { id: 'analyze', label: 'Analyze Repository', icon: Search },
    { id: 'repositories', label: 'My Repositories', icon: FolderGit2 },
    { id: 'launches', label: 'Launch History', icon: PlaySquare },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside className="w-64 bg-[#161b22] border-r border-[#30363d] flex flex-col justify-between select-none">
      <div>
        {/* Brand */}
        <div className="p-5 border-b border-[#30363d] flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white shadow-md shadow-indigo-950 font-bold tracking-tight">
              <Terminal className="w-4 h-4" />
            </div>
            <div>
              <span className="font-semibold text-white text-base tracking-tight block">RepoRamp</span>
              <span className="text-[10px] text-gray-400 block tracking-wide uppercase font-mono">Dev Engine v1.0</span>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentTab(item.id)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-md text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-indigo-600/15 text-indigo-400 border border-indigo-500/30'
                    : 'text-gray-400 hover:text-gray-200 hover:bg-[#21262d]'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-indigo-400' : 'text-gray-400'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}

          {selectedRepoId && (
            <div className="pt-4 mt-4 border-t border-[#30363d]">
              <span className="px-3.5 text-[11px] font-semibold text-gray-400 uppercase tracking-wider block mb-1">
                Active Dossier
              </span>
              <button
                onClick={() => setCurrentTab('repo_detail')}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-md text-sm font-medium transition-all ${
                  currentTab === 'repo_detail'
                    ? 'bg-emerald-600/15 text-emerald-400 border border-emerald-500/30'
                    : 'text-gray-400 hover:text-gray-200 hover:bg-[#21262d]'
                }`}
              >
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span>Repository Review</span>
              </button>
            </div>
          )}
        </nav>
      </div>

      {/* Preflight Environment Mini-Card */}
      <div className="p-3 border-t border-[#30363d] bg-[#0d1117]/60">
        <div className="px-2 py-1.5 flex items-center justify-between text-xs text-gray-400 font-medium">
          <span>Host Runtime</span>
          <span className="text-[10px] text-gray-400 uppercase">{preflight?.os || 'System'}</span>
        </div>
        <div className="mt-1 space-y-1 text-xs">
          <div className="flex items-center justify-between px-2 py-1 bg-[#161b22] rounded border border-[#30363d]/60">
            <span className="text-gray-300">Python</span>
            {preflight?.python?.installed ? (
              <span className="text-emerald-400 flex items-center gap-1 font-mono text-[11px]">
                <CheckCircle2 className="w-3 h-3" /> {preflight.python.version || 'OK'}
              </span>
            ) : (
              <span className="text-rose-400 flex items-center gap-1 font-mono text-[11px]">
                <XCircle className="w-3 h-3" /> Missing
              </span>
            )}
          </div>

          <div className="flex items-center justify-between px-2 py-1 bg-[#161b22] rounded border border-[#30363d]/60">
            <span className="text-gray-300">Node</span>
            {preflight?.node?.installed ? (
              <span className="text-emerald-400 flex items-center gap-1 font-mono text-[11px]">
                <CheckCircle2 className="w-3 h-3" /> {preflight.node.version || 'OK'}
              </span>
            ) : (
              <span className="text-rose-400 flex items-center gap-1 font-mono text-[11px]">
                <XCircle className="w-3 h-3" /> Missing
              </span>
            )}
          </div>

          <div className="flex items-center justify-between px-2 py-1 bg-[#161b22] rounded border border-[#30363d]/60">
            <span className="text-gray-300">Docker Daemon</span>
            {preflight?.docker_daemon ? (
              <span className="text-emerald-400 flex items-center gap-1 font-mono text-[11px]">
                <CheckCircle2 className="w-3 h-3" /> Active
              </span>
            ) : (
              <span className="text-amber-400 flex items-center gap-1 font-mono text-[11px]" title="Docker installed but engine stopped">
                <AlertTriangle className="w-3 h-3" /> Stopped
              </span>
            )}
          </div>
        </div>
      </div>
    </aside>
  );
};
