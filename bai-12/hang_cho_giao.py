"""Hàng chờ giao theo giờ hẹn của tài xế GHN: list (giờ, mã đơn) luôn xếp tăng dần, thao tác bằng bisect."""
from bisect import bisect_left, insort


def add(queue, time, code):
    """Thêm (time, code) đúng vị trí; trả vị trí đã chèn, hoặc thông báo nếu đơn đã có cùng giờ hẹn."""
    item = (time, code)
    pos = bisect_left(queue, item)
    # Kiểm tra vị trí chèn có nằm trong phạm vi list và đúng bằng item không (tránh trùng)
    if pos < len(queue) and queue[pos] == item:
        return f"Đơn đã có trong hàng chờ: {code}"
    queue.insert(pos, item)
    return pos


def cancel(queue, time, code):
    """Xóa (time, code) khỏi hàng chờ; trả True nếu đã xóa, False nếu không có."""
    item = (time, code)
    pos = bisect_left(queue, item)
    # Kiểm tra vị trí chèn thực sự chứa đúng cặp (time, code) trước khi xóa
    if pos < len(queue) and queue[pos] == item:
        del queue[pos]
        return True
    return False


def pop_due(queue, now):
    """Lấy ra (khỏi hàng chờ) mọi đơn có giờ hẹn trước now, theo thứ tự; trả list mã đơn."""
    # Tuple (now,) nhỏ hơn mọi tuple (now, code) nên pos là số đơn có giờ hẹn trước now
    pos = bisect_left(queue, (now,))
    due_codes = [code for _, code in queue[:pos]]
    del queue[:pos]
    return due_codes


if __name__ == "__main__":
    queue = []
    for time, code in [("09:00", "GH205"), ("08:30", "GH201"), ("09:00", "GH203"), ("10:15", "GH209"), ("09:00", "GH203")]:
        print("Thêm", code, time, "->", add(queue, time, code))
    print("Hàng chờ:", queue)
    print("Hủy GH205 09:00:", cancel(queue, "09:00", "GH205"))
    print("Hủy GH205 09:00:", cancel(queue, "09:00", "GH205"))
    print("Hủy GH209 10:00:", cancel(queue, "10:00", "GH209"))
    print("Đến 09:00, giao:", pop_due(queue, "09:00"))
    print("Đến 09:01, giao:", pop_due(queue, "09:01"))
    print("Còn lại:", queue)