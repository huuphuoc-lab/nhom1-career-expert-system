# Đặc tả Yêu cầu Hệ thống (Requirements Specification)

> **Phiên bản:** Tuần 1 — Chốt yêu cầu nghiệp vụ & Data Contract (Thành viên 1 — Phước phụ trách).

---

## 1. Mục tiêu bài toán

### 1.1. Bối cảnh
Học sinh THPT (lớp 10, 11, 12) khi chọn tổ hợp môn và định hướng ngành/nghề thường phải cân nhắc đồng thời nhiều yếu tố: kết quả học tập từng môn, khối thi dự kiến, sở thích cá nhân, kỹ năng nổi trội, nhóm tính cách nghề nghiệp (Holland/RIASEC) và môi trường làm việc mong muốn. Việc lựa chọn cảm tính hoặc chỉ dựa vào điểm thi dễ dẫn đến chọn sai ngành.

### 1.2. Mục tiêu Hệ chuyên gia
Xây dựng **Hệ chuyên gia tư vấn chọn ngành/nghề cho học sinh THPT** (`expert-system-career-guidance`) hoạt động dựa trên cơ sở tri thức dạng luật `IF-THEN`:
- **Suy diễn tiến 2 tầng (Two-Tier Forward Chaining):** Từ dữ kiện thô của học sinh (điểm số, khối thi, sở thích, kỹ năng, RIASEC, môi trường làm việc) suy ra **năng lực/đặc điểm trung gian (Tầng 1)**, sau đó kết hợp với định hướng cá nhân để đề xuất **nhóm ngành phù hợp (Tầng 2)**.
- **Minh bạch và giải trình được (Explainable AI):** Trả về chuỗi giải trình chi tiết (`explanation_trace`) cho thấy luật nào đã kích hoạt ở từng bước và vì sao.
- **Tính toán độ tin cậy rõ ràng:** Hỗ trợ hệ số chắc chắn (Certainty Factor — CF theo MYCIN) và cơ chế giải quyết xung đột xác định (deterministic Conflict Resolution).

---

## 2. Đối tượng sử dụng
- **Học sinh THPT:** Nhập hồ sơ học tập, sở thích, kỹ năng và nhận gợi ý nhóm ngành kèm lời giải thích cụ thể.
- **Phụ huynh & Giáo viên hướng nghiệp:** Tham khảo chuỗi suy luận và mức độ cạnh tranh điểm chuẩn của từng nhóm ngành để tư vấn bổ sung.

---

## 3. Phạm vi hệ thống & Nguyên tắc tách biệt dữ liệu

### 3.1. Tách bạch hai lớp dữ liệu
Hệ thống quy định **tách biệt hoàn toàn** giữa dữ liệu suy luận năng lực/sở thích và dữ liệu điểm chuẩn tham khảo:

| Lớp dữ liệu | Vị trí lưu trữ | Vai trò trong hệ thống | Quy định sử dụng |
|---|---|---|---|
| **Cơ sở tri thức suy luận (Luật `IF-THEN` 2 tầng)** | `data/processed/` (`rules.json`, `rules_v2_draft.json`) | Đầu vào cho `ai_engine` suy diễn năng lực trung gian (Tầng 1) và đề xuất `career_group` (Tầng 2). | Chỉ suy luận dựa trên học lực, sở thích, kỹ năng, RIASEC, khối thi, môi trường làm việc. **Cấm** nhúng điểm chuẩn tuyển sinh đại học vào điều kiện luật suy luận. |
| **Dữ liệu điểm chuẩn tham khảo** | `data/reference/university_benchmarks.json` | Cung cấp khoảng điểm chuẩn minh họa (thang 30), mức độ cạnh tranh (`high`/`medium`) và ngành tiêu biểu của 7 nhóm ngành. | Chỉ dùng để tham khảo mức độ cạnh tranh sau khi có kết quả suy diễn; ghi rõ tuyên bố miễn trừ (không phải điểm chuẩn chính thức của một trường cụ thể). |

### 3.2. Lộ trình phiên bản
- **v1.0 (Project Skeleton — hiện tại trên `develop`):** Giữ nguyên `data/processed/rules.json` gồm 3 luật mẫu (4 toán tử `>=`, `<=`, `==`, `in`) để đảm bảo 100% kiểm thử tích hợp hiện có tiếp tục hoạt động ổn định.
- **Tuần 1 (Data Contract — hiện tại):** Chốt từ điển dữ liệu, danh mục 7 nhóm ngành, dữ liệu tham khảo `data/reference/university_benchmarks.json`, và 10 luật mẫu 2 tầng dùng đủ 7 toán tử tại `data/processed/rules_v2_draft.json`.
- **Tuần 2+:** Sau khi TV2 hoàn thiện nâng cấp 7 toán tử và công thức CF MYCIN trong `ai_engine`, mở rộng bộ luật chính thức và thay thế `data/processed/rules.json`. Không sử dụng cơ sở dữ liệu ở giai đoạn v1.x.

---

## 4. Danh mục 7 nhóm ngành đầu ra (`career_group`)

Mọi kết luận ở Tầng 2 (`conclusion.fact == "career_group"`) phải sử dụng chính xác một trong 7 mã định danh viết hoa sau:

