# BasketRec - Brief dự án

Cập nhật: 14/11/2026. Tài liệu này giúp người mới đọc nắm toàn bộ dự án và các luồng chạy trong khoảng 15 phút.
Chi tiết cài đặt và lệnh chạy nằm ở [README](../README.md); lập luận và số liệu đầy đủ nằm trong báo cáo
`37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.pdf`.

## 1. Dự án làm gì

Khóa luận *Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp - Phân tích giỏ hàng* (Phạm Tấn Cường,
Đặng Nguyễn Thành Công; GVHD TS. Lê Thị Vĩnh Thanh).

Bài toán: khách đang có một giỏ hàng, hệ thống gợi ý những sản phẩm thường được mua cùng và giải thích vì sao.

- **Đầu vào:** danh sách product_id trong giỏ.
- **Đầu ra:** tối đa 10 sản phẩm chưa có trong giỏ. Mỗi gợi ý ghi nguồn: "Theo luật" (kèm luật làm bằng chứng)
  hoặc "Phổ biến" (dự phòng khi luật không đủ).
- **Ví dụ thật:** giỏ {Organic Raspberries, Organic Hass Avocado} nhận gợi ý Bag of Organic Bananas nhờ luật
  {Organic Raspberries, Organic Hass Avocado} → Bag of Organic Bananas: 275 đơn mua cùng (support 0,34%),
  confidence 41,1%, lift 3,52.

Dữ liệu là bộ *Instacart Online Grocery Shopping Dataset 2017* (chỉ dùng cho học tập). Bộ dữ liệu không có giá bán.

## 2. Bức tranh tổng thể

Hệ thống chia hai giai đoạn, chỉ giao tiếp với nhau qua một tệp SQLite là kho luật `web/data/basketrec.db`.

```mermaid
flowchart LR
  subgraph offline["Ngoại tuyến - experiments/ (Python, notebook)"]
    A["Data/*.csv<br/>Instacart"] --> B["Lấy mẫu, chia tập,<br/>vocabulary 5.000"]
    B --> C["Khai phá luật<br/>Apriori / FP-Growth / ECLAT"]
    C --> D["Đánh giá E1-E8,<br/>chọn tham số"]
    D --> E["Xuất 3 cấu hình luật"]
  end
  E --> DB[("basketrec.db<br/>kho luật SQLite")]
  subgraph online["Trực tuyến - web/ (Node.js, React, Docker)"]
    DB --> F["API Express<br/>chỉ mục ngược + xếp hạng"]
    F <--> G["Giao diện React<br/>cửa hàng + quản trị"]
  end
```

Nhờ tách như vậy, có thể khai phá lại luật mà không sửa dịch vụ web, và ngược lại.

## 3. Dữ liệu

| Bước | Giá trị | Ghi chú |
|---|---|---|
| Nguồn | 6 tệp CSV trong `Data/` (Git LFS) | orders, order_products__prior/train, products, aisles, departments |
| Lấy mẫu | 100.000 đơn từ order_products__prior | seed 42, chọn theo order_id |
| Chia tập | 70.000 train, 10.000 valid, 20.000 test | train + valid = 80.000 đơn "dev" dùng để khai phá luật xuất cho web |
| Vocabulary | 5.000 sản phẩm phổ biến nhất | sản phẩm ngoài vocabulary bị bỏ khi đánh giá (18,73% ở tập test) |
| Truy vấn đánh giá | mỗi đơn tách 20% sản phẩm làm đáp án H, phần còn lại là giỏ B | seed 43; đơn cần ít nhất 2 sản phẩm trong vocabulary; 18.270 truy vấn test |

Mọi tham số nằm trong `experiments/config.yaml`; không có số nào viết cứng trong notebook.

## 4. Luồng ngoại tuyến: notebook thực nghiệm

Mã nguồn notebook ở `experiments/src/*.py` (định dạng jupytext); `experiments/build_notebooks.ps1` dựng và chạy ra
`*.ipynb`. Hai chế độ: `quick` (vài phút, ghi vào thư mục riêng, chỉ để kiểm tra quy trình) và `full` (khoảng 30 phút,
cho số liệu báo cáo).

Notebook `01_basketrec_experiments` đi theo thứ tự:

1. **Dữ liệu và khám phá:** thống kê, độ thưa (mật độ ma trận 0,00166), sản phẩm phổ biến (Banana có trong 14,79% đơn).
2. **Ba thuật toán khai phá** tự cài đặt: Apriori, FP-Growth, ECLAT; đối chiếu kết quả với thư viện mlxtend.
   Tập mục dài tối đa 3 (tiền đề tối đa 2 sản phẩm), hệ quả đúng 1 sản phẩm, chỉ giữ luật có lift > 1.
