# Phân tích và thiết kế: hàng đợi thanh toán MoMo

## 1. Input / Output

Quy ước chung: mọi dữ liệu nhập vào hàm nghiệp vụ là chuỗi (đã `strip()`), hàm nghiệp vụ không gọi `input()`/`print()`, chỉ trả kết quả hoặc báo `ValueError`; `main.py` bắt `ValueError` và in `Lỗi: <thông báo>` rồi quay lại menu, nên chương trình không dừng vì lỗi.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng đợi | Không nhập | Mỗi yêu cầu một dòng `YC00001 \| 0901112223 \| 150.000đ` theo thứ tự gửi, cuối cùng `Đang chờ: N yêu cầu` | Hàng trống: không có dòng yêu cầu, in `Đang chờ: 0 yêu cầu` |
| 2. Gửi yêu cầu | Số điện thoại (chuỗi), số tiền (chuỗi) | `Đã nhận YC00005: 300.000đ.`; yêu cầu thêm vào cuối hàng, mã tăng dần, không dùng lại | Số điện thoại không đủ 10 chữ số, không bắt đầu bằng 0, có chữ, rỗng: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Số tiền ngoài 1.000 đến 50.000.000, là số thập phân, số âm, có chữ, rỗng: `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 50.000.000`. Dữ liệu sai thì không thêm vào hàng và không tốn mã |
| 3. Xử lý yêu cầu | k (chuỗi) | Mỗi yêu cầu lấy ra một dòng `Đã xử lý YC00001: 150.000đ`, theo thứ tự gửi (lấy bằng `popleft`) | k lớn hơn số yêu cầu đang chờ: xử lý hết, không báo lỗi. k không phải số nguyên dương (0, âm, chữ, rỗng): `Lỗi: Số yêu cầu phải là số nguyên dương`. Hàng trống: `Lỗi: Không có yêu cầu đang chờ` |
| 4. Đo ba cách | Không nhập | Bảng `n \| list.pop(0) (ms) \| LinkedQueue (ms) \| deque (ms)` cho n = 20000, 40000, 80000, rồi `80000 phần tử: list ... byte, deque ... byte` | Ba hàng đợi dựng ngoài phần tính giờ; số đo lấy trên chính máy chạy |
| 5. Thoát | Không nhập | `MoMo cảm ơn bạn!` | Không có |
| Menu | Lựa chọn (chuỗi) | Chạy chức năng tương ứng | Khác 1 đến 5 (chữ, rỗng, số khác): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```
main():
    queue = make_queue()                 # 4 yêu cầu mẫu
    lặp mãi:
        in menu; đọc lựa chọn (strip)
        "1": với mỗi (mã, sđt, tiền) trong queue.requests: in; in "Đang chờ: N yêu cầu"
        "2": đọc sđt, đọc tiền
             thử submit(queue, sđt, tiền) -> in "Đã nhận <mã>: <tiền>."
             bắt ValueError -> in "Lỗi: <thông báo>"
        "3": đọc k
             thử process(queue, k) -> in "Đã xử lý <mã>: <tiền>" cho từng yêu cầu
             bắt ValueError -> in "Lỗi: <thông báo>"
        "4": in bảng bench_drain((20000, 40000, 80000)); in memory_report(80000)
        "5": in lời cảm ơn; dừng
        khác: in thông báo lựa chọn không hợp lệ

submit(queue, phone, amount):
    strip hai chuỗi
    sđt phải gồm đúng 10 chữ số ASCII và bắt đầu bằng "0", nếu không: ValueError
    tiền phải toàn chữ số ASCII và 1000 <= tiền <= 50000000, nếu không: ValueError
    queue.issued += 1; mã = "YC" + issued (5 chữ số); append (mã, sđt, tiền) vào cuối; trả về

process(queue, k_text):
    k phải toàn chữ số ASCII và >= 1, nếu không: ValueError
    hàng rỗng: ValueError
    đếm = min(k, len(queue.requests)); popleft đếm lần; trả về list theo thứ tự

bench_drain(sizes):
    với mỗi n: dựng list, LinkedQueue, deque đủ n phần tử (không tính giờ)
               đo riêng từng cách: lấy hết n lần từ đầu (pop(0) / dequeue / popleft)
memory_report(n): (getsizeof(list(range(n))), getsizeof(deque(range(n))))
```

Các điểm chặn bẫy: kiểm tra bằng `isascii()` và `isdigit()` nên loại được `1.5`, `-1000`, `+1000`, `1_000` và chữ số không phải ASCII (mà `int()` có thể chấp nhận); `issued` chỉ tăng khi dữ liệu hợp lệ, nên mã không bị nhảy hay dùng lại dù đã xử lý hết hàng.

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết n phần tử (Big-O) |
|---|---|---|
| list.pop(0) | O(n): mọi phần tử còn lại phải dịch sang trái một ô | O(n²): tổng (n-1) + (n-2) + ... + 1 = n(n-1)/2 lần dịch |
| LinkedQueue (dequeue) | O(1): đổi `head`, giảm `_size` | O(n) |
| deque.popleft | O(1): bỏ phần tử ở khối đầu của danh sách liên kết các khối | O(n) |

