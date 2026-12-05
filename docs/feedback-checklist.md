# Đối chiếu góp ý của giảng viên hướng dẫn

Bản góp ý: `37_BaoCaoKhoaLuan_TanCuong_ThanhCong_GopY_GVHD.docx` (nhận xét ngày 02/11/2026). Bản mới: `37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.docx`, dựng từ `report/src/`.

Bảng dưới liệt kê từng góp ý màu đỏ theo thứ tự trong file gốc. Các gợi ý viết lại màu xanh đi kèm được dùng làm khung nội dung cho đúng mục đó. Số mục là số trong bản mới; số hình, bảng, công thức do công cụ dựng đánh tự động theo chương.

## Bìa và nhận xét chung

| # | Góp ý | Xử lý trong bản mới |
|---|---|---|
| 1 | Thời gian trên bìa không khớp mục 1.6.3; ghi tháng nộp và thống nhất bìa tiếng Anh | Bìa Việt và Anh ghi tháng 12/2026; mục 1.6.3 ghi thời gian thực hiện từ 15/08/2026 |
| 2 | Viết hoa đúng "Major: Computer Science", tên tiếng Anh bám sát tên tiếng Việt | Bìa tiếng Anh theo gợi ý |
| 3 | Báo cáo mới khoảng 33 trang, cần 80–100 trang | Bản mới đạt từ 80 trang trở lên (kiểm tra bằng `check_report --min-pages 80`) |
| 4 | (1) Chương 5, mục 4.10, tiến độ trống; thiếu phần đầu | Chương 5 đầy đủ (5.1–5.7); 4.9–4.11; Tiến độ thực hiện đề tài; lời cam đoan, lời cảm ơn, nhận xét GVHD và phản biện, tóm tắt Việt – Anh, danh mục hình, bảng, từ viết tắt, ký hiệu |
| 5 | (2) Chưa có hình; cần 25–35 hình | Hơn 40 hình: sơ đồ PlantUML, lưu đồ, ví dụ FP-tree, biểu đồ thực nghiệm, ảnh chụp giao diện |
| 6 | (3) Chương 2 quá mỏng, thiếu ví dụ, mã giả, công thức, tài liệu mới | Chương 2 viết lại (2.1–2.13) với ví dụ tính tay, mã giả Apriori, FP-Growth, công thức đánh số, tổng quan ba nhánh |
| 7 | (4) Công thức viết dạng chữ, sót mã LaTeX | Mọi công thức là Equation của Word, căn giữa, đánh số theo chương; giữ nguyên công thức cô gợi ý |
| 8 | (5) Thiết kế thực nghiệm khiến kết quả tầm thường (7/9 cấu hình 0 luật) | Lưới min_support mở rộng xuống 0,0005 (3.6, 4.3.2); cơ chế lai, ba đối chứng, bootstrap (3.7, 3.8, 4.5) |
| 9 | (6) Mục lục không khớp nội dung | Mục lục, danh mục hình, bảng do Word tự cập nhật từ đề mục |
| 10 | (7) Tài liệu tham khảo cần 25–35, ít nhất 8–10 từ 2019 | Danh mục 35 tài liệu theo chuẩn IEEE, 9 tài liệu từ năm 2019 trở lại |
| 11 | (8) Lỗi trình bày: "đánh gái", "Làm sự khác biệt", câu thiếu chủ ngữ, câu lặp | Đã sửa; "BasketRec" được định nghĩa một lần ở Chương 1 |
| 12 | Phân bổ số trang; tách Chương 5 thành Chương 5 và Chương 6 | Bố cục sáu chương theo bảng phân bổ của cô; số trang thực tế của bản cuối (153 trang): Chương 2 là 26, Chương 3 là 21, Chương 4 là 27, Chương 5 là 19, Chương 6 là 6, Phụ lục là 15 |
| 13 | Thứ tự các phần đầu theo mẫu của Khoa | Thứ tự theo `report/src/order.yaml` và mẫu |
| 14 | Tóm tắt 250–350 từ, viết sau khi có số liệu cuối | Tóm tắt 342 từ, Abstract 311 từ, số liệu lấy tự động từ kết quả cuối |
| 15 | Danh sách hình đề nghị bổ sung | Đã bổ sung các hình theo danh sách (Chương 1–5) |
| 16 | Mục lục không khớp đề mục | Như mục 9 |
| 17 | Danh mục ký hiệu | Danh mục ký hiệu theo gợi ý |

