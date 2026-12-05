# Thiết kế tổng thể: hoàn thiện khóa luận BasketRec

Ngày lập: 11/11/2026. Phạm vi: báo cáo khóa luận (.docx), code thực nghiệm (.ipynb), web demo (React + Node.js, Docker).

## 1. Mục đích và lý do

Khóa luận "Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp – Phân tích giỏ hàng" (Phạm Tấn Cường, Đặng Nguyễn Thành Công; GVHD TS. Lê Thị Vĩnh Thanh) đã nhận góp ý ngày 02/11/2026. Bản hiện tại dài 33 trang, chưa có hình, Chương 2 mỏng, Chương 5 trống. Vấn đề khoa học nặng nhất là lưới min_support {0,01; 0,03; 0,05} quá cao nên 7/9 cấu hình không sinh luật, bảng chất lượng thực chất là Top-Popular.

Kết quả cuối cùng cần nộp gồm ba phần, số liệu phải khớp nhau:

1. Báo cáo .docx hoàn chỉnh theo bố cục 6 chương cô đề xuất, tối thiểu 80 trang (mục tiêu 110–130 trang tính cả phần đầu và phụ lục).
2. Code thực nghiệm dạng .ipynb chạy lại được từ đầu đến cuối, sinh mọi bảng và hình của Chương 4.
3. Web demo (giao diện React, backend Node.js) đóng gói Docker, mở được trên máy khác chỉ với Docker.

Repo hiện chỉ có 6 tệp CSV Instacart và file báo cáo có góp ý. Chưa có code nào, nên notebook và web viết mới toàn bộ.

## 2. Mục tiêu, không làm, điều cần tránh

**Mục tiêu**

- Xử lý hết góp ý của cô: 8 vấn đề trong phần nhận xét chung và mọi góp ý theo từng mục (danh sách kiểm ở mục 5.5.4).
- Chạy lại thực nghiệm E1–E9 theo giao thức chống rò rỉ dữ liệu, có tập kiểm định (validation), kiểm định thống kê và đo độ trễ API.
- Web demo có đủ: tìm sản phẩm, giỏ hàng, khung "Thường được mua cùng", giải thích luật, trang quản trị luật (bảng + đồ thị mạng), chuyển cấu hình luật.

**Không làm**

- Không cá nhân hóa theo người dùng, không mô hình học sâu, không triển khai lên đám mây.
- Không có đăng nhập; trang quản trị là bản demo, ghi rõ ở phần hạn chế.
- Không chạy khai phá luật từ giao diện web. FR01 (nạp dữ liệu) và FR02 (khai phá) chạy bằng notebook, đóng vai trò pipeline ngoại tuyến của Quản trị viên.

**Điều cần tránh (sai dù chạy được)**

- Số liệu trong báo cáo lệch so với notebook hoặc web.
- Chọn tham số trên tập test, hoặc "tô hồng" khi luật thua baseline.
- Bịa tài liệu tham khảo, DOI hay số liệu thống kê không có nguồn.
- Chép nguyên văn phần gợi ý màu xanh của cô. Phải viết lại bằng lời của nhóm, đối chiếu với code và số liệu thật.

## 3. Ràng buộc

- Định dạng (bạn chốt): khổ A4 cho toàn bộ báo cáo, lề trái 3 cm, phải 2 cm, trên 2,5 cm, dưới 2,5 cm; Times New Roman 13; giãn dòng 1,5; tiêu đề đánh số "CHƯƠNG n.", "n.m.", "n.m.k."; header "Khóa luận tốt nghiệp". File gốc đang lẫn khổ Letter (bìa, phần đầu) và A4 lề 2,54 cm (các chương), bản mới thống nhất lại.
- Mọi công thức hiển thị dùng Equation của Word, căn giữa, số (chương.thứ tự) ở lề phải. Dùng lại nguyên 48 công thức cô đã viết (sao chép OMML).
- Dữ liệu chỉ lấy từ thư mục Data/ (Instacart Online Grocery Shopping Dataset 2017).
- Theo CLAUDE.md: tên file, biến, hàm, URI bằng tiếng Anh; chú thích tiếng Việt ngắn, không icon; tham số đặt trong file cấu hình; ngày tháng ghi trong tài liệu là ngày làm việc thật (đối chiếu git log); chụp ảnh giao diện bằng Playwright để tự kiểm tra.
- Máy thực nghiệm: Intel Core i7-11700 (8 nhân, 16 luồng, 2,5 GHz), 64 GB RAM, Windows 11 Pro 64-bit build 26200, SSD NVMe.

