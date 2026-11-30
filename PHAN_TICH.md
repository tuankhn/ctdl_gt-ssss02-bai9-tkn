# Phân tích & thiết kế: Khung giờ cao điểm đặt hàng

## 1. Phân tích Input/Output

### 1.1. `parse_hour(text)`

- **Input**: `text` là một chuỗi (`str`), ví dụ `"20:15"`, có thể có khoảng trắng thừa hai đầu.
- **Output**: số nguyên (giờ, 0..23) nếu hợp lệ, hoặc `None` nếu không hợp lệ.

| Trường hợp | Input | Output |
|---|---|---|
| Thường | `"20:15"` | `20` |
| Bẫy 1 (thừa khoảng trắng) | `" 09:05 "` | `9` |
| Bẫy 2 (giờ ngoài khoảng) | `"24:10"` | `None` |
| Bẫy 2 (phút ngoài khoảng) | `"07:60"` | `None` |
| Bẫy 2 (thiếu số 0, sai độ dài) | `"9:05"` | `None` |
| Bẫy 2 (không phải số) | `"ab:cd"` | `None` |
| Bẫy 2 (chuỗi rỗng) | `""` | `None` |
| Bẫy 2 (sai ký tự phân cách) | `"12-30"` | `None` |
| Bẫy 2 (quá dài) | `"123:4"` | `None` |

### 1.2. `count_by_hour(times)`

- **Input**: `times` là một `list` các chuỗi `"HH:MM"` (có thể lẫn dòng lỗi, khoảng trắng thừa).
- **Output**: tuple `(counts, invalid)` trong đó `counts` là `list` đúng 24 số nguyên (ô thứ `h` là số đơn giờ `h`), `invalid` là số dòng không hợp lệ (số nguyên).

| Trường hợp | Input | Output |
|---|---|---|
| Thường | danh sách hỗn hợp | `counts` có các ô > 0 tương ứng, `invalid` đếm đúng số dòng lỗi |
| Bẫy 5 (rỗng) | `[]` | `([0]*24, 0)` |
| Bẫy 5 (toàn lỗi) | `["25:00", "ab:cd"]` | `([0]*24, 2)` |

### 1.3. `peak_hour_message(times)`

- **Input**: `times` là `list` các chuỗi `"HH:MM"`.
- **Output**: chuỗi thông báo (`str`).

| Trường hợp | Input | Output |
|---|---|---|
| Thường | có 1 giờ nổi bật | `"Giờ cao điểm: HH:00 - HH:59 (n đơn). Bỏ qua k dòng lỗi."` |
| Bẫy 3 (hòa nhau) | `["13:10","08:00","13:55","08:30"]` | chọn giờ **08** (sớm hơn 13) |
| Bẫy 4 (giờ 0) | có đơn giờ 0 là đỉnh | `"Giờ cao điểm: 00:00 - 00:59 (...)"` (đệm số 0) |
| Bẫy 5 (không có đơn hợp lệ) | `[]` hoặc toàn lỗi | `"Chưa có đơn hàng hợp lệ. Bỏ qua k dòng lỗi."` |

## 2. Thiết kế giải pháp

### 2.1. Vì sao 24 ô đếm là đủ?

Yêu cầu nghiệp vụ chỉ cần biết **giờ nào có nhiều đơn nhất** (và số đơn của giờ đó), không cần biết chi tiết từng đơn thuộc đơn hàng nào hay đặt vào phút nào. Vì giờ chỉ nhận một trong 24 giá trị cố định (0..23), nên ta chỉ cần một mảng 24 phần tử để tích lũy số đơn theo từng giá trị giờ đó — đây chính là kỹ thuật **đếm theo nhóm (bucket/counting)**. Kích thước mảng này **không phụ thuộc vào số đơn n**, nên bộ nhớ phụ là O(1) dù có 10 hay 10 triệu đơn.

### 2.2. 24 ô đếm sau khi xử lý kịch bản chạy thử

Với `times = ["20:15", " 09:05 ", "20:47", "13:30", "24:10", "21:02", "07:60", "20:59", "9:05", "13:01", "21:40"]`:

```
Giờ  9: 1   (" 09:05 ")
Giờ 13: 2   ("13:30", "13:01")
Giờ 20: 3   ("20:15", "20:47", "20:59")
Giờ 21: 2   ("21:02", "21:40")
(các giờ còn lại: 0)
Số dòng lỗi: 3  ("24:10", "07:60", "9:05")
```

### 2.3. Các bước kiểm tra chuỗi trong `parse_hour` (theo thứ tự)

1. Cắt khoảng trắng hai đầu (`strip()`).
2. Kiểm tra độ dài chuỗi đúng bằng 5.
3. Kiểm tra ký tự ở vị trí số 2 (index 2) là dấu `:`.
4. Kiểm tra 2 ký tự đầu và 2 ký tự cuối đều là chữ số (`isdigit()`).
5. Chuyển 2 phần thành số nguyên giờ và phút (`int()`).
6. Kiểm tra giờ trong khoảng [0, 23] và phút trong khoảng [0, 59].

