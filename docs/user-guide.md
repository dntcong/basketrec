# Hướng dẫn sử dụng BasketRec

**Đề tài 37:** Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp – Phân tích giỏ hàng

**Sinh viên:** Phạm Tấn Cường, Đặng Nguyễn Thành Công · **GVHD:** TS. Lê Thị Vĩnh Thanh

**Mã nguồn:** thư mục `SourceCode_Demo/SourceCode` của gói nộp (repo GitHub `BeatBlue/shopping_cart-analysis` để
riêng tư) · **Cập nhật:** 04/12/2026

Tài liệu hướng dẫn cài đặt môi trường, chuẩn bị dữ liệu, chạy lại thực nghiệm (chế độ quick và full), chạy ứng dụng
web bằng Docker và sử dụng các chức năng chính. Mục 9 chỉ rõ mỗi bảng, hình trong báo cáo được sinh ra từ ô notebook
hoặc tệp nào.

## 1. Thành phần mã nguồn

Trong gói nộp, thư mục `SourceCode_Demo/` gồm: `SourceCode/` (toàn bộ mã nguồn, không kèm dữ liệu gốc; cách tải dữ
liệu ở `SourceCode/Data/LinkData.txt`), `basketrec-web.tar` (ảnh Docker của ứng dụng, mục 5.2), tài liệu này và
`Demo.mp4` (video demo có phụ đề, phân cảnh ở `docs/defense/demo-script.md`).

| Thư mục, tệp | Nội dung |
|---|---|
| `Data/` | Sáu tệp CSV của Instacart (680 MB, lưu bằng Git LFS; gói nộp không kèm, xem mục 3) |
| `experiments/config.yaml` | Mọi tham số thực nghiệm: đường dẫn, seed, lưới ngưỡng, K, số lượt đo |
| `experiments/src/*.py` | Mã nguồn notebook dạng jupytext (đọc và so sánh thay đổi dễ hơn .ipynb) |
| `experiments/01_basketrec_experiments.ipynb` | Notebook chính E1–E8 đã chạy ở chế độ full, giữ nguyên output |
| `experiments/02_api_benchmark.ipynb` | Notebook E9 đo độ trễ API, đã chạy, giữ nguyên output |
| `experiments/03_colab_reproduce.ipynb` | Notebook tái lập cho Google Colab: kiểm chứng bảng, demo suy luận, chạy lại quy trình |
| `experiments/results/`, `experiments/figures/` | Bảng (CSV, Markdown), `summary.json`, kết quả từng truy vấn, hình của lần chạy full |
| `web/data/basketrec.db` | Kho luật SQLite (mô hình đã khai phá): danh mục, 3 cấu hình, luật, danh sách phổ biến |
| `web/backend/` | API Express 5, đặc tả OpenAPI, 56 ca kiểm thử tự động |
| `web/frontend/` | Giao diện React 19 + Vite |
| `web/Dockerfile`, `web/docker-compose.yml` | Đóng gói một container phục vụ cả API và giao diện ở cổng 8080 |
| `report/` | Nguồn báo cáo (Markdown mở rộng) và công cụ dựng tệp Word |
| `presentation/` | Script dựng bộ slide bảo vệ (`npm run build`) và quay video demo (`npm run demo`) |
| `docs/defense/` | Kịch bản thuyết trình, kịch bản demo, câu hỏi phản biện dự kiến, mẫu ghi nhận góp ý |

## 2. Yêu cầu môi trường

| Thành phần | Phiên bản đã kiểm thử | Dùng cho |
|---|---|---|
| Hệ điều hành | Windows 11 (build 10.0.26200) | Mọi bước; Linux, macOS dùng lệnh ở mục 4.4 |
| Python | 3.12.10 | Notebook thực nghiệm, công cụ báo cáo |
| Git, Git LFS | Git LFS 3.7.1 | Tải mã nguồn và dữ liệu |
| Docker Desktop | 29.6.2 | Chạy ứng dụng web, đo độ trễ E9 |
| Node.js | 24 (ảnh Docker dùng node:24.22.2) | Chỉ cần khi phát triển giao diện, API ngoài Docker |
| Microsoft Word | Microsoft 365 | Chỉ cần khi dựng lại tệp báo cáo |

Phần cứng của máy thực nghiệm: Intel Core i7-11700 (8 nhân, 16 luồng), RAM 63,8 GB, SSD NVMe. Không cần GPU. Thời
gian và bộ nhớ của E1, E2 phụ thuộc máy; các chỉ số chất lượng gợi ý không phụ thuộc máy vì seed cố định.

## 3. Dữ liệu

Bộ dữ liệu *The Instacart Online Grocery Shopping Dataset 2017* (Instacart, chỉ dùng cho học tập và nghiên cứu) gồm
3,4 triệu đơn hàng của hơn 200.000 khách hàng. Khóa luận dùng sáu tệp CSV, lưu trong repo bằng Git LFS:

