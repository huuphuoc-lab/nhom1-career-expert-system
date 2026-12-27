import { useCallback, useEffect, useState } from 'react';
import { API_BASE_URL, checkHealth } from '../services/api';
import type { HealthResponse } from '../types/career';

interface HomePageProps {
  onStartAssessment: () => void;
}

type ConnectionState = 'checking' | 'connected' | 'error';

export function HomePage({ onStartAssessment }: HomePageProps) {
  const [status, setStatus] = useState<ConnectionState>('checking');
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [errorMessage, setErrorMessage] = useState<string>('');

  const verifyBackend = useCallback(async () => {
    setStatus('checking');
    setErrorMessage('');
    try {
      const data = await checkHealth();
      setHealth(data);
      setStatus('connected');
    } catch (err) {
      setHealth(null);
      setStatus('error');
      setErrorMessage(
        err instanceof Error
          ? err.message
          : 'Không thể kết nối tới backend Flask.',
      );
    }
  }, []);

  useEffect(() => {
    void verifyBackend();
  }, [verifyBackend]);

  return (
    <section className="card">
      <h1>Hệ chuyên gia tư vấn chọn ngành/nghề cho học sinh THPT</h1>
      <p className="muted">
        Phiên bản khung dự án (Project Skeleton v1.0) sử dụng suy diễn tiến
        (Forward Chaining) đọc luật từ <code>data/processed/rules.json</code>.
      </p>

      <div className="status-box" role="status" aria-live="polite">
        <div className="status-box__header">
          <strong>Trạng thái kết nối Backend ({API_BASE_URL}/api/health)</strong>
          <button type="button" className="btn btn--secondary" onClick={() => void verifyBackend()}>
            Kiểm tra lại
          </button>
        </div>

        {status === 'checking' && <p>Đang kiểm tra kết nối tới backend...</p>}

        {status === 'connected' && health && (
          <p className="status-ok">
            Đã kết nối — <code>status: {health.status}</code>,{' '}
            <code>service: {health.service}</code>
          </p>
        )}

        {status === 'error' && (
          <div className="status-error">
            <p>Chưa kết nối được tới backend: {errorMessage}</p>
            <p className="muted">
              Hãy chạy <code>python -m backend.app</code> ở thư mục gốc dự án rồi thử lại.
            </p>
          </div>
        )}
      </div>

      <div className="notice">
        <strong>Lưu ý v1.0:</strong> Bộ luật hiện tại chỉ gồm 3 luật mẫu 2 tầng để
        kiểm thử luồng Frontend &rarr; Backend &rarr; AI Engine &rarr; JSON rules, chưa phải
        dữ liệu tư vấn hướng nghiệp khoa học hoàn chỉnh.
      </div>

      <div className="actions">
        <button type="button" className="btn btn--primary" onClick={onStartAssessment}>
          Bắt đầu khảo sát mẫu
        </button>
      </div>
    </section>
  );
}
