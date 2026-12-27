export type PageKey = 'home' | 'assessment' | 'result';

interface NavbarProps {
  currentPage: PageKey;
  hasResult: boolean;
  onNavigate: (page: PageKey) => void;
}

export function Navbar({ currentPage, hasResult, onNavigate }: NavbarProps) {
  return (
    <header className="navbar">
      <div className="navbar__brand">
        <strong>Career Guidance Expert System</strong>
        <span className="badge">Skeleton v1.0</span>
      </div>
      <nav className="navbar__nav" aria-label="Điều hướng chính">
        <button
          type="button"
          className={`nav-btn ${currentPage === 'home' ? 'nav-btn--active' : ''}`}
          onClick={() => onNavigate('home')}
        >
          Trang chủ
        </button>
        <button
          type="button"
          className={`nav-btn ${currentPage === 'assessment' ? 'nav-btn--active' : ''}`}
          onClick={() => onNavigate('assessment')}
        >
          Khảo sát
        </button>
        <button
          type="button"
          className={`nav-btn ${currentPage === 'result' ? 'nav-btn--active' : ''}`}
          disabled={!hasResult}
          onClick={() => onNavigate('result')}
        >
          Kết quả
        </button>
      </nav>
    </header>
  );
}
