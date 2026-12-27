# Thiết kế Hệ thống (System Design)

> **Trạng thái:** Khung kiến trúc v1.0 — Cả nhóm bổ sung chi tiết thiết kế khi mở rộng tính năng.

## 1. Kiến trúc tổng thể

```text
Frontend (React + Vite + TS :5173)
        |
        | HTTP/JSON (CORS enabled)
        v
Backend (Python + Flask :5000)
        |
        | Root package import (ai_engine.engine.forward_chaining)
        v
AI Engine (Forward Chaining + Conflict Resolution + Explanation Trace)
        |
        | pathlib.Path resolved from source code location
        v
Knowledge Base (data/processed/rules.json)
```

## 2. Phân rã thành phần (4 thành viên làm song song)
### 2.1. Data (`data/` — Thành viên 1)
- Lưu trữ dữ liệu thô (`raw/`), tài liệu tham khảo (`reference/`), và tập luật chuẩn hóa (`processed/rules.json`).

### 2.2. AI Engine (`ai_engine/` — Thành viên 2)
- `engine/forward_chaining.py`: Đọc luật JSON, đánh giá điều kiện (`>=`, `<=`, `==`, `in`), suy diễn tiến nhiều tầng.
- `engine/conflict_resolution.py`: Chọn luật kích hoạt theo thứ tự `priority` giảm dần -> `confidence` giảm dần -> `id` tăng dần.
- `engine/explanation.py`: Tạo và định dạng `explanation_trace`.

### 2.3. Frontend (`frontend/` — Thành viên 3)
- SPA viết bằng React + Vite + TypeScript.
- Giao tiếp Backend qua `src/services/api.ts` dựa trên `VITE_API_BASE_URL`.
- Định nghĩa kiểu dữ liệu thống nhất tại `src/types/career.ts`.

### 2.4. Backend (`backend/` — Thành viên 4)
- Flask app factory trong `backend/app/__init__.py`.
- Entry point tại `backend/app/__main__.py` (kèm `backend/__init__.py`) để chạy bằng `python -m backend.app` từ thư mục gốc mà **không** tạo đồng thời `backend/app.py` (tránh xung đột import package/module).
- Kiểm tra hợp lệ đầu vào tại `backend/app/schemas/recommendation.py`.
- Điều phối gọi `ai_engine` tại `backend/app/services/recommendation_service.py`.

## 3. Luồng xử lý chính (`POST /api/recommend`)
1. Frontend gửi JSON hồ sơ học sinh.
2. Backend validate kiểu dữ liệu và miền giá trị điểm số (`0..10`).
3. Service chuyển hồ sơ sang tập sự kiện (`facts`) và gọi `ai_engine`.
4. AI Engine đọc `data/processed/rules.json`, chạy vòng lặp Forward Chaining.
5. Backend đóng gói `recommendations` + `explanation_trace` trả về Frontend.

## 4. Xử lý lỗi & Định vị tài nguyên
- Đường dẫn `rules.json` luôn được xác định bằng `pathlib.Path(__file__).resolve()` theo vị trí mã nguồn, không phụ thuộc thư mục chạy lệnh.
- Chuẩn hóa mã lỗi API: `VALIDATION_ERROR` (400), `RULE_LOAD_ERROR` (500), `INFERENCE_ERROR` (500).