3. **Chi phí khai phá:** E1, E2.
4. **Bộ gợi ý và độ đo:** Precision, Recall, HitRate, NDCG tại K = 5, 10, 20; Coverage; RuleHitRate; FallbackRate;
   kiểm định bootstrap ghép cặp 10.000 lần.
5. **Chọn tham số và so sánh phương pháp:** E3, E4, E5.
6. **Độ nhạy, độ ổn định, phân tích lỗi:** E6, E7, E8.
7. **Xuất kho luật:** khai phá lại trên 80.000 đơn dev, ghi 3 cấu hình vào `web/data/basketrec.db`, ghi số liệu vào
   `experiments/results/summary.json` (báo cáo đọc số từ tệp này).

Notebook `02_api_benchmark` chạy thí nghiệm E9 trên container web đang chạy.

Notebook `03_colab_reproduce` dành cho Google Colab: tính lại Bảng 4.10, 4.11 từ kết quả từng truy vấn, chạy bộ gợi ý
trên các giỏ của Bảng 4.20 bằng kho luật đã xuất, và chạy lại quy trình ở chế độ quick.

**Hàm điểm được chọn.** Mỗi luật kích hoạt r có trọng số
`w(r) = confidence × log2(1 + lift) × log10(1 + support_count)`. Điểm của một sản phẩm là tổng w(r) của các luật
đề xuất nó (ký hiệu Σ w(r), tên trong mã là `weighted_sum`), được chọn ở E5 vì cho NDCG@10 cao nhất trên tập valid.

**Cơ chế lai.** Lấy các sản phẩm điểm cao nhất từ luật, nếu chưa đủ 10 thì lấp bằng sản phẩm phổ biến nhất chưa
có trong giỏ. Nếu không luật nào kích hoạt, cả danh sách là sản phẩm phổ biến và `fallback_used = true`.

**Ba cấu hình trong kho luật:**

| config_id | min_support | min_confidence | Số luật | Vai trò |
|---|---|---|---|---|
| fp_0.0005_0.01 | 0,0005 | 0,01 | 15.362 | Mặc định, chọn theo NDCG@10 trên valid |
| fp_0.001_0.01 | 0,001 | 0,01 | 4.480 | Ngưỡng support cao hơn một mức, để so sánh |
| fp_0.01_0.1 | 0,01 | 0,1 | 25 | Cấu hình của bản báo cáo trước, để đối chiếu |

### Các thí nghiệm và kết quả chính

| Mã | Câu hỏi | Kết quả |
|---|---|---|
| E1 | Ba thuật toán tốn bao nhiêu thời gian, bộ nhớ? | Cả ba cho cùng tập mục. Ở support 0,0005 (11.188 tập mục): FP-Growth 3,32 s, Apriori 9,43 s, ECLAT 23,68 s; ECLAT ít bộ nhớ nhất (51,4 MB so với 863 MB của Apriori) |
| E2 | Thời gian tăng thế nào khi dữ liệu lớn dần (10.000 đến 500.000 đơn)? | Tăng gần tuyến tính, độ dốc log-log 0,78 đến 1,04 |
| E3 | Chọn min_support, min_confidence nào? | 0,0005 và 0,01 theo NDCG@10 trên valid |
| E4 | Lai có tốt hơn đối chứng không? (test, 18.270 truy vấn, NDCG@10) | Random 0,0009; Top-Popular 0,0592; Luật thuần 0,0767; **Lai 0,0810**; Item-kNN 0,0904. Lai hơn Top-Popular 36,7% (khoảng tin cậy 95% của chênh lệch [0,0197; 0,0237]) nhưng thấp hơn Item-kNN 10,4%. Luật kích hoạt ở 90,2% truy vấn |
| E5 | Hàm điểm nào tốt nhất trong 6 biến thể? | Σ w(r): NDCG@10 valid 0,0795, test 0,0810 |
| E6 | Kết quả nhạy thế nào với vocabulary và max_len? | Vocabulary lớn hơn giảm tỷ lệ ngoài vocabulary (46,0% ở 1.000 xuống 9,4% ở 10.000); max_len 3 gần như bằng max_len 2 |
| E7 | Kết quả có ổn định khi đổi seed chia tập? | Qua 5 seed, Lai luôn hơn Top-Popular có ý nghĩa (chênh NDCG@10 0,0223 ± 0,0013) |
| E8 | Gợi ý sai ở đâu, có đa dạng không? | Gợi ý tập trung vào sản phẩm phổ biến (Coverage 4,4%, Gini 0,995), trong khi Item-kNN phủ 90,8% |
| E9 | API có đủ nhanh? (Docker, 50 người dùng đồng thời) | p95 5,0 ms, p99 7,2 ms, 0% lỗi; mục tiêu p95 dưới 100 ms |