## Chương 1

| # | Góp ý | Xử lý trong bản mới |
|---|---|---|
| 18 | Mở rộng Chương 1 lên 10–12 trang | Chương 1 viết lại (1.1–1.12) |
| 19 | Bối cảnh cần số liệu và nguồn | 1.1 có số liệu thương mại điện tử kèm nguồn |
| 20 | Thêm Hình 1.1 giỏ hàng → gợi ý kèm luật | Hình 1.1 vẽ đúng luật bằng chứng mà hệ thống trả về cho giỏ {Organic Raspberries, Organic Hass Avocado}; số đơn, support, confidence, lift tính trên dữ liệu khai phá của mô hình cuối |
| 21 | Phát biểu bài toán hình thức ở 1.2 | 1.2 có phát biểu hình thức và công thức mục tiêu |
| 22 | Thêm Hình 1.2 đầu vào – đầu ra | Hình 1.2 |
| 23 | Sửa "Làm sự khác biệt" | MT3 viết lại |
| 24 | Mục tiêu 4 nêu rõ cơ chế lai và biến thể hàm điểm | MT4 viết lại theo gợi ý |
| 25 | Bảng 1.1 mục tiêu – câu hỏi – thí nghiệm | Bảng 1.1 |
| 26 | Viết lại RQ3 để không giả định trước kết quả | RQ3 trung lập, trả lời được hai chiều ở 6.1 |
| 27 | Tách phương pháp nghiên cứu thành ba ý, Hình 1.3 | 1.7.1–1.7.3, Hình 1.3 |
| 28 | Thêm mục "Đóng góp của khóa luận" | 1.9 |
| 29 | Cấu trúc theo bố cục sáu chương | 1.11 |
| 30 | Tiểu kết cuối mỗi chương | 1.12, 2.13, 3.10, 4.11, 5.7 |

## Chương 2

| # | Góp ý | Xử lý trong bản mới |
|---|---|---|
| 31 | Chương 2 cần 25–30 trang theo bố cục đề xuất | Chương 2 theo bố cục đề xuất (2.1–2.13), 26 trang |
| 32 | Hệ khuyến nghị có công thức, item-based CF | 2.2, công thức độ tương đồng cosine dùng lại cho Item-kNN |
| 33 | Bổ sung tài liệu, Bảng 2.1 so sánh các nhóm phương pháp | 2.2, Bảng 2.1 |
| 34 | Định nghĩa giao dịch bằng Equation | 2.3 |
| 35 | Công thức support đánh số | 2.4.1 |
| 36 | Công thức confidence, lift | 2.4.1 |
| 37 | Bổ sung các độ đo độ thú vị khác | 2.4.2 |
| 38 | Ví dụ số Bảng 2.2, tính tay Bảng 2.3 (bẫy confidence cao, lift < 1) | 2.4.3, dùng đúng dữ liệu cô gợi ý |
| 39 | Bảng 2.4 tổng hợp các độ đo | 2.4.3 |
| 40 | Tính chất Apriori thành công thức, không gian tìm kiếm | 2.5 |
| 41 | Apriori: công thức sinh ứng viên, mã giả, ví dụ | 2.6.1–2.6.2 |
| 42 | Chạy tay Apriori trên Bảng 2.2, độ phức tạp, sinh luật | 2.6.3–2.6.4 |
| 43 | Ví dụ dựng FP-tree, cơ sở mẫu điều kiện | 2.7.1–2.7.2 |
| 44 | Bảng 2.5 so sánh ba thuật toán, nên có ECLAT | 2.8 (ECLAT được cài đặt và đo trong E1) |
| 45 | Mục 2.x trùng với 3.7, câu lặp | 2.9 chỉ trình bày cách dùng luật nói chung; hàm điểm cụ thể ở 3.7 |
| 46 | Nghiên cứu liên quan 4–5 trang, ba nhánh, khoảng trống | 2.11.1–2.11.4, khoảng 5 trang; mỗi nhánh phân tích phương pháp, kết quả chính và liên hệ với khóa luận; Bảng 2.6 có cột dữ liệu và kết quả chính |
| 47 | Bảng 2.6 có tên, cột "Dữ liệu", "Kết quả chính" | 2.11, Bảng 2.6 |
| 48 | Mục công nghệ 2–3 trang, so sánh lựa chọn, Hình kiến trúc client–server | 2.12 (Express với Fastify/NestJS, SQLite với PostgreSQL/Redis), Bảng 2.7, hình kiến trúc |

