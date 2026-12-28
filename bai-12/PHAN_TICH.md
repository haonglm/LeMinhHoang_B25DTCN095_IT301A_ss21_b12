# Phân tích và thiết kế: hàng chờ giao theo giờ hẹn

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `queue`: `list[tuple[str, str]]` (hàng chờ luôn xếp tăng dần)<br>`time`: `str` (dạng `"HH:MM"`)<br>`code`: `str` (mã đơn) | `int` (vị trí `pos` đã chèn cặp `(time, code)` vào `queue`). | - **Bẫy 1 (cùng giờ hẹn):** xếp tăng dần theo `code`, trả đúng vị trí đã chèn.<br>- **Bẫy 2 (thêm trùng `(time, code)`):** không chèn, hàng chờ giữ nguyên, trả `"Đơn đã có trong hàng chờ: <code>"`. |
| `cancel` | `queue`: `list[tuple[str, str]]`<br>`time`: `str`<br>`code`: `str` | `bool` (`True` nếu đã tìm thấy đúng cặp `(time, code)` và xóa khỏi `queue`). | - **Bẫy 3 (hủy đơn không có / hủy 2 lần / sai giờ hẹn / hàng chờ rỗng):** trả `False`, không xóa nhầm đơn khác. |
| `pop_due` | `queue`: `list[tuple[str, str]]`<br>`now`: `str` (dạng `"HH:MM"`) | `list[str]` chứa các mã đơn có giờ hẹn **trước** `now`, theo đúng thứ tự trong hàng chờ (đã bị lấy ra khỏi `queue`). | - **Bẫy 4 (biên của `pop_due`):**<br>  - `now` sớm hơn mọi đơn: trả `[]`, hàng chờ giữ nguyên.<br>  - `now` muộn hơn mọi đơn: lấy hết, `queue` thành `[]`.<br>  - Đơn có giờ hẹn đúng bằng `now`: ở lại trong `queue`. |

## 2. Vị trí chèn và vị trí tìm thấy trong cancel

**Vì sao `cancel` phải kiểm tra `pos < len(queue) and queue[pos] == (time, code)` sau khi gọi `bisect_left`?**
Hàm `bisect_left(queue, item)` **không** trả về `-1` khi không tìm thấy phần tử. Nó luôn trả về **vị trí chèn** (`pos`) để giữ `queue` đúng thứ tự tăng dần:
- Nếu `item` lớn hơn mọi phần tử trong `queue`, `pos == len(queue)` (truy cập `queue[pos]` sẽ gây lỗi `IndexError` nếu không kiểm tra `pos < len(queue)`).
- Nếu `item` không có trong `queue` nhưng nằm giữa hai phần tử, `pos` là vị trí của phần tử lớn hơn gần nhất — nếu xóa thẳng `del queue[pos]` thì sẽ **xóa nhầm** đơn hàng khác (lỗi *"coi vị trí chèn là vị trí tìm thấy"*).

**Chạy tay `cancel(queue, "10:00", "GH209")` trên hàng chờ của kịch bản:**
Giả sử hàng chờ hiện tại là:
`queue = [('08:30', 'GH201'), ('09:00', 'GH203'), ('09:00', 'GH205'), ('10:15', 'GH209')]`
1. Tạo `item = ('10:00', 'GH209')`.
2. Gọi `pos = bisect_left(queue, ('10:00', 'GH209'))`:
   - So sánh với `'08:30'`, `'09:00'`, `'09:00'` → đều nhỏ hơn `'10:00'`.
   - So sánh với `('10:15', 'GH209')` → `'10:00' < '10:15'` nên vị trí chèn là **`pos = 3`**.
3. Kiểm tra `pos < len(queue) and queue[pos] == item`:
   - `3 < 4` là `True`.
   - `queue[3]` là `('10:15', 'GH209') != ('10:00', 'GH209')` → **`False`**.
4. Hàm không xóa `queue[3]` và trả về **`False`**.

## 3. Mẹo (now,)

Trong Python, khi so sánh hai `tuple` khác độ dài mà phần đầu giống nhau, **tuple ngắn hơn luôn nhỏ hơn**. Vì vậy `("09:00",)` (tuple 1 phần tử) nhỏ hơn mọi tuple `("09:00", code)` (tuple 2 phần tử), bất kể giá trị `code` là gì.

**Tính tay trên hàng chờ của kịch bản:**
`queue = [('08:30', 'GH201'), ('09:00', 'GH203'), ('09:00', 'GH205'), ('10:15', 'GH209')]`
- `bisect_left(queue, ("09:00",))`:
  - `('08:30', 'GH201') < ('09:00',)` → `True` (vì `'08:30' < '09:00'`)
  - `('09:00', 'GH203') < ('09:00',)` → `False` (bằng giờ nhưng tuple 2 phần tử lớn hơn tuple 1 phần tử)
  - Kết quả: **`pos = 1`**. Số đơn có giờ hẹn trước `"09:00"` đúng bằng `1` (`'GH201'`).
- So với `bisect_left(queue, ("09:00", ""))`:
  - Với mọi mã đơn không rỗng (như `'GH203'`), chuỗi rỗng `""` cũng nhỏ hơn nên kết quả thường cũng là **`pos = 1`**.
  - Tuy nhiên, nếu chẳng may có bản ghi mã đơn rỗng `("09:00", "")`, `("09:00", "")` sẽ **bằng** khóa tìm kiếm và bị coi là "trước giờ hẹn" hoặc làm lệch ranh giới nếu dùng `bisect_right`. Dùng `("09:00",)` đảm bảo chặt chẽ tuyệt đối: luôn nhỏ hơn **mọi** tuple có giờ `"09:00"`, kể cả chuỗi rỗng.

