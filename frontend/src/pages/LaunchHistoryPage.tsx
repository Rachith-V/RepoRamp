import React, { useState, useEffect } from 'react';
import {
  PlaySquare,
  RefreshCw,
  Terminal,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Clock,
  Eye,
  X,
  ExternalLink,
} from 'lucide-react';
import { api } from '../services/api';
import { LaunchJob } from '../types';

interface LaunchHistoryPageProps {
  onSelectRepo: (id: string) => void;
}

export const LaunchHistoryPage: React.FC<LaunchHistoryPageProps> = ({ onSelectRepo }) => {
  const [launches, setLaunches] = useState<LaunchJob[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedLaunch, setSelectedLaunch] = useState<LaunchJob | null>(null);

  const loadLaunches = () => {
    setLoading(true);
    api.listLaunches()
      .then(setLaunches)
      .catch(() => setLaunches([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadLaunches();
  }, []);

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-white tracking-tight">Execution & Launch History</h2>
          <p className="text-xs text-gray-400">
            Persistent records of local container and subprocess execution jobs.
          </p>
        </div>

        <button
          onClick={loadLaunches}
          className="p-2 rounded-lg bg-[#161b22] border border-[#30363d] hover:border-gray-500 text-gray-300 transition"
          title="Refresh"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      <div className="rounded-xl bg-[#161b22] border border-[#30363d] overflow-hidden">
        {loading ? (
          <div className="py-16 text-center">
            <RefreshCw className="w-6 h-6 animate-spin text-indigo-400 mx-auto mb-2" />
            <p className="text-xs text-gray-400">Loading launch records...</p>
          </div>
        ) : launches.length === 0 ? (
          <div className="py-16 text-center border border-dashed border-[#30363d] m-4 rounded-lg">
            <PlaySquare className="w-8 h-8 text-gray-400 mx-auto mb-2" />
            <p className="text-sm text-gray-300 font-medium">No launches recorded</p>
            <p className="text-xs text-gray-400 mt-1">
              Applications launched from the setup plan will be logged here.
            </p>
          </div>
        ) : (
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-[#21262d] text-gray-400 uppercase text-[10px] tracking-wider border-b border-[#30363d]">
              <tr>
                <th className="py-3 px-4">Launch Job</th>
                <th className="py-3 px-4">Mode</th>
                <th className="py-3 px-4">Target Endpoint</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Exit Code</th>
                <th className="py-3 px-4">Started At</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#30363d]/60">
              {launches.map((job) => (
                <tr key={job.id} className="hover:bg-[#21262d]/50 transition">
                  <td className="py-3.5 px-4 font-bold text-white">
                    #{job.id.slice(0, 8)}
                  </td>

                  <td className="py-3.5 px-4 text-gray-300">
                    <span className="px-1.5 py-0.5 rounded bg-[#0d1117] border border-[#30363d] text-[10px]">
                      {job.execution_mode}
                    </span>
                  </td>

                  <td className="py-3.5 px-4 text-gray-300">
                    {job.local_url ? (
                      <a href={job.local_url} target="_blank" rel="noreferrer" className="text-indigo-400 hover:underline flex items-center gap-1">
                        <span>{job.local_url}</span>
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    ) : (
                      <span className="text-gray-400">N/A</span>
                    )}
                  </td>

                  <td className="py-3.5 px-4">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-medium ${
                        job.status === 'HEALTHY'
                          ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                          : job.status === 'RUNNING'
                          ? 'bg-blue-950 text-blue-400 border border-blue-800'
                          : job.status === 'FAILED'
                          ? 'bg-rose-950 text-rose-400 border border-rose-800'
                          : 'bg-gray-800 text-gray-400 border border-gray-700'
                      }`}
                    >
                      {job.status}
                    </span>
                  </td>

                  <td className="py-3.5 px-4 text-gray-400">
                    {job.exit_code !== null ? job.exit_code : 'running'}
                  </td>

                  <td className="py-3.5 px-4 text-gray-400">
                    {new Date(job.started_at).toLocaleString()}
                  </td>

                  <td className="py-3.5 px-4 text-right">
                    <button
                      onClick={() => setSelectedLaunch(job)}
                      className="px-2.5 py-1 rounded bg-[#21262d] hover:bg-[#30363d] text-gray-200 transition text-[11px] flex items-center gap-1 ml-auto"
                    >
                      <Eye className="w-3 h-3" />
                      <span>Inspect Logs</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Log Inspection Modal */}
      {selectedLaunch && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#161b22] border border-[#30363d] rounded-xl max-w-3xl w-full max-h-[85vh] flex flex-col shadow-2xl">
            <div className="p-4 border-b border-[#30363d] flex items-center justify-between">
              <div>
                <h3 className="text-sm font-semibold text-white font-mono flex items-center gap-2">
                  <Terminal className="w-4 h-4 text-indigo-400" />
                  <span>Execution Logs: #{selectedLaunch.id}</span>
                </h3>
                <span className="text-xs text-gray-400 font-mono">
                  Mode: {selectedLaunch.execution_mode} | Status: {selectedLaunch.status}
                </span>
              </div>
              <button
                onClick={() => setSelectedLaunch(null)}
                className="p-1 rounded-lg text-gray-400 hover:text-white hover:bg-[#21262d] transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-4 overflow-y-auto font-mono text-xs space-y-1 bg-[#0d1117] flex-1 leading-relaxed">
              {selectedLaunch.logs.length === 0 ? (
                <p className="text-gray-400 italic">No output captured for this run.</p>
              ) : (
                selectedLaunch.logs.map((log) => (
                  <div key={log.id} className="flex items-start gap-2">
                    <span className="text-gray-400 text-[10px] pt-0.5 select-none">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                    <span
                      className={`text-[10px] uppercase font-bold px-1 rounded select-none ${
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

            <div className="p-4 border-t border-[#30363d] flex justify-end">
              <button
                onClick={() => setSelectedLaunch(null)}
                className="px-4 py-1.5 rounded-lg bg-[#21262d] hover:bg-[#30363d] text-white text-xs font-medium transition"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