## Chương 3

| # | Góp ý | Xử lý trong bản mới |
|---|---|---|
| 49 | Thiếu hình và mô hình hóa; 20–25 trang | Sơ đồ use case, đặc tả use case UC01, UC02, kiến trúc hai giai đoạn, chỉ mục ngược, chia dữ liệu, tiền xử lý, lưu đồ và sơ đồ tuần tự gợi ý, mã giả, bảng so sánh các phương pháp, quy trình đánh giá; 21 trang |
| 50 | Câu mở đầu chương thiếu chủ ngữ | Viết lại |
| 51 | Sót mã LaTeX trong đoạn văn | Thay bằng ký hiệu toán |
| 52 | Bảng yêu cầu chức năng có mã, sơ đồ use case | 3.1.1, FR01–FR09 |
| 53 | Yêu cầu phi chức năng có mã và tiêu chí đo được | 3.1.2, NFR01–NFR06 (NFR03: p95 < 100 ms với 50 người dùng) |
| 54 | Ví dụ yêu cầu, phản hồi JSON | 3.2, ví dụ là phản hồi thật của API (số thực làm tròn, các trường lặp lại ở phần tử sau rút gọn bằng "...") |
| 55 | Tách bảng trường request và response | 3.2, hai bảng riêng |
| 56 | Hình kiến trúc hai giai đoạn, hình và công thức chỉ mục ngược | 3.3 |
| 57 | Sơ đồ tuần tự React → API → RuleIndex → Ranker → Fallback | Hình 3.4 trong mục 3.3 (sơ đồ tuần tự React → API → RuleIndex → Ranker → Fallback) |
| 58 | Công thức thiết kế dữ liệu, Hình chia dữ liệu | 3.4 |
| 59 | Kiểm tra cách làm tròn của (3.4); chọn cấu hình theo chất lượng trên tập kiểm định | 3.4 ghi đúng cách làm tròn trong code; cấu hình chọn theo NDCG@10 trên tập kiểm định (4.4.3) |
| 60 | Lưu đồ tiền xử lý, bảng số dòng sau từng bước, mật độ | 3.5 |
| 61 | Thay đổi thiết kế thực nghiệm: lưới thấp hơn, chọn trên kiểm định | 3.6, 4.3.2 |
| 62 | Hàm điểm viết bằng Equation | 3.7.1, (3.7)–(3.9) |
| 63 | Lý do chọn cơ số log, biến thể tổng hợp | 3.7.1, thí nghiệm E5 (4.5.2) |
| 64 | Làm rõ lấp đầy danh sách khi luật thiếu ứng viên | 3.7.2, công thức (3.10); so sánh Luật thuần và Luật + lai |
| 65 | Thêm đối chứng Random và Item-kNN | 3.8 |
| 66 | Tham chiếu công thức thay vì viết trong ô bảng; thêm tỷ lệ dự phòng và tỷ lệ kích hoạt luật | 3.9, (3.13), (3.14) |
| 67 | Định nghĩa phân vị độ trễ | 3.9, (3.15) |

## Chương 4