Kết luận ngắn: luật kết hợp hơn rõ rệt cách gợi ý theo độ phổ biến và có lợi thế giải thích được từng gợi ý,
nhưng chưa vượt Item-kNN về độ chính xác.

## 5. Luồng trực tuyến: API Express

Mã ở `web/backend/src/`. Tất cả tham số (cổng, giới hạn, đường dẫn) ở `config.js`, đổi được bằng biến môi trường
(`web/.env.example`).

**Khi khởi động** (`server.js`, `app.js`):

1. Đọc cấu hình, mở `basketrec.db`. Thiếu tệp thì dừng ngay và báo đường dẫn.
2. Nạp danh mục sản phẩm, ngành hàng, quầy hàng và danh sách ảnh.
3. Nạp cấu hình luật mặc định (`ruleIndex.js`): đọc luật, dựng **chỉ mục ngược** ánh xạ mỗi sản phẩm tới các luật có
   nó trong tiền đề, đọc danh sách phổ biến. Mô hình đã nạp được giữ lại để chuyển cấu hình nhanh.
4. Phục vụ trên cùng cổng 8080: API ở `/api/v1`, tài liệu Swagger ở `/api/docs/`, ảnh ở `/images`, bản build giao
   diện React cho mọi đường dẫn còn lại.

**Một yêu cầu gợi ý** (`routes/recommend.js`, `ranker.js`):

```mermaid
sequenceDiagram
  participant UI as Giao diện
  participant API as POST /api/v1/recommend
  participant R as ranker.js
  UI->>API: { cart_items: [47209, 27966], top_n: 10 }
  API->>API: Kiểm tra bằng zod (tối đa 100 mã, top_n 1-50), bỏ mã trùng, tách mã không có trong danh mục
  API->>R: giỏ, chỉ mục ngược, danh sách phổ biến, hàm điểm
  R->>R: Lấy luật theo chỉ mục ngược, giữ luật có tiền đề nằm trọn trong giỏ, hệ quả chưa có trong giỏ, lift > 1
  R->>R: Cộng w(r) theo từng sản phẩm hệ quả, giữ luật mạnh nhất làm bằng chứng, xếp hạng
  R->>R: Thiếu thì lấp bằng sản phẩm phổ biến chưa có trong giỏ
  R-->>API: danh sách, fallback_used
  API-->>UI: recommendations[] (thông tin sản phẩm, score, source, evidence), fallback_used, config_id, unknown_items, latency_ms
```

Mã xếp hạng của web được viết giống hệt bộ gợi ý trong notebook. `web/tools/make_parity_cases.py` chạy chính mã
notebook trên 300 giỏ hàng và ghi kết quả mong đợi; kiểm thử `realdb.smoke.test.js` gọi API với cùng giỏ và so sánh
từng gợi ý, nên số liệu đánh giá ở Chương 4 đúng với hệ thống đang chạy.

**Các API:**

| Phương thức và đường dẫn | Dùng cho |
|---|---|
| GET /health, GET /stats | Tình trạng dịch vụ, cấu hình đang dùng, thống kê |
| GET /products, /products/popular, /products/:id | Duyệt theo ngành hàng, tìm theo tên, sản phẩm bán chạy, chi tiết |
| GET /departments, /aisles | Danh mục ngành hàng, quầy hàng |
| POST /recommend | Gợi ý cho giỏ hàng |
| GET /rules, /rules/graph | Tra cứu luật (lọc, sắp xếp, phân trang), đồ thị luật có lift cao nhất |
| GET /configs, POST /configs/:id/activate | Liệt kê và chuyển cấu hình luật đang phục vụ (giữ đến khi khởi động lại) |

Lỗi trả về theo một dạng chung `{ error: { code, message, details } }` với các mã 400, 404, 413, 415, 422, 500.

## 6. Luồng giao diện: React

Mã ở `web/frontend/src/`, tham số giao diện ở `config.js`. Hai khu tách riêng, mỗi khu có thanh trái của mình.

**Khu cửa hàng** (khách hàng):

