# Cơ sở Tri thức & Data Contract (Knowledge Base Specification)

> **Phiên bản:** Tuần 1 — Chốt Data Contract cho cả nhóm (Thành viên 1 — Phước phụ trách).
>
> **Lưu ý an toàn nhánh `develop`:**
> - Tệp `data/processed/rules.json` (bộ 3 luật mẫu v1.0 dùng 4 toán tử `>=`, `<=`, `==`, `in`) đang được **giữ nguyên** để 100% (22/22) test tích hợp hiện tại trên `develop` tiếp tục PASS trong thời gian TV2 chưa merge bộ 7 toán tử.
> - Bộ **10 luật mẫu 2 tầng mới** (dùng đầy đủ 7 toán tử chuẩn) được lưu tại `data/processed/rules_v2_draft.json` để làm chuẩn Data Contract cho TV2, TV3, TV4 code song song. Tệp này sẽ thay thế `data/processed/rules.json` ở **Tuần 2** sau khi TV2 merge bản nâng cấp 7 toán tử vào `develop`.

---

## 1. Từ điển Dữ liệu Đầu vào (Input Facts — `snake_case`)

Toàn bộ khóa dữ kiện dùng chuẩn `snake_case` viết thường, giá trị chuỗi chuẩn hóa như bảng dưới đây để thống nhất 100% giữa Frontend (`frontend/`), Backend (`backend/`), AI Engine (`ai_engine/`) và Bộ luật (`data/`).

### 1.1. Điểm môn học (`float`, khoảng `0.0 – 10.0`)

| Tên fact (`snake_case`) | Môn học (Tiếng Việt) | Kiểu | Miền giá trị | Ghi chú |
|---|---|---|---|---|
| `math` | Toán học | `float` | `0.0 – 10.0` | Điểm TB môn Toán THPT |
| `physics` | Vật lý | `float` | `0.0 – 10.0` | Điểm TB môn Vật lý THPT |
| `chemistry` | Hóa học | `float` | `0.0 – 10.0` | Điểm TB môn Hóa học THPT |
| `biology` | Sinh học | `float` | `0.0 – 10.0` | Điểm TB môn Sinh học THPT |
| `literature` | Ngữ văn | `float` | `0.0 – 10.0` | Điểm TB môn Ngữ văn THPT |
| `english` | Tiếng Anh | `float` | `0.0 – 10.0` | Điểm TB môn Tiếng Anh THPT |
| `informatics` | Tin học | `float` | `0.0 – 10.0` | Điểm TB môn Tin học THPT |
| `history_geo` | Lịch sử / Địa lý | `float` | `0.0 – 10.0` | Điểm TB đại diện nhóm môn Sử – Địa |

### 1.2. Định hướng cá nhân (`string` — chọn 1 giá trị)

| Tên fact | Kiểu | Giá trị hợp lệ | Diễn giải |
|---|---|---|---|
| `exam_block` | `string` | `"A00"`, `"A01"`, `"B00"`, `"C00"`, `"D01"`, `"H00"` | Tổ hợp khối thi chính: `A00` (Toán–Lý–Hóa), `A01` (Toán–Lý–Anh), `B00` (Toán–Hóa–Sinh), `C00` (Văn–Sử–Địa), `D01` (Toán–Văn–Anh), `H00` (Văn–Năng khiếu vẽ). |
| `riasec_type` | `string` | `"R"`, `"I"`, `"A"`, `"S"`, `"E"`, `"C"` | Nhóm tính cách nổi trội nhất theo mật mã Holland (chi tiết bên dưới). |
| `work_environment` | `string` | `"office"`, `"lab"`, `"creative"`, `"field"`, `"hospital"`, `"school"` | Môi trường làm việc ưu tiên: văn phòng (`office`), phòng thí nghiệm/nghiên cứu (`lab`), không gian sáng tạo (`creative`), hiện trường/nhà máy (`field`), bệnh viện/y tế (`hospital`), trường học/đào tạo (`school`). |

#### Bảng giải thích 6 nhóm tính cách Holland (`riasec_type`)

