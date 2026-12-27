# Đặc tả Yêu cầu Hệ thống (Requirements)

> **Trạng thái:** Khung dàn ý v1.0 — Cả nhóm hoàn thiện nội dung chi tiết trong quá trình phát triển.

## 1. Giới thiệu bài toán
- Bối cảnh chọn ngành/nghề của học sinh THPT.
- Mục tiêu xây dựng Hệ chuyên gia (Expert System) minh bạch, có khả năng giải trình suy luận.

## 2. Đối tượng sử dụng
- Học sinh THPT (lớp 10, 11, 12).
- Giáo viên hướng nghiệp / Phụ huynh (tham khảo chuỗi giải trình).

## 3. Phạm vi phiên bản
### 3.1. Phiên bản v1.0 (Project Skeleton)
- Kiến trúc tách lớp 4 phần (`frontend/`, `backend/`, `ai_engine/`, `data/`).
- Bộ luật mẫu 2 tầng trong `data/processed/rules.json` (chỉ phục vụ kiểm thử kỹ thuật).
- Không sử dụng cơ sở dữ liệu ở v1.0.

### 3.2. Các phiên bản tiếp theo (v1.1+)
- Mở rộng bộ tri thức hướng nghiệp có nguồn tham chiếu rõ ràng.
- Hoàn thiện giao diện khảo sát, biểu đồ trực quan và bộ test nghiệp vụ.

## 4. Yêu cầu chức năng (Functional Requirements)
- FR-01: Kiểm tra trạng thái hoạt động của Backend (`GET /api/health`).
- FR-02: Nhập điểm học tập, sở thích, tính cách học sinh.
- FR-03: Suy diễn tiến nhiều tầng (Forward Chaining) từ bộ luật JSON.
- FR-04: Giải quyết xung đột luật (Conflict Resolution) theo `priority`, `confidence`, và quy tắc xử lý hòa.
- FR-05: Hiển thị danh sách nhóm ngành đề xuất kèm chuỗi giải trình (`explanation_trace`).

## 5. Yêu cầu phi chức năng (Non-Functional Requirements)
- Tính giải thích được (Explainability): mọi kết luận phải truy vết được luật kích hoạt.
- Tính tách biệt (Modularity): không hardcode luật trong Python; 4 thành viên có thể phát triển song song.
- Xử lý lỗi rõ ràng: phân biệt lỗi đầu vào (`400`), lỗi tải luật (`500`), lỗi suy diễn (`500`).

## 6. Ràng buộc & Giả định
- Không dùng thư viện AI bên ngoài để thay thế bộ suy diễn tiến tự cài đặt.
- Không trình bày các luật mẫu minh họa như kết quả tư vấn khoa học đã kiểm chứng.