| # | Góp ý | Xử lý trong bản mới |
|---|---|---|
| 68 | Chương 4 là cốt lõi; thiết kế hiện tại khiến hầu hết cấu hình không có luật | Chương 4 làm lại với lưới mới, tám thí nghiệm E1–E8 |
| 69 | Bố cục 4.1–4.11 đề xuất | Đúng bố cục đề xuất |
| 70 | Ghi đủ phần cứng, hệ điều hành, phiên bản thư viện | 4.1, bảng môi trường do notebook đọc lúc chạy: CPU, số nhân, RAM, ổ đĩa, hệ điều hành và bản build, phiên bản thư viện |
| 71 | Bổ sung các dòng cho bảng môi trường | 4.1, thêm dòng ổ đĩa, cách đo thời gian của E1 và E2, đủ các seed (kể cả Random và giỏ hàng E9) |
| 72 | Thiếu EDA, bảng thống kê, Hình 4.1–4.4 | 4.2 |
| 73 | Dòng support của sản phẩm phổ biến giải thích số tập mục ít; hình log–log | 4.2.1, 4.2.2 |
| 74 | Bảng kiểm tra các thuật toán cho cùng tập mục | 4.3.1, so khớp cả ba thuật toán với mlxtend |
| 75 | Thay bảng tham số bằng lưới mở rộng | 4.3.2 |
| 76 | Ghi rõ nếu Apriori vượt giới hạn thời gian | 4.4.1: không lượt nào vượt giới hạn 30 phút |
| 77 | Đổi tên mục "Lưu trữ và tái lập kết quả" cho khớp nội dung | 4.3.3 Giao thức đánh giá chất lượng gợi ý; 4.3.4 Lưu trữ và tái lập kết quả |
| 78 | Bổ sung tỷ số tăng tốc và tỷ số bộ nhớ | (4.1), cột Speedup và MemRatio ở bảng E1 |
| 79 | Thời gian Apriori ở 0,03 lớn hơn ở 0,01 là bất thường | Đo lại với một lượt khởi động và năm lượt đo lấy trung vị kèm Q1–Q3; thời gian giảm đều theo ngưỡng |
| 80 | Lỗi chính tả "đánh gái" | Sửa, mục 4.5 |
| 81 | Gộp các dòng trùng Top-Popular; gộp bảng @5, @10 | Một bảng E4 cho K = 5, 10, 20; lưới ngưỡng ở bảng E3 riêng |
| 82 | Phân tích nguyên nhân sâu hơn | 4.5.1: độ thay đổi tương đối (4.2), cận trên Precision (4.3), ba nguyên nhân luật vượt Top-Popular và lý do thua Item-kNN |
| 83 | Kiểm định bootstrap ghép cặp | (4.4), bảng bootstrap 10.000 lần lấy mẫu lại |
| 84 | Kết quả trên tập con có luật được kích hoạt | 4.5.1, bảng tập con |
| 85 | Đổi tên mục 4.7 | 4.7 Phân tích các luật tiêu biểu và trực quan hóa |
| 86 | Scatter support – confidence, đồ thị mạng luật | 4.7 |
| 87 | Đổi chỗ phân tích lỗi và thảo luận | 4.8 Phân tích lỗi (năm truy vấn ví dụ thuộc năm đơn khác nhau), 4.9 Thảo luận |
| 88 | RQ4 chưa được trả lời; giao thức đo độ trễ | Thí nghiệm E9, 5.6.2; bảng có p50, p95, p99, thông lượng, tỷ lệ lỗi theo mẫu bảng của cô |
| 89 | Chuyển các đoạn thảo luận xuống mục thảo luận | 4.9 |
| 90 | Mục thảo luận 2–3 trang | 4.9: so sánh với Han và cộng sự, Zaki, Fournier-Viger và cộng sự, Li và cộng sự, Ferrari Dacrema và cộng sự, Lin và cộng sự; 4.10 mối đe dọa tính hợp lệ |

## Chương 5, Chương 6, tiến độ, tài liệu, phụ lục

| # | Góp ý | Xử lý trong bản mới |
|---|---|---|
| 91 | Chương 5 trống; tách Chương 5 và Chương 6 | Chương 5 Xây dựng và kiểm thử hệ thống (19 trang); Chương 6 Kết luận và hướng phát triển (6 trang) |
| 92 | Bảng thành phần, cây thư mục mã nguồn | 5.1 |
| 93 | Đoạn mã chính của hàm recommend | 5.3 (vòng kích hoạt và tính điểm), toàn văn ở Phụ lục C |
| 94 | Mỗi ảnh màn hình có mô tả 4–6 dòng, gắn yêu cầu chức năng | 5.4 và Phụ lục D: mọi ảnh màn hình (kể cả Swagger, giao diện điện thoại, trang cấu hình) có đoạn mô tả gắn FR |
| 95 | Hình 5.9 histogram độ trễ, Hình 5.10 p95 theo số người dùng, kết luận RQ4 | 5.6.2 |
| 96 | Kết luận trả lời từng câu hỏi nghiên cứu bằng số liệu | 6.1, bảng mức độ đạt mục tiêu 6.2, hạn chế 6.3, hướng phát triển 6.4 |
| 97 | Bảng tiến độ theo tuần, phân công hai thành viên | Tiến độ thực hiện đề tài theo giai đoạn, phân công hai thành viên; các mốc từ 11/11/2026 khớp lịch sử commit. Giai đoạn trước 11/11/2026 chưa chia theo tuần vì kho mã không có dữ liệu để kiểm chứng; nhóm bổ sung theo nhật ký thực tế |
| 98 | Tài liệu 25–35 theo IEEE, sửa khoảng trắng thừa | 35 tài liệu theo IEEE |
| 99 | Phụ lục 8–15 trang | Phụ lục 15 trang: A cài đặt và chạy lại; B bảng E2 và lưới E3 đầy đủ, chỉ dẫn tới các bảng đầy đủ của E1, E4–E8 ở Chương 4; C mã nguồn chính (tiền xử lý, khai phá, sinh luật, độ đo, hàm recommend); D API và hướng dẫn giao diện; E 50 luật lift cao nhất |

