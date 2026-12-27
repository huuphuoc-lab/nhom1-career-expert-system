import { useState } from 'react';
import { Navbar, type PageKey } from './components/Navbar';
import { AssessmentPage } from './pages/AssessmentPage';
import { HomePage } from './pages/HomePage';
import { ResultPage } from './pages/ResultPage';
import type { RecommendationResponse } from './types/career';

export default function App() {
  const [currentPage, setCurrentPage] = useState<PageKey>('home');
  const [latestResult, setLatestResult] = useState<RecommendationResponse | null>(null);

  const handleResultReady = (result: RecommendationResponse) => {
    setLatestResult(result);
    setCurrentPage('result');
  };

  return (
    <div className="app-shell">
      <Navbar
        currentPage={currentPage}
        hasResult={latestResult !== null}
        onNavigate={setCurrentPage}
      />
      <main className="main-content">
        {currentPage === 'home' && (
          <HomePage onStartAssessment={() => setCurrentPage('assessment')} />
        )}
        {currentPage === 'assessment' && (
          <AssessmentPage onResultReady={handleResultReady} />
        )}
        {currentPage === 'result' && (
          <ResultPage
            result={latestResult}
            onRetry={() => setCurrentPage('assessment')}
          />
        )}
      </main>
    </div>
  );
}