## 4. Quyết định

### 4.1 Do bạn quyết định

| Vấn đề | Quyết định |
|---|---|
| Backend | Node.js + Express |
| Frontend | React |
| Docker | 1 container: Express phục vụ cả API và bản build React; chạy bằng `docker compose up` |
| Thuật toán E1 | Tự cài đặt cả Apriori, FP-Growth, ECLAT cùng một phong cách; đối chiếu kết quả với mlxtend |
| Notebook | `01_basketrec_experiments.ipynb` (Chương 4: EDA, E1–E8, xuất kho luật) và `02_api_benchmark.ipynb` (E9, kết quả vào Chương 5) |
| Git | Khởi tạo Git, thư mục Data/ đưa vào qua Git LFS |
| Bìa | MSSV và Lớp để `[..]`, nhóm tự điền; tháng nộp: 12/2026 |
| Phân công | Cường: dữ liệu, khai phá, E1–E8. Công: API, giao diện, Docker, kiểm thử E9. Cả nhóm: viết báo cáo |
| Ảnh sản phẩm | Chủ động tìm ảnh có giấy phép mở để giao diện giỏ hàng giống thật |
| Khổ giấy | A4 toàn bộ, lề 3/2/2,5/2,5 cm |
| Lời cam đoan | Theo mẫu thông thường; nhóm tự đối chiếu với quy định của trường |
| Bảng tiến độ | Giai đoạn 15/08–10/11/2026 dùng lịch cô gợi ý (bạn xác nhận khớp thực tế); từ 11/11/2026 lấy theo ngày commit thật |

Hệ quả: mọi chỗ báo cáo gốc và góp ý ghi FastAPI, Uvicorn, pytest, TestClient sẽ đổi thành Node.js, Express, node:test, supertest. Phần so sánh công nghệ ở mục 2.12 đổi thành Express so với Fastify/NestJS.

### 4.2 Do mình quyết định (bạn có thể đổi)