- Thanh đầu trang: tên ứng dụng, ô tìm kiếm, liên kết "Quản trị", nút "Giỏ hàng" kèm số sản phẩm.
- Thanh trái: "Sản phẩm bán chạy" và 21 ngành hàng chia 5 nhóm (`DEPARTMENT_GROUPS`).
- Vùng giữa: lưới sản phẩm; mỗi thẻ có ảnh, tên, quầy hàng, số đơn đã mua (thay cho giá) và nút "Thêm vào giỏ".
- Cột phải (màn hình từ 1.280 px): 4 dòng đầu của giỏ và khung "Thường được mua cùng". Màn hình hẹp hơn thì cột
  này ẩn, nút "Giỏ hàng" mở trang `/cart`. Trên điện thoại, thanh trái thành trang phủ toàn màn hình.

**Khu quản trị** (`/admin/*`): "Luật kết hợp" (bảng luật và đồ thị mạng 40 luật), "Cấu hình luật" (xem và chuyển
cấu hình), "Tài liệu API".

```mermaid
flowchart TD
  H["Trang chủ / ngành hàng / tìm kiếm"] -->|Thêm vào giỏ| C["Giỏ hàng<br/>(localStorage, tối đa 100 sản phẩm)"]
  C -->|tập sản phẩm đổi, chờ 250 ms| R["POST /recommend"]
  R --> L["Khung Thường được mua cùng<br/>nhãn Theo luật / Phổ biến"]
  L -->|bấm Vì giỏ có...| X["Hộp thoại giải thích luật<br/>số đơn, confidence, lift"]
  L -->|bấm Thêm| C
  C -->|đổi số lượng 1-99| C
  A["Quản trị: Cấu hình luật"] -->|Dùng cấu hình này| P["POST /configs/:id/activate"]
  P -.->|lần gợi ý tiếp theo dùng luật mới| R
```

Những điểm cần biết khi sửa giao diện:

- **Giỏ hàng** (`hooks/useCart.jsx`) lưu trong trình duyệt, mỗi món có số lượng 1-99. Gợi ý chỉ phụ thuộc tập sản
  phẩm, nên đổi số lượng không gọi lại API.
- **Gợi ý** (`hooks/useRecommendations.js`) gộp các thay đổi liên tiếp trong 250 ms rồi mới gọi API. Trong lúc chờ,
  danh sách cũ vẫn hiện kèm "Đang cập nhật"; dòng "Vì giỏ có..." luôn ghi đúng giỏ đã sinh ra gợi ý đó.
- **Trạng thái:** mọi khối có trạng thái đang tải (khung xương), lỗi (thông báo và "Thử lại", bỏ dữ liệu cũ) và rỗng.
- **Màu:** xanh lá cho nút mua, xanh dương chỉ cho gợi ý theo luật.

Bản đồ tệp chính:

| Tệp | Vai trò |
|---|---|
| `App.jsx` | Định tuyến, khung chung (thanh đầu trang, thanh trái, nội dung) cho hai khu |
| `components/TopBar.jsx`, `CategoryNav.jsx`, `AdminNav.jsx` | Thanh đầu trang, thanh trái của cửa hàng và của quản trị |
| `components/ProductCard.jsx`, `ProductGrid.jsx`, `QuantityStepper.jsx` | Thẻ và lưới sản phẩm, bộ chọn số lượng |
| `components/CartRail.jsx`, `CartLine.jsx`, `pages/CartPage.jsx` | Cột giỏ bên phải, dòng giỏ hàng, trang Giỏ hàng |
| `components/RecommendationList.jsx`, `RuleExplainDialog.jsx` | Khung gợi ý, hộp thoại giải thích luật |
| `pages/HomePage.jsx`, `SearchPage.jsx`, `CreditsPage.jsx` | Trang chủ và ngành hàng, tìm kiếm, nguồn ảnh |
| `pages/AdminRulesPage.jsx`, `AdminConfigsPage.jsx` | Tra cứu luật, chuyển cấu hình |
| `api/client.js` | Mọi lời gọi API |

## 7. Đóng gói và chạy

- **Docker:** `web/Dockerfile` ba giai đoạn (build giao diện, cài thư viện backend, ảnh chạy với người dùng node và
  HEALTHCHECK). Ảnh `basketrec-web:1.0.0` chứa backend, bản build giao diện, kho luật và ảnh sản phẩm.
  - Build từ mã nguồn: `docker compose -f web/docker-compose.yml up -d --build`, mở `http://localhost:8080`.
  - Không cần mạng: `docker load -i basketrec-web.tar` rồi `docker run -d -p 8080:8080 basketrec-web:1.0.0`.
- **Phát triển:** `npm test && npm start` trong `web/backend`; `npm run dev` trong `web/frontend` (chuyển `/api` và
  `/images` sang backend).