**Vì sao phải kiểm tra độ dài và dấu `:` trước khi gọi `int()`?**
Vì `int()` chỉ nhận chuỗi số hợp lệ — nếu gọi `int()` ngay trên một chuỗi không đúng hình dạng (như `"ab:cd"`, `""`, `"123:4"`), chương trình sẽ ném ra `ValueError` và dừng chạy giữa chừng (vi phạm yêu cầu "không được làm chương trình dừng"). Kiểm tra độ dài và vị trí dấu `:` trước giúp loại bỏ sớm các chuỗi sai hình dạng bằng so sánh chuỗi đơn giản (rẻ, không ném lỗi), chỉ khi hình dạng đã đúng mới thử chuyển sang số.

### 2.4. Mã giả cho `peak_hour_message`

```
hàm peak_hour_message(times):
    (counts, invalid) = count_by_hour(times)

    peak_hour = None
    peak_count = 0
    với hour chạy từ 0 đến 23:
        # Dùng so sánh "lớn hơn tuyệt đối" (>), KHÔNG dùng ">=".
        # Vì duyệt hour từ nhỏ đến lớn, nếu dùng ">=" thì giờ xuất hiện
        # SAU sẽ ghi đè giờ xuất hiện TRƯỚC khi bằng điểm, làm sai yêu cầu
        # "hòa nhau thì chọn giờ sớm hơn". Dùng ">" đảm bảo chỉ giờ có
        # số đơn nhiều hơn thực sự mới thay thế giờ đang giữ.
        nếu counts[hour] > peak_count:
            peak_count = counts[hour]
            peak_hour = hour

    nếu peak_hour là None:
        trả về "Chưa có đơn hàng hợp lệ. Bỏ qua {invalid} dòng lỗi."

    trả về "Giờ cao điểm: {peak_hour:02d}:00 - {peak_hour:02d}:59 ({peak_count} đơn). Bỏ qua {invalid} dòng lỗi."
```

### 2.5. Thêm "khung giờ vắng nhất" trong các giờ có ít nhất 1 đơn

Cần thêm một vòng lặp (hoặc gộp vào vòng lặp đang có) để tìm giờ có `counts[hour] > 0` nhỏ nhất, tương tự cách tìm đỉnh nhưng theo chiều ngược lại và phải loại các giờ có `counts[hour] == 0` (vì đó là giờ không có đơn, không phải "giờ vắng nhất có đơn"). Mã giả:

```
min_hour = None
min_count = +vô cực
với hour chạy từ 0 đến 23:
    nếu counts[hour] > 0 và counts[hour] < min_count:
        min_count = counts[hour]
        min_hour = hour
```

Việc này vẫn chỉ cần duyệt 24 ô đếm (có thể gộp chung với vòng lặp tìm đỉnh thành một lần duyệt). **Độ phức tạp không đổi**: vẫn là O(n) thời gian (duyệt n dòng để đếm) + O(24) = O(1) thời gian duyệt mảng đếm, và vẫn O(1) bộ nhớ phụ (chỉ thêm vài biến số, không thêm cấu trúc dữ liệu tăng theo n).

## 3. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `parse_hour` | O(1) (chuỗi độ dài cố định ≤ 5) | O(1) |
| `count_by_hour` | O(n) — duyệt n dòng một lần, mỗi dòng xử lý O(1) | O(1) — chỉ 24 ô đếm cố định |
| `peak_hour_message` | O(n) — gọi `count_by_hour` (O(n)) rồi duyệt 24 ô (O(1)) | O(1) |

**So với cách lưu tất cả giờ vào một list rồi sắp xếp:**

- Cách lưu danh sách rồi sắp xếp: cần O(n) bộ nhớ phụ để lưu toàn bộ các giờ hợp lệ, và thời gian sắp xếp là O(n log n) (hoặc O(n) nếu tự đếm tần suất sau đó, nhưng vẫn phải giữ list n phần tử trước đó). Với hàng trăm nghìn đơn mỗi gian hàng, chạy đồng thời cho nhiều gian hàng, tổng bộ nhớ phụ sẽ tăng tuyến tính theo tổng số đơn của tất cả gian hàng — rủi ro cao về bộ nhớ (OOM) khi hệ thống chạy báo cáo đồng loạt.
- Cách 24 ô đếm: thời gian O(n) (chỉ một lượt duyệt, không sắp xếp), bộ nhớ phụ O(1) tuyệt đối (luôn đúng 24 số nguyên dù n là bao nhiêu). Đây là lựa chọn phù hợp hơn hẳn cho bài toán có n lớn và chạy song song cho nhiều gian hàng.
