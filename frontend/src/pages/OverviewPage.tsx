import React, { useState, useEffect } from 'react';
import {
  Search,
  FolderGit2,
  PlaySquare,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  ExternalLink,
  Cpu,
  Layers,
  ArrowRight,
} from 'lucide-react';
import { api } from '../services/api';
import { Repository, LaunchJob, CompatibilityReport } from '../types';

interface OverviewPageProps {
  onAnalyzeUrl: (url: string) => void;
  onSelectRepo: (id: string) => void;
}

export const OverviewPage: React.FC<OverviewPageProps> = ({ onAnalyzeUrl, onSelectRepo }) => {
  const [quickUrl, setQuickUrl] = useState('');
  const [repositories, setRepositories] = useState<Repository[]>([]);
  const [launches, setLaunches] = useState<LaunchJob[]>([]);
  const [preflight, setPreflight] = useState<CompatibilityReport['host_environment'] | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.listRepositories().catch(() => []),
      api.listLaunches().catch(() => []),
      api.getHostPreflight().catch(() => null),
    ]).then(([repos, pastLaunches, hostEnv]) => {
      setRepositories(repos);
      setLaunches(pastLaunches);
      setPreflight(hostEnv);
      setLoading(false);
    });
  }, []);

  const handleQuickSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!quickUrl.trim()) return;
    onAnalyzeUrl(quickUrl.trim());
  };

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Hero Search Box */}
      <div className="p-8 rounded-xl bg-gradient-to-b from-[#1c2128] to-[#161b22] border border-[#30363d] shadow-lg">
        <div className="max-w-2xl">
          <span className="text-xs uppercase tracking-wider font-semibold text-indigo-400 font-mono block mb-2">
            Repository Intelligence & Verification Engine
          </span>
          <h2 className="text-2xl font-semibold text-white tracking-tight mb-2">
            Inspect, evaluate, and safely run any public GitHub repository.
          </h2>
          <p className="text-sm text-gray-400 mb-6 leading-relaxed">
            RepoRamp performs real deterministic AST parsing, dependency manifest inspection, OSV vulnerability queries,
            license compliance audits, host runtime preflight, and controlled isolated execution.
          </p>

          <form onSubmit={handleQuickSubmit} className="flex gap-2.5">
            <div className="relative flex-1">
              <Search className="w-4 h-4 absolute left-3.5 top-3.5 text-gray-400" />
              <input
                type="text"
                value={quickUrl}
                onChange={(e) => setQuickUrl(e.target.value)}
                placeholder="https://github.com/owner/repository"
                className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg pl-10 pr-4 py-2.5 text-sm text-white placeholder-gray-400 focus:outline-none focus:border-indigo-500 font-mono transition"
              />
            </div>
            <button
              type="submit"
              disabled={!quickUrl.trim()}
              className="px-5 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium transition shadow disabled:opacity-50 flex items-center gap-2"
            >
              <span>Analyze Repo</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>
        </div>
      </div>

      {/* Host Preflight Matrix */}
      <div>
        <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-3 flex items-center gap-2">
          <Cpu className="w-4 h-4 text-indigo-400" />
          <span>Host Machine Runtimes & Preflight</span>
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="p-4 rounded-lg bg-[#161b22] border border-[#30363d]">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs text-gray-400">Operating System</span>
              <span className="text-[11px] font-mono text-indigo-400">{preflight?.architecture || 'x86_64'}</span>
            </div>
            <p className="text-sm font-semibold text-white">{preflight?.os || 'Windows'} {preflight?.os_release || ''}</p>
          </div>

          <div className="p-4 rounded-lg bg-[#161b22] border border-[#30363d]">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs text-gray-400">Python Runtime</span>
              {preflight?.python?.installed ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              ) : (
                <XCircle className="w-4 h-4 text-rose-400" />
              )}
            </div>
            <p className="text-sm font-semibold text-white">
              {preflight?.python?.version ? `Python ${preflight.python.version}` : 'Not detected in PATH'}
            </p>
          </div>

          <div className="p-4 rounded-lg bg-[#161b22] border border-[#30363d]">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs text-gray-400">Node.js Runtime</span>
              {preflight?.node?.installed ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              ) : (
                <XCircle className="w-4 h-4 text-rose-400" />
              )}
            </div>
            <p className="text-sm font-semibold text-white">
              {preflight?.node?.version ? `Node.js ${preflight.node.version}` : 'Not detected in PATH'}
            </p>
          </div>

          <div className="p-4 rounded-lg bg-[#161b22] border border-[#30363d]">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs text-gray-400">Docker Daemon</span>
              {preflight?.docker_daemon ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              ) : (
                <AlertTriangle className="w-4 h-4 text-amber-400" />
              )}
            </div>
            <p className="text-sm font-semibold text-white">
              {preflight?.docker_daemon ? 'Operational Engine' : 'CLI ready (Engine stopped)'}
            </p>
          </div>
        </div>
      </div>

      {/* Two Column Section: Recent Repositories and Past Launches */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Repositories */}
        <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <FolderGit2 className="w-4 h-4 text-indigo-400" />
              <span>Ingested Repositories ({repositories.length})</span>
            </h3>
            <span className="text-xs text-gray-400 font-mono">Managed Workspaces</span>
          </div>

          {repositories.length === 0 ? (
            <div className="py-8 text-center border border-dashed border-[#30363d] rounded-lg">
              <p className="text-sm text-gray-400">No repositories ingested yet.</p>
              <p className="text-xs text-gray-400 mt-1">Paste a GitHub URL above to start your first analysis.</p>
            </div>
          ) : (
            <div className="space-y-2.5">
              {repositories.slice(0, 5).map((repo) => (
                <div
                  key={repo.id}
                  onClick={() => onSelectRepo(repo.id)}
                  className="p-3.5 rounded-lg bg-[#0d1117] border border-[#30363d] hover:border-indigo-500/50 cursor-pointer transition flex items-center justify-between group"
                >
                  <div className="space-y-1">
                    <p className="text-sm font-semibold text-white group-hover:text-indigo-400 transition flex items-center gap-1.5">
                      <span>{repo.owner}/{repo.name}</span>
                      <ExternalLink className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition" />
                    </p>
                    <div className="flex items-center gap-2 text-xs text-gray-400 font-mono">
                      <span>branch: {repo.default_branch}</span>
                      {repo.current_revision && <span>rev: {repo.current_revision.slice(0, 7)}</span>}
                    </div>
                  </div>

                  <div>
                    <span
                      className={`px-2 py-0.5 rounded text-[11px] font-mono font-medium ${
                        repo.status === 'ANALYZED'
                          ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                          : repo.status === 'FAILED'
                          ? 'bg-rose-950 text-rose-400 border border-rose-800'
                          : 'bg-amber-950 text-amber-400 border border-amber-800 animate-pulse'
                      }`}
                    >
                      {repo.status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Launches */}
        <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <PlaySquare className="w-4 h-4 text-emerald-400" />
              <span>Launch & Execution Activity</span>
            </h3>
            <span className="text-xs text-gray-400 font-mono">Controlled Runs</span>
          </div>

          {launches.length === 0 ? (
            <div className="py-8 text-center border border-dashed border-[#30363d] rounded-lg">
              <p className="text-sm text-gray-400">No applications launched yet.</p>
              <p className="text-xs text-gray-400 mt-1">Review a setup plan and approve execution to start a local application.</p>
            </div>
          ) : (
            <div className="space-y-2.5">
              {launches.slice(0, 5).map((l) => (
                <div
                  key={l.id}
                  onClick={() => onSelectRepo(l.repository_id)}
                  className="p-3.5 rounded-lg bg-[#0d1117] border border-[#30363d] hover:border-emerald-500/50 cursor-pointer transition flex items-center justify-between"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-mono text-gray-300">Launch #{l.id.slice(0, 8)}</span>
                      <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-[#21262d] text-gray-400">
                        {l.execution_mode}
                      </span>
                    </div>
                    <p className="text-xs text-gray-400 font-mono">
                      {l.local_url ? `Target: ${l.local_url}` : 'Managed Subprocess'}
                    </p>
                  </div>

                  <div>
                    <span
                      className={`px-2 py-0.5 rounded text-[11px] font-mono font-medium ${
                        l.status === 'HEALTHY'
                          ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                          : l.status === 'RUNNING'
                          ? 'bg-blue-950 text-blue-400 border border-blue-800'
                          : l.status === 'FAILED'
                          ? 'bg-rose-950 text-rose-400 border border-rose-800'
                          : 'bg-gray-800 text-gray-300 border border-gray-700'
                      }`}
                    >
                      {l.status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