| Tệp | Dung lượng | SHA-256 (16 ký tự đầu) |
|---|---|---|
| `orders.csv` | 104 MB | 92a60ced67ac33bd |
| `order_products__prior.csv` | 551 MB | 27b59dc9cf0d485f |
| `order_products__train.csv` | 24 MB | d27c4034883051c8 |
| `products.csv` | 2,1 MB | abc61fdd748003d2 |
| `aisles.csv` | 2,5 KB | 2c5f4677761907d3 |
| `departments.csv` | 270 B | e6829cea3da95ec2 |

**Cách tải.** Gói nộp không kèm dữ liệu; link tải ghi trong `SourceCode/Data/LinkData.txt`. Nguồn gốc là cuộc thi
*Instacart Market Basket Analysis* trên Kaggle, có cùng sáu tệp. Giải nén sáu tệp vào thư mục `Data/` và đối chiếu
SHA-256 với bảng trên (Windows: `Get-FileHash Data\*.csv`). Thành viên có quyền truy cập repo GitHub (riêng tư) tải
bằng `git lfs pull` (mục 4.1).

**Chuẩn bị dữ liệu.** Không cần xử lý tay. Notebook chính tự kiểm tra lược đồ, giá trị thiếu, dòng trùng; lấy mẫu
100.000 đơn với seed 42; chia tập theo mã đơn hàng; xác định 5.000 sản phẩm phổ biến từ dữ liệu khai phá và tách giỏ
quan sát, tập mục tiêu với seed 43 (mục 3.4, 3.5 của báo cáo).

## 4. Cài đặt và chạy lại thực nghiệm

### 4.1. Tải mã nguồn và dữ liệu

Từ gói nộp: dùng thư mục `SourceCode_Demo/SourceCode` làm thư mục gốc của dự án và chép sáu tệp CSV vào `Data/`
(mục 3). Các lệnh ở những mục sau đều chạy từ thư mục này.

Thành viên có quyền truy cập repo GitHub (riêng tư):

```bash
git clone https://github.com/BeatBlue/shopping_cart-analysis.git
cd shopping_cart-analysis
git lfs install
git lfs pull
```

### 4.2. Môi trường Python

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r experiments/requirements.txt      # Windows
# Linux, macOS: .venv/bin/python -m pip install -r experiments/requirements.txt
```

### 4.3. Chạy notebook (Windows, PowerShell)

| Lệnh | Thời gian | Kết quả |
|---|---|---|
| `powershell -File experiments/build_notebooks.ps1 -RunProfile quick` | khoảng 1 phút | `experiments/01_basketrec_experiments.quick.ipynb`, `experiments/results/quick/`, `experiments/figures/quick/` |
| `powershell -File experiments/build_notebooks.ps1 -RunProfile full` | khoảng 30 phút | `experiments/01_basketrec_experiments.ipynb`, `experiments/results/`, `experiments/figures/`, `web/data/basketrec.db` |
| `powershell -File experiments/build_notebooks.ps1 -Notebooks 02_api_benchmark` | khoảng 7 phút | `experiments/02_api_benchmark.ipynb`; mục `e9` trong `summary.json`; Hình 5.9, 5.10 |
| `powershell -File experiments/build_notebooks.ps1 -Notebooks 03_colab_reproduce` | khoảng 1–2 phút | `experiments/03_colab_reproduce.ipynb` (gồm một lần chạy quick) |

Chế độ quick dùng mẫu 20.000 đơn và lưới rút gọn để kiểm tra toàn bộ quy trình; số liệu khác báo cáo. Chế độ quick
ghi vào tệp notebook riêng nên không đè notebook full đã nộp. Chế độ full sinh lại đúng các bảng, hình và kho luật của
báo cáo; chất lượng gợi ý trùng khớp vì seed cố định, chỉ thời gian chạy dao động theo tải máy.

Notebook E9 đo dịch vụ đang chạy trong container, nên cần khởi động ứng dụng trước (mục 5.1). Sau khi chạy lại chế độ
full (kho luật mới), sinh lại ca kiểm thử đối chiếu web – notebook:
`.venv/Scripts/python web/tools/make_parity_cases.py`.

### 4.4. Lệnh tương đương trên Linux, macOS

```bash
cd experiments
export BASKETREC_PROFILE=quick            # hoặc full
../.venv/bin/python -m jupytext --to ipynb --output 01_basketrec_experiments.quick.ipynb src/01_basketrec_experiments.py
../.venv/bin/python -m jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=-1 01_basketrec_experiments.quick.ipynb
```

Ở chế độ full, đặt tên tệp đầu ra là `01_basketrec_experiments.ipynb`.

### 4.5. Notebook trên Google Colab

1. Vào https://colab.research.google.com, chọn File > Upload notebook, chọn
   `SourceCode/experiments/03_colab_reproduce.ipynb`. Notebook đã lưu sẵn output nên xem được ngay mà không cần chạy.
2. Để chạy lại: nén thư mục `SourceCode` thành tệp `.zip` (chuột phải > Nén thành tệp ZIP), kéo tệp zip vào bảng Files
   (biểu tượng thư mục ở cột trái của Colab), chờ tải lên xong.
3. Chọn Runtime > Run all. Notebook tự giải nén mã nguồn, cài thư viện đúng phiên bản và chạy ba phần:

- **Phần A** tính lại Bảng 4.10, Bảng 4.11 và các thống kê tập mục tiêu ở mục 4.5.1 từ kết quả từng truy vấn của lần
  chạy full, rồi kiểm tra trùng khớp với bảng trong báo cáo (không cần dữ liệu gốc).
- **Phần B** nạp kho luật `basketrec.db`, chạy bộ gợi ý trên các giỏ của Bảng 4.20, hiển thị giỏ đầu vào, 10 gợi ý
  kèm luật giải thích và sản phẩm khách thực sự mua (nhãn thật); có ô để thử giỏ hàng tùy ý.
- **Phần C** chạy lại toàn bộ quy trình ở chế độ quick (đặt `RUN_FULL = True` để chạy full). Phần này cần sáu tệp CSV
  trong `Data/` (mục 3); chưa có dữ liệu thì notebook bỏ qua Phần C và báo cách tải.

Nếu Colab báo cần khởi động lại sau khi cài thư viện, chọn Runtime > Restart session rồi chạy lại từ ô đầu.

## 5. Chạy ứng dụng web

### 5.1. Docker, build từ mã nguồn

```bash
docker compose -f web/docker-compose.yml up -d --build
```

Mở http://localhost:8080. Tài liệu API (Swagger UI) ở http://localhost:8080/api/docs/. Đổi cổng ngoài bằng biến
`APP_PORT`, ví dụ `APP_PORT=9090 docker compose -f web/docker-compose.yml up -d`. Dừng: `docker compose -f
web/docker-compose.yml down`.

### 5.2. Docker, không cần mạng (tệp ảnh đóng gói)

Gói nộp kèm `basketrec-web.tar` (108 MB, SHA-256 `3d1e3029ab27e897a2104c1136f01b4467a0b09715072a58b95d56866c1d706e`):

```bash
docker load -i basketrec-web.tar
docker run -d --name basketrec -p 8080:8080 basketrec-web:1.0.0
```

### 5.3. Kiểm tra dịch vụ

`curl http://127.0.0.1:8080/api/v1/health` trả về `{"status":"ok", ...}` kèm cấu hình đang phục vụ và số luật. Nếu
thiếu kho luật, container dừng ngay và ghi rõ đường dẫn tệp còn thiếu. Ví dụ gọi API gợi ý cho giỏ gồm Organic Hass
Avocado (47209) và Organic Raspberries (27966):