| Mã | Tên tiếng Anh | Tên tiếng Việt | Đặc trưng nghề nghiệp nổi bật |
|---|---|---|---|
| `"R"` | Realistic | Kỹ thuật / Thực tế | Thích thao tác với máy móc, công cụ, thiết bị, kỹ thuật và công việc thực hành cụ thể. |
| `"I"` | Investigative | Nghiên cứu / Điều tra | Thích phân tích, tư duy logic, lập trình, giải quyết vấn đề khoa học và khám phá dữ liệu. |
| `"A"` | Artistic | Nghệ thuật / Sáng tạo | Thích sáng tạo, thiết kế mỹ thuật, ngôn ngữ biểu đạt, truyền thông và làm việc trong môi trường linh hoạt. |
| `"S"` | Social | Xã hội / Hỗ trợ | Thích giao tiếp, giảng dạy, chăm sóc, tư vấn và giúp đỡ con người. |
| `"E"` | Enterprising | Quản lý / Khởi nghiệp | Thích lãnh đạo, thuyết phục, kinh doanh, tổ chức dự án và chinh phục mục tiêu. |
| `"C"` | Conventional | Nghiệp vụ / Quy củ | Thích làm việc có cấu trúc, chính xác với số liệu, quy trình, tài chính – kế toán hoặc pháp lý. |

### 1.3. Mảng chọn nhiều (`list[string]`, chọn từ `1` đến `3` giá trị)

| Tên fact | Kiểu | Tập giá trị hợp lệ | Diễn giải tiếng Việt |
|---|---|---|---|
| `interests` | `list[string]` | `"technology"`, `"data"`, `"business"`, `"design"`, `"medicine"`, `"teaching"`, `"engineering"`, `"communication"`, `"law"` | Sở thích: công nghệ (`technology`), dữ liệu (`data`), kinh doanh (`business`), thiết kế (`design`), y học (`medicine`), giảng dạy (`teaching`), kỹ thuật (`engineering`), truyền thông (`communication`), pháp luật (`law`). |
| `skills` | `list[string]` | `"programming"`, `"problem_solving"`, `"drawing"`, `"public_speaking"`, `"leadership"`, `"analysis"`, `"caregiving"`, `"writing"` | Kỹ năng: lập trình (`programming`), giải quyết vấn đề (`problem_solving`), vẽ/phác thảo (`drawing`), thuyết trình (`public_speaking`), lãnh đạo (`leadership`), phân tích (`analysis`), chăm sóc (`caregiving`), viết lách (`writing`). |

---

## 2. Từ điển Dữ kiện Trung gian (Intermediate Facts — Tầng 1) & Kết luận (Tầng 2)

### 2.1. Dữ kiện trung gian (Tầng 1 — kết luận bởi `R001–R099`)

| Tên fact (`snake_case`) | Miền giá trị | Ý nghĩa suy diễn |
|---|---|---|
| `logical_thinking` | `"high"`, `"medium"` | Mức độ tư duy logic, thuật toán và giải quyết vấn đề có cấu trúc. |
| `science_aptitude` | `"high"`, `"medium"` | Năng lực khoa học tự nhiên (Toán – Lý – Hóa – Sinh). |
| `language_skill` | `"high"`, `"medium"` | Năng lực ngôn ngữ, đọc hiểu, diễn đạt (Ngữ văn – Tiếng Anh). |
| `tech_affinity` | `"high"`, `"medium"` | Mức độ phù hợp và thiên hướng gắn bó với công nghệ – kỹ thuật số. |
| `business_mindset` | `"high"`, `"medium"` | Tư duy kinh doanh, tổ chức, quản trị và phân tích thị trường. |
| `creative_ability` | `"high"`, `"medium"` | Năng lực sáng tạo thẩm mỹ, thiết kế và ý tưởng truyền thông. |
| `people_oriented` | `"high"`, `"medium"` | Thiên hướng làm việc với con người, chăm sóc, hỗ trợ và giáo dục. |

### 2.2. Dữ kiện kết luận (Tầng 2 — kết luận bởi `R101–R199`)

| Tên fact | Miền giá trị hợp lệ (7 nhóm ngành) |
|---|---|
| `career_group` | `"IT"`, `"ENGINEERING"`, `"BUSINESS"`, `"DESIGN_MEDIA"`, `"HEALTHCARE"`, `"EDUCATION"`, `"LAW_SOCIAL"` |

---

## 3. Bộ 7 Toán tử Chuẩn (Target v2 cho AI Engine)

