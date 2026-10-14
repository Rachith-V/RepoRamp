import React, { useState } from 'react';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { OverviewPage } from './pages/OverviewPage';
import { AnalyzePage } from './pages/AnalyzePage';
import { RepositoryDetailPage } from './pages/RepositoryDetailPage';
import { MyRepositoriesPage } from './pages/MyRepositoriesPage';
import { LaunchHistoryPage } from './pages/LaunchHistoryPage';
import { SettingsPage } from './pages/SettingsPage';

export function App() {
  const [currentTab, setCurrentTab] = useState<string>('overview');
  const [selectedRepoId, setSelectedRepoId] = useState<string | null>(null);
  const [initialAnalyzeUrl, setInitialAnalyzeUrl] = useState<string>('');

  const handleQuickAnalyze = (url: string) => {
    setInitialAnalyzeUrl(url);
    setCurrentTab('analyze');
  };

  const handleSelectRepo = (repoId: string) => {
    setSelectedRepoId(repoId);
    setCurrentTab('repo_detail');
  };

  const handleAnalysisComplete = (repoId: string) => {
    setSelectedRepoId(repoId);
    setCurrentTab('repo_detail');
  };

  const getPageTitle = () => {
    switch (currentTab) {
      case 'overview':
        return { title: 'Dashboard Overview', subtitle: 'System status, preflight runtimes, and recent repositories' };
      case 'analyze':
        return { title: 'Analyze GitHub Repository', subtitle: 'Ingest public repository and compute full verification dossier' };
      case 'repositories':
        return { title: 'My Repositories', subtitle: 'Cloned projects in managed isolated workspaces' };
      case 'launches':
        return { title: 'Launch History', subtitle: 'Audit log of past container and subprocess executions' };
      case 'settings':
        return { title: 'System Settings', subtitle: 'Host machine runtimes, execution policies, and limits' };
      case 'repo_detail':
        return { title: 'Repository Dossier', subtitle: 'Intelligence, security assessment, setup plan, and controlled launch' };
      default:
        return { title: 'RepoRamp', subtitle: 'Developer Tool' };
    }
  };

  const { title, subtitle } = getPageTitle();

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0d1117] text-[#e6edf3]">
      <Sidebar
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        selectedRepoId={selectedRepoId}
      />

      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header
          title={title}
          subtitle={subtitle}
          onNewAnalysisClick={() => {
            setInitialAnalyzeUrl('');
            setCurrentTab('analyze');
          }}
        />

        <main className="flex-1 overflow-y-auto p-8">
          {currentTab === 'overview' && (
            <OverviewPage
              onAnalyzeUrl={handleQuickAnalyze}
              onSelectRepo={handleSelectRepo}
            />
          )}

          {currentTab === 'analyze' && (
            <AnalyzePage
              initialUrl={initialAnalyzeUrl}
              onAnalysisComplete={handleAnalysisComplete}
            />
          )}

          {currentTab === 'repositories' && (
            <MyRepositoriesPage
              onSelectRepo={handleSelectRepo}
              onNewAnalysis={() => {
                setInitialAnalyzeUrl('');
                setCurrentTab('analyze');
              }}
            />
          )}

          {currentTab === 'launches' && (
            <LaunchHistoryPage onSelectRepo={handleSelectRepo} />
          )}

          {currentTab === 'settings' && <SettingsPage />}

          {currentTab === 'repo_detail' && selectedRepoId && (
            <RepositoryDetailPage
              repoId={selectedRepoId}
              onBack={() => setCurrentTab('repositories')}
            />
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