```bash
curl -X POST http://127.0.0.1:8080/api/v1/recommend -H "Content-Type: application/json" \
  -d '{"cart_items": [47209, 27966], "top_n": 5}'
```

Phản hồi gồm danh sách gợi ý (mã, tên, điểm, nguồn `rule` hoặc `popular`, luật bằng chứng với support, confidence,
lift), cờ `fallback_used` và mã cấu hình đang phục vụ.

### 5.4. Chế độ phát triển (không dùng Docker)

```bash
cd web/backend && npm ci && npm test && npm start        # API ở cổng 8080
cd web/frontend && npm ci && npm run dev                 # giao diện, chuyển /api và /images sang backend
```

Sau `npm run build` trong `web/frontend`, backend phục vụ luôn giao diện ở cổng 8080 như bản Docker. Biến môi trường
của backend mô tả trong `web/.env.example`.

## 6. Sử dụng các chức năng chính

![Cửa hàng với giỏ hàng và khung "Thường được mua cùng"](report/assets/screens/shop_cart.png)

1. **Tìm và thêm sản phẩm.** Trang chủ hiện sản phẩm bán chạy. Chọn ngành hàng ở thanh trái hoặc gõ tên vào ô "Tìm
   sản phẩm" (ví dụ "yogurt"). Bấm "Thêm vào giỏ"; nút chuyển thành bộ chọn số lượng.
2. **Xem gợi ý.** Cột phải hiện giỏ hàng và khung "Thường được mua cùng", cập nhật ngay khi giỏ thay đổi. Gợi ý từ luật
   mang nhãn "Theo luật" kèm lift; khi giỏ trống hoặc không khớp luật, gợi ý dự phòng mang nhãn "Phổ biến".
3. **Xem giải thích.** Bấm dòng "Vì giỏ có ..." dưới một gợi ý để mở hộp thoại giải thích: luật X → Y cùng support,
   confidence, lift và ý nghĩa của từng chỉ số. Bấm "Thêm" để đưa gợi ý vào giỏ.
4. **Trang Giỏ hàng.** Nút "Giỏ hàng" trên thanh đầu trang mở danh sách đầy đủ, đổi số lượng, "Xóa" từng món hoặc
   "Xóa hết". Giỏ hàng được lưu trong trình duyệt.
5. **Tra cứu luật.** Liên kết "Quản trị" > "Luật kết hợp": bảng luật lọc theo tên sản phẩm, lift tối thiểu, sắp xếp
   theo lift, confidence hoặc support, kèm mạng các luật có lift cao nhất.
