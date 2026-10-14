import React, { useEffect, useState } from 'react';
import {
  Settings,
  Cpu,
  ShieldCheck,
  Folder,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  RefreshCw,
  Terminal,
} from 'lucide-react';
import { api } from '../services/api';
import { CompatibilityReport } from '../types';

export const SettingsPage: React.FC = () => {
  const [preflight, setPreflight] = useState<CompatibilityReport['host_environment'] | null>(null);
  const [loading, setLoading] = useState(true);

  const loadPreflight = () => {
    setLoading(true);
    api.getHostPreflight()
      .then(setPreflight)
      .catch(() => setPreflight(null))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadPreflight();
  }, []);

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      <div>
        <h2 className="text-xl font-semibold text-white tracking-tight">System Configuration & Preflight</h2>
        <p className="text-xs text-gray-400">
          Inspection of host runtimes, execution boundaries, and safety policies.
        </p>
      </div>

      {/* Host Environment Overview */}
      <div className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
        <div className="flex items-center justify-between border-b border-[#30363d] pb-3">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <Cpu className="w-4 h-4 text-indigo-400" />
            <span>Host Development Runtimes</span>
          </h3>
          <button
            onClick={loadPreflight}
            className="p-1.5 rounded-md hover:bg-[#21262d] text-gray-400 hover:text-white transition"
            title="Refresh Preflight"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>

        <div className="space-y-3 font-mono text-xs">
          <div className="flex items-center justify-between p-3 rounded-lg bg-[#0d1117] border border-[#30363d]">
            <div>
              <span className="text-white block font-bold">Python Interpreter</span>
              <span className="text-[11px] text-gray-400">{preflight?.python?.path || 'Not detected in PATH'}</span>
            </div>
            {preflight?.python?.installed ? (
              <span className="text-emerald-400 flex items-center gap-1 font-bold">
                <CheckCircle2 className="w-3.5 h-3.5" /> {preflight.python.version}
              </span>
            ) : (
              <span className="text-rose-400 flex items-center gap-1 font-bold">
                <XCircle className="w-3.5 h-3.5" /> Missing
              </span>
            )}
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg bg-[#0d1117] border border-[#30363d]">
            <div>
              <span className="text-white block font-bold">Node.js Runtime</span>
              <span className="text-[11px] text-gray-400">{preflight?.node?.path || 'Not detected in PATH'}</span>
            </div>
            {preflight?.node?.installed ? (
              <span className="text-emerald-400 flex items-center gap-1 font-bold">
                <CheckCircle2 className="w-3.5 h-3.5" /> {preflight.node.version}
              </span>
            ) : (
              <span className="text-rose-400 flex items-center gap-1 font-bold">
                <XCircle className="w-3.5 h-3.5" /> Missing
              </span>
            )}
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg bg-[#0d1117] border border-[#30363d]">
            <div>
              <span className="text-white block font-bold">Git Version Control</span>
              <span className="text-[11px] text-gray-400">{preflight?.git?.path || 'Not detected in PATH'}</span>
            </div>
            {preflight?.git?.installed ? (
              <span className="text-emerald-400 flex items-center gap-1 font-bold">
                <CheckCircle2 className="w-3.5 h-3.5" /> {preflight.git.version}
              </span>
            ) : (
              <span className="text-rose-400 flex items-center gap-1 font-bold">
                <XCircle className="w-3.5 h-3.5" /> Missing
              </span>
            )}
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg bg-[#0d1117] border border-[#30363d]">
            <div>
              <span className="text-white block font-bold">Docker Engine & Daemon</span>
              <span className="text-[11px] text-gray-400">
                CLI: {preflight?.docker_cli?.version || 'None'} | Daemon:{' '}
                {preflight?.docker_daemon ? 'Running' : 'Inactive / Stopped'}
              </span>
            </div>
            {preflight?.docker_daemon ? (
              <span className="text-emerald-400 flex items-center gap-1 font-bold">
                <CheckCircle2 className="w-3.5 h-3.5" /> Engine Active
              </span>
            ) : (
              <span className="text-amber-400 flex items-center gap-1 font-bold" title="Start Docker Desktop to enable containers">
                <AlertTriangle className="w-3.5 h-3.5" /> Daemon Offline
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Docker Daemon Guidance */}
      {!preflight?.docker_daemon && (
        <div className="p-5 rounded-xl bg-amber-950/20 border border-amber-800/60 space-y-2">
          <h4 className="text-xs font-bold text-amber-300 uppercase font-mono flex items-center gap-1.5">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            <span>Enabling Isolated Docker Execution</span>
          </h4>
          <p className="text-xs text-gray-300 leading-relaxed">
            Docker CLI was detected on your machine, but the Docker daemon engine is not currently running.
            To enable isolated container runs, start <strong>Docker Desktop</strong> from your Start Menu or system tray.
            RepoRamp will automatically detect the active daemon and make containerized launch available.
            In the meantime, you can run applications directly using your machine's native Python/Node runtimes with full
            permission verification.
          </p>
        </div>
      )}

      {/* Security Policies */}
      <div className="p-6 rounded-xl bg-[#161b22] border border-[#30363d] space-y-4">
        <h3 className="text-sm font-semibold text-white flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-emerald-400" />
          <span>Execution Security Policies</span>
        </h3>

        <div className="space-y-2 text-xs text-gray-300 leading-relaxed">
          <div className="p-3 rounded-lg bg-[#0d1117] border border-[#30363d]">
            <strong className="text-white block mb-0.5">Explicit User Approval Required:</strong>
            No command from any repository is ever executed without an interactive approval checkbox by the developer.
          </div>
          <div className="p-3 rounded-lg bg-[#0d1117] border border-[#30363d]">
            <strong className="text-white block mb-0.5">Deterministic Prohibited Patterns:</strong>
            Destructive commands (e.g. root deletions, disk formatting, forkbombs) are statically rejected by the Execution Manager.
          </div>
          <div className="p-3 rounded-lg bg-[#0d1117] border border-[#30363d]">
            <strong className="text-white block mb-0.5">Isolated Directory Boundaries:</strong>
            Processes and containers are restricted strictly to the designated managed repository workspace directory.
          </div>
        </div>
      </div>
    </div>
  );
};
