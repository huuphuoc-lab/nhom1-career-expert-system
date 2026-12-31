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



@'

## 5. Cơ chế suy diễn tiến (Forward Chaining)

AI Engine sử dụng phương pháp suy diễn tiến dựa trên luật (Rule-based Forward Chaining).

Quá trình hoạt động:
1. Khởi tạo working memory từ các dữ kiện đầu vào (`facts`) của học sinh.
2. Đánh giá các điều kiện của từng luật trong Knowledge Base.
3. Một luật được xem là thỏa mãn khi tất cả điều kiện trong `conditions` đều đúng (phép AND).
4. Nếu có nhiều luật cùng thỏa mãn, hệ thống sử dụng Conflict Resolution để lựa chọn luật kích hoạt.
5. Khi luật được kích hoạt, kết luận được bổ sung vào working memory.
6. Kết luận mới có thể trở thành dữ kiện để kích hoạt các luật ở tầng suy diễn tiếp theo.
7. Quá trình tiếp tục cho đến khi không còn luật phù hợp chưa được kích hoạt hoặc đạt giới hạn số chu kỳ.

## 6. Certainty Factor (CF)

Certainty Factor biểu diễn mức độ tin cậy của dữ kiện hoặc kết luận trong quá trình suy diễn.

### 6.1. CF của dữ kiện đầu vào
- Dữ kiện được người dùng cung cấp trực tiếp được gán `CF = 1.0`.
- Trường `confidence` trong luật JSON được sử dụng làm CF của luật (`CF_rule`).

### 6.2. CF của tiền đề

Với nhiều điều kiện kết hợp bằng AND, CF của tiền đề được tính bằng giá trị nhỏ nhất:

```text
CF_premise = min(CF_cond1, CF_cond2, ..., CF_condN)
```

### 6.3. CF của kết luận

CF của kết luận được tính bằng tích giữa CF của luật và CF của tiền đề:

```text
CF_conclusion = CF_rule * CF_premise
```

### 6.4. Kết hợp các bằng chứng dương

Khi có nhiều bằng chứng dương cùng hỗ trợ một kết luận, sử dụng công thức:

```text
CF_combined = CF1 + CF2 * (1 - CF1)
```

Chỉ kết hợp CF khi các bằng chứng cùng hướng đến một fact và một giá trị kết luận giống nhau. Không kết hợp CF của các giá trị kết luận khác nhau.

### 6.5. Ví dụ tính CF

Với dữ kiện đầu vào:

```json
{
  "math": 9,
  "informatics": 9,
  "interests": ["technology", "programming"]
}
```

Giả sử:
- R001 có confidence = 0.85, suy ra `logical_thinking = high`.
- R002 có confidence = 0.9, sử dụng `logical_thinking = high` và sở thích để suy ra `career_group = IT`.

Kết quả:

```text
R001:
CF_premise = min(1.0, 1.0) = 1.0
CF_conclusion = 0.85 * 1.0 = 0.85

R002:
CF_premise = min(0.85, 1.0) = 0.85
CF_conclusion = 0.9 * 0.85 = 0.765
```

## 7. Conflict Resolution

Khi có nhiều luật cùng thỏa mãn điều kiện, hệ thống lựa chọn luật theo thứ tự ưu tiên:

1. `priority` giảm dần: luật có độ ưu tiên cao hơn được chọn trước.
2. `confidence` giảm dần: nếu cùng priority, luật có độ tin cậy cao hơn được chọn trước.
3. `id` tăng dần theo thứ tự từ điển (lexicographical): nếu hai tiêu chí trên bằng nhau, luật có ID đứng trước được chọn.

Quy tắc này giúp việc lựa chọn luật có tính nhất quán và xác định.

## 8. Các toán tử điều kiện được hỗ trợ

AI Engine hỗ trợ bảy toán tử:

| Toán tử | Ý nghĩa | Ví dụ |
|---|---|---|
| `>=` | Lớn hơn hoặc bằng | `math >= 8` |
| `<=` | Nhỏ hơn hoặc bằng | `math <= 5` |
| `>` | Lớn hơn | `math > 8` |
| `<` | Nhỏ hơn | `math < 5` |
| `==` | Bằng nhau | `logical_thinking == high` |
| `in` | Kiểm tra giá trị thuộc tập hợp | `interests in ["technology", "programming"]` |
| `contains` | Kiểm tra chuỗi hoặc tập hợp chứa giá trị | `interests contains "technology"` |

Quy tắc đánh giá:
- Các toán tử `>=`, `<=`, `>`, `<` yêu cầu hai giá trị so sánh phải là số.
- `==` kiểm tra tính bằng nhau giữa hai giá trị.
- `in` kiểm tra một giá trị có thuộc tập hợp hay không; cũng hỗ trợ kiểm tra các phần tử chung giữa hai tập hợp.
- `contains` kiểm tra chuỗi con trong chuỗi hoặc phần tử trong list, tuple, set và khóa trong dictionary.
- Nếu kiểu dữ liệu không phù hợp với toán tử, hệ thống phát sinh `InferenceError`.

## 9. Cơ chế chống lặp trong suy diễn

Hệ thống sử dụng tập `fired_rule_ids` để quản lý các luật đã được kích hoạt trong một lượt suy diễn.

- Khi một luật được kích hoạt, ID của luật được thêm vào `fired_rule_ids`.
- Luật đã kích hoạt sẽ không được kích hoạt lại trong cùng lượt suy diễn.
- Số chu kỳ suy diễn tối đa được giới hạn theo số lượng luật (`len(rules)`).
- Nếu không còn luật phù hợp chưa được kích hoạt, quá trình suy diễn kết thúc sớm.

Cơ chế này giúp hạn chế vòng lặp suy diễn và bảo đảm mỗi luật chỉ được kích hoạt tối đa một lần trong một lượt chạy.

## 10. Chính sách xử lý bằng chứng âm

Phiên bản hiện tại chỉ hỗ trợ CF dương.

- Dữ kiện đầu vào do người dùng cung cấp được xem là bằng chứng dương với `CF = 1.0`.
- Giá trị `confidence` của luật được sử dụng làm CF của luật và nằm trong khoảng `0.0` đến `1.0`.
- Hệ thống chưa định nghĩa cấu trúc dữ liệu hoặc công thức tính toán riêng cho bằng chứng âm.
- Việc một dữ kiện không xuất hiện trong working memory không tự động được xem là bằng chứng phủ định.
- Không sử dụng công thức kết hợp CF dương để kết hợp bằng chứng âm.

Nếu mở rộng hỗ trợ CF âm trong tương lai, nhóm cần thống nhất cách biểu diễn và công thức kết hợp trước khi triển khai.

## 11. Explanation Trace

`explanation_trace` lưu lại quá trình suy diễn để giải thích cách hệ thống đưa ra kết luận.

Thông tin trong mỗi bước giải thích bao gồm:
- Thứ tự bước suy diễn.
- ID và tên luật được kích hoạt.
- Các điều kiện đã thỏa mãn cùng giá trị thực tế tương ứng.
- Fact và giá trị kết luận.
- `priority` và `confidence` của luật.
- CF của tiền đề, CF của kết luận và CF sau khi kết hợp (nếu có).

Nếu không có luật nào được kích hoạt, hệ thống trả về thông báo không có luật phù hợp với dữ kiện đầu vào hiện tại.

'@ | Add-Content -Path docs/system-design.md -Encoding UTF8