## Nhận xét lần hai (bản ngày 14/11/2026)

Bản nhận xét: `37_BaoCaoKhoaLuan_TanCuong_ThanhCong_NhanXet_GVHD.pdf`, cô nhận xét trên bản có giao diện mới ngày 14/11/2026. Phần chữ xanh là câu cô sửa trực tiếp, đã đưa nguyên văn vào `report/src/`. Phần chữ đỏ là góp ý, không còn trong bản nộp.

| # | Góp ý hoặc chỗ cô sửa | Xử lý trong bản mới |
|---|---|---|
| 100 | Sửa xanh 3.5: "(tổng hợp từ quy trình tiền xử lý dữ liệu)" thay cho "số liệu do notebook sinh ra" | `ch3.md`, câu trước Bảng 3.8 |
| 101 | Hạn chế cụm từ kỹ thuật lập trình cục bộ ("notebook sinh ra", "lịch sử commit") | Bỏ ở 3.5, phần mở đầu Chương 3, phần mở đầu và mục 4.1 Chương 4, mục Tiến độ; 5.6.1 đổi "khung cô đề xuất" thành "khung kịch bản kiểm thử do giảng viên hướng dẫn đề xuất"; lần đầu nhắc "bản báo cáo trước" (1.8) ghi rõ là bản ngày 02/11/2026 |
| 102 | Giải thích Precision@10 = 0,0194 và NDCG@10 = 0,0810 trước Hội đồng | 4.5.1 thêm số liệu thật từ `per_query_test.parquet`: trung bình \|H\| = 1,62; 65,1% truy vấn che 1 sản phẩm; trần Precision@10 trung bình 0,162; HitRate@10 = 0,1817 tương đương 1 trên 5,5 giỏ. Slide kết quả E4 giải thích lại |
| 103 | Chọn 1–2 ví dụ từ Bảng 4.20 cho slide | Slide phân tích lỗi dùng ví dụ "Trúng nhờ luật" và "Mục tiêu toàn hàng đuôi dài" |
| 104 | Sửa xanh RQ3: thêm lợi thế minh bạch, giải thích được và cấu trúc gọn nhẹ của Luật + lai | `ch6.md`, cuối RQ3 |
| 105 | Câu hỏi "Tại sao không dùng Item-kNN?" trả lời theo 3 luận điểm | Bộ câu hỏi phản biện và slide trả lời câu hỏi |
| 106 | Sửa xanh 6.1.1: đóng góp thứ ba định lượng đánh đổi độ chính xác và khả năng giải thích | `ch6.md`, Tổng kết đóng góp |
| 107 | Sửa xanh Bảng 6.1 và đoạn sau: MT4 là "Đạt", thấp hơn Item-kNN là phát hiện chứ không phải chưa đạt | `ch6.md`: ô MT4 "Đạt (vượt Top-Popular; làm rõ đánh đổi với Item-kNN)", đoạn giải thích theo câu của cô, +36,7% lấy từ `summary.json` |
| 108 | Sửa xanh câu cuối mục Tiến độ; ký trang Lời cam đoan; cập nhật số trang mục lục, danh mục | `progress.md`; thêm mốc 14/11/2026 và 04/12/2026; mục lục và danh mục do `word_finalize.ps1` cập nhật toàn bộ trường; chữ ký nhóm tự ký khi in |
| 109 | Tham chiếu công thức in thành "((3.8))" | Bộ dựng bỏ cặp ngoặc bao quanh `@eq:` (`mdparse.py`, có kiểm thử) |

## Kiểm tra tự động trước khi nộp

- Không còn chữ "Cô góp ý", "[Góp ý GVHD]" và "((" trong bản mới.
- Không còn `[..]` ngoài MSSV và Lớp (nhóm tự điền).
- Mọi tài liệu trong danh mục đều được trích dẫn; mọi hình, bảng đều được nhắc tới trong bài.
- Số trang từ 80 trở lên.