6. **Đổi cấu hình luật.** "Quản trị" > "Cấu hình luật" liệt kê ba cấu hình trong kho. Bấm "Dùng cấu hình này" để đổi
   cấu hình phục vụ ngay, không cần khởi động lại; ví dụ chuyển sang cấu hình min_support 0,01 (25 luật) thì cùng giỏ
   hàng chỉ còn 3 gợi ý theo luật. Lựa chọn giữ đến khi dịch vụ khởi động lại.

![Hộp thoại giải thích luật](report/assets/screens/explain_dialog.png)

![Trang cấu hình luật](report/assets/screens/admin_configs.png)

## 7. Kiểm thử

| Lệnh | Kiểm tra |
|---|---|
| `cd web/backend && npm test` | 56 ca kiểm thử API, gồm đối chiếu 300 giỏ hàng thật với kết quả của notebook |
| `cd web/frontend && npm run build` | Build giao diện không lỗi |
| `.venv/Scripts/python -m pytest report/tools/tests` | Công cụ dựng báo cáo, bảng đối chiếu nguồn |
| Notebook 01 | Các ô `assert` kiểm chứng ba thuật toán cho cùng tập mục phổ biến, khớp mlxtend, độ đo và bootstrap trên ví dụ tính tay |
| Notebook 03, Phần A, B | Bảng 4.10, 4.11 và Bảng 4.20 tính lại trùng với báo cáo |

## 8. Dựng lại báo cáo (Windows, cần Microsoft Word)

```powershell
.venv/Scripts/python -m pip install -r requirements-report.txt
.venv/Scripts/python -m report.tools.build_report --out report/build/report.docx
powershell -File report/tools/word_finalize.ps1 -InputDocx report/build/report.docx `
  -OutputDocx 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.docx -OutputPdf 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.pdf
.venv/Scripts/python -m report.tools.check_report --docx 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.docx `
  --pdf 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.pdf --manifest report/build/report.manifest.json --min-pages 80
```

Số liệu trong văn bản lấy tự động từ `experiments/results/summary.json`; bảng, hình nhúng từ `experiments/results/tables`
và `experiments/figures`. Vì vậy sau khi chạy lại thực nghiệm chỉ cần dựng lại báo cáo, không sửa số bằng tay.

## 9. Bảng, hình trong báo cáo và nguồn sinh ra

Số ô "In [n]" là số thứ tự thực thi hiển thị trong notebook đã nộp. Hình sơ đồ, minh họa khái niệm được vẽ bằng công
cụ trong `report/tools`; bảng "Soạn trong ..." là bảng nội dung viết trực tiếp trong nguồn báo cáo. Ba con số |H| trung
bình 1,62, tỷ lệ 65,1% và trần Precision@10 0,162 ở mục 4.5.1 được tính từ `experiments/results/per_query_test.parquet`
(notebook 03, Phần A).

<div class="source-map">

