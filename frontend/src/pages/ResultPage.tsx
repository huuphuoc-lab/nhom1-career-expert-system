import type { RecommendationResponse } from '../types/career';

interface ResultPageProps {
  result: RecommendationResponse | null;
  onRetry: () => void;
}

export function ResultPage({ result, onRetry }: ResultPageProps) {
  if (!result) {
    return (
      <section className="card">
        <h1>Chưa có kết quả suy diễn</h1>
        <p className="muted">Vui lòng thực hiện khảo sát trước để xem gợi ý ngành/nghề.</p>
        <div className="actions">
          <button type="button" className="btn btn--primary" onClick={onRetry}>
            Đi tới trang khảo sát
          </button>
        </div>
      </section>
    );
  }

  const derivedEntries = Object.entries(result.derived_facts);

  return (
    <section className="card">
      <h1>
        Kết quả tư vấn
        {result.student_name ? ` — ${result.student_name}` : ''}
      </h1>

      <div className="notice">{result.note}</div>

      <h2>1. Nhóm ngành được đề xuất</h2>
      {result.recommendations.length === 0 ? (
        <p className="muted">
          Không có nhóm ngành nào khớp với 3 luật mẫu hiện tại. Hãy thử điều chỉnh
          điểm Toán, Tin học (&ge; 8.0) và sở thích (ví dụ: technology hoặc business).
        </p>
      ) : (
        <ul className="recommendation-list">
          {result.recommendations.map((rec) => (
            <li key={`${rec.rule_id}-${rec.career_group}`} className="recommendation-item">
              <div className="recommendation-item__title">
                <strong>{rec.career_group}</strong>
                <span className="badge">
                  {rec.rule_id} | priority: {rec.priority} | confidence: {rec.confidence}
                </span>
              </div>
              <p>{rec.rule_name}</p>
              <p className="muted">{rec.description}</p>
            </li>
          ))}
        </ul>
      )}

      <h2>2. Sự kiện trung gian / kết luận đã suy ra</h2>
      {derivedEntries.length === 0 ? (
        <p className="muted">Chưa có sự kiện mới được suy ra.</p>
      ) : (
        <ul className="fact-list">
          {derivedEntries.map(([fact, value]) => (
            <li key={fact}>
              <code>{fact}</code> = <strong>{String(value)}</strong>
            </li>
          ))}
        </ul>
      )}

      <h2>3. Chuỗi giải trình suy diễn tiến (Explanation Trace)</h2>
      {result.explanation_trace.length === 0 ? (
        <p className="muted">Không có luật nào được kích hoạt.</p>
      ) : (
        <ol className="trace-list">
          {result.explanation_trace.map((step) => (
            <li key={`${step.step}-${step.rule_id}`} className="trace-item">
              <p>{step.message}</p>
            </li>
          ))}
        </ol>
      )}

      <div className="actions">
        <button type="button" className="btn btn--secondary" onClick={onRetry}>
          Thực hiện khảo sát lại
        </button>
      </div>
    </section>
  );
}
