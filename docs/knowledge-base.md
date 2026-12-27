# Cơ sở Tri thức (Knowledge Base)

> **Lưu ý quan trọng v1.0:** 3 luật hiện có trong `data/processed/rules.json` là **luật mẫu minh họa kỹ thuật** phục vụ kiểm thử kiến trúc Forward Chaining 2 tầng, **chưa phải** dữ liệu tư vấn hướng nghiệp khoa học đã được thẩm định. Thành viên 1 sẽ xây dựng bộ luật chính thức có nguồn tham khảo trong các phiên bản sau.

## 1. Cấu trúc tập luật JSON (`data/processed/rules.json`)
Mỗi luật là một đối tượng JSON gồm 7 trường bắt buộc:

| Trường | Kiểu dữ liệu | Mô tả |
|---|---|---|
| `id` | `string` | Mã định danh duy nhất của luật (ví dụ: `"R001"`). |
| `name` | `string` | Tên mô tả ngắn của luật. |
| `conditions` | `Condition[]` | Mảng điều kiện kết hợp logic `AND`. Mỗi phần tử gồm `fact`, `op`, `value`. |
| `conclusion` | `{ fact, value }` | Sự kiện mới được thêm vào bộ nhớ làm việc (working memory) khi luật kích hoạt. |
| `priority` | `integer` | Độ ưu tiên giải quyết xung đột (số lớn hơn ưu tiên cao hơn). |
| `confidence` | `number` (`0.0 - 1.0`) | Hệ số tin cậy của luật. |
| `description` | `string` | Diễn giải ngữ nghĩa của luật. |

## 2. Các toán tử điều kiện được hỗ trợ
- `>=`: So sánh lớn hơn hoặc bằng (giá trị số).
- `<=`: So sánh nhỏ hơn hoặc bằng (giá trị số).
- `==`: So sánh bằng chính xác.
- `in`: Kiểm tra tập hợp (giá trị sự kiện thuộc danh sách điều kiện, hoặc có phần tử giao nhau giữa hai danh sách).

## 3. Thiết kế suy diễn 2 tầng (Two-Tier Forward Chaining)
- **Tầng 1 (Sự kiện đầu vào -> Sự kiện trung gian):**
  - Ví dụ mẫu `R001`: `math >= 8.0` VÀ `informatics >= 8.0` $\Rightarrow$ `logical_thinking = "high"`.
- **Tầng 2 (Sự kiện trung gian + Sở thích -> Nhóm ngành):**
  - Ví dụ mẫu `R002`: `logical_thinking == "high"` VÀ `interests in ["technology", "programming"]` $\Rightarrow$ `career_group = "IT"` (`priority: 20, confidence: 0.9`).
  - Ví dụ mẫu `R003`: `logical_thinking == "high"` VÀ `interests in ["business", "finance", "data"]` $\Rightarrow$ `career_group = "Business Analytics"` (`priority: 15, confidence: 0.8`).

## 4. Chính sách giải quyết xung đột (Conflict Resolution)
Khi nhiều luật chưa kích hoạt cùng thỏa mãn trong một chu kỳ suy diễn:
1. Ưu tiên luật có `priority` cao hơn.
2. Nếu `priority` bằng nhau, ưu tiên luật có `confidence` cao hơn.
3. Nếu cả `priority` và `confidence` bằng nhau, chọn luật có `id` nhỏ hơn theo thứ tự từ điển (ví dụ `"R001"` trước `"R002"`) để bảo đảm kết quả luôn xác định (deterministic).

## 5. Từ điển sự kiện (Fact Dictionary — Nhóm tiếp tục bổ sung)
### 5.1. Sự kiện đầu vào (Input Facts)
- `math`, `informatics`, `physics`, `literature`, `english`: Điểm học tập (0.0 – 10.0).
- `interests`: Danh sách sở thích (chuỗi chữ thường).
- `personality`: Xu hướng tính cách (tùy chọn).

### 5.2. Sự kiện trung gian (Intermediate Facts)
- `logical_thinking`: Mức tư duy logic (`"high"`, ...).

### 5.3. Sự kiện kết luận (Goal Facts)
- `career_group`: Nhóm ngành đề xuất (ví dụ `"IT"`, `"Business Analytics"`).

## 6. Nguồn tham khảo & Thẩm định tri thức (Điền ở giai đoạn sau)
- *(Thành viên 1 cập nhật các nguồn hướng nghiệp chính thống, khung RIASEC/Holland, chương trình giáo dục THPT, v.v.)*
