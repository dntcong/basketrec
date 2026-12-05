#! PHỤ LỤC

##! Phụ lục A. Cấu hình môi trường và hướng dẫn cài đặt, chạy lại thực nghiệm

Toàn bộ mã nguồn, dữ liệu, kết quả và báo cáo nằm trong một kho mã git. Cấu hình phần cứng và phiên bản thư viện của máy thực nghiệm ở @tbl:environment. Mọi lệnh dưới đây chạy từ thư mục gốc của kho mã trên Windows 11 (PowerShell hoặc Git Bash); trên Linux, đường dẫn .venv/Scripts thay bằng .venv/bin.

**Yêu cầu chung.** Python 3.12 và Git LFS để chạy thực nghiệm; Docker Desktop hoặc Docker Engine có Compose để chạy hệ thống; Node.js 24 chỉ cần khi phát triển giao diện hoặc dịch vụ. Sáu tệp CSV Instacart được lưu bằng Git LFS và tải về bằng lệnh git lfs pull.

**Chạy lại thực nghiệm Chương 4.** Tạo môi trường Python, cài thư viện theo experiments/requirements.txt rồi chạy notebook qua tệp lệnh build_notebooks.ps1. Chế độ quick chạy toàn bộ quy trình trên mẫu nhỏ trong vài phút để kiểm tra; chế độ full sinh lại đúng các bảng, hình và kho luật dùng trong báo cáo, mất khoảng 30 phút trên máy thực nghiệm.

```text
git lfs pull
python -m venv .venv
.venv/Scripts/python -m pip install -r experiments/requirements.txt
powershell -File experiments/build_notebooks.ps1 -RunProfile quick
powershell -File experiments/build_notebooks.ps1 -RunProfile full
.venv/Scripts/python web/tools/make_parity_cases.py
```

Kết quả được ghi vào experiments/results (bảng Markdown, CSV, summary.json chứa mọi số liệu báo cáo trích dẫn), experiments/figures (hình) và web/data/basketrec.db (kho luật). Mọi tham số nằm trong experiments/config.yaml; các seed 42, 43 và 44–47 cố định nên chạy lại cho cùng kết quả chất lượng, chỉ thời gian chạy dao động theo tải của máy. Lệnh cuối sinh lại ca kiểm thử đối chiếu giữa dịch vụ và notebook sau khi xuất lại kho luật.

**Chạy hệ thống BasketRec.** Cách thứ nhất build từ mã nguồn (cần mạng để tải thư viện khi build); cách thứ hai nạp tệp ảnh đã đóng gói, không cần mạng. Sau khi chạy, mở http://localhost:8080 để dùng giao diện và http://localhost:8080/api/docs/ để xem tài liệu API.

```text
docker compose -f web/docker-compose.yml up -d --build

docker load -i basketrec-web.tar
docker run -d --name basketrec -p 8080:8080 basketrec-web:1.0.0
```

**Đo lại độ trễ (E9).** Khi container đang chạy, notebook 02 gửi tải theo mục api_benchmark của experiments/config.yaml và gộp kết quả vào summary.json:

```text
powershell -File experiments/build_notebooks.ps1 -Notebooks 02_api_benchmark
```

**Kiểm thử và dựng lại báo cáo.** Bộ kiểm thử của dịch vụ chạy bằng npm test trong thư mục web/backend. Báo cáo được dựng từ các tệp Markdown trong report/src: công cụ build_report sinh tệp Word, word_finalize.ps1 dùng Microsoft Word cập nhật mục lục, danh mục hình, bảng và xuất PDF, check_report kiểm tra số trang, chú thích, tham chiếu và trích dẫn.

```text
cd web/backend && npm install && npm test
.venv/Scripts/python -m pip install -r requirements-report.txt
.venv/Scripts/python -m report.tools.build_report --out report/build/report.docx
```

##! Phụ lục B. Kết quả đầy đủ của lưới tham số

