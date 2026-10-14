import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  AlertTriangle,
  Play,
  Square,
  CheckCircle2,
  XCircle,
  FileCode,
  Layers,
  Terminal,
  Cpu,
  ListOrdered,
  FolderTree,
  ExternalLink,
  ChevronRight,
  ChevronDown,
  Info,
  Key,
  Database,
  Box,
  Copy,
  Check,
  RefreshCw,
  Folder,
  FileText,
} from 'lucide-react';
import { api } from '../services/api';
import {
  Repository,
  AnalysisJob,
  SecurityAssessment,
  CompatibilityReport,
  SetupPlan,
  LaunchJob,
  FileTreeNode,
  FileContent,
  ASTFileSymbols,
  ModuleGraph,
} from '../types';

interface RepositoryDetailPageProps {
  repoId: string;
  onBack: () => void;
}

export const RepositoryDetailPage: React.FC<RepositoryDetailPageProps> = ({ repoId, onBack }) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'security' | 'compatibility' | 'setup' | 'launch' | 'explorer'>('overview');
  const [repo, setRepo] = useState<Repository | null>(null);
  const [analysis, setAnalysis] = useState<AnalysisJob | null>(null);
  const [security, setSecurity] = useState<SecurityAssessment | null>(null);
  const [compatibility, setCompatibility] = useState<CompatibilityReport | null>(null);
  const [setupPlan, setSetupPlan] = useState<SetupPlan | null>(null);
  const [loading, setLoading] = useState(true);

  // Launch state
  const [activeLaunch, setActiveLaunch] = useState<LaunchJob | null>(null);
  const [userApproved, setUserApproved] = useState(false);
  const [executionMode, setExecutionMode] = useState<'DOCKER' | 'HOST_PROCESS'>('HOST_PROCESS');
  const [customEnv, setCustomEnv] = useState<Record<string, string>>({});
  const [overrideCmd, setOverrideCmd] = useState('');
  const [isLaunching, setIsLaunching] = useState(false);

  // Explorer state
  const [fileTree, setFileTree] = useState<FileTreeNode | null>(null);
  const [selectedFilePath, setSelectedFilePath] = useState<string | null>(null);
  const [selectedFileContent, setSelectedFileContent] = useState<FileContent | null>(null);
  const [selectedSymbols, setSelectedSymbols] = useState<ASTFileSymbols | null>(null);
  const [moduleGraph, setModuleGraph] = useState<ModuleGraph | null>(null);
  const [copiedText, setCopiedText] = useState<string | null>(null);

  // Fetch all repository data
  const loadAllData = () => {
    setLoading(true);
    Promise.all([
      api.getRepository(repoId),
      api.getRepositoryAnalysis(repoId).catch(() => null),
      api.getRepositorySecurity(repoId).catch(() => null),
      api.getRepositoryCompatibility(repoId).catch(() => null),
      api.getRepositorySetupPlan(repoId).catch(() => null),
    ])
      .then(([r, a, s, c, p]) => {
        setRepo(r);
        setAnalysis(a);
        setSecurity(s);
        setCompatibility(c);
        setSetupPlan(p);

        // Prepopulate custom env from setup plan template
        if (p?.env_template) {
          setCustomEnv(p.env_template);
        }

        // Set default execution mode if Docker daemon is active
        if (c?.host_environment?.docker_daemon && a?.has_docker) {
          setExecutionMode('DOCKER');
        } else {
          setExecutionMode('HOST_PROCESS');
        }

        setLoading(false);
      })
      .catch(() => setLoading(false));
  };

  useEffect(() => {
    loadAllData();
  }, [repoId]);

  // Polling for active launch logs and status
  useEffect(() => {
    if (!activeLaunch || activeLaunch.status === 'TERMINATED' || activeLaunch.status === 'FAILED' || activeLaunch.status === 'HEALTHY') {
      return;
    }

    const interval = setInterval(async () => {
      try {
        const updated = await api.getLaunch(activeLaunch.id);
        setActiveLaunch(updated);
      } catch {
        // ignore
      }
    }, 1500);

    return () => clearInterval(interval);
  }, [activeLaunch]);

  // Load explorer tree when switching to explorer tab
  useEffect(() => {
    if (activeTab === 'explorer' && !fileTree) {
      api.getFileTree(repoId).then(setFileTree).catch(() => {});
      api.getModuleGraph(repoId).then(setModuleGraph).catch(() => {});
    }
  }, [activeTab, fileTree, repoId]);

  // Load file content when a file is clicked in explorer
  const handleSelectFile = async (filePath: string) => {
    setSelectedFilePath(filePath);
    try {
      const content = await api.getFileContent(repoId, filePath);
      setSelectedFileContent(content);
      if (filePath.endsWith('.py')) {
        const syms = await api.getFileSymbols(repoId, filePath);
        setSelectedSymbols(syms);
      } else {
        setSelectedSymbols(null);
      }
    } catch {
      setSelectedFileContent(null);
      setSelectedSymbols(null);
    }
  };

  const handleLaunch = async () => {
    if (!userApproved) return;
    setIsLaunching(true);
    try {
      const job = await api.launchRepository(repoId, {
        execution_mode: executionMode,
        approved: true,
        env_vars: customEnv,
        override_command: overrideCmd.trim() || undefined,
      });
      setActiveLaunch(job);
    } catch (err: any) {
      alert(err.message || 'Failed to start application.');
    } finally {
      setIsLaunching(false);
    }
  };

  const handleTerminate = async () => {
    if (!activeLaunch) return;
    try {
      await api.terminateLaunch(activeLaunch.id);
      const updated = await api.getLaunch(activeLaunch.id);
      setActiveLaunch(updated);
    } catch {
      // ignore
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedText(text);
    setTimeout(() => setCopiedText(null), 2000);
  };

  if (loading || !repo) {
    return (
      <div className="py-24 text-center">
        <RefreshCw className="w-8 h-8 animate-spin text-indigo-400 mx-auto mb-3" />
        <p className="text-sm text-gray-400">Loading repository dossier...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-6xl mx-auto pb-16">
      {/* Top Banner */}
      <div className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <button onClick={onBack} className="text-xs text-gray-400 hover:text-white transition">
              Repositories
            </button>
            <span className="text-gray-400">/</span>
            <span className="text-xs text-gray-300 font-mono">{repo.owner}</span>
            <span className="text-gray-400">/</span>
            <span className="text-xs text-white font-semibold font-mono">{repo.name}</span>
          </div>
          <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-3">
            <span>{repo.name}</span>
            <span
              className={`px-2.5 py-0.5 rounded-full text-xs font-mono font-medium ${
                repo.status === 'ANALYZED'
                  ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                  : 'bg-amber-950 text-amber-400 border border-amber-800'
              }`}
            >
              {repo.status}
            </span>
          </h2>
          <div className="flex items-center gap-4 text-xs text-gray-400 font-mono mt-2">
            <span>branch: <strong className="text-gray-300">{repo.default_branch}</strong></span>
            {repo.current_revision && (
              <span>revision: <strong className="text-gray-300">{repo.current_revision.slice(0, 8)}</strong></span>
            )}
            <span>size: <strong className="text-gray-300">{Math.round(repo.size_bytes / 1024)} KB</strong></span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => setActiveTab('launch')}
            className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium transition flex items-center gap-2 shadow"
          >
            <Play className="w-3.5 h-3.5" />
            <span>Launch Application</span>
          </button>
          <a
            href={repo.url}
            target="_blank"
            rel="noreferrer"
            className="px-3.5 py-2 rounded-lg bg-[#21262d] hover:bg-[#30363d] text-gray-300 text-xs font-medium transition flex items-center gap-1.5"
          >
            <span>GitHub</span>
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="flex border-b border-[#30363d] gap-2 overflow-x-auto select-none">
        {[
          { id: 'overview', label: '1. Overview & Architecture', icon: Layers },
          { id: 'security', label: '2. Security & Suitability', icon: ShieldCheck },
          { id: 'compatibility', label: '3. Compatibility Preflight', icon: Cpu },
          { id: 'setup', label: '4. Setup Plan', icon: ListOrdered },
          { id: 'launch', label: '5. Launch & Verify', icon: Terminal },
          { id: 'explorer', label: '6. Codebase Explorer', icon: FolderTree },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex items-center gap-2 px-4 py-3 text-xs font-medium border-b-2 whitespace-nowrap transition-all ${
                isActive
                  ? 'border-indigo-500 text-indigo-400 bg-indigo-500/5'
                  : 'border-transparent text-gray-400 hover:text-gray-200 hover:border-gray-600'
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab 1: Overview & Architecture */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* Summary Card */}
          <div className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-400 font-mono">
              Project Purpose & Category
            </h3>
            <p className="text-lg text-white font-medium leading-relaxed">
              {analysis?.summary || 'Project intelligence is being computed.'}
            </p>
            <div className="p-4 rounded-lg bg-[#0d1117] border border-[#30363d] text-sm text-gray-300 leading-relaxed">
              <strong className="text-white block mb-1">Architecture Outline:</strong>
              {analysis?.architecture_description || 'Static analysis found standard project structure.'}
            </div>
          </div>

          {/* Metrics Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d]">
              <span className="text-xs text-gray-400 uppercase font-mono block mb-1">Primary Technology</span>
              <p className="text-lg font-bold text-white">{analysis?.primary_language || 'Unknown'}</p>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {Object.entries(analysis?.languages || {}).map(([lang, count]) => (
                  <span key={lang} className="px-2 py-0.5 rounded bg-[#21262d] text-[11px] font-mono text-gray-300">
                    {lang} ({count})
                  </span>
                ))}
              </div>
            </div>

            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d]">
              <span className="text-xs text-gray-400 uppercase font-mono block mb-1">Application Type</span>
              <p className="text-lg font-bold text-white">{analysis?.app_type || 'Module / Library'}</p>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {analysis?.frameworks.map((fw) => (
                  <span key={fw} className="px-2 py-0.5 rounded bg-indigo-950/70 border border-indigo-800 text-[11px] font-mono text-indigo-300 font-medium">
                    {fw}
                  </span>
                ))}
              </div>
            </div>

            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d]">
              <span className="text-xs text-gray-400 uppercase font-mono block mb-1">Ecosystem & CI</span>
              <div className="mt-2 space-y-1.5 text-xs font-mono">
                <div className="flex items-center justify-between">
                  <span className="text-gray-400">Docker Support:</span>
                  <span className={analysis?.has_docker ? 'text-emerald-400' : 'text-gray-400'}>
                    {analysis?.has_docker ? 'Dockerfile Present' : 'None'}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-gray-400">Docker Compose:</span>
                  <span className={analysis?.has_compose ? 'text-emerald-400' : 'text-gray-400'}>
                    {analysis?.has_compose ? 'Compose Ready' : 'None'}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-gray-400">Automated Tests:</span>
                  <span className={analysis?.has_tests ? 'text-emerald-400' : 'text-gray-400'}>
                    {analysis?.has_tests ? 'Tests Detected' : 'No tests found'}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Technical Discoveries */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Entrypoints & Manifests */}
            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-300 flex items-center gap-2">
                <FileCode className="w-4 h-4 text-indigo-400" />
                <span>Entry Points & Manifests</span>
              </h4>
              <div className="space-y-2">
                <span className="text-xs text-gray-400 block font-mono">Discovered Entry Points:</span>
                {analysis?.entrypoints.length === 0 ? (
                  <p className="text-xs text-gray-400 italic">No standard top-level entrypoint detected.</p>
                ) : (
                  analysis?.entrypoints.map((ep) => (
                    <div key={ep} className="px-3 py-1.5 rounded bg-[#0d1117] border border-[#30363d] font-mono text-xs text-emerald-400">
                      {ep}
                    </div>
                  ))
                )}
              </div>
              <div className="space-y-2 pt-2 border-t border-[#30363d]/60">
                <span className="text-xs text-gray-400 block font-mono">Manifest Files:</span>
                <div className="flex flex-wrap gap-1.5">
                  {analysis?.manifests.map((m) => (
                    <span key={m} className="px-2 py-1 rounded bg-[#21262d] text-xs font-mono text-gray-300">
                      {m}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            {/* Environment Variables & Services */}
            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-300 flex items-center gap-2">
                <Key className="w-4 h-4 text-amber-400" />
                <span>Environment Keys & Backing Services</span>
              </h4>
              <div className="space-y-2">
                <span className="text-xs text-gray-400 block font-mono">Discovered Environment Variables (Keys Only):</span>
                {analysis?.env_vars.length === 0 ? (
                  <p className="text-xs text-gray-400 italic">No environment template keys found in repository.</p>
                ) : (
                  <div className="flex flex-wrap gap-1.5">
                    {analysis?.env_vars.map((v) => (
                      <span key={v} className="px-2 py-1 rounded bg-[#0d1117] border border-amber-900/50 text-amber-300 text-xs font-mono">
                        {v}
                      </span>
                    ))}
                  </div>
                )}
              </div>
              <div className="space-y-2 pt-2 border-t border-[#30363d]/60">
                <span className="text-xs text-gray-400 block font-mono">Detected Backing Services:</span>
                {analysis?.services.length === 0 ? (
                  <p className="text-xs text-gray-400 italic">No external databases or caches required.</p>
                ) : (
                  <div className="flex flex-wrap gap-1.5">
                    {analysis?.services.map((s) => (
                      <span key={s} className="px-2 py-1 rounded bg-blue-950/70 border border-blue-800 text-blue-300 text-xs font-mono">
                        {s}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Security & Suitability Assessment */}
      {activeTab === 'security' && (
        <div className="space-y-6">
          {/* 3-Tier Recommendation Header */}
          <div
            className={`p-6 rounded-xl border flex items-start gap-4 ${
              security?.recommendation === 'SUITABLE'
                ? 'bg-emerald-950/30 border-emerald-800 text-emerald-300'
                : security?.recommendation === 'REVIEW_BEFORE_LAUNCH'
                ? 'bg-amber-950/30 border-amber-800 text-amber-300'
                : 'bg-rose-950/30 border-rose-800 text-rose-300'
            }`}
          >
            {security?.recommendation === 'SUITABLE' ? (
              <ShieldCheck className="w-8 h-8 text-emerald-400 shrink-0" />
            ) : security?.recommendation === 'REVIEW_BEFORE_LAUNCH' ? (
              <AlertTriangle className="w-8 h-8 text-amber-400 shrink-0" />
            ) : (
              <ShieldAlert className="w-8 h-8 text-rose-400 shrink-0" />
            )}

            <div className="space-y-1">
              <span className="text-xs uppercase font-mono tracking-wider font-bold">
                Assessment Verdict
              </span>
              <h3 className="text-xl font-bold text-white">
                {security?.recommendation === 'SUITABLE'
                  ? 'Suitable to try'
                  : security?.recommendation === 'REVIEW_BEFORE_LAUNCH'
                  ? 'Review issues before launching'
                  : 'Not recommended for automatic launch'}
              </h3>
              <p className="text-xs leading-relaxed text-gray-300">
                {security?.recommendation === 'SUITABLE'
                  ? 'Permissive license present, documentation instructions verified, and no suspicious script execution patterns detected.'
                  : security?.recommendation === 'REVIEW_BEFORE_LAUNCH'
                  ? 'Some considerations identified (such as dependency warnings, lifecycle hooks, or sparse documentation). Review below.'
                  : 'Critical safety issues detected (such as destructive shell commands or severe script patterns). Do not execute automatically.'}
              </p>
            </div>
          </div>

          {/* License & Documentation Score Gauge */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d]">
              <span className="text-xs text-gray-400 uppercase font-mono block mb-1">License Classification</span>
              <p className="text-lg font-bold text-white">{security?.license_type || 'Unlicensed / Missing'}</p>
              <span className="text-xs font-mono text-gray-400 block mt-1">Status: {security?.license_status}</span>
            </div>

            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d]">
              <span className="text-xs text-gray-400 uppercase font-mono block mb-1">Documentation Score</span>
              <p className="text-lg font-bold text-white">{security?.documentation_score} / 100</p>
              <div className="w-full bg-[#0d1117] h-2 rounded-full mt-2 overflow-hidden border border-[#30363d]">
                <div
                  className="bg-indigo-500 h-full rounded-full transition-all"
                  style={{ width: `${security?.documentation_score || 0}%` }}
                />
              </div>
            </div>

            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d]">
              <span className="text-xs text-gray-400 uppercase font-mono block mb-1">OSV Scanner Status</span>
              <p className="text-sm font-bold text-white">
                {security?.scanner_status.osv_cli === 'available' ? 'OSV CLI Available' : 'OSV REST API Verified'}
              </p>
              <span className="text-[11px] font-mono text-gray-400 block mt-1">
                CLI: {security?.scanner_status.osv_cli} | API: {security?.scanner_status.osv_api || 'checked'}
              </span>
            </div>
          </div>

          {/* Findings List */}
          <div className="space-y-3">
            <h4 className="text-sm font-semibold text-white uppercase tracking-wider font-mono">
              Findings & Evidence Log ({security?.findings.length || 0})
            </h4>

            {security?.findings.length === 0 ? (
              <div className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] text-center">
                <CheckCircle2 className="w-6 h-6 text-emerald-400 mx-auto mb-2" />
                <p className="text-sm text-gray-300 font-medium">Clean audit report.</p>
                <p className="text-xs text-gray-400 mt-1">No vulnerabilities or suspicious lifecycle hooks were detected.</p>
              </div>
            ) : (
              security?.findings.map((finding, idx) => (
                <div
                  key={idx}
                  className={`p-4 rounded-xl bg-[#161b22] border transition ${
                    finding.severity === 'CRITICAL'
                      ? 'border-rose-800/80 bg-rose-950/10'
                      : finding.severity === 'HIGH'
                      ? 'border-orange-800/80 bg-orange-950/10'
                      : finding.severity === 'MEDIUM'
                      ? 'border-amber-800/60 bg-amber-950/10'
                      : 'border-[#30363d]'
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-bold font-mono uppercase ${
                          finding.severity === 'CRITICAL'
                            ? 'bg-rose-900 text-rose-200'
                            : finding.severity === 'HIGH'
                            ? 'bg-orange-900 text-orange-200'
                            : finding.severity === 'MEDIUM'
                            ? 'bg-amber-900 text-amber-200'
                            : 'bg-blue-900 text-blue-200'
                        }`}
                      >
                        {finding.severity}
                      </span>
                      <span className="text-xs font-mono text-gray-400">[{finding.category}]</span>
                      <h5 className="text-sm font-semibold text-white">{finding.title}</h5>
                    </div>

                    {finding.file_path && (
                      <span className="text-xs font-mono text-gray-400">
                        {finding.file_path} {finding.line_number ? `:${finding.line_number}` : ''}
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-gray-300 font-mono bg-[#0d1117] p-2.5 rounded border border-[#30363d]/60 mb-2">
                    {finding.evidence}
                  </p>

                  <div className="flex items-start justify-between text-xs text-gray-400 pt-1">
                    <div>
                      <strong className="text-gray-300">Recommendation:</strong> {finding.recommendation}
                    </div>
                    {finding.limitation && (
                      <span className="text-[11px] text-gray-400 italic ml-4 text-right">
                        Limitation: {finding.limitation}
                      </span>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Tab 3: Environment Compatibility */}
      {activeTab === 'compatibility' && (
        <div className="space-y-6">
          <div
            className={`p-5 rounded-xl border flex items-center justify-between ${
              compatibility?.overall_compatible
                ? 'bg-emerald-950/30 border-emerald-800 text-emerald-300'
                : 'bg-amber-950/30 border-amber-800 text-amber-300'
            }`}
          >
            <div className="flex items-center gap-3">
              {compatibility?.overall_compatible ? (
                <CheckCircle2 className="w-6 h-6 text-emerald-400" />
              ) : (
                <AlertTriangle className="w-6 h-6 text-amber-400" />
              )}
              <div>
                <h4 className="text-base font-bold text-white">
                  {compatibility?.overall_compatible
                    ? 'Target Host is Compatible'
                    : 'Target Host Requires Configuration / Prerequisites'}
                </h4>
                <p className="text-xs text-gray-300">
                  {compatibility?.overall_compatible
                    ? 'Your local workstation has all necessary tools and runtimes required by this project.'
                    : 'Some prerequisites are missing or need service activation before running locally.'}
                </p>
              </div>
            </div>
          </div>

          {/* Requirements Matrix */}
          <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
            <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider font-mono">
              Repository Runtimes vs Host Detection
            </h4>

            <div className="space-y-2.5">
              {compatibility?.requirements.map((req) => (
                <div
                  key={req.tool}
                  className="p-3.5 rounded-lg bg-[#0d1117] border border-[#30363d] flex items-center justify-between"
                >
                  <div className="space-y-0.5">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-semibold text-white uppercase font-mono">{req.tool}</span>
                      <span className="text-xs text-gray-400 font-mono">required: {req.required_version || 'any'}</span>
                    </div>
                    <p className="text-xs text-gray-400">{req.details}</p>
                  </div>

                  <div className="text-right">
                    {req.satisfied ? (
                      <span className="px-2 py-0.5 rounded text-xs font-mono font-medium bg-emerald-950 text-emerald-400 border border-emerald-800 flex items-center gap-1">
                        <Check className="w-3 h-3" /> {req.detected_version || 'Satisfied'}
                      </span>
                    ) : (
                      <span className="px-2 py-0.5 rounded text-xs font-mono font-medium bg-rose-950 text-rose-400 border border-rose-800 flex items-center gap-1">
                        <XCircle className="w-3 h-3" /> Missing / Inactive
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Missing Prerequisites Action Steps */}
          {compatibility?.missing_prerequisites && compatibility.missing_prerequisites.length > 0 && (
            <div className="p-5 rounded-xl bg-[#161b22] border border-amber-800/80 space-y-3">
              <h4 className="text-xs font-semibold text-amber-300 uppercase tracking-wider font-mono flex items-center gap-1.5">
                <AlertTriangle className="w-4 h-4 text-amber-400" />
                <span>Action Required: Missing Prerequisites</span>
              </h4>

              <div className="space-y-2">
                {compatibility.missing_prerequisites.map((m, idx) => (
                  <div key={idx} className="p-3 rounded-lg bg-[#0d1117] border border-[#30363d] text-xs">
                    <strong className="text-white block mb-0.5 font-mono uppercase">{m.tool}:</strong>
                    <span className="text-gray-300">{m.instructions}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tab 4: Setup Plan */}
      {activeTab === 'setup' && (
        <div className="space-y-6">
          <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-2">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-semibold text-white">Synthesized Setup Pipeline</h3>
              <span className="text-xs font-mono px-2 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800">
                Mode: {setupPlan?.runtime_name}
              </span>
            </div>
            <p className="text-xs text-gray-400">
              Each command is tagged by its derivation source: Extracted from docs, Derived from config manifests, or Inferred.
            </p>
          </div>

          {/* Ordered Steps */}
          <div className="space-y-3">
            {setupPlan?.steps.map((step) => (
              <div key={step.order} className="p-4 rounded-xl bg-[#161b22] border border-[#30363d] space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="w-6 h-6 rounded-full bg-[#21262d] border border-[#30363d] text-xs font-mono text-gray-300 flex items-center justify-center font-bold">
                      {step.order}
                    </span>
                    <span className="text-xs font-mono uppercase font-semibold text-gray-300">{step.category}</span>
                  </div>

                  <div className="flex items-center gap-2">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-mono font-medium ${
                        step.source_type === 'EXTRACTED_FROM_DOCS'
                          ? 'bg-purple-950 text-purple-300 border border-purple-800'
                          : step.source_type === 'DERIVED_FROM_CONFIG'
                          ? 'bg-blue-950 text-blue-300 border border-blue-800'
                          : 'bg-gray-800 text-gray-400 border border-gray-700'
                      }`}
                    >
                      {step.source_type.replace(/_/g, ' ')}
                    </span>
                  </div>
                </div>

                <div className="flex items-center justify-between bg-[#0d1117] p-3 rounded-lg border border-[#30363d] font-mono text-xs text-emerald-400">
                  <code>{step.command}</code>
                  <button
                    onClick={() => copyToClipboard(step.command)}
                    className="text-gray-400 hover:text-white transition p-1"
                    title="Copy command"
                  >
                    {copiedText === step.command ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  </button>
                </div>

                <p className="text-xs text-gray-400 pl-8">{step.description}</p>
              </div>
            ))}
          </div>

          {/* Potential Pitfalls */}
          {setupPlan?.failure_scenarios && setupPlan.failure_scenarios.length > 0 && (
            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-2">
              <h4 className="text-xs font-semibold uppercase font-mono text-gray-400">Likely Failure Scenarios to Watch For:</h4>
              <ul className="list-disc pl-5 text-xs text-gray-400 space-y-1">
                {setupPlan.failure_scenarios.map((scen, i) => (
                  <li key={i}>{scen}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Tab 5: Managed Local Launch */}
      {activeTab === 'launch' && (
        <div className="space-y-6">
          {/* Permission & Approval Panel */}
          <div className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
            <h3 className="text-base font-semibold text-white flex items-center gap-2">
              <Terminal className="w-5 h-5 text-emerald-400" />
              <span>Controlled Local Launch Manager</span>
            </h3>

            <p className="text-xs text-gray-400 leading-relaxed">
              RepoRamp runs this repository in an isolated workspace with strict resource bounds, log streaming, and automated health checks.
              To preserve system integrity, arbitrary shell execution requires explicit confirmation.
            </p>

            {/* Approval Checkbox */}
            <div className="p-4 rounded-lg bg-[#0d1117] border border-[#30363d] flex items-start gap-3">
              <input
                type="checkbox"
                id="userApproval"
                checked={userApproved}
                onChange={(e) => setUserApproved(e.target.checked)}
                className="mt-0.5 rounded bg-[#161b22] border-[#30363d] text-emerald-500 focus:ring-0 w-4 h-4 cursor-pointer"
              />
              <label htmlFor="userApproval" className="text-xs text-gray-200 cursor-pointer leading-relaxed">
                <strong className="text-white block mb-0.5">Explicit Execution Authorization:</strong>
                I authorize RepoRamp to launch this repository inside managed directory{' '}
                <code className="text-indigo-400">{repo.local_path}</code>.
              </label>
            </div>

            {/* Execution Controls */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
              <div>
                <label className="block text-xs font-medium text-gray-300 mb-1">Execution Mode</label>
                <select
                  value={executionMode}
                  onChange={(e) => setExecutionMode(e.target.value as any)}
                  className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-indigo-500 font-mono"
                >
                  <option value="HOST_PROCESS">Host Managed Subprocess (Native Runtime)</option>
                  <option value="DOCKER" disabled={!compatibility?.host_environment.docker_daemon}>
                    Docker Container {compatibility?.host_environment.docker_daemon ? '(Available)' : '(Daemon Stopped)'}
                  </option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-300 mb-1">Command Override (Optional)</label>
                <input
                  type="text"
                  value={overrideCmd}
                  onChange={(e) => setOverrideCmd(e.target.value)}
                  placeholder="Leave empty to use synthesized startup command"
                  className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-3 py-2 text-xs text-white placeholder-gray-400 focus:outline-none focus:border-indigo-500 font-mono"
                />
              </div>
            </div>

            {/* Launch & Stop Buttons */}
            <div className="flex items-center justify-between pt-3 border-t border-[#30363d]/60">
              <div className="flex items-center gap-2">
                {activeLaunch && (
                  <span
                    className={`px-2.5 py-1 rounded text-xs font-mono font-medium ${
                      activeLaunch.status === 'HEALTHY'
                        ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                        : activeLaunch.status === 'RUNNING'
                        ? 'bg-blue-950 text-blue-400 border border-blue-800 animate-pulse'
                        : activeLaunch.status === 'FAILED'
                        ? 'bg-rose-950 text-rose-400 border border-rose-800'
                        : 'bg-gray-800 text-gray-300'
                    }`}
                  >
                    Status: {activeLaunch.status}
                  </span>
                )}
              </div>

              <div className="flex items-center gap-3">
                {activeLaunch && activeLaunch.status === 'RUNNING' && (
                  <button
                    onClick={handleTerminate}
                    className="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-medium transition flex items-center gap-1.5 shadow"
                  >
                    <Square className="w-3.5 h-3.5" />
                    <span>Stop / Terminate</span>
                  </button>
                )}

                <button
                  onClick={handleLaunch}
                  disabled={!userApproved || isLaunching || activeLaunch?.status === 'RUNNING'}
                  className="px-6 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium transition flex items-center gap-2 shadow disabled:opacity-50"
                >
                  <Play className="w-3.5 h-3.5" />
                  <span>{isLaunching ? 'Starting...' : 'Launch Application'}</span>
                </button>
              </div>
            </div>
          </div>

          {/* Diagnosis Modal / Card if Failed */}
          {activeLaunch?.diagnosis && (
            <div className="p-6 rounded-xl bg-[#161b22] border border-rose-800/80 space-y-4">
              <div className="flex items-center gap-2.5 text-rose-400">
                <AlertTriangle className="w-5 h-5 shrink-0" />
                <h4 className="text-base font-bold text-white">Startup Diagnosis & Root Cause</h4>
              </div>

              <div className="p-3.5 rounded-lg bg-rose-950/20 border border-rose-900/60 space-y-1">
                <span className="text-xs font-mono font-bold text-rose-300 block">
                  Probable Cause: {activeLaunch.diagnosis.probable_cause}
                </span>
                <p className="text-xs text-gray-300">{activeLaunch.diagnosis.explanation}</p>
              </div>

              {activeLaunch.diagnosis.cited_logs.length > 0 && (
                <div className="space-y-1.5">
                  <span className="text-xs font-mono text-gray-400 block">Supporting Cited Log Lines:</span>
                  <div className="p-3 rounded-lg bg-[#0d1117] border border-[#30363d] font-mono text-xs text-rose-300 space-y-1">
                    {activeLaunch.diagnosis.cited_logs.map((line, idx) => (
                      <div key={idx} className="truncate">
                        &gt; {line}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="space-y-1.5 pt-2">
                <span className="text-xs font-mono text-gray-400 block">Recommended Next Steps:</span>
                <ul className="list-disc pl-5 text-xs text-gray-300 space-y-1">
                  {activeLaunch.diagnosis.remediation_steps.map((step, idx) => (
                    <li key={idx}>{step}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}

          {/* Health Check Details */}
          {activeLaunch?.health_checks && activeLaunch.health_checks.length > 0 && (
            <div className="p-4 rounded-xl bg-[#161b22] border border-[#30363d] flex items-center justify-between text-xs font-mono">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span className="text-gray-300">Health Check Target: {activeLaunch.health_checks[0].target_url}</span>
              </div>
              <div className="flex items-center gap-4 text-gray-400">
                <span>Status: {activeLaunch.health_checks[0].status}</span>
                <span>Latency: {activeLaunch.health_checks[0].response_time_ms}ms</span>
                {activeLaunch.health_checks[0].http_status && (
                  <span className="text-emerald-400 font-bold">HTTP {activeLaunch.health_checks[0].http_status}</span>
                )}
              </div>
            </div>
          )}

          {/* Live Terminal Output */}
          <div className="rounded-xl bg-[#0d1117] border border-[#30363d] overflow-hidden">
            <div className="px-4 py-2.5 bg-[#161b22] border-b border-[#30363d] flex items-center justify-between text-xs font-mono">
              <div className="flex items-center gap-2 text-gray-400">
                <Terminal className="w-3.5 h-3.5 text-indigo-400" />
                <span>Execution Output Console</span>
              </div>
              <span className="text-gray-400">{activeLaunch?.logs.length || 0} lines</span>
            </div>

            <div className="p-4 max-h-96 overflow-y-auto font-mono text-xs space-y-1 leading-relaxed">
              {!activeLaunch || activeLaunch.logs.length === 0 ? (
                <p className="text-gray-400 italic">No execution logs yet. Authorize and click Launch.</p>
              ) : (
                activeLaunch.logs.map((log) => (
                  <div key={log.id} className="flex items-start gap-2">
                    <span className="text-gray-400 select-none text-[10px] pt-0.5">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                    <span
                      className={`select-none text-[10px] uppercase font-bold px-1 rounded ${
                        log.stream === 'stderr'
                          ? 'bg-rose-950 text-rose-400'
                          : log.stream === 'system'
                          ? 'bg-blue-950 text-blue-400'
                          : 'bg-emerald-950 text-emerald-400'
                      }`}
                    >
                      {log.stream}
                    </span>
                    <span
                      className={`flex-1 break-all ${
                        log.stream === 'stderr' ? 'text-rose-300' : log.stream === 'system' ? 'text-blue-300' : 'text-gray-200'
                      }`}
                    >
                      {log.message}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Tab 6: Codebase Explorer */}
      {activeTab === 'explorer' && (
        <div className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 min-h-[550px]">
            {/* File Tree Panel */}
            <div className="lg:col-span-4 p-4 rounded-xl bg-[#161b22] border border-[#30363d] flex flex-col">
              <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider font-mono mb-3 flex items-center gap-2">
                <FolderTree className="w-4 h-4 text-indigo-400" />
                <span>Project Hierarchy</span>
              </h4>

              <div className="flex-1 overflow-y-auto max-h-[500px] text-xs font-mono space-y-0.5">
                {fileTree && <TreeNode node={fileTree} onSelectFile={handleSelectFile} selectedPath={selectedFilePath} />}
              </div>
            </div>

            {/* Code & Symbol Viewer Panel */}
            <div className="lg:col-span-8 p-4 rounded-xl bg-[#161b22] border border-[#30363d] flex flex-col space-y-3">
              <div className="flex items-center justify-between border-b border-[#30363d] pb-2">
                <span className="text-xs font-mono text-gray-300">
                  {selectedFilePath || 'Select a file from the tree to inspect code and symbols'}
                </span>
                {selectedFileContent && (
                  <span className="text-[11px] font-mono text-gray-400">
                    {selectedFileContent.lines_count} lines ({Math.round(selectedFileContent.size / 1024)} KB)
                  </span>
                )}
              </div>

              {/* AST Symbols Outline if Python */}
              {selectedSymbols && selectedSymbols.symbols.length > 0 && (
                <div className="p-2.5 rounded bg-[#0d1117] border border-[#30363d] text-xs font-mono space-y-1">
                  <span className="text-[10px] uppercase font-bold text-indigo-400 block">AST Symbol Outline:</span>
                  <div className="flex flex-wrap gap-2">
                    {selectedSymbols.symbols.map((sym, i) => (
                      <span key={i} className="px-2 py-0.5 rounded bg-[#21262d] text-gray-300 text-[11px]">
                        <strong className="text-indigo-300">{sym.type}</strong> {sym.name} (L{sym.line})
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Code Content */}
              <div className="flex-1 bg-[#0d1117] rounded-lg p-3 border border-[#30363d] overflow-auto max-h-[440px] font-mono text-xs leading-relaxed text-gray-300">
                {selectedFileContent ? (
                  <pre className="whitespace-pre">
                    {selectedFileContent.content.split('\n').map((line, idx) => (
                      <div key={idx} className="flex">
                        <span className="w-10 text-gray-400 select-none shrink-0 text-right pr-3">{idx + 1}</span>
                        <span className="text-gray-200">{line}</span>
                      </div>
                    ))}
                  </pre>
                ) : (
                  <div className="py-24 text-center text-gray-400 italic">
                    Click any file in the tree to view its source code and AST metadata.
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Module Dependency Graph Summary */}
          {moduleGraph && moduleGraph.nodes.length > 0 && (
            <div className="p-5 rounded-xl bg-[#161b22] border border-[#30363d] space-y-3">
              <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider font-mono flex items-center gap-2">
                <Layers className="w-4 h-4 text-emerald-400" />
                <span>Internal Module Dependencies ({moduleGraph.nodes.length} Modules)</span>
              </h4>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs font-mono">
                {moduleGraph.nodes.slice(0, 16).map((node) => {
                  const outEdges = moduleGraph.edges.filter((e) => e.source === node.id);
                  return (
                    <div key={node.id} className="p-2.5 rounded bg-[#0d1117] border border-[#30363d]">
                      <span className="font-semibold text-white block truncate">{node.label}</span>
                      <span className="text-[10px] text-gray-400 block mt-0.5">
                        Imports {outEdges.length} internal {outEdges.length === 1 ? 'module' : 'modules'}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

// Recursive Tree Node helper
const TreeNode: React.FC<{
  node: FileTreeNode;
  onSelectFile: (path: string) => void;
  selectedPath: string | null;
  depth?: number;
}> = ({ node, onSelectFile, selectedPath, depth = 0 }) => {
  const [isOpen, setIsOpen] = useState(depth === 0);

  if (node.type === 'directory') {
    return (
      <div>
        <div
          onClick={() => setIsOpen(!isOpen)}
          className="flex items-center gap-1.5 py-1 px-1.5 rounded hover:bg-[#21262d] cursor-pointer text-gray-300 select-none transition"
          style={{ paddingLeft: `${depth * 12 + 6}px` }}
        >
          {isOpen ? <ChevronDown className="w-3.5 h-3.5 text-gray-400" /> : <ChevronRight className="w-3.5 h-3.5 text-gray-400" />}
          <Folder className="w-3.5 h-3.5 text-amber-400 shrink-0" />
          <span className="truncate">{node.name}</span>
        </div>
        {isOpen && node.children && (
          <div>
            {node.children.map((child) => (
              <TreeNode
                key={child.path}
                node={child}
                onSelectFile={onSelectFile}
                selectedPath={selectedPath}
                depth={depth + 1}
              />
            ))}
          </div>
        )}
      </div>
    );
  }

  const isSelected = selectedPath === node.path;
  return (
    <div
      onClick={() => onSelectFile(node.path)}
      className={`flex items-center gap-1.5 py-1 px-1.5 rounded cursor-pointer select-none transition ${
        isSelected ? 'bg-indigo-600/20 text-indigo-400 border border-indigo-500/30' : 'text-gray-400 hover:text-gray-200 hover:bg-[#21262d]'
      }`}
      style={{ paddingLeft: `${depth * 12 + 18}px` }}
    >
      <FileText className="w-3.5 h-3.5 text-gray-400 shrink-0" />
      <span className="truncate">{node.name}</span>
    </div>
  );
};