| STT | Mã `career_group` | Tên nhóm ngành (Tiếng Việt) | Tổ hợp xét tuyển chính | Phạm vi ngành nghề tiêu biểu |
|---|---|---|---|---|
| 1 | `IT` | Công nghệ Thông tin & Khoa học Dữ liệu | `A00`, `A01`, `D01` | Khoa học Máy tính, Kỹ thuật Phần mềm, Trí tuệ Nhân tạo, Khoa học Dữ liệu, An toàn Thông tin |
| 2 | `ENGINEERING` | Kỹ thuật & Tự động hóa | `A00`, `A01` | Tự động hóa, Cơ điện tử, Kỹ thuật Điện – Điện tử, Cơ khí |
| 3 | `BUSINESS` | Kinh tế, Tài chính & Quản trị Kinh doanh | `A00`, `A01`, `D01` | Quản trị Kinh doanh, Tài chính – Ngân hàng, Kinh doanh Quốc tế, Marketing, Kế toán |
| 4 | `DESIGN_MEDIA` | Thiết kế Đồ họa, Kiến trúc & Truyền thông | `H00`, `D01` | Thiết kế Đồ họa, Kiến trúc, Truyền thông Đa phương tiện, Quan hệ Công chúng |
| 5 | `HEALTHCARE` | Y – Dược & Khoa học Sức khỏe | `B00` | Y khoa, Dược học, Răng – Hàm – Mặt, Điều dưỡng, Xét nghiệm Y học |
| 6 | `EDUCATION` | Sư phạm & Ngôn ngữ | `C00`, `D01` | Sư phạm Toán/Văn/Anh, Ngôn ngữ Anh, Ngôn ngữ Nhật, Giáo dục học |
| 7 | `LAW_SOCIAL` | Luật, Quan hệ Quốc tế & Khoa học Xã hội | `C00`, `D01` | Luật học, Luật Kinh tế, Quan hệ Quốc tế, Báo chí, Tâm lý học |

---

## 5. Yêu cầu chức năng (Functional Requirements)

- **FR-01 — Kiểm tra trạng thái hệ thống:** Cung cấp `GET /api/health` để Frontend kiểm tra kết nối Backend.
- **FR-02 — Thu thập hồ sơ học sinh:** Hỗ trợ nhập điểm 8 môn học (`0.0–10.0`), tổ hợp khối thi (`exam_block`), nhóm tính cách (`riasec_type`), môi trường làm việc (`work_environment`), mảng sở thích (`interests`, 1–3 lựa chọn) và mảng kỹ năng (`skills`, 1–3 lựa chọn).
- **FR-03 — Kiểm tra hợp lệ đầu vào:** Từ chối dữ liệu thiếu trường bắt buộc, sai kiểu hoặc điểm ngoài khoảng `[0.0, 10.0]` với mã lỗi `400 VALIDATION_ERROR`.
- **FR-04 — Suy diễn tiến 2 tầng:** Đọc luật từ JSON, kích hoạt luật Tầng 1 tạo sự kiện trung gian, tiếp tục dùng sự kiện trung gian để kích hoạt luật Tầng 2 đề xuất `career_group`.
- **FR-05 — Giải quyết xung đột & Độ tin cậy:** Sắp xếp luật thỏa mãn theo cơ chế ưu tiên xác định và tính độ tin cậy (CF MYCIN ở bản nâng cấp Tuần 2).
- **FR-06 — Giải trình & Tham chiếu điểm chuẩn:** Trả về danh sách `recommendations`, `derived_facts`, `explanation_trace` và cho phép đối chiếu mức độ cạnh tranh từ `data/reference/university_benchmarks.json`.

---

## 6. Yêu cầu phi chức năng (Non-Functional Requirements)

1. **Khả năng giải trình (Explainability):** Mọi nhóm ngành được đề xuất phải truy vết đầy đủ chuỗi suy diễn 2 tầng (bước Tầng 1 tạo sự kiện trung gian nào -> bước Tầng 2 kết hợp thêm điều kiện nào để ra `career_group`), kèm giá trị thực tế đã đối chiếu.
2. **Tính xác định khi giải quyết xung đột (Deterministic Conflict Resolution):** Với cùng một bộ đầu vào và cùng bộ luật, hệ thống luôn trả về đúng một thứ tự luật kích hoạt duy nhất: `priority` giảm dần -> `confidence` giảm dần -> `id` nhỏ hơn theo thứ tự từ điển (không phụ thuộc thứ tự viết luật trong file JSON).
3. **Không hardcode tri thức (Data-Driven Architecture):** Tuyệt đối không viết cứng tên ngành, ngưỡng điểm hoặc luật `if/else` nghiệp vụ vào mã nguồn Python; toàn bộ luật phải đọc từ tệp JSON bằng `pathlib.Path` độc lập với thư mục chạy lệnh.
4. **Tính tách biệt và làm việc song song (Modularity):** Tuân thủ Data Contract trong `docs/knowledge-base.md` để 4 thành viên (`data/`, `ai_engine/`, `frontend/`, `backend/`) phát triển song song mà không phá vỡ kiểm thử tích hợp trên `develop`.
5. **Trung thực khoa học (Scientific Integrity):** Ghi chú minh bạch đối với các bộ luật mẫu và khoảng điểm chuẩn tham khảo; không trình bày dữ liệu minh họa như chuẩn tuyển sinh chính thức hay kết quả thẩm định khoa học.
6. **Xử lý lỗi rõ ràng:** Phân biệt rạch ròi lỗi dữ liệu đầu vào (`400 VALIDATION_ERROR`), lỗi đọc/validate tệp luật JSON (`500 RULE_LOAD_ERROR`) và lỗi trong quá trình suy diễn (`500 INFERENCE_ERROR`).
