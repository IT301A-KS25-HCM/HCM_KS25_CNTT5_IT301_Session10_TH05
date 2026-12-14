"""Nghiệp vụ hàng đợi yêu cầu thanh toán của ví MoMo, kèm đo ba cách cài hàng đợi.

Yêu cầu là tuple (mã, số điện thoại, số tiền); gửi trước xử lý trước. Hàng đợi của hệ thống là collections.deque
(append ở cuối, popleft ở đầu). LinkedQueue (Session 09) có sẵn để so sánh.
"""
import sys
import timeit
from collections import deque


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedQueue:
    """Có sẵn. Hàng đợi liên kết của Session 09."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def enqueue(self, value):
        """Có sẵn."""
        node = Node(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self._size += 1

    def dequeue(self):
        """Có sẵn. Rỗng báo IndexError("hàng đợi rỗng")."""
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return value


class PaymentQueue:
    """Có sẵn. Hàng đợi yêu cầu (requests là deque) và số yêu cầu đã cấp mã."""

    def __init__(self):
        self.requests = deque()
        self.issued = 0


def money(value):
    """Có sẵn. 150000 -> "150.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(queue, phone_text, amount_text):
    """Gửi yêu cầu: số điện thoại 10 chữ số bắt đầu bằng 0 (sai báo ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")),
    số tiền nguyên 1.000 đến 50.000.000 (sai báo ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")).
    Mã "YC" + 5 chữ số. Thêm vào cuối hàng đợi, trả về yêu cầu."""

    # Làm sạch chuỗi nhập: bỏ khoảng trắng hai đầu
    phone = phone_text.strip()
    amount = amount_text.strip()
    # Số điện thoại: đúng 10 chữ số ASCII, chữ số đầu là 0
    if not (len(phone) == 10 and phone.isascii() and phone.isdigit() and phone[0] == "0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    # Số tiền: chỉ gồm chữ số ASCII (loại "1.5", "-1000", "1_000", "+1000"), rồi kiểm tra khoảng
    if not (amount.isascii() and amount.isdigit()) or not 1000 <= int(amount) <= 50000000:
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")
    # Chỉ khi dữ liệu hợp lệ mới cấp mã mới (mã không bao giờ dùng lại)
    queue.issued += 1
    request = (f"YC{queue.issued:05d}", phone, int(amount))
    queue.requests.append(request)
    return request


def make_queue():
    """Có sẵn. Hàng đợi mẫu 4 yêu cầu."""
    queue = PaymentQueue()
    for phone, amount in [("0901112223", "150000"), ("0934556677", "2500000"), ("0987001122", "45000"), ("0909090909", "800000")]:
        submit(queue, phone, amount)
    return queue


def process(queue, k_text):
    """Xử lý tối đa k yêu cầu đầu hàng (k nguyên dương; sai báo ValueError("Số yêu cầu phải là số nguyên dương");
    hàng trống báo ValueError("Không có yêu cầu đang chờ")). Trả về list yêu cầu đã xử lý theo thứ tự."""

    # Kiểm tra k: số nguyên dương, chỉ gồm chữ số ASCII
    k_clean = k_text.strip()
    if not (k_clean.isascii() and k_clean.isdigit()) or int(k_clean) < 1:
        raise ValueError("Số yêu cầu phải là số nguyên dương")
    if not queue.requests:
        raise ValueError("Không có yêu cầu đang chờ")
    # k lớn hơn số yêu cầu đang chờ thì xử lý hết
    count = min(int(k_clean), len(queue.requests))
    return [queue.requests.popleft() for _ in range(count)]


def bench_drain(sizes):
    """Với từng n: dựng sẵn ba hàng đợi n phần tử (list, LinkedQueue, deque; không tính giờ) rồi đo (ms) lấy hết từ đầu bằng
    pop(0), dequeue, popleft. Trả về list bộ (n, ms list, ms LinkedQueue, ms deque)."""

    rows = []
    for n in sizes:
        # Dựng sẵn ba hàng đợi NGOÀI phần tính giờ
        plain_list = list(range(n))
        linked = LinkedQueue()
        for value in range(n):
            linked.enqueue(value)
        fast = deque(range(n))

        # Chỉ đo việc lấy hết từ đầu hàng
        start = timeit.default_timer()
        for _ in range(n):
            plain_list.pop(0)
        list_ms = (timeit.default_timer() - start) * 1000

        start = timeit.default_timer()
        for _ in range(n):
            linked.dequeue()
        linked_ms = (timeit.default_timer() - start) * 1000

        start = timeit.default_timer()
        for _ in range(n):
            fast.popleft()
        deque_ms = (timeit.default_timer() - start) * 1000

        rows.append((n, list_ms, linked_ms, deque_ms))
    return rows


def memory_report(n):
    """Byte của chính cấu trúc khi chứa n số nguyên (không tính các số): (getsizeof(list n phần tử), getsizeof(deque n phần tử))."""

    # getsizeof chỉ tính cấu trúc, không tính bản thân các số nguyên bên trong
    return sys.getsizeof(list(range(n))), sys.getsizeof(deque(range(n)))