1. **Chia dữ liệu.** Mẫu 100.000 order_id từ order_products__prior (seed 42), chia theo order_id thành 70.000 train, 10.000 validation, 20.000 test (seed 42). Chọn tham số: khai phá trên 70.000 đơn train, đánh giá trên validation. Mô hình cuối: khai phá lại trên train + validation (80.000 đơn) với tham số đã chọn, báo cáo test đúng một lần. Nhờ vậy E1 dùng N = 80.000 và σ_min = 40; 80; 160; 400; 800; 2.400; 4.000 đúng như cô tính.
2. **Môi trường Python.** Python 3.12.10 trong `.venv` (tạo bằng uv), `requirements.txt` ghim phiên bản.
3. **Notebook tự chứa.** Toàn bộ code thuật toán, đánh giá và vẽ hình nằm trong cell, không phụ thuộc module .py ngoài. Thời gian đo bằng `time.perf_counter` (1 lượt khởi động + 5 lượt đo, báo trung vị và khoảng tứ phân vị). Bộ nhớ đo bằng `tracemalloc` ở lượt riêng: đỉnh bộ nhớ do thuật toán cấp phát, tức đã trừ phần nền của trình thông dịch như cô yêu cầu. Giới hạn 30 phút/lượt bằng kiểm tra hạn chót bên trong thuật toán; lượt vượt giới hạn ghi "vượt giới hạn thời gian".
4. **Sinh luật.** Hệ quả chỉ có 1 sản phẩm (|Y| = 1), max_len = 3 nên |X| ≤ 2; chỉ giữ luật có lift > 1. Các độ đo tính trên dữ liệu khai phá, mẫu số N tính cả giao dịch rỗng sau khi lọc vocabulary.
5. **So sánh công bằng.** Item-kNN và "Luật + lai" cùng được lấp đầy bằng Top-Popular đến đủ K; "Luật thuần" không lấp đầy. Random lấy ngẫu nhiên trong V \ B với seed cố định.
6. **Tiêu chí chọn.** Cấu hình tốt nhất của mỗi phương pháp chọn theo NDCG@10 trên validation.
7. **Kiểm định.** Bootstrap ghép cặp 10.000 lần trên các truy vấn test, khoảng tin cậy 95%.
8. **Seed.** 42 cho lấy mẫu và chia tập; 43 cho tách B/H; E7 dùng các seed chia tập {42, 44, 45, 46, 47}.
9. **E2.** N ∈ {10.000; 50.000; 100.000; 200.000; 500.000} đơn, min_support = 0,002, ba thuật toán, 1 lượt khởi động + 3 lượt đo.
10. **Backend.** Express 5 + better-sqlite3 + zod (dữ liệu vào sai trả HTTP 422) + swagger-ui-express với đặc tả OpenAPI 3 viết tay. Kiểm thử bằng `node:test` + supertest. JavaScript (ESM), không bước build.
11. **Frontend.** React + Vite (JavaScript). Giao diện tiếng Việt; tên sản phẩm giữ tiếng Anh như dữ liệu gốc. Giỏ hàng lưu trong trình duyệt.
12. **Kho luật.** Notebook xuất `web/data/basketrec.db` (SQLite) gồm danh mục sản phẩm, cấu hình được chọn (đang phục vụ) và 3–4 cấu hình đối chứng để trang quản trị chuyển đổi.
13. **Ảnh.** Ảnh cấp sản phẩm cho khoảng 200–300 sản phẩm phổ biến nhất (nhóm xuất hiện nhiều nhất trong gợi ý và trang chủ), ảnh đại diện cho 134 quầy hàng làm ảnh dự phòng. Nguồn có giấy phép mở (Wikimedia Commons, Openverse, Open Food Facts), thu nhỏ sang WebP, ghi nguồn và giấy phép vào tệp credits. Chỉ gửi tên sản phẩm (dữ liệu công khai) tới dịch vụ tìm ảnh.
14. **Dựng báo cáo.** Script Python (python-docx + lxml) dựng .docx từ nội dung nguồn dạng Markdown mở rộng, lấy file gốc làm mẫu định dạng. Công thức của cô sao chép nguyên OMML; công thức mới viết LaTeX rồi chuyển sang Equation qua MathML và bộ chuyển MML2OMML.XSL của Office. Word (qua COM) cập nhật mục lục, danh mục hình, danh mục bảng, đếm số trang và xuất PDF để soát. Kết quả lưu file mới `37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.docx`, giữ nguyên file góp ý gốc.
15. **Hình.** Sơ đồ use case, tuần tự, lưu đồ, kiến trúc, lược đồ CSDL vẽ bằng PlantUML (bố cục smetana, không cần Graphviz). Dàn tập mục, FP-tree và biểu đồ số liệu vẽ bằng matplotlib. Ảnh giao diện và trang Swagger chụp bằng Playwright.
16. **Phần đầu.** Bỏ trang "Nhiệm vụ khóa luận" (cô ghi "nếu Khoa yêu cầu"). Trang nhận xét của GVHD và GVPB để mẫu trống có dòng kẻ.
17. **Đánh số trang.** Bìa không đánh số; phần đầu đánh số La Mã; từ Chương 1 đánh số Ả Rập bắt đầu từ 1.
18. **Tài liệu tham khảo.** 28–35 mục theo chuẩn IEEE, đánh số theo thứ tự trích dẫn lần đầu. Mỗi mục kiểm tra năm, tập, trang, DOI qua nguồn chính thức. Trình dựng báo cáo báo lỗi nếu có mục không được trích hoặc trích mục không có trong danh sách.
19. **Số liệu bối cảnh.** Số liệu thương mại điện tử Việt Nam lấy từ nguồn chính thức (Sách trắng TMĐT Việt Nam của Bộ Công Thương, báo cáo e-Conomy SEA), chỉ dùng số đã kiểm chứng được.
20. **Nguồn sự thật của báo cáo.** Nội dung nằm trong `report/src/` (Markdown) và thông tin hành chính (MSSV, Lớp, tháng nộp, tên đề tài) nằm trong `report/src/metadata.yaml`. Mọi lần dựng lại đều sinh .docx từ các tệp này. Sau bản cuối, nhóm sửa trực tiếp trên .docx cũng được. Nếu cô gửi thêm góp ý trước đó, góp ý được đưa vào tệp nguồn rồi dựng lại.
21. **Làm liên tục.** Các giai đoạn chạy nối tiếp, không dừng chờ cô duyệt bản giữa kỳ. Nếu thiếu thời gian, thứ tự ưu tiên: (1) E1, E3, E4, E5, E8 và các chương báo cáo; (2) web demo lõi và Docker; (3) E2, E6, E7, E9; (4) ảnh sản phẩm.