- **Chạy lại thực nghiệm:** `powershell -File experiments/build_notebooks.ps1 -RunProfile full`, sau đó chạy lại
  `web/tools/make_parity_cases.py`.
- **Ảnh sản phẩm:** lấy từ Wikimedia Commons và Open Food Facts bằng `web/tools/fetch_images.py`; nguồn và giấy phép
  ghi trong `web/data/images/credits.json` và trang "Nguồn ảnh".

Lệnh đầy đủ xem [README](../README.md).

## 8. Kiểm thử

| Phần | Cách kiểm | Ở đâu |
|---|---|---|
| Thuật toán khai phá | Đối chiếu tập mục với mlxtend; cả ba thuật toán cho cùng kết quả | Notebook 01, mục 2-3 |
| API | 56 kiểm thử `node:test` + supertest: dữ liệu vào, mã lỗi, xếp hạng, cấu hình, phục vụ tệp tĩnh | `web/backend/test/` |
| Web khớp notebook | 300 giỏ hàng, so từng gợi ý và điểm (sai số 1e-9) | `realdb.smoke.test.js` |
| Độ trễ | Locust và kịch bản tuần tự trên container (E9) | Notebook 02 |
| Giao diện | Kiểm thử luồng bằng Playwright ở 1.440, 1.100 và 390 px | Mô tả trong Chương 5 của báo cáo |

## 9. Báo cáo khóa luận

Nguồn ở `report/src/` (Markdown mở rộng, mỗi chương một tệp). `report/tools/build_report.py` dựng tệp Word, lấy số
liệu tự động từ `experiments/results/summary.json`, bảng từ `experiments/results/tables/`, hình từ
`experiments/figures/` và `report/assets/`. `word_finalize.ps1` cập nhật mục lục và xuất PDF bằng Microsoft Word;
`check_report.py` kiểm tra số trang, hình, bảng, trích dẫn. Bản hiện tại: 155 trang.

| Chương | Nội dung |
|---|---|
| 1 | Bối cảnh, vấn đề, mục tiêu, câu hỏi nghiên cứu, phạm vi, phương pháp, đóng góp |
| 2 | Hệ khuyến nghị, phân tích giỏ hàng, luật kết hợp và độ đo, Apriori, FP-Growth, ECLAT, độ đo Top-N, nghiên cứu liên quan |
| 3 | Yêu cầu (FR01-FR09, NFR01-NFR06), đầu vào và đầu ra, kiến trúc, thiết kế dữ liệu, mô hình khai phá, xếp hạng và cơ chế lai, đối chứng, quy trình đánh giá |
| 4 | Thực nghiệm E1-E8, phân tích luật tiêu biểu, phân tích lỗi, thảo luận, mối đe dọa tính hợp lệ |
| 5 | Kiến trúc triển khai, cơ sở dữ liệu, API, giao diện, Docker, kiểm thử và E9 |
| 6 | Kết luận, mức độ đạt mục tiêu, hạn chế, hướng phát triển |

**Tài liệu bảo vệ.**

- `presentation/build_slides.js` dựng bộ slide 32 trang (`npm run build` trong `presentation/`). Lời thuyết trình nằm
  trong ghi chú từng slide và được xuất ra `docs/defense/presentation-script.md`.
- `presentation/record_demo.js` (`npm run demo`) quay video demo 4 phút 22 giây bằng Playwright trên notebook 03 và
  ứng dụng đang chạy, in phụ đề bằng ffmpeg. Nhóm lồng tiếng theo `docs/defense/demo-script.md`.
- `docs/defense/` còn có bộ câu hỏi phản biện dự kiến và mẫu ghi nhận góp ý.
- `docs/user-guide.md` được dựng thành `HuongDanSuDung.pdf` bằng `report/tools/build_guide.py`.

## 10. Giới hạn cần nhớ

- Dữ liệu không có giá; thẻ sản phẩm hiện số đơn có sản phẩm đó trong 80.000 đơn dev.
- Chỉ 5.000 sản phẩm phổ biến nhất có luật; sản phẩm khác vẫn mua được nhưng không kích hoạt luật.
- Gợi ý tập trung vào sản phẩm phổ biến (Coverage 4,4%); độ chính xác thấp hơn Item-kNN.
- Chuyển cấu hình luật áp dụng cho mọi người dùng và mất khi dịch vụ khởi động lại.
- Giỏ hàng chỉ lưu trong trình duyệt; hệ thống không có tài khoản người dùng hay đơn hàng thật.
