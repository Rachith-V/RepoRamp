import React, { useState, useEffect } from 'react';
import {
  FolderGit2,
  Search,
  ExternalLink,
  Trash2,
  RefreshCw,
  Folder,
  ArrowRight,
  ShieldCheck,
} from 'lucide-react';
import { api } from '../services/api';
import { Repository } from '../types';

interface MyRepositoriesPageProps {
  onSelectRepo: (id: string) => void;
  onNewAnalysis: () => void;
}

export const MyRepositoriesPage: React.FC<MyRepositoriesPageProps> = ({ onSelectRepo, onNewAnalysis }) => {
  const [repositories, setRepositories] = useState<Repository[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  const loadRepos = () => {
    setLoading(true);
    api.listRepositories()
      .then(setRepositories)
      .catch(() => setRepositories([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadRepos();
  }, []);

  const handleDelete = async (id: string, name: string) => {
    if (!window.confirm(`Delete repository '${name}' and its managed local workspace?`)) {
      return;
    }
    try {
      await api.deleteRepository(id);
      loadRepos();
    } catch (err: any) {
      alert(err.message || 'Failed to delete repository.');
    }
  };

  const filtered = repositories.filter(
    (r) =>
      r.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      r.owner.toLowerCase().includes(searchQuery.toLowerCase()) ||
      r.url.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold text-white tracking-tight">My Ingested Repositories</h2>
          <p className="text-xs text-gray-400">
            All repositories retrieved and stored in managed sandboxed workspaces.
          </p>
        </div>

        <button
          onClick={onNewAnalysis}
          className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition flex items-center gap-1.5 shadow"
        >
          <span>Analyze New Repo</span>
        </button>
      </div>

      {/* Search Input */}
      <div className="relative">
        <Search className="w-4 h-4 absolute left-3.5 top-3 text-gray-400" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Filter repositories by name or owner..."
          className="w-full bg-[#161b22] border border-[#30363d] rounded-lg pl-10 pr-4 py-2 text-xs text-white placeholder-gray-400 focus:outline-none focus:border-indigo-500 font-mono"
        />
      </div>

      {/* Table / List */}
      <div className="rounded-xl bg-[#161b22] border border-[#30363d] overflow-hidden">
        {loading ? (
          <div className="py-16 text-center">
            <RefreshCw className="w-6 h-6 animate-spin text-indigo-400 mx-auto mb-2" />
            <p className="text-xs text-gray-400">Loading repositories...</p>
          </div>
        ) : filtered.length === 0 ? (
          <div className="py-16 text-center border border-dashed border-[#30363d] m-4 rounded-lg">
            <FolderGit2 className="w-8 h-8 text-gray-400 mx-auto mb-2" />
            <p className="text-sm text-gray-300 font-medium">No repositories found</p>
            <p className="text-xs text-gray-400 mt-1">
              {searchQuery ? 'Try matching a different keyword.' : 'Paste a public repository URL to get started.'}
            </p>
          </div>
        ) : (
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-[#21262d] text-gray-400 uppercase text-[10px] tracking-wider border-b border-[#30363d]">
              <tr>
                <th className="py-3 px-4">Repository</th>
                <th className="py-3 px-4">Branch / Rev</th>
                <th className="py-3 px-4">Size</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Ingested At</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#30363d]/60">
              {filtered.map((repo) => (
                <tr key={repo.id} className="hover:bg-[#21262d]/50 transition">
                  <td className="py-3.5 px-4">
                    <button
                      onClick={() => onSelectRepo(repo.id)}
                      className="text-white hover:text-indigo-400 font-bold transition flex items-center gap-1.5"
                    >
                      <span>{repo.owner}/{repo.name}</span>
                    </button>
                    <span className="text-[11px] text-gray-400 truncate block max-w-xs">{repo.url}</span>
                  </td>

                  <td className="py-3.5 px-4 text-gray-300">
                    <div>branch: {repo.default_branch}</div>
                    <div className="text-[11px] text-gray-400">{repo.current_revision ? repo.current_revision.slice(0, 7) : 'unknown'}</div>
                  </td>

                  <td className="py-3.5 px-4 text-gray-300">
                    {Math.round(repo.size_bytes / 1024)} KB
                  </td>

                  <td className="py-3.5 px-4">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-medium ${
                        repo.status === 'ANALYZED'
                          ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                          : repo.status === 'FAILED'
                          ? 'bg-rose-950 text-rose-400 border border-rose-800'
                          : 'bg-amber-950 text-amber-400 border border-amber-800'
                      }`}
                    >
                      {repo.status}
                    </span>
                  </td>

                  <td className="py-3.5 px-4 text-gray-400">
                    {new Date(repo.created_at).toLocaleDateString()}
                  </td>

                  <td className="py-3.5 px-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        onClick={() => onSelectRepo(repo.id)}
                        className="px-2.5 py-1 rounded bg-[#21262d] hover:bg-[#30363d] text-gray-200 transition text-[11px] flex items-center gap-1"
                      >
                        <span>Dossier</span>
                        <ArrowRight className="w-3 h-3" />
                      </button>
                      <button
                        onClick={() => handleDelete(repo.id, `${repo.owner}/${repo.name}`)}
                        className="p-1 rounded hover:bg-rose-950 text-gray-400 hover:text-rose-400 transition"
                        title="Delete repository"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
