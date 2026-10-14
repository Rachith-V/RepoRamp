import React, { useState, useEffect } from 'react';
import {
  Search,
  CheckCircle2,
  AlertCircle,
  Loader2,
  ArrowRight,
  GitBranch,
  RefreshCw,
  FolderGit2,
  FileCode,
  ShieldCheck,
  Check,
  Terminal,
} from 'lucide-react';
import { api } from '../services/api';
import { Repository } from '../types';

interface AnalyzePageProps {
  initialUrl?: string;
  onAnalysisComplete: (repoId: string) => void;
}

export const AnalyzePage: React.FC<AnalyzePageProps> = ({ initialUrl = '', onAnalysisComplete }) => {
  const [url, setUrl] = useState(initialUrl);
  const [branch, setBranch] = useState('');
  const [forceFresh, setForceFresh] = useState(false);
  const [activeRepo, setActiveRepo] = useState<Repository | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Poll repository status if in progress
  useEffect(() => {
    if (!activeRepo) return;
    if (activeRepo.status === 'ANALYZED' || activeRepo.status === 'FAILED') return;

    const interval = setInterval(async () => {
      try {
        const updated = await api.getRepository(activeRepo.id);
        setActiveRepo(updated);
        if (updated.status === 'ANALYZED') {
          clearInterval(interval);
        } else if (updated.status === 'FAILED') {
          setError(updated.error_message || 'Pipeline analysis failed.');
          clearInterval(interval);
        }
      } catch (err: any) {
        // network or server glitch
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [activeRepo]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim()) return;

    setError(null);
    setIsSubmitting(true);

    try {
      const repo = await api.submitRepository(url.trim(), branch.trim() || undefined, forceFresh);
      setActiveRepo(repo);
    } catch (err: any) {
      setError(err.message || 'Failed to submit repository.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const setExampleUrl = (example: string) => {
    setUrl(example);
    setError(null);
  };

  const steps = [
    { title: 'URL Validation & Host Policy', desc: 'Verify HTTPS GitHub domain and sanitize input tokens' },
    { title: 'Managed Shallow Clone', desc: 'Create sandboxed workspace and retrieve revision commit' },
    { title: 'Deterministic Static Intelligence', desc: 'Inspect manifests, entrypoints, and Python AST imports' },
    { title: 'Security & OSV Scanner Audit', desc: 'Audit licenses, dangerous scripts, and vulnerability databases' },
    { title: 'Host Compatibility Evaluation', desc: 'Cross-check repo requirements against host machine tools' },
    { title: 'Verified Setup Plan Synthesis', desc: 'Generate ordered, labeled installation and startup commands' },
  ];

  const getStepStatus = (index: number) => {
    if (!activeRepo) return 'idle';
    if (activeRepo.status === 'FAILED') return index === 1 ? 'error' : 'idle';
    if (activeRepo.status === 'ANALYZED') return 'completed';

    if (activeRepo.status === 'CLONING') {
      if (index === 0) return 'completed';
      if (index === 1) return 'active';
      return 'idle';
    }

    if (activeRepo.status === 'ANALYZING') {
      if (index < 2) return 'completed';
      if (index === 2 || index === 3) return 'active';
      return 'idle';
    }

    return 'idle';
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div>
        <h2 className="text-xl font-semibold text-white tracking-tight mb-1">Ingest & Analyze Repository</h2>
        <p className="text-sm text-gray-400">
          Paste any public GitHub repository URL. RepoRamp clones it into a managed workspace and performs deterministic analysis.
        </p>
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] space-y-5">
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-gray-300 mb-2">
            GitHub Repository URL
          </label>
          <div className="relative">
            <Search className="w-4 h-4 absolute left-3.5 top-3.5 text-gray-400" />
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://github.com/fastapi/fastapi"
              className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg pl-10 pr-4 py-2.5 text-sm text-white placeholder-gray-400 focus:outline-none focus:border-indigo-500 font-mono transition"
            />
          </div>
        </div>

        {/* Quick Example Pills */}
        <div className="flex items-center gap-2 text-xs text-gray-400">
          <span className="font-medium">Examples:</span>
          <button
            type="button"
            onClick={() => setExampleUrl('https://github.com/tiangolo/fastapi')}
            className="px-2.5 py-1 rounded bg-[#21262d] hover:bg-[#30363d] text-gray-300 font-mono transition"
          >
            tiangolo/fastapi
          </button>
          <button
            type="button"
            onClick={() => setExampleUrl('https://github.com/expressjs/express')}
            className="px-2.5 py-1 rounded bg-[#21262d] hover:bg-[#30363d] text-gray-300 font-mono transition"
          >
            expressjs/express
          </button>
          <button
            type="button"
            onClick={() => setExampleUrl('https://github.com/pallets/flask')}
            className="px-2.5 py-1 rounded bg-[#21262d] hover:bg-[#30363d] text-gray-300 font-mono transition"
          >
            pallets/flask
          </button>
        </div>

        {/* Advanced Options */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-[#30363d]/60">
          <div>
            <label className="block text-xs font-medium text-gray-300 mb-1 flex items-center gap-1.5">
              <GitBranch className="w-3.5 h-3.5 text-gray-400" />
              <span>Target Branch or Tag (Optional)</span>
            </label>
            <input
              type="text"
              value={branch}
              onChange={(e) => setBranch(e.target.value)}
              placeholder="main, master, v1.0.0..."
              className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-3.5 py-2 text-xs text-white placeholder-gray-400 focus:outline-none focus:border-indigo-500 font-mono"
            />
          </div>

          <div className="flex items-center gap-2 pt-5">
            <input
              type="checkbox"
              id="forceFresh"
              checked={forceFresh}
              onChange={(e) => setForceFresh(e.target.checked)}
              className="rounded bg-[#0d1117] border-[#30363d] text-indigo-600 focus:ring-0 w-4 h-4"
            />
            <label htmlFor="forceFresh" className="text-xs text-gray-300 cursor-pointer">
              Force fresh clone (ignore previously cached workspace)
            </label>
          </div>
        </div>

        {error && (
          <div className="p-3.5 rounded-lg bg-rose-950/40 border border-rose-800 text-rose-300 text-xs flex items-center gap-2.5">
            <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex justify-end pt-2">
          <button
            type="submit"
            disabled={isSubmitting || !url.trim()}
            className="px-6 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium transition shadow flex items-center gap-2 disabled:opacity-50"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Dispatching Pipeline...</span>
              </>
            ) : (
              <>
                <span>Begin Ingestion & Analysis</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      </form>

      {/* Real Progress Pipeline Indicator */}
      {activeRepo && (
        <div className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] space-y-6">
          <div className="flex items-center justify-between border-b border-[#30363d] pb-4">
            <div>
              <h3 className="text-base font-semibold text-white flex items-center gap-2">
                <span>Pipeline Status:</span>
                <span
                  className={`px-2 py-0.5 rounded text-xs font-mono font-medium ${
                    activeRepo.status === 'ANALYZED'
                      ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                      : activeRepo.status === 'FAILED'
                      ? 'bg-rose-950 text-rose-400 border border-rose-800'
                      : 'bg-indigo-950 text-indigo-400 border border-indigo-800 animate-pulse'
                  }`}
                >
                  {activeRepo.status}
                </span>
              </h3>
              <p className="text-xs text-gray-400 font-mono mt-0.5">
                Target: {activeRepo.owner}/{activeRepo.name} ({activeRepo.url})
              </p>
            </div>

            {activeRepo.status === 'ANALYZED' && (
              <button
                onClick={() => onAnalysisComplete(activeRepo.id)}
                className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium transition flex items-center gap-2 shadow"
              >
                <span>View Full Repository Dossier</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <div className="space-y-4">
            {steps.map((st, idx) => {
              const status = getStepStatus(idx);
              return (
                <div key={idx} className="flex items-start gap-3.5">
                  <div className="pt-0.5">
                    {status === 'completed' ? (
                      <div className="w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center border border-emerald-500/40">
                        <Check className="w-3 h-3" />
                      </div>
                    ) : status === 'active' ? (
                      <div className="w-5 h-5 rounded-full bg-indigo-500/20 text-indigo-400 flex items-center justify-center border border-indigo-500/40">
                        <Loader2 className="w-3 h-3 animate-spin" />
                      </div>
                    ) : status === 'error' ? (
                      <div className="w-5 h-5 rounded-full bg-rose-500/20 text-rose-400 flex items-center justify-center border border-rose-500/40">
                        <AlertCircle className="w-3 h-3" />
                      </div>
                    ) : (
                      <div className="w-5 h-5 rounded-full bg-[#21262d] text-gray-400 flex items-center justify-center border border-[#30363d] text-[10px] font-mono">
                        {idx + 1}
                      </div>
                    )}
                  </div>

                  <div className="flex-1">
                    <p
                      className={`text-sm font-medium ${
                        status === 'completed'
                          ? 'text-gray-200'
                          : status === 'active'
                          ? 'text-indigo-400 font-semibold'
                          : status === 'error'
                          ? 'text-rose-400'
                          : 'text-gray-400'
                      }`}
                    >
                      {st.title}
                    </p>
                    <p className="text-xs text-gray-400">{st.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
