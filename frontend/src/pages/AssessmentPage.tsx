import { useState, type FormEvent } from 'react';
import { ApiClientError, getRecommendation } from '../services/api';
import type { RecommendationRequest, RecommendationResponse } from '../types/career';

interface AssessmentPageProps {
  onResultReady: (result: RecommendationResponse) => void;
}

const INTEREST_OPTIONS: Array<{ value: string; label: string }> = [
  { value: 'technology', label: 'Công nghệ (technology)' },
  { value: 'programming', label: 'Lập trình (programming)' },
  { value: 'business', label: 'Kinh doanh (business)' },
  { value: 'finance', label: 'Tài chính (finance)' },
  { value: 'data', label: 'Phân tích dữ liệu (data)' },
];

export function AssessmentPage({ onResultReady }: AssessmentPageProps) {
  const [studentName, setStudentName] = useState<string>('');
  const [math, setMath] = useState<string>('8.5');
  const [informatics, setInformatics] = useState<string>('9.0');
  const [physics, setPhysics] = useState<string>('7.5');
  const [literature, setLiterature] = useState<string>('6.5');
  const [english, setEnglish] = useState<string>('7.5');
  const [interests, setInterests] = useState<string[]>(['technology']);
  const [personality, setPersonality] = useState<string>('analytical');

  const [submitting, setSubmitting] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string>('');
  const [errorDetails, setErrorDetails] = useState<string[]>([]);

  const toggleInterest = (value: string) => {
    setInterests((prev) =>
      prev.includes(value) ? prev.filter((item) => item !== value) : [...prev, value],
    );
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSubmitting(true);
    setErrorMessage('');
    setErrorDetails([]);

    const payload: RecommendationRequest = {
      student_name: studentName.trim() || undefined,
      scores: {
        math: Number(math),
        informatics: Number(informatics),
        physics: Number(physics),
        literature: Number(literature),
        english: Number(english),
      },
      interests,
      personality: personality || undefined,
    };

    try {
      const response = await getRecommendation(payload);
      onResultReady(response);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setErrorMessage(`${err.message} (${err.code})`);
        setErrorDetails(err.details);
      } else if (err instanceof Error) {
        setErrorMessage(err.message);
      } else {
        setErrorMessage('Đã xảy ra lỗi không xác định khi gọi API tư vấn.');
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="card">
      <h1>Khảo sát thông tin học sinh THPT (Khung v1.0)</h1>
      <p className="muted">
        Nhập điểm học tập (0 - 10) và sở thích để gửi tới <code>POST /api/recommend</code>.
      </p>

      <form className="form" onSubmit={(e) => void handleSubmit(e)}>
        <div className="field">
          <label htmlFor="studentName">Họ và tên (không bắt buộc)</label>
          <input
            id="studentName"
            type="text"
            value={studentName}
            onChange={(e) => setStudentName(e.target.value)}
            placeholder="Ví dụ: Nguyễn Văn A"
          />
        </div>

        <fieldset className="fieldset">
          <legend>Điểm trung bình các môn (thang 0 - 10)</legend>
          <div className="grid-scores">
            <div className="field">
              <label htmlFor="score-math">Toán (math)</label>
              <input
                id="score-math"
                type="number"
                step="0.1"
                min="0"
                max="10"
                required
                value={math}
                onChange={(e) => setMath(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="score-informatics">Tin học (informatics)</label>
              <input
                id="score-informatics"
                type="number"
                step="0.1"
                min="0"
                max="10"
                required
                value={informatics}
                onChange={(e) => setInformatics(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="score-physics">Vật lý (physics)</label>
              <input
                id="score-physics"
                type="number"
                step="0.1"
                min="0"
                max="10"
                required
                value={physics}
                onChange={(e) => setPhysics(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="score-literature">Ngữ văn (literature)</label>
              <input
                id="score-literature"
                type="number"
                step="0.1"
                min="0"
                max="10"
                required
                value={literature}
                onChange={(e) => setLiterature(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="score-english">Tiếng Anh (english)</label>
              <input
                id="score-english"
                type="number"
                step="0.1"
                min="0"
                max="10"
                required
                value={english}
                onChange={(e) => setEnglish(e.target.value)}
              />
            </div>
          </div>
        </fieldset>

        <fieldset className="fieldset">
          <legend>Sở thích (interests)</legend>
          <div className="checkbox-list">
            {INTEREST_OPTIONS.map((option) => (
              <label key={option.value} className="checkbox-item">
                <input
                  type="checkbox"
                  checked={interests.includes(option.value)}
                  onChange={() => toggleInterest(option.value)}
                />
                <span>{option.label}</span>
              </label>
            ))}
          </div>
        </fieldset>

        <div className="field">
          <label htmlFor="personality">Xu hướng tính cách (không bắt buộc)</label>
          <select
            id="personality"
            value={personality}
            onChange={(e) => setPersonality(e.target.value)}
          >
            <option value="">-- Không chọn --</option>
            <option value="analytical">Phân tích (analytical)</option>
            <option value="creative">Sáng tạo (creative)</option>
            <option value="social">Giao tiếp xã hội (social)</option>
          </select>
        </div>

        {errorMessage && (
          <div className="status-error" role="alert">
            <strong>{errorMessage}</strong>
            {errorDetails.length > 0 && (
              <ul>
                {errorDetails.map((detail) => (
                  <li key={detail}>{detail}</li>
                ))}
              </ul>
            )}
          </div>
        )}

        <div className="actions">
          <button type="submit" className="btn btn--primary" disabled={submitting}>
            {submitting ? 'Đang suy diễn...' : 'Gửi khảo sát & Xem gợi ý'}
          </button>
        </div>
      </form>
    </section>
  );
}
