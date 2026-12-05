Table: Cấu hình môi trường thực nghiệm {#tbl:environment widths=4,10 font=11.5}
| Thành phần | Thiết lập |
|---|---|
| CPU | 11th Gen Intel(R) Core(TM) i7-11700 @ 2.50GHz |
| Số nhân / số luồng | 8 / 16 |
| RAM | 63,8 GB |
| Ổ đĩa (dữ liệu và kết quả) | Samsung SSD 980 1TB (SSD, NVMe) |
| Hệ điều hành | Windows 11 (build 10.0.26200) |
| Python | 3.12.10 |
| pandas / NumPy / SciPy | 3.1.1 / 2.5.4 / 1.18.1 |
| mlxtend (đối chiếu kết quả) | 0.25.0 |
| matplotlib / networkx | 3.11.2 / 3.7 |
| Đo thời gian | time.perf_counter; 1 lượt khởi động + 5 lượt đo ở E1, 3 lượt đo ở E2; báo trung vị và khoảng tứ phân vị |
| Đo bộ nhớ | tracemalloc, đỉnh bộ nhớ do thuật toán cấp phát, đo ở lượt riêng |
| Giới hạn thời gian | 30 phút mỗi lượt khai phá |
| Seed | 42 (lấy mẫu, chia tập); 43 (tách B/H); 7 (Random); 42, 44, 45, 46, 47 (E7); 2026 (giỏ hàng E9) |