## 5. Thiết kế chi tiết

### 5.1 Cấu trúc repo

```
shopping_cart-analysis/
  Data/                          6 tệp CSV Instacart (Git LFS)
  37_BaoCaoKhoaLuan_..._GopY_GVHD.docx   bản góp ý gốc, giữ nguyên
  37_BaoCaoKhoaLuan_..._Final.docx       báo cáo hoàn chỉnh (sinh ra)
  README.md                      hướng dẫn chạy notebook, web, dựng báo cáo
  experiments/
    config.yaml                  toàn bộ tham số thực nghiệm
    requirements.txt
    01_basketrec_experiments.ipynb
    02_api_benchmark.ipynb
    locustfile.py                kịch bản tải cho E9
    results/                     CSV/JSON kết quả từng thí nghiệm
    figures/                     PNG dùng trong báo cáo
  web/
    backend/                     Express API (src/, test/, openapi.yaml)
    frontend/                    React + Vite
    data/                        basketrec.db, images/, credits
    Dockerfile
    docker-compose.yml
    .env.example
  report/
    src/                         nội dung từng chương (.md), references.yaml
    diagrams/                    nguồn PlantUML
    assets/                      hình sơ đồ, ảnh chụp giao diện
    tools/                       script dựng .docx, cập nhật bằng Word
  docs/superpowers/              thiết kế và kế hoạch
```

### 5.2 Notebook 01: thực nghiệm Chương 4

Các phần của notebook đi theo đúng thứ tự mục Chương 4.

**Dữ liệu và EDA (mục 4.2).** Thống kê bộ gốc (3.421.083 đơn, 206.209 người dùng, khoảng 32,4 triệu dòng prior, 1,38 triệu dòng train, 49.688 sản phẩm, 134 quầy hàng, 21 ngành hàng; notebook tự đếm lại). Thống kê mẫu 100.000 đơn theo từng tập: kích thước giỏ trung bình, trung vị, lớn nhất; tỷ lệ giỏ rỗng hoặc chỉ 1 sản phẩm sau lọc; mật độ ρ (3.6); support của Banana; số sản phẩm có support ≥ 0,01 và ≥ 0,001. Bảng số dòng còn lại sau từng bước tiền xử lý. Hình 4.1–4.4.

**Kiểm chứng trên dữ liệu ví dụ.** Các cell kiểm tra trên Bảng 2.2 (6 giao dịch): supp, conf, lift khớp Bảng 2.3; ba thuật toán cho cùng itemset; ví dụ Hình 2.9 cho NDCG@5 ≈ 0,624. Đây cũng là ca kiểm thử TC10.

**Thuật toán.** Apriori theo từng mức (sinh ứng viên theo (2.14), đếm bằng cách liệt kê tập con k phần tử của từng giao dịch), FP-Growth (FP-tree, bảng header, cơ sở mẫu điều kiện, đệ quy có giới hạn độ dài), ECLAT (tidset dạng bitset số nguyên Python, giao theo (2.16)). Dùng chung một kiểu dữ liệu vào: danh sách giao dịch đã mã hóa thành chỉ số sản phẩm.

**E1 – So sánh thuật toán.** N = 80.000; min_support ∈ {0,0005; 0,001; 0,002; 0,005; 0,01; 0,03; 0,05}; max_len = 3. Ghi riêng thời gian mã hóa dữ liệu và thời gian khai phá. Bảng số itemset theo độ dài 1, 2, 3 của từng thuật toán và của mlxtend, kèm kết quả so khớp. Speedup và MemRatio (4.1). Hình 4.5, 4.6 (trục y log).

**E2 – Khả năng mở rộng.** Hình 4.7.

**E3 – Ảnh hưởng ngưỡng.** Trên validation: lưới support × confidence {0,01; 0,05; 0,1; 0,2; 0,3}. Heatmap số luật, RuleHitRate (3.14), catalog coverage (2.22) (Hình 4.8).

