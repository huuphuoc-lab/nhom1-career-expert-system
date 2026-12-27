# Kế hoạch & Danh sách Ca kiểm thử (Test Cases)

> **Trạng thái:** Bộ ca kiểm thử nền tảng v1.0 — Cả nhóm mở rộng khi thêm luật và tính năng.

## 1. Chiến lược kiểm thử
- **AI Engine Unit Tests (`ai_engine/tests/`):** Kiểm thử độc lập bộ đọc luật JSON, suy diễn tiến 2 tầng, giải quyết xung đột, và chuỗi giải trình.
- **Backend API Tests (`backend/tests/`):** Kiểm thử `GET /api/health`, CORS, `POST /api/recommend` (thành công, lỗi đầu vào 400, lỗi đọc JSON 500, lỗi suy diễn 500).
- **Frontend Build Check (`frontend/`):** Kiểm thử biên dịch TypeScript (`tsc --noEmit`) và đóng gói Vite (`vite build`).

## 2. Danh sách ca kiểm thử v1.0

| Mã TC | Nhóm | Mô tả | Đầu vào | Kết quả kỳ vọng | File test |
|---|---|---|---|---|---|
| TC-01 | Rules Loader | Đọc tệp `data/processed/rules.json` mặc định | Đường dẫn mặc định | Nạp đủ 3 luật hợp lệ `R001`, `R002`, `R003` | `ai_engine/tests/test_rules_loader.py` |
| TC-02 | Rules Loader | Xử lý thiếu tệp / JSON hỏng / toán tử không hỗ trợ | Đường dẫn sai hoặc JSON lỗi | Ném `RuleLoadError` | `ai_engine/tests/test_rules_loader.py` |
| TC-03 | Forward Chaining | Suy diễn tiến 2 tầng | `math=8.5, informatics=9.0, interests=["technology"]` | Suy ra `logical_thinking="high"` (R001) rồi `career_group="IT"` (R002) | `ai_engine/tests/test_forward_chaining.py` |
| TC-04 | Forward Chaining | Tầng 1 không thỏa thì Tầng 2 không kích hoạt | `math=7.0, informatics=9.0, interests=["technology"]` | `recommendations=[]`, `explanation_trace=[]` | `ai_engine/tests/test_forward_chaining.py` |
| TC-05 | Conflict Resolution | Ưu tiên `priority`, sau đó `confidence`, cuối cùng `id` tăng dần | Các luật cạnh tranh cùng thỏa | Chọn đúng thứ tự xác định | `ai_engine/tests/test_conflict_resolution.py` |
| TC-06 | Explanation Trace | Sinh chuỗi giải trình có giá trị thực tế và thông điệp | Hồ sơ thỏa `R001` -> `R002` | Trace gồm 2 bước theo đúng thứ tự kèm `matched_conditions` và `message` | `ai_engine/tests/test_explanation.py` |
| TC-07 | API Health | Gọi `GET /api/health` với Origin `http://localhost:5173` | GET `/api/health` | HTTP 200, `{ "status": "ok", "service": "career-guidance-backend" }`, có CORS header | `backend/tests/test_api.py` |
| TC-08 | API Recommend | Gọi `POST /api/recommend` hợp lệ | Hồ sơ hợp lệ | HTTP 200, trả `recommendations` và `explanation_trace` | `backend/tests/test_api.py` |
| TC-09 | API Errors | Kiểm tra lỗi đầu vào / lỗi đọc JSON / lỗi suy diễn | Payload sai / rules hỏng / `InferenceError` | HTTP 400 (`VALIDATION_ERROR`), HTTP 500 (`RULE_LOAD_ERROR`, `INFERENCE_ERROR`) | `backend/tests/test_api.py` |

## 3. Lệnh chạy kiểm thử
```bash
python -m pytest -v
```
