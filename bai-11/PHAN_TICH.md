# Phân tích và thiết kế: thiết bị dùng chung

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `shared_devices` | `logins: list[tuple[str, str]]`, `limit: int` | `dict[str, list[str]]` ánh xạ thiết bị -> list tài khoản khác nhau (có `>= limit` tài khoản) | `limit < 2` (Bẫy 4): `ValueError("Ngưỡng phải từ 2 trở lên")`; nhật ký rỗng: `{}`; đăng nhập lại/viết khác kiểu (Bẫy 1, 2): tính 1 lần |
| `suspicious_accounts` | `logins: list[tuple[str, str]]`, `limit: int` | `list[str]` tài khoản không trùng theo thứ tự xuất hiện trong `shared_devices` | `limit < 2`: `ValueError("Ngưỡng phải từ 2 trở lên")`; nhật ký rỗng: `[]`; tài khoản ở nhiều thiết bị (Bẫy 3): chỉ xuất hiện 1 lần |
| `alert_lines` | `logins: list[tuple[str, str]]`, `limit: int` | `list[str]` dạng `Thiết bị <DEV>: <k> tài khoản (<KH...>)` | `limit < 2`: `ValueError("Ngưỡng phải từ 2 trở lên")`; không có thiết bị đạt ngưỡng hoặc nhật ký rỗng (Bẫy 4): `["Không có thiết bị đáng ngờ"]` |

## 2. Chạy tay shared_devices(logins, 3)

| Lượt | Cặp đã gặp | Tài khoản theo thiết bị |
|---|---|---|
| 1. `("KH001", "dev-a1")` | `{('KH001', 'DEV-A1')}` | `{'DEV-A1': ['KH001']}` |
| 2. `("KH002", "DEV-B7")` | `..., ('KH002', 'DEV-B7')` | `{'DEV-A1': ['KH001'], 'DEV-B7': ['KH002']}` |
| 3. `("KH003", "DEV-A1")` | `..., ('KH003', 'DEV-A1')` | `{'DEV-A1': ['KH001', 'KH003'], 'DEV-B7': ['KH002']}` |
| 4. `("KH001", "DEV-A1")` | Không đổi (đã có) | Không đổi |
| 5. `("KH004", "DEV-A1 ")` | `..., ('KH004', 'DEV-A1')` | `{'DEV-A1': ['KH001', 'KH003', 'KH004'], 'DEV-B7': ['KH002']}` |
| 6. `("KH005", "DEV-C3")` | `..., ('KH005', 'DEV-C3')` | `..., 'DEV-C3': ['KH005']` |
| 7. `("KH002", "DEV-C3")` | `..., ('KH002', 'DEV-C3')` | `..., 'DEV-C3': ['KH005', 'KH002']` |
| 8. `("kh006", "DEV-B7")` | `..., ('KH006', 'DEV-B7')` | `..., 'DEV-B7': ['KH002', 'KH006']` |
| 9. `("KH005", "DEV-B7")` | `..., ('KH005', 'DEV-B7')` | `..., 'DEV-B7': ['KH002', 'KH006', 'KH005']` |

Lọc `len(accounts) >= 3` trả về `{'DEV-A1': ['KH001', 'KH003', 'KH004'], 'DEV-B7': ['KH002', 'KH006', 'KH005']}`.

## 3. Khóa tuple và kiểm tra đăng nhập lại

Dùng `set` lưu các cặp `(account, device)` đã chuẩn hóa (`.strip().upper()`) để kiểm tra đăng nhập lại trong `O(1)` trung bình. Khóa phải là `tuple` (không thể dùng `list`) vì `set` và `dict` trong Python yêu cầu phần tử/khóa **hashable** (bất biến); `list` không hashable nên sẽ gây `TypeError: unhashable type: 'list'`.

## 4. So sánh list và set các cặp

Với một thiết bị có `m` tài khoản:
- Kiểm tra `account in accounts_of[device]` trên `list`: tốn `O(m)` mỗi lần kiểm tra (tổng `O(m^2)` nếu nhiều lượt lặp trên cùng thiết bị).
- Tra trên `set` các cặp `(account, device)`: tốn `O(1)` trung bình mỗi lần kiểm tra, không phụ thuộc vào `m`.

## 5. Vị trí kiểm tra limit

Kiểm tra `if limit < 2: raise ValueError("Ngưỡng phải từ 2 trở lên")` ngay đầu `shared_devices` giúp báo lỗi sớm, tránh lãng phí thời gian và bộ nhớ dựng `seen_pairs` / `device_accounts` khi đầu vào đã sai, đồng thời đảm bảo `suspicious_accounts` và `alert_lines` cũng báo lỗi nhất quán.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `LOGINS, limit=3` (Bẫy 1, 2) | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}` |
| `[("KH1", "D"), ("KH1", "D"), ("KH1", "d "), ("KH2", "D")], limit=3` (Bẫy 1, 2) | `{}` | `{}` |
| `suspicious_accounts(LOGINS, 2)` (Bẫy 3) | `["KH001", "KH003", "KH004", "KH002", "KH006", "KH005"]` | `["KH001", "KH003", "KH004", "KH002", "KH006", "KH005"]` |
| `suspicious_accounts([], 2)` / `alert_lines([], 2)` (Bẫy 4) | `[]` / `["Không có thiết bị đáng ngờ"]` | `[]` / `["Không có thiết bị đáng ngờ"]` |
| `shared_devices(LOGINS, 1)` (Bẫy 4) | `ValueError: Ngưỡng phải từ 2 trở lên` | `ValueError: Ngưỡng phải từ 2 trở lên` |
| 400.000 lượt đăng nhập trên 50.000 thiết bị, `limit=4` (Bẫy 5) | `len == 50000`, xong < 3s | `len == 50000`, xong ~0.97s |

## 7. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `shared_devices` | `O(n)` trung bình (`n` là số lượt đăng nhập; mỗi lượt chuẩn hóa, tra/thêm `set` và `dict` mất `O(1)` trung bình) | `O(u)` (`u` là số cặp `(account, device)` phân biệt trong `seen_pairs` và `device_accounts`) |
| `suspicious_accounts` | `O(n + u)` trung bình (gọi `shared_devices` + duyệt tài khoản khử trùng bằng `seen_accounts`) | `O(u + k)` (`k` là số tài khoản đáng ngờ lưu trong `seen_accounts` và kết quả) |
| `alert_lines` | `O(n + u)` trung bình (gọi `shared_devices` + ghép chuỗi từng thiết bị đạt ngưỡng) | `O(u)` (lưu danh sách dòng thông báo) |