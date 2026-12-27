# Hệ Chuyên Gia Tư Vấn Chọn Ngành/Nghề Cho Học Sinh THPT (`expert-system-career-guidance`)

Bộ khung dự án **Project Skeleton v1.0** cho đề tài môn **Trí tuệ nhân tạo** (nhóm 4 thành viên phát triển song song).

## 1. Công nghệ & Kiến trúc

- **Frontend (`frontend/`):** React + Vite + TypeScript (chạy tại `http://localhost:5173`).
- **Backend (`backend/`):** Python + Flask + `flask-cors` (chạy tại `http://localhost:5000`).
- **AI Engine (`ai_engine/`):** Python thuần tự cài đặt **Forward Chaining**, **Conflict Resolution**, **Explanation Trace**.
- **Data (`data/`):** Bộ luật `IF-THEN` dạng JSON tại `data/processed/rules.json` (không dùng cơ sở dữ liệu ở v1.0).

**Luồng dữ liệu:**
`Frontend (Vite :5173)` -> `Backend (Flask :5000)` -> `AI Engine` -> đọc `data/processed/rules.json`

> **Lưu ý về bộ luật v1.0:** 3 luật trong `data/processed/rules.json` hiện chỉ là **luật mẫu 2 tầng minh họa kỹ thuật** để kiểm thử luồng suy diễn và API, chưa phải bộ tri thức hướng nghiệp khoa học đã kiểm chứng.

---

## 2. Cấu trúc thư mục

```text
expert-system-career-guidance/
├── frontend/                     # Thành viên 3 (React + Vite + TS)
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   └── Navbar.tsx
│   │   ├── pages/
│   │   │   ├── HomePage.tsx
│   │   │   ├── AssessmentPage.tsx
│   │   │   └── ResultPage.tsx
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── career.ts
│   │   ├── App.tsx
│   │   ├── index.css
│   │   ├── main.tsx
│   │   └── vite-env.d.ts
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── backend/                      # Thành viên 4 (Flask API)
│   ├── __init__.py
│   ├── config.py
│   ├── app/
│   │   ├── __init__.py
│   │   ├── __main__.py           # Entry point cho `python -m backend.app` (không tạo backend/app.py)
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   └── recommendation.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── recommendation.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── recommendation_service.py
│   └── tests/
│       ├── __init__.py
│       └── test_api.py
├── ai_engine/                    # Thành viên 2 (Inference Engine)
│   ├── __init__.py
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── forward_chaining.py
│   │   ├── conflict_resolution.py
│   │   └── explanation.py
│   └── tests/
│       ├── __init__.py
│       ├── test_rules_loader.py
│       ├── test_forward_chaining.py
│       ├── test_conflict_resolution.py
│       └── test_explanation.py
├── data/                         # Thành viên 1 (Knowledge Base)
│   ├── raw/.gitkeep
│   ├── processed/
│   │   └── rules.json
│   └── reference/.gitkeep
├── docs/                         # Cả nhóm
│   ├── requirements.md
│   ├── system-design.md
│   ├── knowledge-base.md
│   ├── api-specification.md
│   └── test-cases.md
├── .gitignore
├── .env.example
├── requirements.txt
├── README.md
└── LICENSE
```

> **Lưu ý thiết kế Python Backend:** Dự án sử dụng `backend/__init__.py` và `backend/app/__main__.py` làm entry point (không tạo đồng thời `backend/app.py` và thư mục `backend/app/`) để tránh xung đột import khi chạy `python -m backend.app`.

---

## 3. Hướng dẫn cài đặt & chạy dự án

### Bước 1: Tạo môi trường ảo Python (`.venv`) và cài đặt thư viện

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

*(Tùy chọn)* Sao chép tệp cấu hình môi trường mẫu nếu muốn tùy chỉnh cổng/biến môi trường:
```powershell
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env
```

### Bước 2: Chạy Backend Flask (từ thư mục gốc dự án)
```powershell
python -m backend.app
```
Backend mặc định chạy tại `http://127.0.0.1:5000`. Kiểm tra nhanh:
```powershell
Invoke-RestMethod http://localhost:5000/api/health
```
Kết quả kỳ vọng: `{ "status": "ok", "service": "career-guidance-backend" }`.

### Bước 3: Chạy bộ kiểm thử Python (AI Engine & Backend)
Từ thư mục gốc dự án:
```powershell
python -m pytest -v
```

### Bước 4: Cài đặt & chạy Frontend React + Vite
Mở một terminal mới:
```powershell
cd frontend
npm install
npm run dev
```
Truy cập `http://localhost:5173`. Để kiểm tra build production (TypeScript + Vite):
```powershell
npm run build
```

---

## 4. Phân công công việc (Nhóm 4 thành viên)

| Thành viên | Phụ trách chính | Thư mục làm việc | Nhiệm vụ cốt lõi |
|---|---|---|---|
| **Thành viên 1** | Tri thức & Dữ liệu | `data/`, `docs/knowledge-base.md` | Nghiên cứu nguồn hướng nghiệp, xây dựng & chuẩn hóa bộ luật JSON nhiều tầng. |
| **Thành viên 2** | AI Engine | `ai_engine/`, `docs/test-cases.md` | Phát triển Forward Chaining, Conflict Resolution, Explanation Trace và unit tests. |
| **Thành viên 3** | Frontend | `frontend/` | Xây dựng giao diện khảo sát, gọi API theo contract, hiển thị gợi ý & chuỗi giải trình. |
| **Thành viên 4** | Backend & Tích hợp | `backend/`, `docs/api-specification.md` | Xây dựng Flask API, validate schema, tích hợp `ai_engine`, CORS và API tests. |
| **Cả nhóm** | Tài liệu & Kiểm thử | `docs/` | Thống nhất yêu cầu, thiết kế hệ thống, đặc tả API và nghiệm thu. |

---

## 5. Quy ước Git & Quy trình làm việc nhóm

### Mô hình nhánh (Branching Strategy)
- `main`: Nhánh ổn định dùng để nộp bài / demo; chỉ merge từ `develop` qua Pull Request.
- `develop`: Nhánh tích hợp chung của cả nhóm; luôn bảo đảm pass `pytest` và `npm run build`.
- `feature/<module>-<mo-ta>`: Nhánh phát triển tính năng riêng của từng thành viên, tách từ `develop`.
  - Ví dụ: `feature/data-it-rules`, `feature/ai-conflict-resolution`, `feature/frontend-assessment-form`, `feature/backend-recommend-api`.

### Quy ước Commit (Conventional Commits)
- `feat(<scope>): ...` — thêm tính năng mới (ví dụ: `feat(ai_engine): add conflict resolution tie-breaker`)
- `fix(<scope>): ...` — sửa lỗi
- `docs(<scope>): ...` — cập nhật tài liệu
- `test(<scope>): ...` — bổ sung hoặc chỉnh sửa test
- `chore(<scope>): ...` — cấu hình dự án, dependencies

### Checklist trước khi tạo Pull Request vào `develop`
1. Pull mới nhất từ `develop` và giải quyết xung đột (nếu có).
2. Chạy `python -m pytest -v` tại thư mục gốc — tất cả test đều PASS.
3. Chạy `npm run build` trong `frontend/` — không lỗi TypeScript/Vite.
4. Không commit các thư mục/tệp nhạy cảm (`.venv/`, `node_modules/`, `.env`, `dist/`).