Phụ lục này bổ sung các bảng kết quả chưa trình bày đầy đủ trong Chương 4. Kết quả đầy đủ của các thí nghiệm còn lại đã nằm trong Chương 4: E1 ở @tbl:e1-itemset-check và @tbl:e1-mining (bảy mức support, ba thuật toán), E4 ở @tbl:e4-methods, @tbl:e4-bootstrap và @tbl:e4-rule-subset, E5 ở @tbl:e5-scoring (sáu hàm điểm), E6 ở @tbl:e6-sensitivity (bốn kích thước vocabulary, hai giá trị max_len), E7 ở @tbl:e7-stability (năm seed) và E8 ở @tbl:e8-basket-size, @tbl:e8-department, @tbl:e8-popularity.

@tbl:e2-scalability ghi thời gian và bộ nhớ của ba thuật toán ở từng cỡ dữ liệu của thí nghiệm E2, là số liệu dùng để vẽ @fig:scalability.

{{include: experiments/results/tables/e2_scalability.md}}

@tbl:e3-grid-full liệt kê kết quả của toàn bộ 35 cấu hình ngưỡng trong thí nghiệm E3 trên tập kiểm định, là cơ sở chọn cấu hình ở @tbl:selection. Các cấu hình có min_support từ 0,03 trở lên không sinh luật nào nên chất lượng bằng đúng Top-Popular, đúng như nhận xét về lưới ngưỡng của bản báo cáo trước.

{{include: experiments/results/tables/e3_grid_full.md}}

##! Phụ lục C. Mã nguồn chính

Phụ lục này trích nguyên văn các hàm cốt lõi từ mã nguồn: tiền xử lý dữ liệu (làm sạch, lấy mẫu, chia tập, kiểm tra rò rỉ, mã hóa), ba bước khai phá (Apriori, FP-Growth, sinh luật), độ đo dùng trong đánh giá và hàm recommend của dịch vụ web cài đặt @algo:recommend. Bộ gợi ý RuleRecommender của notebook cài đặt cùng thuật toán với hàm recommend và được đối chiếu với nó trên 300 giỏ hàng thật (ca TC14) nên không trích lại; ECLAT, các đối chứng và toàn bộ mã còn lại nằm trong notebook experiments/src/01_basketrec_experiments.py và thư mục web/backend/src.

{{include: report/src/snippets/code_preprocessing.md}}

{{include: report/src/snippets/code_encoding.md}}

{{include: report/src/snippets/code_apriori.md}}

{{include: report/src/snippets/code_fpgrowth.md}}

{{include: report/src/snippets/code_rules.md}}

{{include: report/src/snippets/code_metrics.md}}

{{include: report/src/snippets/code_ranker.md}}

##! Phụ lục D. Tài liệu API và hướng dẫn sử dụng giao diện

**Tài liệu API.** Đặc tả đầy đủ theo chuẩn OpenAPI 3.1 nằm trong web/backend/openapi.yaml, được phục vụ tại /api/openapi.json và hiển thị bằng Swagger UI tại /api/docs (@fig:swagger). @tbl:api-endpoints liệt kê các điểm cuối; @tbl:api-params bổ sung các tham số truy vấn của nhóm tra cứu.

