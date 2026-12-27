# Đặc tả API (API Specification v1.0)

- **Base URL (Local Dev):** `http://localhost:5000`
- **CORS Allowed Origin (Default):** `http://localhost:5173`
- **Content-Type:** `application/json`

---

## 1. `GET /api/health`
Kiểm tra trạng thái hoạt động của Backend Flask.

### Request
Không có body.

### Response — `200 OK`
```json
{
  "status": "ok",
  "service": "career-guidance-backend"
}
```

---

## 2. `POST /api/recommend`
Nhận thông tin học sinh THPT, chuyển thành tập sự kiện (`facts`), chạy Forward Chaining trên `data/processed/rules.json` và trả về gợi ý nhóm ngành cùng chuỗi giải trình.

### Request Body
```json
{
  "student_name": "Nguyen Van A",
  "scores": {
    "math": 8.5,
    "informatics": 9.0,
    "physics": 7.5,
    "literature": 6.5,
    "english": 7.5
  },
  "interests": ["technology", "programming"],
  "personality": "analytical"
}
```

#### Quy tắc kiểm tra dữ liệu đầu vào
| Trường | Bắt buộc | Kiểu | Ràng buộc |
|---|---|---|---|
| `scores` | Có | `object` (`Record<string, number>`) | Không rỗng; mỗi điểm là số thực hợp lệ trong khoảng `[0, 10]`. |
| `interests` | Có | `string[]` | Mảng chuỗi không rỗng (có thể là mảng rỗng `[]`). |
| `student_name` | Không | `string` | Nếu có phải là chuỗi ký tự. |
| `personality` | Không | `string` | Nếu có phải là chuỗi ký tự. |

### Response — `200 OK`
```json
{
  "status": "ok",
  "student_name": "Nguyen Van A",
  "input_facts": {
    "math": 8.5,
    "informatics": 9.0,
    "physics": 7.5,
    "literature": 6.5,
    "english": 7.5,
    "interests": ["technology", "programming"],
    "personality": "analytical"
  },
  "derived_facts": {
    "logical_thinking": "high",
    "career_group": "IT"
  },
  "recommendations": [
    {
      "career_group": "IT",
      "rule_id": "R002",
      "rule_name": "Đề xuất nhóm ngành Công nghệ thông tin (Luật mẫu tầng 2)",
      "priority": 20,
      "confidence": 0.9,
      "description": "[Luật mẫu minh họa v1.0 - chưa phải dữ liệu khoa học đã kiểm chứng] Tầng 2: Từ sự kiện trung gian logical_thinking = high kết hợp sở thích công nghệ/lập trình suy ra nhóm ngành IT."
    }
  ],
  "explanation_trace": [
    {
      "step": 1,
      "rule_id": "R001",
      "rule_name": "Suy diễn tư duy logic cao (Luật mẫu tầng 1)",
      "matched_conditions": [
        { "fact": "math", "op": ">=", "value": 8.0, "actual": 8.5 },
        { "fact": "informatics", "op": ">=", "value": 8.0, "actual": 9.0 }
      ],
      "conclusion": { "fact": "logical_thinking", "value": "high" },
      "priority": 10,
      "confidence": 0.85,
      "message": "Bước 1 [R001 - Suy diễn tư duy logic cao (Luật mẫu tầng 1)]: Thỏa (math >= 8.0 (thực tế: 8.5) VÀ informatics >= 8.0 (thực tế: 9.0)) => Suy ra logical_thinking = high (priority=10, confidence=0.85)."
    },
    {
      "step": 2,
      "rule_id": "R002",
      "rule_name": "Đề xuất nhóm ngành Công nghệ thông tin (Luật mẫu tầng 2)",
      "matched_conditions": [
        { "fact": "logical_thinking", "op": "==", "value": "high", "actual": "high" },
        { "fact": "interests", "op": "in", "value": ["technology", "programming"], "actual": ["technology", "programming"] }
      ],
      "conclusion": { "fact": "career_group", "value": "IT" },
      "priority": 20,
      "confidence": 0.9,
      "message": "Bước 2 [R002 - Đề xuất nhóm ngành Công nghệ thông tin (Luật mẫu tầng 2)]: Thỏa (logical_thinking == high (thực tế: high) VÀ interests in [technology, programming] (thực tế: [technology, programming])) => Suy ra career_group = IT (priority=20, confidence=0.9)."
    }
  ],
  "note": "Kết quả được suy diễn từ bộ luật mẫu v1.0 (3 luật minh họa kỹ thuật) trong data/processed/rules.json, chưa phải bộ tri thức hướng nghiệp khoa học đã kiểm chứng."
}
```

### Error Responses

#### `400 Bad Request` — Dữ liệu đầu vào không hợp lệ (`VALIDATION_ERROR`)
```json
{
  "status": "error",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Dữ liệu đầu vào không hợp lệ.",
    "details": [
      "Điểm môn 'math' phải là số hợp lệ trong khoảng từ 0 đến 10."
    ]
  }
}
```

#### `500 Internal Server Error` — Lỗi đọc / phân tích `rules.json` (`RULE_LOAD_ERROR`)
```json
{
  "status": "error",
  "error": {
    "code": "RULE_LOAD_ERROR",
    "message": "Không thể đọc hoặc phân tích bộ luật tri thức.",
    "details": [
      "Không tìm thấy tệp luật tại: ..."
    ]
  }
}
```

#### `500 Internal Server Error` — Lỗi trong quá trình suy diễn (`INFERENCE_ERROR`)
```json
{
  "status": "error",
  "error": {
    "code": "INFERENCE_ERROR",
    "message": "Đã xảy ra lỗi trong quá trình suy diễn.",
    "details": [
      "..."
    ]
  }
}
```