TV2 sẽ nâng cấp `ai_engine/engine/forward_chaining.py` (Tuần 2) để hỗ trợ đầy đủ 7 toán tử dưới đây:

| Toán tử (`op`) | Kiểu dữ kiện (`actual`) | Kiểu giá trị luật (`value`) | Ngữ nghĩa đánh giá | Ví dụ trong `conditions` |
|---|---|---|---|---|
| `>=` | `int` / `float` | `int` / `float` | `actual >= value` | `{ "fact": "math", "op": ">=", "value": 8.0 }` |
| `<=` | `int` / `float` | `int` / `float` | `actual <= value` | `{ "fact": "physics", "op": "<=", "value": 7.5 }` |
| `>` | `int` / `float` | `int` / `float` | `actual > value` | `{ "fact": "informatics", "op": ">", "value": 7.5 }` |
| `<` | `int` / `float` | `int` / `float` | `actual < value` | `{ "fact": "literature", "op": "<", "value": 8.0 }` |
| `==` | `string` / `number` / `bool` | cùng kiểu với `actual` | So sánh bằng chính xác (`actual == value`) | `{ "fact": "riasec_type", "op": "==", "value": "A" }` |
| `in` | `string` / `number` (giá trị đơn) | `list` (danh sách giá trị cho phép) | Kiểm tra `actual` thuộc tập `value` (`actual in value`) | `{ "fact": "exam_block", "op": "in", "value": ["A00", "A01", "D01"] }` |
| `contains` | `list[string]` (mảng chọn nhiều) | `string` (1 phần tử cần có) | Kiểm tra danh sách `actual` có chứa `value` (`value in actual`) | `{ "fact": "interests", "op": "contains", "value": "technology" }` |

> **Phân biệt `in` và `contains`:** Dùng `in` khi **dữ kiện đơn** phải nằm trong **danh sách cho phép của luật** (ví dụ `exam_block in ["A00", "A01"]`). Dùng `contains` khi **dữ kiện là mảng chọn nhiều** (`interests`, `skills`) phải **chứa phần tử cụ thể** (ví dụ `skills contains "programming"`).

---

## 4. Quy ước Kỹ thuật Đã Chốt

### 4.1. Cấu trúc đối tượng luật JSON (Schema v2)
Mỗi luật trong `data/processed/rules_v2_draft.json` gồm 8 trường bắt buộc:

| Trường | Kiểu | Ràng buộc & Mô tả |
|---|---|---|
| `id` | `string` | Mã duy nhất: `R001–R099` (Tầng 1), `R101–R199` (Tầng 2). |
| `tier` | `integer` | `1` (suy diễn dữ kiện trung gian) hoặc `2` (suy diễn `career_group`). |
| `name` | `string` | Tên mô tả ngắn của luật. |
| `conditions` | `Condition[]` | Mảng không rỗng kết hợp logic `AND`, mỗi phần tử gồm `{ "fact", "op", "value" }`. |
| `conclusion` | `{ "fact", "value" }` | Kết luận thêm vào working memory khi luật kích hoạt. |
| `priority` | `integer` | Độ ưu tiên giải quyết xung đột (số lớn hơn ưu tiên cao hơn). |
| `confidence` | `float` (`0.0 – 1.0`) | Hệ số chắc chắn của luật (`CF_rule`). |
| `description` | `string` | Diễn giải ngữ nghĩa luật và lưu ý nguồn gốc. |

### 4.2. Công thức Certainty Factor (CF) theo MYCIN
Áp dụng cho tính toán độ chắc chắn của các sự kiện suy diễn ở Tuần 2 (với mọi $CF \in [0.0, 1.0]$):

1. **Dữ kiện đầu vào do học sinh cung cấp:**
   $$CF(\text{input}) = 1.0$$
2. **Tiền đề kết hợp nhiều điều kiện bằng phép `AND`:**
   $$CF_{\text{premise}} = \min\big(CF(c_1), CF(c_2), \dots, CF(c_n)\big)$$
3. **Độ chắc chắn của kết luận sinh ra từ một luật:**
   $$CF_{\text{conclusion}} = CF_{\text{rule}} \times CF_{\text{premise}}$$
   *(Trong đó $CF_{\text{rule}}$ là trường `confidence` của luật.)*