## 4. Thiết kế từng hàm và lưu đồ add

**Hàm `add(queue, time, code)`:**
- **B1:** Tạo `item = (time, code)`.
- **B2:** Tìm vị trí chèn `pos = bisect_left(queue, item)`.
- **B3:** Kiểm tra `pos < len(queue) and queue[pos] == item`. Nếu đúng (đã tồn tại) → trả về `f"Đơn đã có trong hàng chờ: {code}"`.
- **B4:** Chèn `queue.insert(pos, item)` và trả về `pos`.

**Lưu đồ hàm `add`:**
```text
[Bắt đầu add(queue, time, code)]
             │
             ▼
     item = (time, code)
             │
             ▼
  pos = bisect_left(queue, item)
             │
             ▼
  pos < len(queue) và queue[pos] == item?
      │ Có                        │ Không
      ▼                           ▼
  Trả về thông báo          queue.insert(pos, item)
  "Đơn đã có trong                │
   hàng chờ: <code>"              ▼
      │                       Trả về pos
      ▼                           │
  [Kết thúc] ◄────────────────────┘
```

**Hàm `cancel(queue, time, code)`:**
- **B1:** Tạo `item = (time, code)`.
- **B2:** Tìm vị trí chèn `pos = bisect_left(queue, item)`.
- **B3:** Kiểm tra `pos < len(queue) and queue[pos] == item`. Nếu đúng → `del queue[pos]` và trả về `True`.
- **B4:** Nếu không → trả về `False`.

**Hàm `pop_due(queue, now)`:**
- **B1:** Tìm số lượng đơn có giờ hẹn trước `now`: `pos = bisect_left(queue, (now,))`.
- **B2:** Tách danh sách mã đơn đến hạn: `due_codes = [code for _, code in queue[:pos]]`.
- **B3:** Xóa các đơn đã lấy khỏi đầu hàng chờ: `del queue[:pos]`.
- **B4:** Trả về `due_codes`.

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **Bẫy 1 (Cùng giờ hẹn):** Thêm `("09:00", "GH205")`, `("08:30", "GH201")`, `("09:00", "GH203")` | Hàng chờ xếp tăng dần: `[('08:30', 'GH201'), ('09:00', 'GH203'), ('09:00', 'GH205')]` | Đúng như mong đợi |
| **Bẫy 2 (Thêm trùng):** Gọi `add(queue, "09:00", "GH203")` lần thứ 2 | Trả `"Đơn đã có trong hàng chờ: GH203"`, hàng chờ không đổi | Đúng như mong đợi |
| **Bẫy 3a (Hủy 2 lần):** `cancel(queue, "09:00", "GH205")` gọi 2 lần liên tiếp | Lần 1 trả `True`, lần 2 trả `False` | Đúng như mong đợi |
| **Bẫy 3b (Hủy sai giờ / hàng chờ rỗng):** `cancel(queue, "10:00", "GH209")` (trong hàng có `10:15`), `cancel([], "09:00", "GH1")` | Cả hai đều trả `False`, không xóa nhầm đơn `('10:15', 'GH209')` | Đúng như mong đợi |
| **Bẫy 4 (Biên `pop_due`):** `pop_due(queue, "08:00")`, `pop_due(queue, "09:00")`, `pop_due(queue, "23:59")` | Lần 1: `[]`; lần 2: `['GH201']` (giữ `09:00` ở lại); lần 3: lấy hết còn lại, `queue` thành `[]` | Đúng như mong đợi |
| **Bẫy 5 (Dữ liệu lớn):** 50.000 thao tác thêm và hủy ngẫu nhiên | Chạy xong dưới 2 giây, hàng chờ cuối cùng vẫn xếp tăng dần | Đạt |

## 6. Độ phức tạp

Gọi $n$ là số đơn hiện có trong hàng chờ `queue`.

| Thao tác | Tìm vị trí (`bisect_left`) | Chèn / Xóa / Lấy ra | Tổng thời gian | Bộ nhớ phụ |
|---|---|---|---|---|
| `add` | $O(\log n)$ | `queue.insert(pos, item)` dời các phần tử sau: $O(n)$ | **$O(n)$** | $O(1)$ |
| `cancel` | $O(\log n)$ | `del queue[pos]` dời các phần tử sau: $O(n)$ | **$O(n)$** | $O(1)$ |
| `pop_due` | $O(\log n)$ | Cắt list và `del queue[:pos]`: $O(n)$ | **$O(n)$** | $O(k)$ với $k$ là số đơn lấy ra |

**So sánh với cách cũ (`append` rồi `sort()`):**
- Cách cũ gọi `sort()` sau mỗi lần thêm tốn **$O(n \log n)$** (tốt nhất $O(n)$ với Timsort nhưng vẫn chậm hơn vì phải kiểm tra lại toàn bộ mảng), còn hủy đơn phải duyệt tuyến tự và `remove()` cũng tốn $O(n)$.
- Cách mới dùng `bisect_left` chỉ tìm vị trí trong **$O(\log n)$** bước (giảm mạnh số phép so sánh khi tìm kiếm), không bao giờ gọi `sort()`, chỉ dời vùng bộ nhớ bằng C qua `insert`/`del` nên nhanh hơn rõ rệt trong thực tế.