Table: Tham số truy vấn của các điểm cuối tra cứu {#tbl:api-params widths=3.4,3.2,7.4 font=11}
| Điểm cuối | Tham số | Ý nghĩa |
|---|---|---|
| GET /products | q, department_id, aisle_id, page | Tìm theo một phần tên (tối đa 100 ký tự), lọc theo ngành hàng hoặc quầy hàng; 24 sản phẩm mỗi trang, sắp theo độ phổ biến |
| GET /products/popular | limit | Số sản phẩm phổ biến cần lấy, mặc định 10, tối đa 50 (trang chủ lấy 24) |
| GET /aisles | department_id | Lọc quầy hàng theo ngành hàng |
| GET /rules | q, min_lift, min_confidence, sort, page | Tìm luật theo tên sản phẩm ở tiền đề hoặc hệ quả; sort nhận lift, confidence hoặc support; 24 luật mỗi trang |
| GET /rules/graph | limit | Số luật một tiền đề có lift cao nhất, mặc định 40, tối đa 200 |
| POST /configs/{id}/activate | id | Mã cấu hình, ví dụ fp_0.0005_0.01; cấu hình được giữ đến khi dịch vụ khởi động lại |

**Hướng dẫn sử dụng giao diện.** Trang chủ hiển thị sản phẩm bán chạy; chọn ngành hàng ở thanh trái (chia thành năm nhóm) hoặc nhập tên vào ô tìm kiếm trên thanh đầu trang để thu hẹp danh sách. Bấm "Thêm vào giỏ" để đưa sản phẩm vào giỏ; nút chuyển thành bộ chọn số lượng, bấm dấu trừ khi số lượng là 1 để bỏ món khỏi giỏ. Trên màn hình rộng, cột phải hiển thị giỏ hàng và khung "Thường được mua cùng"; khung cập nhật ngay, gợi ý từ luật mang nhãn "Theo luật" kèm lift, gợi ý dự phòng mang nhãn "Phổ biến". Bấm dòng "Vì giỏ có ..." để mở hộp thoại giải thích luật; bấm "Thêm" ở một gợi ý để đưa sản phẩm đó vào giỏ. Nút "Giỏ hàng" trên thanh đầu trang mở trang Giỏ hàng với đủ các món, nút "Xóa" cho từng món và "Xóa hết" để làm trống giỏ. Giỏ hàng được lưu trong trình duyệt. Trên điện thoại, nút "Danh mục" mở danh sách ngành hàng phủ toàn màn hình (@fig:ui-phone). Liên kết "Quản trị" mở khu quản trị có thanh trái riêng: "Luật kết hợp" mở trang tra cứu luật, "Cấu hình luật" liệt kê các cấu hình trong kho luật và cho phép chuyển cấu hình đang phục vụ (@fig:ui-configs), "Về cửa hàng" quay lại cửa hàng. Trang "Nguồn ảnh" ghi tác giả, nguồn và giấy phép của từng ảnh.

![Giao diện trên điện thoại: trang chủ và trang Giỏ hàng có gợi ý](report/assets/screens/phone_shop_cart.png){#fig:ui-phone width=9.5}

@fig:ui-phone ghép hai màn hình ở độ rộng 390 px. Bên trái là trang chủ: thanh đầu trang có nút "Danh mục" mở danh sách ngành hàng, tên ứng dụng, nút "Giỏ hàng" kèm số sản phẩm đang có và ô tìm kiếm ở hàng thứ hai; sản phẩm xếp thành hai cột, mỗi thẻ gồm ảnh, tên, quầy hàng, số đơn đã mua và nút "Thêm vào giỏ" (FR04, FR05). Bên phải là trang Giỏ hàng với Organic Hass Avocado (số lượng 2) và Organic Raspberries, mỗi món có bộ chọn số lượng và nút "Xóa". Bên dưới, khung "Thường được mua cùng" ghi "10 gợi ý theo luật kết hợp"; mỗi gợi ý có nhãn "Theo luật", giá trị lift và dòng "Vì giỏ có…" để mở hộp thoại giải thích luật (FR06, FR07). Trên điện thoại, trang không có thanh cuộn ngang và các nút đủ lớn để bấm bằng ngón tay.

![Trang cấu hình luật](report/assets/screens/admin_configs.png){#fig:ui-configs width=15}

@fig:ui-configs là trang "Cấu hình luật" phục vụ FR03. Đầu trang cho biết cấu hình đang phục vụ gợi ý kèm liên kết quay lại cửa hàng. Mỗi cấu hình trong kho luật là một khối gồm mã cấu hình, một câu mô tả (ví dụ cấu hình được chọn theo NDCG@10 trên tập kiểm định, hay cấu hình của bản báo cáo trước) và bảng thông số: thuật toán, min_support, min_confidence, hàm điểm, số luật và dữ liệu khai phá. Cấu hình đang dùng mang nhãn "Đang dùng" và "Mặc định khi khởi động"; các cấu hình khác có nút "Dùng cấu hình này" để chuyển cấu hình phục vụ ngay, không cần khởi động lại dịch vụ. Lựa chọn áp dụng cho mọi người dùng cho đến khi dịch vụ khởi động lại, vì vậy trang dành cho quản trị viên khi trình diễn so sánh các cấu hình.

##! Phụ lục E. Danh sách 50 luật có lift cao nhất

@tbl:top50-rules liệt kê 50 luật có lift cao nhất của mô hình cuối, sắp giảm dần theo lift. Phần lớn là luật giữa các biến thể của cùng một dòng sản phẩm, như đã phân tích ở @sec:rule-analysis.

{{include: experiments/results/tables/top50_rules.md}}