4. **Kết hợp 2 bằng chứng dương độc lập cùng kết luận một sự kiện / nhóm ngành:**
   $$CF_{\text{combined}} = CF_1 + CF_2 \times (1 - CF_1)$$
   - **Tuyệt đối không lấy trung bình cộng** $(CF_1 + CF_2)/2$, vì nhiều bằng chứng cùng ủng hộ một kết luận phải làm tăng độ tin cậy, không được làm giảm.
   - *Ví dụ minh họa:* Nếu `R001` (`confidence = 0.88`) tạo `logical_thinking = "high"` với $CF = 0.88 \times 1.0 = 0.88$, rồi `R101` (`confidence = 0.90`) dùng `logical_thinking == "high"` cùng các dữ kiện đầu vào ($CF = 1.0$) thì $CF_{\text{premise}} = \min(0.88, 1.0, 1.0, 1.0) = 0.88$ và $CF(\text{IT}) = 0.90 \times 0.88 = 0.792$. Nếu có thêm một luật Tầng 2 khác cũng suy ra `IT` với $CF_2 = 0.70$, độ tin cậy tổng hợp là $0.792 + 0.70 \times (1 - 0.792) = 0.9376$.

### 4.3. Giải quyết xung đột (Conflict Resolution — chuẩn v1.0)
Khi nhiều luật chưa kích hoạt cùng thỏa mãn trong một chu kỳ suy diễn, chọn đúng 1 luật theo thứ tự ưu tiên xác định (deterministic):
1. `priority` **giảm dần** (số nguyên lớn hơn ưu tiên trước).
2. Nếu cùng `priority`, chọn `confidence` **giảm dần**.
3. Nếu cả `priority` và `confidence` bằng nhau, chọn `id` **tăng dần theo thứ tự từ điển** (ví dụ `"R101"` trước `"R102"`).

### 4.4. Quy ước mã luật & Nguyên tắc 2 tầng bắt buộc
- **`R001–R099` (`tier: 1`):** Chỉ nhận Input Facts -> kết luận Intermediate Facts.
- **`R101–R199` (`tier: 2`):** Bắt buộc sử dụng **ít nhất 1 Intermediate Fact** từ Tầng 1 kết hợp với Input Facts (như `interests`, `skills`, `exam_block`, `work_environment`, `riasec_type`) -> kết luận `career_group`.
- **Cấm luật 1 bước (shortcut):** Không được viết luật đi thẳng từ điểm số sang nhóm ngành kiểu `IF math >= 8.0 THEN career_group = "IT"`.
- **Tách biệt điểm chuẩn tham khảo:** Không đưa khoảng điểm chuẩn đại học vào điều kiện luật; điểm chuẩn chỉ lưu tại `data/reference/university_benchmarks.json` để tham khảo mức độ cạnh tranh.

---

## 5. Mẫu JSON Request chuẩn (`POST /api/recommend` — Target v2)

```json
{
  "student_name": "Nguyen Van A",
  "scores": {
    "math": 8.5,
    "physics": 8.0,
    "chemistry": 7.5,
    "biology": 6.5,
    "literature": 7.0,
    "english": 8.0,
    "informatics": 9.0,
    "history_geo": 7.0
  },
  "exam_block": "A01",
  "riasec_type": "I",
  "work_environment": "office",
  "interests": ["technology", "data"],
  "skills": ["programming", "problem_solving"]
}
```

> **Ghi chú cho Backend (TV4):** Khi chuyển đổi Request sang `facts` để truyền vào `ai_engine`, Backend **flatten** (làm phẳng) các khóa bên trong `scores` thành khóa cấp cao nhất (`facts["math"] = 8.5`, `facts["physics"] = 8.0`, ..., `facts["history_geo"] = 7.0`), đồng thời giữ nguyên các khóa `exam_block`, `riasec_type`, `work_environment`, `interests`, `skills` ở cấp cao nhất của `facts`.

---

## 6. Bảng tóm tắt 10 luật mẫu 2 tầng (`data/processed/rules_v2_draft.json`)

> **Trạng thái:** 10 luật mẫu minh họa kỹ thuật (đủ cả 7 toán tử `>=`, `<=`, `>`, `<`, `==`, `in`, `contains`) phục vụ kiểm thử Data Contract và unit test cho TV2. Sẽ được mở rộng và thay thế `data/processed/rules.json` ở Tuần 2 sau khi TV2 merge bản nâng cấp 7 toán tử.