<!-- source-map:start -->
| Bảng/Hình | Nội dung | Tệp trong repo | Sinh ra từ |
|---|---|---|---|
| Hình 1.1 | Minh họa gợi ý bán chéo theo giỏ hàng kèm luật giải thích | `report/assets/concepts/basket_example.png` | report/tools/concept_figures.py, hàm basket_example |
| Hình 1.2 | Phát biểu bài toán: từ giỏ hàng B đến danh sách Top-N | `report/assets/diagrams/problem_io.png` | report/tools/flow_figures.py, hàm problem_io |
| Bảng 1.1 | Liên kết mục tiêu, câu hỏi nghiên cứu và thí nghiệm | `report/src/ch1.md` | Soạn trong report/src/ch1.md |
| Hình 1.3 | Quy trình nghiên cứu của khóa luận | `report/assets/diagrams/research_process.png` | report/tools/flow_figures.py, hàm research_process |
| Hình 2.1 | Quy trình khám phá tri thức trong cơ sở dữ liệu (theo Fayyad và cộng… | `report/assets/diagrams/kdd_process.png` | report/tools/flow_figures.py, hàm kdd_process |
| Hình 2.2 | Phân loại các nhóm phương pháp khuyến nghị | `report/assets/diagrams/recsys_taxonomy.png` | report/diagrams/recsys_taxonomy.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 2.1 | So sánh các nhóm phương pháp khuyến nghị | `report/src/ch2.md` | Soạn trong report/src/ch2.md |
| Bảng 2.2 | Cơ sở dữ liệu giao dịch ví dụ (N = 6) | `report/src/ch2.md` | Soạn trong report/src/ch2.md |
| Bảng 2.3 | Tính các độ đo cho một số luật trên dữ liệu ví dụ | `report/src/ch2.md` | Soạn trong report/src/ch2.md |
| Bảng 2.4 | Tổng hợp các độ đo của luật kết hợp | `report/src/ch2.md` | Soạn trong report/src/ch2.md |
| Hình 2.3 | Dàn tập mục và cắt tỉa của Apriori trên dữ liệu ví dụ | `report/assets/concepts/itemset_lattice.png` | report/tools/concept_figures.py, hàm itemset_lattice |
| Hình 2.4 | Lưu đồ thuật toán Apriori | `report/assets/diagrams/apriori_flow.png` | report/diagrams/apriori_flow.puml (dựng bằng report/tools/render_diagrams.py) |
| Hình 2.5 | Các vòng của Apriori trên dữ liệu ví dụ | `report/assets/concepts/apriori_steps.png` | report/tools/concept_figures.py, hàm apriori_steps |
| Hình 2.6 | FP-tree và bảng header của dữ liệu ví dụ | `report/assets/concepts/fp_tree.png` | report/tools/concept_figures.py, hàm fp_tree |
| Hình 2.7 | Cơ sở mẫu điều kiện và cây FP điều kiện của mục Bơ | `report/assets/concepts/conditional_tree.png` | report/tools/concept_figures.py, hàm conditional_tree |
| Hình 2.8 | Biểu diễn dọc (tidset) và phép giao trong ECLAT | `report/assets/concepts/eclat_tidsets.png` | report/tools/concept_figures.py, hàm eclat_tidsets |
| Bảng 2.5 | So sánh ba thuật toán Apriori, FP-Growth và ECLAT | `report/src/ch2.md` | Soạn trong report/src/ch2.md |
| Hình 2.9 | Ví dụ tính các độ đo xếp hạng tại K = 5 | `report/assets/concepts/ranking_metrics_example.png` | report/tools/concept_figures.py, hàm ranking_metrics_example |
| Bảng 2.6 | So sánh các nghiên cứu liên quan | `report/src/ch2.md` | Soạn trong report/src/ch2.md |
| Bảng 2.7 | Công cụ và phiên bản sử dụng | `report/src/ch2.md` | Soạn trong report/src/ch2.md |
| Hình 2.10 | Kiến trúc khách – chủ của BasketRec | `report/assets/diagrams/client_server.png` | report/diagrams/client_server.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 3.1 | Danh sách yêu cầu chức năng | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Hình 3.1 | Sơ đồ use case của BasketRec | `report/assets/diagrams/use_case.png` | report/diagrams/use_case.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 3.2 | Đặc tả use case UC01 – Nhận gợi ý cho giỏ hàng | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Bảng 3.3 | Đặc tả use case UC02 – Chuyển cấu hình luật đang phục vụ | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Bảng 3.4 | Danh sách yêu cầu phi chức năng | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Bảng 3.5 | Các trường dữ liệu của yêu cầu | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Bảng 3.6 | Các trường dữ liệu của phản hồi | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Hình 3.2 | Kiến trúc hai giai đoạn ngoại tuyến – trực tuyến của BasketRec | `report/assets/diagrams/two_stage_architecture.png` | report/tools/flow_figures.py, hàm two_stage_architecture |
| Hình 3.3 | Chỉ mục ngược từ sản phẩm đến luật và ví dụ truy vấn | `report/assets/diagrams/inverted_index.png` | report/tools/flow_figures.py, hàm inverted_index |
| Hình 3.4 | Sơ đồ tuần tự xử lý một yêu cầu gợi ý | `report/assets/diagrams/recommend_sequence.png` | report/diagrams/recommend_sequence.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 3.7 | Mô tả các tệp dữ liệu Instacart | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Hình 3.5 | Sơ đồ chia dữ liệu train/validation/test và tách giỏ quan sát – tập m… | `report/assets/diagrams/data_split.png` | report/tools/flow_figures.py, hàm data_split |
| Hình 3.6 | Lưu đồ tiền xử lý dữ liệu | `report/assets/diagrams/preprocessing_flow.png` | report/diagrams/preprocessing_flow.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 3.8 | Số đơn hàng và số dòng còn lại sau từng bước tiền xử lý | `experiments/results/tables/preprocessing_steps.md` | 01_basketrec_experiments.ipynb, mục Bảng cho báo cáo: môi trường, bộ dữ liệu gốc, mẫu nghiên cứu, các bước tiền xử lý, ô In [9] |
| Bảng 3.9 | Ví dụ xếp hạng với cơ chế lai trên dữ liệu ví dụ (N = 3) | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Hình 3.7 | Cơ chế lai: phần đầu từ luật, phần còn lại từ Top-Popular | `report/assets/diagrams/hybrid_fill.png` | report/tools/flow_figures.py, hàm hybrid_fill |
| Hình 3.8 | Lưu đồ thuật toán gợi ý | `report/assets/diagrams/recommend_flow.png` | report/diagrams/recommend_flow.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 3.10 | Các phương pháp gợi ý được so sánh | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Bảng 3.11 | Các nhóm chỉ số đánh giá BasketRec | `report/src/ch3.md` | Soạn trong report/src/ch3.md |
| Bảng 4.1 | Cấu hình môi trường thực nghiệm | `experiments/results/tables/environment.md` | 01_basketrec_experiments.ipynb, mục Bảng cho báo cáo: môi trường, bộ dữ liệu gốc, mẫu nghiên cứu, các bước tiền xử lý, ô In [9] |
| Bảng 4.2 | Thống kê bộ dữ liệu Instacart gốc | `experiments/results/tables/eda_full.md` | 01_basketrec_experiments.ipynb, mục 1. Dữ liệu và phân tích khám phá (mục 4.2), ô In [4] |
| Bảng 4.3 | Thống kê mẫu nghiên cứu sau khi lấy mẫu và lọc vocabulary | `experiments/results/tables/eda_sample.md` | 01_basketrec_experiments.ipynb, mục Giao dịch, vocabulary và mã hóa, ô In [8] |
| Hình 4.1 | Phân bố kích thước giỏ hàng trong dữ liệu khai phá | `experiments/figures/fig4_1_basket_size.png` | 01_basketrec_experiments.ipynb, mục Hình 4.1–4.4: phân bố kích thước giỏ, tần suất sản phẩm, sản phẩm và ngành hàng phổ biến, ô In [10] |
| Hình 4.2 | Phân bố tần suất sản phẩm trên thang log–log | `experiments/figures/fig4_2_product_frequency.png` | 01_basketrec_experiments.ipynb, mục Hình 4.1–4.4: phân bố kích thước giỏ, tần suất sản phẩm, sản phẩm và ngành hàng phổ biến, ô In [10] |
| Hình 4.3 | Hai mươi sản phẩm phổ biến nhất trong dữ liệu khai phá | `experiments/figures/fig4_3_top_products.png` | 01_basketrec_experiments.ipynb, mục Hình 4.1–4.4: phân bố kích thước giỏ, tần suất sản phẩm, sản phẩm và ngành hàng phổ biến, ô In [10] |
| Hình 4.4 | Tỷ lệ lượt mua theo ngành hàng trong dữ liệu khai phá | `experiments/figures/fig4_4_departments.png` | 01_basketrec_experiments.ipynb, mục Hình 4.1–4.4: phân bố kích thước giỏ, tần suất sản phẩm, sản phẩm và ngành hàng phổ biến, ô In [10] |
| Bảng 4.4 | Số tập mục phổ biến theo độ dài trên 80.000 giao dịch và kết quả so k… | `experiments/results/tables/e1_itemset_check.md` | 01_basketrec_experiments.ipynb, mục 3. Chi phí khai phá: E1, E2 (mục 4.4.1, 4.4.2), ô In [21] |
| Bảng 4.5 | Thiết kế các thí nghiệm | `report/src/ch4.md` | Soạn trong report/src/ch4.md |
| Bảng 4.6 | Không gian tham số của thí nghiệm | `report/src/ch4.md` | Soạn trong report/src/ch4.md |
| Bảng 4.7 | Thời gian khai phá và bộ nhớ đỉnh trên 80.000 giao dịch (trung vị của… | `experiments/results/tables/e1_mining.md` | 01_basketrec_experiments.ipynb, mục 3. Chi phí khai phá: E1, E2 (mục 4.4.1, 4.4.2), ô In [21] |
| Hình 4.5 | Thời gian khai phá theo min_support (trục tung thang log) | `experiments/figures/fig4_5_mining_time.png` | 01_basketrec_experiments.ipynb, mục Hình 4.5–4.6: thời gian và bộ nhớ theo min_support (trục tung thang log), ô In [23] |
| Hình 4.6 | Bộ nhớ đỉnh theo min_support (trục tung thang log) | `experiments/figures/fig4_6_mining_memory.png` | 01_basketrec_experiments.ipynb, mục Hình 4.5–4.6: thời gian và bộ nhớ theo min_support (trục tung thang log), ô In [23] |
| Hình 4.7 | Thời gian khai phá theo số giao dịch tại min_support = 0,002 | `experiments/figures/fig4_7_scalability.png` | 01_basketrec_experiments.ipynb, mục E2 – Khả năng mở rộng (mục 4.4.2), ô In [24] |
| Bảng 4.8 | NDCG@10 của Luật + lai trên tập kiểm định theo min_support (hàng) và… | `experiments/results/tables/e3_grid.md` | 01_basketrec_experiments.ipynb, mục Giai đoạn chọn tham số trên tập kiểm định, ô In [30] |
| Hình 4.8 | Số luật, RuleHitRate, coverage và NDCG@10 theo ngưỡng trên tập kiểm đ… | `experiments/figures/fig4_8_threshold_heatmaps.png` | 01_basketrec_experiments.ipynb, mục Hình 4.8: số luật, RuleHitRate, coverage và NDCG@10 theo ngưỡng, ô In [32] |
| Bảng 4.9 | Tham số được chọn theo NDCG@10 trên 9.112 truy vấn của tập kiểm định… | `experiments/results/tables/selection.md` | 01_basketrec_experiments.ipynb, mục Chọn hàm điểm và k của Item-kNN, ô In [33] |
| Bảng 4.10 | Chất lượng gợi ý trên 18.270 truy vấn của tập kiểm thử (giá trị tốt n… | `experiments/results/tables/e4_methods.md` | 01_basketrec_experiments.ipynb, mục Mô hình cuối và E4 trên tập kiểm thử (mục 4.5.1), ô In [34] |
| Hình 4.9 | Chất lượng gợi ý của các phương pháp trên tập kiểm thử | `experiments/figures/fig4_11_method_comparison.png` | 01_basketrec_experiments.ipynb, mục Hình 4.11: chất lượng gợi ý của các phương pháp, ô In [37] |
| Bảng 4.11 | Bootstrap ghép cặp (10.000 lần lấy mẫu lại) cho các khác biệt trên tậ… | `experiments/results/tables/e4_bootstrap.md` | 01_basketrec_experiments.ipynb, mục Mô hình cuối và E4 trên tập kiểm thử (mục 4.5.1), ô In [36] |
| Bảng 4.12 | Chất lượng gợi ý trên tập con 16.483 truy vấn có luật được kích hoạt… | `experiments/results/tables/e4_rule_subset.md` | 01_basketrec_experiments.ipynb, mục Mô hình cuối và E4 trên tập kiểm thử (mục 4.5.1), ô In [35] |
| Bảng 4.13 | So sánh sáu hàm điểm trên cùng tập luật (giá trị tốt nhất mỗi cột in… | `experiments/results/tables/e5_scoring.md` | 01_basketrec_experiments.ipynb, mục E5 – Ablation hàm điểm (mục 4.5.2), ô In [38] |
| Hình 4.10 | So sánh các hàm điểm trên tập kiểm định và tập kiểm thử | `experiments/figures/fig4_13_scoring_ablation.png` | 01_basketrec_experiments.ipynb, mục E5 – Ablation hàm điểm (mục 4.5.2), ô In [38] |
| Bảng 4.14 | Ảnh hưởng của kích thước vocabulary M và max_len trên tập kiểm định (… | `experiments/results/tables/e6_sensitivity.md` | 01_basketrec_experiments.ipynb, mục E6 – Độ nhạy theo kích thước vocabulary và max_len (tập kiểm định), ô In [40] |
| Hình 4.11 | Ảnh hưởng của kích thước vocabulary và max_len | `experiments/figures/fig4_14_sensitivity.png` | 01_basketrec_experiments.ipynb, mục E6 – Độ nhạy theo kích thước vocabulary và max_len (tập kiểm định), ô In [40] |
| Bảng 4.15 | Trung bình ± độ lệch chuẩn qua 5 seed chia dữ liệu trên tập kiểm thử;… | `experiments/results/tables/e7_stability.md` | 01_basketrec_experiments.ipynb, mục E7 – Độ ổn định theo seed chia dữ liệu, ô In [41] |
| Bảng 4.16 | 10 luật có lift cao nhất của mô hình cuối | `experiments/results/tables/top10_lift.md` | 01_basketrec_experiments.ipynb, mục Trực quan hóa tập luật của mô hình cuối (mục 4.7), ô In [45] |
| Hình 4.12 | Phân bố support và confidence của các luật, tô màu theo lift | `experiments/figures/fig4_9_rule_scatter.png` | 01_basketrec_experiments.ipynb, mục Trực quan hóa tập luật của mô hình cuối (mục 4.7), ô In [45] |
| Hình 4.13 | Đồ thị mạng các luật có lift cao nhất | `experiments/figures/fig4_10_rule_network.png` | 01_basketrec_experiments.ipynb, mục Trực quan hóa tập luật của mô hình cuối (mục 4.7), ô In [46] |
| Bảng 4.17 | NDCG@10 theo kích thước giỏ quan sát trên tập kiểm thử (RuleHitRate c… | `experiments/results/tables/e8_basket_size.md` | 01_basketrec_experiments.ipynb, mục E8 – Phân tích theo nhóm truy vấn và độ thiên lệch về sản phẩm phổ biến (tập kiểm thử), ô In [42] |
| Hình 4.14 | Chất lượng gợi ý theo kích thước giỏ quan sát | `experiments/figures/fig4_12_by_basket_size.png` | 01_basketrec_experiments.ipynb, mục Hình 4.12: chất lượng gợi ý theo kích thước giỏ quan sát, ô In [43] |
| Bảng 4.18 | Tỷ lệ sản phẩm mục tiêu nằm trong 10 gợi ý đầu theo ngành hàng của sả… | `experiments/results/tables/e8_department.md` | 01_basketrec_experiments.ipynb, mục E8 – Phân tích theo nhóm truy vấn và độ thiên lệch về sản phẩm phổ biến (tập kiểm thử), ô In [42] |
| Bảng 4.19 | Độ thiên lệch về sản phẩm phổ biến và tỷ lệ sản phẩm mục tiêu nằm tro… | `experiments/results/tables/e8_popularity.md` | 01_basketrec_experiments.ipynb, mục E8 – Phân tích theo nhóm truy vấn và độ thiên lệch về sản phẩm phổ biến (tập kiểm thử), ô In [42] |
| Bảng 4.20 | Một số truy vấn ví dụ trên tập kiểm thử (sản phẩm đúng in đậm; † là g… | `experiments/results/tables/e8_examples.md` | 01_basketrec_experiments.ipynb, mục Truy vấn ví dụ, ô In [44] |
| Hình 5.1 | Kiến trúc triển khai của BasketRec trong một container Docker | `report/assets/diagrams/deployment.png` | report/diagrams/deployment.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 5.1 | Các thành phần của hệ thống BasketRec | `report/src/ch5.md` | Soạn trong report/src/ch5.md |
| Bảng 5.2 | Các mô-đun của dịch vụ gợi ý | `report/src/ch5.md` | Soạn trong report/src/ch5.md |
| Hình 5.2 | Lược đồ cơ sở dữ liệu của kho luật | `report/assets/diagrams/database_schema.png` | report/diagrams/database_schema.puml (dựng bằng report/tools/render_diagrams.py) |
| Bảng 5.3 | Các điểm cuối của API BasketRec | `report/src/ch5.md` | Soạn trong report/src/ch5.md |
| Hình 5.3 | Tài liệu API tự động bằng Swagger UI | `report/assets/screens/swagger.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Bảng 5.4 | Mã lỗi của API | `report/src/ch5.md` | Soạn trong report/src/ch5.md |
| Hình 5.4 | Trang chủ khi giỏ hàng trống | `report/assets/screens/shop_empty.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Hình 5.5 | Tìm kiếm sản phẩm theo tên | `report/assets/screens/search.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Hình 5.6 | Giỏ hàng và khung gợi ý theo luật | `report/assets/screens/shop_cart.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Hình 5.7 | Hộp thoại giải thích luật của một gợi ý | `report/assets/screens/explain_dialog.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Hình 5.8 | Trang quản trị luật kết hợp | `report/assets/screens/admin_rules.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Bảng 5.5 | Các giai đoạn build ảnh Docker | `report/src/ch5.md` | Soạn trong report/src/ch5.md |
| Bảng 5.6 | Các ca kiểm thử chức năng chính của API | `report/src/ch5.md` | Soạn trong report/src/ch5.md |
| Bảng 5.7 | Độ trễ và thông lượng của API gợi ý (cấu hình fp_0.0005_0.01, 10 gợi… | `experiments/results/tables/e9_latency.md` | 02_api_benchmark.ipynb, mục 4. Tổng hợp và kiểm tra định luật Little, ô In [8] |
| Hình 5.9 | Phân bố độ trễ phía máy khách của API gợi ý | `experiments/figures/fig5_9_latency_hist.png` | 02_api_benchmark.ipynb, mục 5. Hình 5.9 và 5.10, ô In [9] |
| Hình 5.10 | Độ trễ p95 theo số người dùng đồng thời | `experiments/figures/fig5_10_p95_by_users.png` | 02_api_benchmark.ipynb, mục 5. Hình 5.9 và 5.10, ô In [10] |
| Bảng 6.1 | Mức độ đạt mục tiêu của khóa luận | `report/src/ch6.md` | Soạn trong report/src/ch6.md |
| Bảng B.1 | Thời gian khai phá và bộ nhớ đỉnh theo số giao dịch tại min_support =… | `experiments/results/tables/e2_scalability.md` | 01_basketrec_experiments.ipynb, mục E2 – Khả năng mở rộng (mục 4.4.2), ô In [24] |
| Bảng B.2 | Kết quả đầy đủ của lưới ngưỡng E3 trên tập kiểm định (Luật + lai, hàm… | `experiments/results/tables/e3_grid_full.md` | 01_basketrec_experiments.ipynb, mục Giai đoạn chọn tham số trên tập kiểm định, ô In [31] |
| Bảng D.1 | Tham số truy vấn của các điểm cuối tra cứu | `report/src/appendix.md` | Soạn trong report/src/appendix.md |
| Hình D.1 | Giao diện trên điện thoại: trang chủ và trang Giỏ hàng có gợi ý | `report/assets/screens/phone_shop_cart.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Hình D.2 | Trang cấu hình luật | `report/assets/screens/admin_configs.png` | Ảnh chụp ứng dụng web BasketRec đang chạy (Playwright) |
| Bảng E.1 | 50 luật có lift cao nhất của mô hình cuối | `experiments/results/tables/top50_rules.md` | 01_basketrec_experiments.ipynb, mục Trực quan hóa tập luật của mô hình cuối (mục 4.7), ô In [45] |
<!-- source-map:end -->

</div>

## 10. Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Notebook báo lỗi đọc CSV, tệp trong `Data/` chỉ vài trăm byte hoặc chưa có | Dữ liệu chưa tải về: tải theo mục 3 (trong repo đã clone: chạy `git lfs pull`) |
| PowerShell chặn chạy tệp .ps1 | Chạy `powershell -ExecutionPolicy Bypass -File ...` |
| Cổng 8080 đã bị dùng | Đổi cổng ngoài: `APP_PORT=9090` (compose) hoặc `-p 9090:8080` (docker run) |
| Độ trễ đo qua `localhost` cao bất thường trên Docker Desktop | Dùng `127.0.0.1`; tên `localhost` đi qua IPv6 và cộng thêm khoảng 40 ms mỗi yêu cầu |
| Container dừng ngay khi khởi động | Thiếu kho luật `web/data/basketrec.db`; xem dòng lỗi bằng `docker logs basketrec` |
| Colab báo xung đột phiên bản thư viện | Runtime > Restart session, chạy lại từ ô đầu |
