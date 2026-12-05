Table: Độ trễ và thông lượng của API gợi ý (cấu hình fp_0.0005_0.01, 10 gợi ý mỗi yêu cầu; Locust gọi 127.0.0.1, mỗi người dùng nghỉ 0,5–1,5 s giữa hai yêu cầu, Z̄ = 1,0 s; với Locust, thông lượng là tải do người dùng ảo đặt vào, xấp xỉ N/(W + Z̄)) {#tbl:e9-latency widths=2.3,1.4,1.6,1.5,1.5,1.5,1.5,1.3,1.3,1.6 font=10.5}
| Kịch bản | Số yêu cầu | Thông lượng (yêu cầu/s) | p50 máy khách (ms) | p95 máy khách (ms) | p99 máy khách (ms) | p95 máy chủ (ms) | Tỷ lệ lỗi | L = λW | λ(W + Z̄) |
|---|---|---|---|---|---|---|---|---|---|
| Tuần tự (127.0.0.1) | 1.000 | 347,5 | 2,64 | 3,77 | 5,76 | 0,52 | 0,00% | 0,97 | – |
| Tuần tự (localhost, ::1) | 1.000 | 22,4 | 44,02 | 48,03 | 48,73 | 0,59 | 0,00% | 1,00 | – |
| 10 người dùng | 1.155 | 9,8 | 3,08 | 4,10 | 4,95 | 0,53 | 0,00% | 0,03 | 9,8 |
| 50 người dùng | 5.675 | 49,7 | 3,26 | 5,03 | 7,17 | 0,55 | 0,00% | 0,17 | 49,9 |
| 100 người dùng | 10.761 | 98,5 | 3,30 | 5,33 | 7,69 | 0,56 | 0,00% | 0,35 | 98,9 |