### 6.1. Tầng 1 (`R001–R005` — Suy diễn dữ kiện trung gian)

| Mã luật | Tên luật | Điều kiện (`AND`) | Kết luận | Priority | Confidence | Toán tử sử dụng |
|---|---|---|---|---:|---:|---|
| `R001` | Suy diễn tư duy logic cao | `math >= 8.0`, `informatics > 7.5`, `skills contains "problem_solving"` | `logical_thinking = "high"` | 10 | 0.88 | `>=`, `>`, `contains` |
| `R002` | Suy diễn năng lực khoa học tự nhiên cao | `math >= 7.5`, `physics >= 7.5`, `exam_block in ["A00", "A01"]` | `science_aptitude = "high"` | 10 | 0.85 | `>=`, `in` |
| `R003` | Suy diễn tư duy kinh doanh cao | `math >= 7.5`, `english > 7.0`, `riasec_type in ["E", "C"]`, `skills contains "leadership"` | `business_mindset = "high"` | 10 | 0.82 | `>=`, `>`, `in`, `contains` |
| `R004` | Suy diễn năng lực sáng tạo thẩm mỹ cao | `riasec_type == "A"`, `literature >= 7.0`, `physics <= 7.5`, `skills contains "drawing"` | `creative_ability = "high"` | 10 | 0.86 | `==`, `>=`, `<=`, `contains` |
| `R005` | Suy diễn thiên hướng chăm sóc & con người cao | `biology >= 8.0`, `chemistry >= 8.0`, `riasec_type in ["S", "I"]`, `skills contains "caregiving"` | `people_oriented = "high"` | 10 | 0.87 | `>=`, `in`, `contains` |

### 6.2. Tầng 2 (`R101–R105` — Đề xuất nhóm ngành `career_group`)

| Mã luật | Tên luật | Điều kiện (`AND`) | Kết luận (`career_group`) | Priority | Confidence | Toán tử sử dụng |
|---|---|---|---|---:|---:|---|
| `R101` | Đề xuất nhóm ngành CNTT & Khoa học Dữ liệu | `logical_thinking == "high"`, `interests contains "technology"`, `skills contains "programming"`, `exam_block in ["A00", "A01", "D01"]` | `"IT"` | 20 | 0.90 | `==`, `contains`, `in` |
| `R102` | Đề xuất nhóm ngành Kỹ thuật & Tự động hóa | `science_aptitude == "high"`, `interests contains "engineering"`, `riasec_type in ["R", "I"]`, `work_environment in ["lab", "field"]`, `literature < 8.0` | `"ENGINEERING"` | 18 | 0.86 | `==`, `contains`, `in`, `<` |
| `R103` | Đề xuất nhóm ngành Kinh tế, Tài chính & QTKD | `business_mindset == "high"`, `interests contains "business"`, `exam_block in ["A00", "A01", "D01"]`, `work_environment == "office"` | `"BUSINESS"` | 18 | 0.85 | `==`, `contains`, `in` |
| `R104` | Đề xuất nhóm ngành Thiết kế, Kiến trúc & Truyền thông | `creative_ability == "high"`, `interests contains "design"`, `exam_block in ["H00", "D01"]`, `work_environment == "creative"` | `"DESIGN_MEDIA"` | 17 | 0.87 | `==`, `contains`, `in` |
| `R105` | Đề xuất nhóm ngành Y – Dược & Khoa học Sức khỏe | `people_oriented == "high"`, `interests contains "medicine"`, `exam_block == "B00"`, `work_environment in ["hospital", "lab"]` | `"HEALTHCARE"` | 20 | 0.92 | `==`, `contains`, `in` |

---

## 7. Tài liệu tham khảo & Nguồn xây dựng tri thức
- Mô hình 6 nhóm tính cách nghề nghiệp **Holland (RIASEC)** — John L. Holland.
- Cơ chế tính hệ số chắc chắn **Certainty Factor (CF)** của hệ chuyên gia **MYCIN** (Shortliffe & Buchanan).
- Danh mục tổ hợp xét tuyển đại học THPT phổ biến (`A00`, `A01`, `B00`, `C00`, `D01`, `H00`) và dữ liệu khung điểm chuẩn tham khảo tại `data/reference/university_benchmarks.json`.
