"""Tìm khung giờ cao điểm đặt hàng của gian hàng trên Shopee."""


def parse_hour(text):
    """Trả về giờ (số nguyên 0..23) của chuỗi thời điểm dạng "HH:MM", hoặc None nếu chuỗi không hợp lệ (xem đề, mục 2.1)."""
    text = text.strip()

    # Kiểm tra độ dài và vị trí dấu ":" trước, để tránh gọi int() trên
    # chuỗi có hình dạng sai (ví dụ "ab:cd", "9:05", "123:4") gây lỗi
    # hoặc tốn công xử lý không cần thiết.
    if len(text) != 5 or text[2] != ":":
        return None

    hour_text, minute_text = text[:2], text[3:]
    if not (hour_text.isdigit() and minute_text.isdigit()):
        return None

    hour, minute = int(hour_text), int(minute_text)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None

    return hour


def count_by_hour(times):
    """Trả về (list 24 số đếm đơn theo giờ, số dòng không hợp lệ) (xem đề, mục 2.2)."""
    # Bộ nhớ phụ cố định: đúng 24 ô, không phụ thuộc số dòng n -> O(1).
    counts = [0] * 24
    invalid = 0

    # Duyệt danh sách đúng một lần -> O(n) thời gian.
    for text in times:
        hour = parse_hour(text)
        if hour is None:
            invalid += 1
        else:
            counts[hour] += 1

    return counts, invalid


def peak_hour_message(times):
    """Trả về thông báo khung giờ cao điểm (xem đề, mục 2.3)."""
    counts, invalid = count_by_hour(times)

    peak_hour = None
    peak_count = 0
    for hour in range(24):
        # Chỉ cập nhật khi số đơn LỚN HƠN (không phải >=) số đơn hiện tại
        # của giờ đang giữ -> khi bằng nhau, giờ nhỏ hơn (duyệt trước) được giữ lại.
        if counts[hour] > peak_count:
            peak_count = counts[hour]
            peak_hour = hour

    if peak_hour is None:
        return f"Chưa có đơn hàng hợp lệ. Bỏ qua {invalid} dòng lỗi."

    return (
        f"Giờ cao điểm: {peak_hour:02d}:00 - {peak_hour:02d}:59 "
        f"({peak_count} đơn). Bỏ qua {invalid} dòng lỗi."
    )


if __name__ == "__main__":
    times = ["20:15", " 09:05 ", "20:47", "13:30", "24:10", "21:02", "07:60", "20:59", "9:05", "13:01", "21:40"]
    print("parse_hour(\" 09:05 \"):", parse_hour(" 09:05 "), "| parse_hour(\"24:10\"):", parse_hour("24:10"))
    counts, invalid = count_by_hour(times)
    print("Số đơn lúc 20 giờ:", counts[20], "| số dòng lỗi:", invalid)
    print(peak_hour_message(times))
    print(peak_hour_message(["13:10", "08:00", "13:55", "08:30"]))
    print(peak_hour_message(["00:05", "23:59", "00:40"]))
    print(peak_hour_message(["25:00", "ab:cd"]))
    print(peak_hour_message([]))