**E4 – So sánh phương pháp.** Random, Top-Popular (3.11), Item-kNN (3.12) với k ∈ {20; 50; 100}, Luật thuần, Luật + lai (3.10). Báo cáo P, R, HR, NDCG tại K ∈ {5; 10; 20} trên test. Kèm kết quả trên tập con truy vấn có luật được kích hoạt. Hình 4.11.

**E5 – Ablation hàm điểm.** conf; lift; conf×lift; (3.7); sum (3.8); noisy-OR (3.9). Chọn trên validation, báo cáo cả validation và test. Hình 4.13.

**Thứ tự chọn tham số.** (1) Trên validation, chọn ngưỡng support/confidence cho "Luật + lai" với hàm điểm (3.7). (2) Tại ngưỡng đó, chọn hàm điểm tốt nhất trong 6 biến thể. (3) Chọn k cho Item-kNN. (4) Khai phá lại trên 80.000 đơn, chạy test một lần cho mọi phương pháp.

**E6 – Độ nhạy.** M ∈ {1.000; 2.000; 5.000; 10.000}; max_len ∈ {2; 3}; báo trên validation.

**E7 – Độ ổn định.** 5 seed chia tập; mỗi seed chạy lại quy trình cuối với tham số đã chọn; báo trung bình ± độ lệch chuẩn trên test. Bootstrap CI 95% (4.4) cho các khác biệt chính.

**E8 – Phân tích theo nhóm.** Theo |B| (1; 2–3; 4–7; ≥ 8), theo ngành hàng, theo nhóm sản phẩm đuôi dài. ARP (4.5), Gini (4.6). 3–5 truy vấn ví dụ gồm giỏ, danh sách gợi ý, tập mục tiêu và lý do trúng/trượt. Hình 4.12.

**Trực quan luật (mục 4.7).** Scatter support–confidence tô màu theo lift (Hình 4.9), đồ thị mạng luật bằng networkx (Hình 4.10), top-10 luật theo lift, top-50 luật cho Phụ lục E.

**Xuất cho web.** Ghi `web/data/basketrec.db` và `experiments/results/*`.

### 5.3 Notebook 02: đo độ trễ API (E9)

Chạy khi container web đang chạy. Nạp xong kho luật, bỏ 100 yêu cầu khởi động. Kịch bản tuần tự: 1.000 yêu cầu với giỏ hàng lấy ngẫu nhiên từ test (seed cố định). Kịch bản đồng thời: Locust chế độ không giao diện, 10, 50 và 100 người dùng, mỗi mức 2 phút. Ghi p50, p95, p99 theo (3.15), thông lượng, tỷ lệ lỗi; độ trễ phía máy chủ (trường `latency_ms`) ghi riêng với độ trễ phía máy khách; kiểm tra định luật Little (5.3). Hình 5.9, 5.10.

### 5.4 Web demo

**API** (tiền tố `/api/v1`, đặc tả OpenAPI tại `/api/docs`):

| Phương thức | Đường dẫn | Chức năng | Yêu cầu |
|---|---|---|---|
| POST | /recommend | Gợi ý Top-N theo giỏ, kèm luật giải thích, cờ fallback | FR06, FR07, FR08 |
| GET | /products?q=&department_id=&aisle_id=&page= | Tìm và lọc sản phẩm | FR04 |
| GET | /products/popular?limit= | Danh sách phổ biến | FR08 |
| GET | /departments, /aisles | Danh mục lọc | FR04 |
| GET | /rules?min_lift=&q=&sort=&page= | Tra cứu, lọc, sắp xếp luật | FR09 |
| GET | /rules/graph?limit= | Nút và cạnh cho đồ thị mạng luật | FR09 |
| GET | /configs; POST /configs/:id/activate | Xem và chọn cấu hình luật | FR03 |
| GET | /health, /stats | Sức khỏe và thống kê dịch vụ | NFR |

**Xử lý gợi ý trong bộ nhớ.** Khi khởi động, backend nạp cấu hình đang hoạt động thành chỉ mục ngược sản phẩm → luật (3.1), lọc luật kích hoạt (3.2), tính điểm (3.7) hoặc hàm điểm được chọn ở E5, lấp đầy theo (3.10), phân xử hòa điểm theo confidence giảm, support_count giảm, product_id tăng. Thuật toán 3.1 trong báo cáo khớp với code.