Phiên bản Python, máy đo: Python 3.13, Linux x86_64 (máy ảo 2 nhân CPU, môi trường cloud), đo bằng `timeit.default_timer` trong `bench_drain`. Một lần chạy đại diện (ba lần chạy cho kết quả cùng cỡ, dao động vài chục phần trăm ở cột nhỏ):

| n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms) |
|---|---|---|---|
| 20.000 | 419.3 | 1.8 | 0.5 |
| 40.000 | 1798.1 | 4.3 | 0.9 |
| 80.000 | 6894.5 | 7.2 | 1.9 |

Khi n gấp đôi thì mỗi cột tăng bao nhiêu lần (20.000 sang 40.000, rồi 40.000 sang 80.000):

| Cột | 20.000 → 40.000 | 40.000 → 80.000 | Nhận xét |
|---|---|---|---|
| list.pop(0) | khoảng 4,3 lần | khoảng 3,8 lần | Xấp xỉ 4 lần, đúng O(n²) |
| LinkedQueue | khoảng 2,4 lần | khoảng 1,7 lần | Gần 2 lần, đúng O(n) |
| deque | khoảng 1,8 lần | khoảng 2,1 lần | Gần 2 lần, đúng O(n) |

Số tuyệt đối của list.pop(0) trên máy này lớn hơn nhiều so với bảng mẫu của đề (517,9 ms ở n = 80.000), nhưng quy luật tăng giống nhau. Cách `memmove` dịch mảng phụ thuộc mạnh vào máy, nên chỉ so tỉ lệ tăng và thứ tự các cột, không so số ms tuyệt đối. Ở n = 80.000, deque nhanh hơn list.pop(0) khoảng 3.600 lần và nhanh hơn LinkedQueue khoảng 3,8 lần.

## 4. Bộ nhớ

Đo bằng `sys.getsizeof` trên chính máy này, chỉ tính cấu trúc, không tính các số nguyên bên trong:

| Cấu trúc (80.000 phần tử) | Byte |
|---|---|
| list | 640.056 (56 byte đầu đối tượng + 8 byte mỗi con trỏ x 80.000) |
| deque | 660.760 |

deque tốn hơn list khoảng 3%. deque lưu các khối 64 con trỏ nối nhau, nên ngoài con trỏ tới phần tử còn có phần đầu khối và hai con trỏ nối. Con số của deque phụ thuộc phiên bản Python (bảng mẫu của đề ghi 660.624 byte trên Python 3.10, máy này ra 660.760 trên Python 3.13), còn con số của list thì trùng nhau. LinkedQueue không đo bằng `getsizeof` một lần được, vì mỗi `Node` là một đối tượng Python riêng (có thuộc tính `value` và `next`), nên về lý thuyết mỗi phần tử tốn thêm một đối tượng Node, lớn hơn nhiều so với 8 byte con trỏ của list hay khoảng 8,3 byte của deque.

## 5. Kết luận

So sánh LinkedQueue tự cài với `collections.deque`:

| Tiêu chí | LinkedQueue tự cài | collections.deque |
|---|---|---|
| Tốc độ | O(1) mỗi thao tác, nhưng chậm hơn deque khoảng 3 đến 4 lần trên máy này (mỗi thao tác chạy mã Python thuần, tạo và giải phóng đối tượng Node) | O(1) mỗi thao tác, cài bằng C nên nhanh nhất |
| Bộ nhớ | Tốn nhất: mỗi phần tử một Node riêng, rải rác trong bộ nhớ | Gần bằng list (hơn khoảng 3%), liên tục theo khối |
| Công sức bảo trì | Phải tự viết, tự kiểm thử và tự sửa lỗi biên (hàng rỗng, `tail` khi lấy hết phần tử cuối); thiếu `len`, `iter`, `clear`, an toàn luồng... | Có sẵn trong thư viện chuẩn, đã được kiểm thử kỹ, API đầy đủ |
| Ưu điểm riêng | Giúp hiểu cấu trúc dữ liệu, tùy biến được | Không có điểm nào cần tự cài thêm |

Kết luận cho MoMo: dùng `collections.deque` làm hàng đợi yêu cầu thanh toán (đúng yêu cầu của trưởng nhóm). Đây là cách duy nhất vừa giữ lấy phần tử đầu hàng ở O(1), vừa nhanh nhất, vừa tốn bộ nhớ ngang list, và không phải bảo trì mã cấu trúc dữ liệu riêng. Tuyệt đối không dùng `list.pop(0)`: lấy hết hàng chục nghìn yêu cầu mất cỡ giây trong giờ cao điểm (80.000 yêu cầu mất khoảng 6,9 giây trên máy đo, trong khi deque chỉ khoảng 1,9 ms) và còn tăng theo bình phương khi hàng dài thêm. LinkedQueue chỉ phù hợp để học hoặc khi cần tự quản lý nút; trong sản phẩm thì deque thay thế được nó hoàn toàn.
