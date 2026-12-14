# Phân tích và thiết kế: màn hình bếp Jollibee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 (Xem màn hình) | Chọn `"1"` từ menu chính | Các dòng `"JBxxx \| <tên_món>"` từ cũ đến mới và `"Đang hiện <k>/6 đơn"` | Ít hơn 6 đơn: in đúng `k` đơn hiện có (`0..5`). |
| 2 (Thêm đơn) | `text: str` (tên món `1..40` ký tự sau khi `strip()`) | `"Đã thêm JBxxx: <món>."`; nếu màn hình đã đủ 6 đơn trước đó thì in thêm `"JBxxx rời màn hình."` | **Bẫy 1 & 2**: chỉ đẩy đơn cũ nhất khi màn hình đủ 6 đơn; sau khi bỏ 1 đơn bằng chức năng 3, thêm đơn mới không đẩy đơn nào ra. **Bẫy 4**: món rỗng, toàn khoảng trắng hoặc `> 40` ký tự: `"Lỗi: Tên món phải có từ 1 đến 40 ký tự"` (không tăng số thứ tự mã). |
| 3 (Bếp làm xong đơn) | `text: str` (mã đơn, gõ thường hoặc thừa khoảng trắng vẫn hợp lệ) | `"Đã xong JBxxx: <món>."`, bỏ đơn đó khỏi màn hình | **Bẫy 4**: mã không có trên màn hình: `"Lỗi: Đơn <MÃ> không có trên màn hình"`. |
| 4 (Đo ba cách giữ N đơn) | Chọn `"4"` từ menu chính | Bảng thời gian (ms) `del items[0]`, `cắt lát`, `deque` khi thêm `20.000` phần tử với `N = 1000, 2000, 4000` | **Bẫy 3**: nếu `m < N` thì cả ba cách đều giữ đủ toàn bộ `m` phần tử đúng thứ tự. |
| 5 & Menu chính | Lựa chọn `str` | Chọn `"5"`: `"Bếp đóng ca. Tạm biệt!"` | Nhập khác `1..5`: `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."` |

## 2. Luồng chương trình

```text
Khởi tạo board = make_board()  # có sẵn 5 đơn JB001..JB005 trong deque(maxlen=6)
Lặp vô hạn:
    In menu chính (1..5), đọc choice
    Nếu choice == "1": duyệt board.orders in từng đơn và dòng "Đang hiện <len>/6 đơn"
    Nếu choice == "2": đọc tên món -> gọi add_order(board, text) trong try/except ValueError:
        - Hợp lệ: in "Đã thêm ...", nếu có đơn bị đẩy ra (dropped != None) in "<mã> rời màn hình."
        - Lỗi: in "Lỗi: Tên món phải có từ 1 đến 40 ký tự"
    Nếu choice == "3": đọc mã đơn -> gọi finish(board, text) trong try/except ValueError -> in "Đã xong ..." hoặc "Lỗi: ..."
    Nếu choice == "4": gọi bench_window((1000, 2000, 4000)) -> in bảng ms của 3 cách
    Nếu choice == "5": in "Bếp đóng ca. Tạm biệt!" -> kết thúc
    Ngược lại: báo "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Ba cách giữ N phần tử gần nhất

| Cách | Mỗi lần thêm (Big-O theo N) | m lần thêm |
|---|---|---|
| `del items[0]` | `O(N)` (khi đầy phải dịch `N - 1` con trỏ còn lại lên đầu list) | `O(m · N)` |
| `cắt lát` (`items[-N:]`) | `O(N)` (mỗi lần phải cấp phát list mới và chép `N` phần tử cuối) | `O(m · N)` (hệ số hằng lớn hơn `del items[0]`) |
| `deque(maxlen)` | **`O(1)`** (hàng đợi hai đầu tự ghi đè/bỏ đầu trong thời gian hằng số) | **`O(m)`** (không phụ thuộc `N`) |

Phiên bản Python, máy đo: Python 3.13, Windows 11 (CPU Intel64), `m = 20.000`:

| N | `del items[0]` (ms) | cắt lát (ms) | `deque` (ms) |
|---|---|---|---|
| 1.000 | `5.68` | `27.85` | `0.57` |
| 2.000 | `9.64` (x1.7) | `61.46` (x2.2) | `0.54` (x0.9) |
| 4.000 | `15.66` (x1.6) | `92.75` (x1.5) | `0.53` (x1.0) |

**Nhận xét khi `N` gấp đôi:**
- Cắt lát list (`items[-N:]`) tăng khoảng **1,5–2,2 lần** mỗi khi `N` gấp đôi (chậm tới `92.75 ms` ở `N = 4.000`).
- `del items[0]` cũng tăng khoảng **1,6–1,7 lần** mỗi lần `N` gấp đôi (`memmove` trên mảng con trỏ C nên hệ số hằng nhỏ hơn cắt lát Python, nhưng vẫn tăng tuyến tính theo `N`).
- `deque(maxlen=N)` giữ nguyên quanh **`0.53–0.57 ms`** (hệ số ~`1.0x`), nhanh hơn cắt lát tới **175 lần** ở `N = 4.000`.

## 4. finish và kết luận

- **Vì sao `finish` dùng `remove` trên `deque` vẫn chấp nhận được với màn hình `6` đơn:** `deque.remove()` tìm và xóa một phần tử ở giữa mất `O(N)`, nhưng ở đây kích thước tối đa cố định là `N = 6` — tức mỗi lần hoàn thành đơn chỉ xét tối đa `6` phần tử (`O(1)` theo nghĩa hằng số nhỏ), hoàn toàn tức thì và giúp code gọn gàng.
- **Nếu `N` là `100.000`:** `remove()` phải duyệt tuyến tính `O(N)` và dịch chuyển hàng chục nghìn phần tử bên trong các khối nhớ của `deque`, gây chậm rõ rệt mỗi lần bấm hoàn thành đơn. Khi đó cần kết hợp bảng băm lưu vị trí/node với danh sách liên kết đôi (hoặc đánh dấu xóa lười) để xóa theo mã trong `O(1)`.
- **Kết luận cho Jollibee:** Với màn hình bếp 6 đơn, `deque(maxlen=6)` kết hợp `finish` dùng `remove` là thiết kế đơn giản, chính xác và không có độ trễ. Còn với hệ thống báo cáo giữ `N` sự kiện gần nhất hàng nghìn phần tử, bắt buộc dùng `deque(maxlen=N)` để mỗi lần thêm đạt `O(1)` ổn định.