**CSDL SQLite.** products, aisles, departments, mining_configs, rules, popular_items (theo gợi ý của cô); chỉ mục trên rules(config_id, antecedent_key).

**Giao diện.** Trang chủ (sản phẩm phổ biến theo ngành hàng), tìm kiếm và lọc, giỏ hàng kèm khung "Thường được mua cùng" cập nhật mỗi lần thêm/xóa, hộp thoại giải thích luật X → Y với support, confidence, lift, trang quản trị luật (bảng lọc/sắp xếp + đồ thị mạng), trang cấu hình. Gợi ý từ luật và từ danh sách phổ biến có nhãn khác nhau. Thiết kế theo kỹ năng design-taste-frontend và ux_writing_master_directive.

**Docker.** Dockerfile nhiều giai đoạn: build React, sau đó image chạy Node.js chứa backend, bản build React và `web/data`. `docker-compose.yml` một dịch vụ, cổng cấu hình qua `.env`, có healthcheck. README hướng dẫn hai cách: build từ mã nguồn, hoặc nạp image đã lưu bằng `docker save`/`docker load` (không cần mạng).

**Kiểm thử.** Ca kiểm thử TC01–TC10 theo bảng của cô (TC10 nằm trong notebook), thêm ca cho các API còn lại. Chụp màn hình Playwright để tự soát giao diện.

### 5.5 Báo cáo

#### 5.5.1 Cách dựng

Nguồn nội dung là Markdown mở rộng, mỗi chương một tệp, hỗ trợ: tiêu đề 3 cấp; đoạn văn có in đậm, in nghiêng, công thức nội dòng `$...$`; danh sách; bảng có tiêu đề phía trên; hình có tiêu đề phía dưới; công thức hiển thị có nhãn; khối mã giả; khối mã nguồn; trích dẫn theo khóa `[@key]`; tham chiếu chéo `@fig:...`, `@tbl:...`, `@eq:...`, `@sec:...`. Trình dựng tự đánh số hình, bảng, công thức theo chương và báo lỗi khi tham chiếu sai. Chú thích hình/bảng dùng kiểu (style) riêng để Word sinh danh mục hình và danh mục bảng.

#### 5.5.2 Bố cục

Phần đầu: bìa chính, bìa phụ (có MSSV, Lớp `[..]`, tháng 12/2026, tên tiếng Anh "BUILDING A PRODUCT RECOMMENDATION SYSTEM USING ASSOCIATION RULES FOR MARKET BASKET ANALYSIS", "Major: Computer Science"), lời cam đoan, lời cảm ơn, nhận xét GVHD, nhận xét GVPB, tóm tắt (250–350 từ), abstract, mục lục, danh mục hình, danh mục bảng, danh mục từ viết tắt, danh mục ký hiệu.

- Chương 1 – Giới thiệu đề tài (10–12 trang): bối cảnh có số liệu và nguồn, lý do chọn đề tài (3 ý), phát biểu hình thức (1.1)–(1.2), mục tiêu, Bảng 1.1 Mục tiêu – RQ – Thí nghiệm – Chỉ số, RQ1–RQ5 (RQ3 viết lại), phạm vi, phương pháp (3 ý), sản phẩm, đóng góp, ý nghĩa, cấu trúc, tiểu kết. Hình 1.1–1.3.
- Chương 2 – Cơ sở lý thuyết và tổng quan (25–30 trang): theo 13 mục cô đề xuất (2.1 KDD đến 2.13 tiểu kết), công thức (2.1)–(2.22), ví dụ tính tay trên Bảng 2.2, mã giả Thuật toán 2.1–2.2, ECLAT, Bảng 2.1–2.7, Hình 2.1–2.10.
- Chương 3 – Phân tích bài toán và phương pháp (20–25 trang): bảng FR01–FR09, NFR01–NFR05, use case, JSON mẫu, bảng request/response tách riêng, kiến trúc hai giai đoạn, chỉ mục ngược, sơ đồ tuần tự, thiết kế dữ liệu 70/10/20, lưu đồ tiền xử lý, mô hình khai phá, hàm điểm và hai biến thể, cơ chế lai, Thuật toán 3.1, baseline, tiêu chí đánh giá, công thức (3.1)–(3.15), Hình 3.1–3.8.
- Chương 4 – Thực nghiệm và đánh giá (25–30 trang): 4.1 Môi trường; 4.2 Dữ liệu và EDA; 4.3 Cài đặt và giao thức đánh giá (gồm mục "Lưu trữ và tái lập kết quả" đúng nghĩa); 4.4 Kết quả khai phá E1–E3; 4.5 Chất lượng gợi ý E4–E5; 4.6 Độ nhạy và độ ổn định E6–E7; 4.7 Phân tích các luật tiêu biểu và trực quan hóa; 4.8 Phân tích lỗi E8; 4.9 Thảo luận và so sánh với nghiên cứu liên quan; 4.10 Mối đe dọa tính hợp lệ; 4.11 Tiểu kết. Công thức (4.1)–(4.6), Hình 4.1–4.13.
- Chương 5 – Xây dựng và kiểm thử hệ thống BasketRec (18–22 trang): kiến trúc triển khai, bảng thành phần, cây thư mục, CSDL, API, đoạn mã recommend, giao diện (mỗi ảnh 4–6 dòng mô tả), đóng gói Docker, kiểm thử chức năng (bảng TC), kiểm thử hiệu năng (E9), tiểu kết. Công thức (5.1)–(5.3), Hình 5.1–5.10.
- Chương 6 – Kết luận và hướng phát triển (5–7 trang): trả lời RQ1–RQ5 bằng số liệu, bảng mức độ đạt mục tiêu, hạn chế, hướng phát triển.
- Tiến độ thực hiện đề tài: bảng theo tuần từ 15/08/2026, có cột người thực hiện; các mốc từ 11/11/2026 lấy theo ngày commit thật.
- Tài liệu tham khảo, Phụ lục A–E theo gợi ý của cô.

#### 5.5.3 Văn phong

Viết lại toàn bộ bằng lời của nhóm, giữ các điểm mạnh cô đã khen (chống rò rỉ dữ liệu, tách luật với dự phòng, kết luận trung thực). "BasketRec" chỉ định nghĩa một lần ở Chương 1. Sửa các lỗi cô chỉ ra ("đánh gái", "Làm sự khác biệt", câu thiếu chủ ngữ đầu Chương 3, câu lặp ở mục 2.7, mã LaTeX sót).

#### 5.5.4 Danh sách kiểm góp ý

Trước khi bàn giao, đối chiếu từng góp ý màu đỏ và gợi ý màu xanh trong file gốc với bản mới, ghi lại vị trí xử lý. Kiểm tra tự động: không còn chữ "Cô góp ý", không còn `[..]` ngoài MSSV và Lớp, mọi tài liệu được trích, mọi hình và bảng được nhắc tới trong bài, số trang ≥ 80.

### 5.6 Trình tự thực hiện và cách kiểm chứng

| Giai đoạn | Nội dung | Kiểm chứng |
|---|---|---|
| 0 | Git + LFS, tài liệu thiết kế, kế hoạch | Đã có commit đầu |
| 1 | Báo cáo bản 1 (bước 2 của yêu cầu): trình dựng, phần đầu, Chương 1–3, khung Chương 4–6, sơ đồ, tài liệu tham khảo | Dựng thành công; Word cập nhật mục lục; soát ảnh PDF |
| 2 | Notebook 01 (bước 3) | Chạy hết từ đầu; kiểm tra trên dữ liệu ví dụ đạt; ba thuật toán khớp mlxtend; đủ bảng và hình |
| 3 | Web demo + Docker + notebook 02 (bước 3) | Kiểm thử API đạt; ảnh Playwright đúng thiết kế; container chạy được từ image sạch; E9 có số liệu |
| 4 | Hoàn thiện Chương 4–6, tóm tắt, phụ lục (bước 4) | Danh sách kiểm 5.5.4 đạt; số liệu khớp tệp kết quả; ≥ 80 trang |

Mỗi giai đoạn kết thúc bằng một commit.

## 6. Để lại cho người thực hiện

Chi tiết thẩm mỹ giao diện, thư viện vẽ đồ thị mạng trên web, tên biến và cách tổ chức code bên trong mỗi phần, cách trình bày cụ thể của từng hình, miễn là đúng các quyết định ở mục 4 và đúng góp ý của cô.
