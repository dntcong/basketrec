# XÂY DỰNG VÀ KIỂM THỬ HỆ THỐNG BASKETREC {#sec:system}

Chương này trình bày việc hiện thực hóa BasketRec theo phương pháp ở Chương 3 và cấu hình được chọn ở Chương 4: kiến trúc triển khai, cơ sở dữ liệu, API, giao diện, đóng gói Docker và kết quả kiểm thử chức năng, hiệu năng.

## Kiến trúc hệ thống triển khai {#sec:deployment-architecture}

BasketRec tách thành hai giai đoạn như thiết kế ở @sec:architecture. Giai đoạn ngoại tuyến là notebook Python khai phá luật trên tập dev và xuất kho luật SQLite. Giai đoạn trực tuyến là một tiến trình Node.js chạy Express, phục vụ trên cùng cổng 8080 cả API REST, bản build giao diện React và ảnh sản phẩm (@fig:deployment). Cách gộp này giúp hệ thống chỉ cần một container, không phát sinh cấu hình CORS hay máy chủ web riêng.

![Kiến trúc triển khai của BasketRec trong một container Docker](report/assets/diagrams/deployment.png){#fig:deployment width=12.5}

Khi khởi động, dịch vụ mở kho luật ở chế độ chỉ đọc, nạp luật của cấu hình mặc định vào chỉ mục ngược @eq:inverted-index và giữ danh sách sản phẩm phổ biến trong bộ nhớ. Cấu hình khác chỉ được nạp khi quản trị viên kích hoạt lần đầu, sau đó được giữ trong bộ nhớ đệm để các lần chuyển sau không phải đọc lại đĩa. Cấu hình đang phục vụ là trạng thái trong bộ nhớ: khởi động lại thì dịch vụ quay về cấu hình mặc định, phù hợp với kho luật chỉ đọc. @tbl:components mô tả các thành phần của hệ thống.

Table: Các thành phần của hệ thống BasketRec {#tbl:components widths=2.8,2.6,5.0,3.6 font=11}
| Thành phần | Công nghệ | Chức năng | Đầu vào / đầu ra |
|---|---|---|---|
| Notebook thực nghiệm | Python, pandas, mlxtend | Tiền xử lý, khai phá luật bằng ba thuật toán tự cài đặt, đánh giá E1–E8, xuất kho luật | Sáu tệp CSV Instacart / bảng, hình, kho luật SQLite |
| Kho luật | SQLite | Lưu danh mục, cấu hình khai phá, luật và danh sách phổ biến của từng cấu hình | Ghi một lần bởi notebook / đọc bởi dịch vụ |
| Dịch vụ gợi ý | Node.js, Express | API REST, chỉ mục ngược luật, xếp hạng theo @algo:recommend, phục vụ giao diện và ảnh | Yêu cầu HTTP JSON / phản hồi JSON, tệp tĩnh |
| Giao diện | React, Vite | Cửa hàng mô phỏng có giỏ hàng, khung gợi ý kèm giải thích, trang quản trị luật và cấu hình | Thao tác người dùng / lời gọi API |
| Notebook đo độ trễ | Python, Locust | Thí nghiệm E9 trên container đang chạy | Giỏ hàng thật của tập kiểm thử / bảng, hình độ trễ |
| Container | Docker | Đóng gói dịch vụ, bản build giao diện, kho luật và ảnh thành một ảnh chạy được ở máy khác | Mã nguồn / ảnh basketrec-web:1.0.0 |

Mã nguồn được tổ chức theo hai giai đoạn trên (@code:source-tree). Mọi tham số của thực nghiệm nằm trong experiments/config.yaml; mọi giá trị mặc định của dịch vụ, kể cả các đường dẫn công khai như /api/v1 và /images, nằm trong một tệp cấu hình duy nhất (config.js), nên không có tham số nào được viết cứng trong mã xử lý. Bốn giá trị phụ thuộc môi trường chạy (cổng, tệp kho luật, thư mục giao diện và thư mục ảnh) ghi đè được bằng biến môi trường PORT, DB_PATH, STATIC_DIR và IMAGES_DIR.

Code: Cây thư mục mã nguồn chính {#code:source-tree}
```text
shopping_cart-analysis/
├── Data/                    sáu tệp CSV Instacart (Git LFS)
├── experiments/
│   ├── config.yaml          tham số của mọi thí nghiệm
│   ├── src/                 mã notebook 01, 02 dạng jupytext
│   ├── *.ipynb              notebook đã chạy kèm kết quả
│   ├── locustfile.py        kịch bản tải cho E9
│   └── results/, figures/   bảng, số liệu, hình của báo cáo
├── web/
│   ├── backend/src/         config, db, catalog, ruleIndex, ranker
│   ├── backend/test/        56 ca kiểm thử node:test, supertest
│   ├── frontend/src/        pages, components, hooks, api, styles
│   ├── data/                schema.sql, basketrec.db, images/
│   ├── tools/               lấy ảnh, sinh ca đối chiếu notebook
│   └── Dockerfile, docker-compose.yml
├── report/                  nguồn Markdown, công cụ dựng tệp Word
└── docs/                    thiết kế và kế hoạch thực hiện
```

Dịch vụ backend chia theo trách nhiệm (@tbl:backend-modules). Mỗi mô-đun nhỏ, có kiểm thử riêng và chỉ phụ thuộc vào cấu hình được truyền vào, nên có thể thay đổi một phần mà không ảnh hưởng phần khác.

Table: Các mô-đun của dịch vụ gợi ý {#tbl:backend-modules widths=3.4,10.6 font=11.5}
| Mô-đun | Trách nhiệm |
|---|---|
| config.js | Giá trị mặc định duy nhất của hệ thống, đọc biến môi trường, báo lỗi kèm đường dẫn khi thiếu kho luật |
| db.js | Mở kho luật SQLite ở chế độ chỉ đọc |
| catalog.js | Danh mục: tìm theo tên, ngành hàng, quầy hàng, sản phẩm phổ biến, đường dẫn ảnh |
| ruleIndex.js | Nạp luật của một cấu hình và dựng chỉ mục ngược theo sản phẩm |
| ranker.js | @algo:recommend: kích hoạt luật, tính điểm, chọn luật làm bằng chứng, lấp đầy bằng sản phẩm phổ biến |
| routes/*.js | Bộ định tuyến REST; dữ liệu vào được kiểm tra bằng zod |
| validation.js | Định dạng lỗi thống nhất cho mọi API; giữ đúng mã 4xx của thư viện (400, 403, 415) và chỉ ghi nhật ký lỗi phía máy chủ |
| app.js, server.js | Lắp ráp ứng dụng, phục vụ giao diện và ảnh, dừng gọn khi Docker gửi tín hiệu dừng |
| healthcheck.js | Kiểm tra sức khỏe cho HEALTHCHECK của Docker, đọc cổng và tiền tố API từ config.js |

## Thiết kế cơ sở dữ liệu {#sec:database}

Kho luật SQLite do notebook xuất ra gồm sáu bảng (@fig:database-schema). Ba bảng departments, aisles và products lưu danh mục sản phẩm. Bảng mining_configs lưu mỗi cấu hình khai phá: thuật toán, ngưỡng, max_len, kích thước vocabulary, số giao dịch, hàm điểm, số luật và cờ cho biết cấu hình mặc định. Bảng rules lưu từng luật với tiền đề dạng chuỗi các product_id tăng dần nối bằng dấu phẩy, hệ quả, số đếm và các độ đo; chỉ mục trên cặp (config_id, antecedent_key) phục vụ tra cứu theo cấu hình. Bảng popular_items lưu thứ hạng độ phổ biến của sản phẩm cho từng cấu hình, dùng cho cơ chế lai và dự phòng.

![Lược đồ cơ sở dữ liệu của kho luật](report/assets/diagrams/database_schema.png){#fig:database-schema width=11.5}

Kho luật hiện có ba cấu hình: cấu hình được chọn ở Chương 4 (min_support {{val: sel.min_support}}, min_confidence {{val: sel.min_confidence}}, {{val: rules.n_rules}} luật, là cấu hình mặc định), cấu hình liền kề với min_support 0,001 (4.480 luật) và cấu hình của bản báo cáo trước với min_support 0,01, min_confidence 0,1 (25 luật) để đối chiếu trực tiếp trên giao diện. Toàn bộ kho luật kể cả danh mục 49.688 sản phẩm chỉ khoảng 5 MB.

Khi khởi động, dịch vụ đọc toàn bộ luật của cấu hình đang phục vụ và dựng chỉ mục ngược @eq:inverted-index trong bộ nhớ. Với chỉ mục này, chi phí xử lý một yêu cầu là:

$$ teacher:5.1 $$ {#eq:request-cost}

trong đó $\bar{\ell}$ là độ dài tiền đề trung bình (chi phí kiểm tra $X \subseteq B$ bằng tập băm) và $\mathcal{S}$ là tập sản phẩm ứng viên cần sắp xếp. Vì max_len = 3 nên $\bar{\ell} \le 2$, và số luật của mỗi sản phẩm nhỏ so với toàn bộ kho luật, nên chi phí này gần tuyến tính theo kích thước giỏ. Thực nghiệm E9 ở @sec:perf-test xác nhận thời gian xử lý phía máy chủ dưới 1 ms. {.noindent}

## Thiết kế API {#sec:api}

API theo phong cách REST, trao đổi dữ liệu dạng JSON, có tiền tố phiên bản /api/v1 để có thể đổi giao diện lập trình sau này mà không làm hỏng máy khách cũ. @tbl:api-endpoints liệt kê các điểm cuối và yêu cầu chức năng tương ứng. Đặc tả OpenAPI 3.1 được phục vụ tại /api/openapi.json và hiển thị bằng Swagger UI tại /api/docs (@fig:swagger); người dùng có thể gửi thử từng yêu cầu ngay trên trang này.

Table: Các điểm cuối của API BasketRec {#tbl:api-endpoints widths=1.8,4.2,6.0,2.0 font=11}
| Phương thức | Đường dẫn | Chức năng | Yêu cầu |
|---|---|---|---|
| POST | /recommend | Gợi ý Top-N cho giỏ hàng, kèm luật giải thích | FR06, FR07, FR08 |
| GET | /products | Tìm sản phẩm theo tên, ngành hàng, quầy hàng, có phân trang | FR04 |
| GET | /products/popular | Sản phẩm phổ biến theo cấu hình đang dùng | FR08 |
| GET | /products/{id} | Chi tiết một sản phẩm | FR04 |
| GET | /departments, /aisles | Danh sách ngành hàng và quầy hàng | FR04 |
| GET | /rules | Luật của cấu hình đang dùng: lọc theo tên, lift, confidence; sắp xếp; phân trang | FR09 |
| GET | /rules/graph | Đồ thị các luật một tiền đề có lift cao nhất | FR09 |
| GET | /configs | Các cấu hình trong kho luật và cấu hình đang dùng | FR03 |
| POST | /configs/{id}/activate | Chuyển cấu hình phục vụ | FR03 |
| GET | /health, /stats | Trạng thái dịch vụ, số liệu tổng quan của kho luật | NFR06 |

![Tài liệu API tự động bằng Swagger UI](report/assets/screens/swagger.png){#fig:swagger width=15}

@fig:swagger là trang tài liệu do Swagger UI dựng trực tiếp từ đặc tả OpenAPI 3.1 của dịch vụ, nên tài liệu luôn khớp với mã. Đầu trang ghi tên, phiên bản 1.0.0 và mô tả ngắn của API; ô Servers chọn tiền tố /api/v1. Các điểm cuối được nhóm theo bốn thẻ: Gợi ý (POST /recommend, phục vụ FR06–FR08), Sản phẩm (tìm kiếm, sản phẩm phổ biến, chi tiết, ngành hàng, quầy hàng, phục vụ FR04), Luật và cấu hình (tra cứu luật, đồ thị luật, danh sách và kích hoạt cấu hình, phục vụ FR03 và FR09) và Hệ thống (health, stats). Mở một điểm cuối sẽ thấy tham số, lược đồ của yêu cầu và phản hồi, các mã lỗi ở @tbl:api-errors và nút gửi thử một yêu cầu thật, nên người kiểm thử đối chiếu được từng yêu cầu chức năng mà không cần giao diện.

Điểm cuối quan trọng nhất là POST /recommend, có ví dụ yêu cầu và phản hồi thật ở @code:api-example. Thân yêu cầu gồm cart_items là mảng mã sản phẩm (tối đa 100 phần tử, có thể rỗng) và top_n tùy chọn từ 1 đến 50, mặc định 10. Mã trùng được loại; mã không có trong danh mục không gây lỗi mà được trả lại trong unknown_items. Mỗi gợi ý gồm thông tin sản phẩm, điểm, nguồn (rule hoặc popular) và luật bằng chứng với tiền đề, hệ quả, support_count, support, confidence, lift, đáp ứng NFR04. Trường fallback_used cho biết toàn bộ danh sách có phải lấy từ sản phẩm phổ biến hay không; latency_ms là thời gian xử lý phía máy chủ, dùng để tách độ trễ mạng khi đo hiệu năng.

Phần lõi của @algo:recommend nằm trong hàm recommend của ranker.js (@code:ranker). Mỗi luật hai tiền đề được xét đúng một lần, bắt đầu từ sản phẩm có mã nhỏ nhất của tiền đề; luật có lift không vượt quá 1 hoặc có hệ quả đã nằm trong giỏ bị bỏ qua; điểm của mỗi sản phẩm được tổng hợp theo hàm điểm của cấu hình và luật có đóng góp lớn nhất được giữ làm bằng chứng. Toàn văn hàm, gồm cả bước lấp đầy theo @eq:hybrid, ở Phụ lục C.

Code: Vòng kích hoạt và tính điểm trong hàm recommend (web/backend/src/ranker.js) {#code:ranker}
```js
for (const item of [...basket].sort((a, b) => a - b)) {
  for (const rule of index.byItem.get(item) ?? []) {
    // moi luat chi xet mot lan, tu muc nho nhat cua tien de
    if (rule.antecedent[0] !== item || basket.has(rule.consequent)
        || rule.lift <= 1) continue;
    if (!rule.antecedent.every((a) => basket.has(a))) continue;
    const value = ruleValue(scoring, rule);
    const entry = scores.get(rule.consequent);
    if (!entry) {
      scores.set(rule.consequent,
        { acc: mode === "noisy_or" ? 1 - value : value, value, rule });
      continue;
    }
    if (mode === "max") entry.acc = Math.max(entry.acc, value);
    else if (mode === "sum") entry.acc += value;
    else entry.acc *= 1 - value;              // tich (1 - conf) cua noisy-OR
    if (isStronger(value, rule, entry)) {
      entry.value = value;
      entry.rule = rule;
    }
  }
}
```

Mọi lỗi trả cùng một cấu trúc {"error": {"code", "message", "details"}} để giao diện xử lý thống nhất (@tbl:api-errors). Chi tiết kỹ thuật của lỗi ngoài dự kiến chỉ được ghi vào nhật ký máy chủ, không trả về máy khách.

Table: Mã lỗi của API {#tbl:api-errors widths=1.7,6.2,8.1 font=11.5}
| HTTP | Mã | Trường hợp |
|---|---|---|
| 400 | INVALID_JSON | Thân yêu cầu không phải JSON hợp lệ |
| 400 | BAD_REQUEST | Đường dẫn mã hóa hỏng, hoặc lỗi 4xx khác của tệp tĩnh |
| 403 | FORBIDDEN | Đường dẫn ảnh trỏ ra ngoài thư mục ảnh |
| 404 | NOT_FOUND | Sản phẩm, cấu hình hoặc điểm cuối không tồn tại |
| 413 | PAYLOAD_TOO_LARGE | Thân yêu cầu vượt 100 KB |
| 415 | UNSUPPORTED_MEDIA_TYPE | Thân yêu cầu không phải JSON, hoặc bảng mã, kiểu nén không hỗ trợ |
| 422 | VALIDATION_ERROR | Sai kiểu hoặc ngoài giới hạn (giỏ quá 100 mã, top_n ngoài 1–50, tham số sắp xếp lạ); details nêu từng trường lỗi |
| 500 | INTERNAL_ERROR | Lỗi ngoài dự kiến |

## Thiết kế giao diện {#sec:ui}

Giao diện mô phỏng một cửa hàng tạp hóa trực tuyến, gồm hai khu tách riêng, mỗi khu có thanh điều hướng của mình: khu cửa hàng cho khách hàng (trang chủ theo ngành hàng, tìm kiếm, giỏ hàng có khung gợi ý, hộp thoại giải thích) và khu quản trị (luật kết hợp, cấu hình luật). Bố cục theo các trang mua sắm phổ biến: thanh đầu trang chứa tên ứng dụng, ô tìm kiếm và nút "Giỏ hàng" kèm số sản phẩm; thanh trái xếp 21 ngành hàng thành năm nhóm (thực phẩm tươi, thực phẩm khô, đồ uống và ăn vặt, gia đình, ngành hàng khác); vùng giữa là danh sách sản phẩm; trên màn hình rộng từ 1.280 px, cột phải luôn hiển thị giỏ hàng cùng khung gợi ý. Trang Giỏ hàng riêng liệt kê đủ các món kèm số lượng; trên màn hình hẹp hơn, nút "Giỏ hàng" dẫn tới trang này, còn trên điện thoại thanh trái chuyển thành trang phủ toàn màn hình (Phụ lục D). Bộ dữ liệu Instacart không có giá bán, nên thẻ sản phẩm hiển thị số đơn có sản phẩm đó trong 80.000 đơn dùng để khai phá thay cho giá. Màu xanh lá dành cho nút mua hàng, màu xanh dương chỉ dùng cho gợi ý đến từ luật, để người dùng phân biệt ngay với gợi ý dự phòng. Ảnh sản phẩm lấy từ kho ảnh mở (Wikimedia Commons và Open Food Facts) theo giấy phép CC0, CC BY, CC BY-SA hoặc phạm vi công cộng; nguồn, tác giả và giấy phép của từng ảnh hiển thị ở trang Nguồn ảnh.

Mỗi màn hình xử lý đủ các trạng thái của dữ liệu: đang tải, đang cập nhật, lỗi và rỗng. Khi chưa có dữ liệu, vùng sản phẩm và khung gợi ý hiển thị khung xương cùng kích thước với nội dung thật để bố cục không nhảy khi dữ liệu về. Khi giỏ hàng thay đổi, giao diện chờ 250 ms để gộp các thao tác liên tiếp rồi mới gọi API; trong lúc chờ, danh sách cũ vẫn hiển thị kèm nhãn "Đang cập nhật", và dòng "Vì giỏ có…" của từng gợi ý luôn ghi đúng các sản phẩm của giỏ đã tạo ra gợi ý đó. Nếu gọi API lỗi, trang bỏ dữ liệu cũ và hiện một thông báo ngắn kèm nút "Thử lại", để người dùng không nhầm kết quả cũ là kết quả của thao tác vừa thực hiện. Trạng thái rỗng có một câu hướng dẫn ngắn, ví dụ giỏ trống thì mời khách thêm sản phẩm để xem những món thường được mua cùng. Giỏ hàng được lưu trong trình duyệt và giới hạn 100 sản phẩm, bằng giới hạn của API; khi giỏ đầy, nút thêm chuyển thành "Giỏ đã đầy" và bị khóa. Mỗi món trong giỏ có bộ chọn số lượng từ 1 đến 99; gợi ý chỉ phụ thuộc tập sản phẩm trong giỏ, nên đổi số lượng không gọi lại API. Văn bản trên giao diện được viết ngắn gọn, nhất quán và không dùng thuật ngữ kỹ thuật như mã lỗi hay tên trường dữ liệu.

![Trang chủ khi giỏ hàng trống](report/assets/screens/shop_empty.png){#fig:ui-home width=15.5}

@fig:ui-home là trang chủ. Vùng giữa hiển thị 24 sản phẩm được mua nhiều nhất của cấu hình đang dùng, mỗi sản phẩm có ảnh, tên, quầy hàng, số đơn đã mua và nút "Thêm vào giỏ"; thanh trái lọc theo 21 ngành hàng chia thành năm nhóm. Khi giỏ trống, cột phải vẫn hiển thị khung "Thường được mua cùng" với các sản phẩm phổ biến, gắn nhãn "Phổ biến" và dòng chú thích cho biết đây là gợi ý dự phòng. Màn hình đáp ứng FR04 (duyệt theo ngành hàng), FR05 (thêm vào giỏ) và FR08 (dự phòng Top-Popular khi chưa có luật để kích hoạt).

![Tìm kiếm sản phẩm theo tên](report/assets/screens/search.png){#fig:ui-search width=15.5}

@fig:ui-search là trang tìm kiếm. Người dùng nhập một phần tên sản phẩm (ví dụ "yogurt" khớp 1.154 sản phẩm); kết quả được sắp theo độ phổ biến, phân trang 24 sản phẩm mỗi trang và giữ nguyên giỏ hàng ở cột phải. Ô tìm kiếm nằm trên thanh đầu trang nên dùng được ở mọi trang của cửa hàng; từ khóa nằm trên địa chỉ trang nên có thể tải lại hoặc chia sẻ đúng kết quả. Màn hình đáp ứng FR04.

![Giỏ hàng và khung gợi ý theo luật](report/assets/screens/shop_cart.png){#fig:ui-cart width=15.5}

@fig:ui-cart là luồng chính của hệ thống. Sau khi thêm Organic Hass Avocado (số lượng 2) và Organic Raspberries, cột phải liệt kê hai món kèm bộ chọn số lượng (cột hiện tối đa bốn món, phần còn lại xem ở trang Giỏ hàng) và nút "Thêm vào giỏ" của thẻ sản phẩm đã có trong giỏ chuyển thành bộ chọn số lượng. Khung "Thường được mua cùng" tự gọi /recommend (gộp các thay đổi liên tiếp trong 250 ms) và hiển thị 10 gợi ý, đều gắn nhãn "Theo luật" kèm lift và dòng "Vì giỏ có ..." nêu tiền đề của luật. Mỗi gợi ý có nút thêm nhanh vào giỏ; sản phẩm đã có trong giỏ không bao giờ được gợi ý lại. Giỏ hàng được lưu trong trình duyệt nên còn nguyên khi tải lại trang. Màn hình đáp ứng FR05 và FR06.

![Hộp thoại giải thích luật của một gợi ý](report/assets/screens/explain_dialog.png){#fig:ui-explain width=15.5}

@fig:ui-explain là hộp thoại mở ra khi bấm vào dòng giải thích của gợi ý Bag of Organic Bananas. Hộp thoại trình bày luật dạng X → Y ({Organic Raspberries, Organic Hass Avocado} → Bag of Organic Bananas) và ba độ đo bằng lời dễ hiểu: 275 đơn mua cùng nhau (support 0,34%), confidence 41,1% (trong các đơn có hai sản phẩm tiền đề, 41,1% có thêm chuối) và lift 3,52 (khả năng mua cao gấp 3,52 lần mức trung bình). Số được định dạng kiểu Việt Nam. Màn hình đáp ứng FR07 và NFR04.

![Trang quản trị luật kết hợp](report/assets/screens/admin_rules.png){#fig:ui-rules width=15.5}

@fig:ui-rules là trang quản trị luật dành cho quản trị viên hoặc nhà phân tích. Bảng bên trái liệt kê {{val: rules.n_rules}} luật của cấu hình đang phục vụ, lọc được theo tên sản phẩm ở tiền đề hoặc hệ quả và theo ngưỡng lift, sắp xếp theo lift, confidence hoặc số đơn, phân trang 24 luật mỗi trang. Bên phải là đồ thị mạng 40 luật một tiền đề có lift cao nhất: mỗi nhóm sản phẩm liên thông nằm trên một vòng tròn, mũi tên đi từ tiền đề tới hệ quả, nét càng đậm lift càng cao. Màn hình đáp ứng FR09. Trang cấu hình luật (Phụ lục D) liệt kê ba cấu hình trong kho cùng ngưỡng, hàm điểm, số luật và cho phép chuyển cấu hình phục vụ (FR03); khi chuyển sang cấu hình của bản báo cáo trước, cùng giỏ hàng ở @fig:ui-cart chỉ còn 3 gợi ý từ luật, 7 gợi ý còn lại là sản phẩm phổ biến, minh họa trực tiếp vai trò của ngưỡng support đã phân tích ở Chương 4.

## Đóng gói và triển khai bằng Docker {#sec:docker}

Dockerfile dùng ba giai đoạn để ảnh chạy gọn và không chứa công cụ build (@tbl:docker-stages). Ảnh nền được ghim đúng phiên bản node:24.22.2-bookworm-slim để build lại trên máy khác cho cùng kết quả. Tiến trình chạy bằng người dùng node thay vì root; HEALTHCHECK chạy tệp healthcheck.js gọi /api/v1/health mỗi 30 giây để Docker biết dịch vụ còn hoạt động. Khi giải nén, ảnh cuối chiếm khoảng 320 MB, gồm khoảng 250 MB của ảnh nền và khoảng 70 MB của ứng dụng: thư viện backend (54,9 MB), ảnh sản phẩm (8,8 MB), kho luật (5,2 MB) và bản build giao diện (0,9 MB). Bản nén để phân phối có kích thước khoảng 108 MB; Docker Desktop báo dung lượng đĩa 427 MB vì tính cả bản nén lẫn bản đã giải nén.

Table: Các giai đoạn build ảnh Docker {#tbl:docker-stages widths=2.4,6.4,5.2 font=11.5}
| Giai đoạn | Nội dung | Kết quả |
|---|---|---|
| frontend | npm ci, vite build | Bản build tĩnh của giao diện React |
| backend | npm ci --omit=dev, kèm trình biên dịch phòng khi better-sqlite3 không có bản dựng sẵn | Thư viện chạy của backend |
| chạy | Chép mã backend, bản build giao diện, kho luật và ảnh; người dùng node; HEALTHCHECK | Ảnh basketrec-web:1.0.0 |

Có hai cách chạy hệ thống trên máy khác, đều không cần cài Python hay Node.js (NFR06). Cách thứ nhất build từ mã nguồn bằng một lệnh docker compose -f web/docker-compose.yml up -d --build, cần mạng để tải thư viện khi build. Cách thứ hai dùng tệp ảnh đã đóng gói bằng docker save (108 MB), nạp bằng docker load và chạy bằng docker run, không cần mạng. Cổng ngoài đổi được bằng biến APP_PORT. Hai cách đã được kiểm tra: bản clone sạch của kho mã build thành công và chạy ở trạng thái healthy trên một cổng khác; khi kho luật không tồn tại, container dừng ngay với thông báo "Không tìm thấy tệp CSDL kho luật" kèm đường dẫn thay vì chạy ở trạng thái lỗi.

## Kiểm thử hệ thống {#sec:testing}

### Kiểm thử chức năng {#sec:func-test}

Dịch vụ có 56 ca kiểm thử tự động viết bằng node:test và supertest, chạy bằng lệnh npm test. Phần lớn ca kiểm thử dùng một kho luật nhỏ được dựng từ chính lược đồ schema.sql (sáu sản phẩm Milk, Bread, Eggs, Butter, Rare Item, Banana và hai cấu hình), nên kết quả mong đợi tính tay được. @tbl:func-tests liệt kê các ca chính theo khung kịch bản kiểm thử do giảng viên hướng dẫn đề xuất; tất cả đều đạt ở lần chạy cuối.

Table: Các ca kiểm thử chức năng chính của API {#tbl:func-tests widths=1.3,3.4,3.2,4.3,1.3 font=10.5}
| Mã | Tình huống | Đầu vào | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|
| TC01 | Giỏ trống | cart_items = [] | Toàn bộ từ danh sách phổ biến, fallback_used = true | Đạt |
| TC02 | Giỏ khớp luật | [Butter] | Bread đứng đầu, nguồn rule, có luật bằng chứng | Đạt |
| TC03 | Giỏ không khớp luật nào | Sản phẩm không có luật | Danh sách phổ biến, fallback_used = true | Đạt |
| TC04 | Mã ngoài danh mục | Mã không tồn tại | Bỏ qua, trả lại trong unknown_items, không lỗi | Đạt |
| TC05 | Mã trùng trong giỏ | [Bread, Bread] | Loại trùng; Butter đứng đầu, không gợi ý Bread | Đạt |
| TC06 | Phần tử sai kiểu | ["abc"] | HTTP 422 kèm trường lỗi | Đạt |
| TC07 | top_n ngoài khoảng | top_n = 0; top_n = 1000 | HTTP 422 | Đạt |
| TC08 | Không gợi ý lại sản phẩm đã có | Giỏ chứa hệ quả của luật | Hệ quả đó không xuất hiện | Đạt |
| TC09 | Lấp đầy đủ N | [Butter], top_n = 4 | Đủ 4 phần tử: đầu tiên từ luật, còn lại phổ biến | Đạt |
| TC10 | Luật hai tiền đề | [Bread, Milk] | Eggs được gợi ý từ luật {Bread, Milk} → Eggs | Đạt |
| TC11 | Giỏ quá lớn, thân JSON hỏng | 101 mã; thân "{oops" | HTTP 422; HTTP 400 | Đạt |
| TC12 | Tổng hợp điểm | Hai luật cùng hệ quả | Max, tổng và noisy-OR đúng @eq:score-max–@eq:score-noisy-or | Đạt |
| TC13 | Phân xử hòa điểm | Hai sản phẩm cùng điểm | Confidence giảm dần, rồi support_count, rồi product_id | Đạt |
| TC14 | Đối chiếu với notebook | 300 giỏ thật của tập kiểm thử | Cùng tập sản phẩm, nguồn và điểm (sai khác dưới 10⁻⁹) | Đạt |
| TC15 | Chuyển cấu hình | Kích hoạt cấu hình thứ hai | Gợi ý dùng luật của cấu hình mới; khởi động lại về mặc định | Đạt |
| TC16 | Tra cứu luật | Lọc tên, lift, confidence; sắp xếp | Kết quả đúng điều kiện và thứ tự | Đạt |
| TC17 | Phục vụ giao diện | Tải lại /admin/rules | Trả index.html; API và ảnh không bị che | Đạt |
| TC18 | Kiểu nội dung không hỗ trợ | Content-Type text/plain; bảng mã latin1 | HTTP 415 kèm mã lỗi ở @tbl:api-errors | Đạt |
| TC19 | Đường dẫn không hợp lệ | /images/..%2f..; mã hóa %E0%A4%A | HTTP 403; HTTP 400; không ghi lỗi máy chủ | Đạt |
| TC20 | Lọc lift và luật bằng chứng | Luật lift 0,9; hai luật cùng (v, conf) | Bỏ luật lift ≤ 1; chọn luật support_count lớn hơn | Đạt |

Ca TC14 quan trọng nhất về tính đúng đắn (NFR01): công cụ make_parity_cases.py chạy chính mã RuleRecommender của notebook trên kho luật thật cho 300 giỏ hàng đầu tiên dùng để đo độ trễ, và API phải trả cùng danh sách. Ca này đã được kiểm tra độ nhạy: sửa một hằng số trong công thức (3.7) của ranker.js làm ca kiểm thử thất bại ngay. Ngoài ra các ca chính được chạy lại trên dữ liệu thật qua container: giỏ [Organic Fuji Apple] cho Banana đứng đầu với lift 2,45 đúng như kết quả mong đợi trong khung kịch bản kiểm thử; mã trùng và mã lạ được xử lý như TC04, TC05; phần tử sai kiểu và top_n = 1000 bị từ chối với HTTP 422.

Giao diện được kiểm thử theo luồng bằng Playwright ở ba độ rộng 1.440 px, 1.100 px và 390 px: thêm hai sản phẩm thì khung gợi ý cập nhật sang 10 gợi ý theo luật; tăng, giảm số lượng thì thẻ sản phẩm và giỏ hàng cùng cập nhật mà không gọi lại API gợi ý, giảm ở số lượng 1 thì món bị bỏ khỏi giỏ; mở hộp thoại giải thích; xóa hết giỏ thì toàn bộ gợi ý chuyển sang nhãn "Phổ biến"; trang Giỏ hàng đếm đúng số sản phẩm và số món; mỗi ngành hàng xuất hiện đúng một lần ở thanh trái; lọc, sắp xếp và phân trang bảng luật; chuyển sang cấu hình của bản báo cáo trước rồi quay lại cửa hàng thì cùng giỏ hàng chỉ còn 3 gợi ý theo luật. Ở 1.100 px cột giỏ được ẩn và nút "Giỏ hàng" mở trang giỏ; ở 390 px thanh trái gập lại, không có thanh cuộn ngang; ở cả ba độ rộng không có lỗi trong bảng điều khiển của trình duyệt. Một kịch bản Playwright riêng kiểm tra các trạng thái biên: ngay sau khi bỏ một sản phẩm, nhãn "Vì giỏ có…" của các gợi ý đang chờ cập nhật vẫn ghi đúng tên sản phẩm của giỏ đã tạo ra gợi ý; khi API trả lỗi, trang sản phẩm và khung gợi ý hiện thông báo lỗi kèm nút "Thử lại" thay vì giữ dữ liệu cũ; giỏ đạt 100 sản phẩm (giới hạn của API) thì nút thêm bị khóa và khung gợi ý vẫn tải được.

### Kiểm thử hiệu năng {#sec:perf-test}

Kiểm thử hiệu năng (thí nghiệm E9) đo độ trễ của API gợi ý khi dịch vụ chạy trong container trên máy thực nghiệm (@tbl:environment). Notebook 02 gửi các giỏ quan sát thật của tập kiểm thử theo hai kịch bản: tuần tự (100 yêu cầu khởi động không tính, rồi 1.000 yêu cầu đo) và đồng thời bằng Locust với 10, 50 và 100 người dùng ảo trong 2 phút mỗi mức, mỗi người dùng nghỉ ngẫu nhiên 0,5–1,5 giây giữa hai yêu cầu; các yêu cầu trong giai đoạn tăng tải bị loại. Độ trễ phía máy khách được đo bằng đồng hồ của máy khách, độ trễ phía máy chủ lấy từ trường latency_ms. Ngoài các phân vị theo @eq:percentile, khóa luận báo cáo thông lượng và dùng định luật Little [@little1961] để kiểm tra tính nhất quán giữa số yêu cầu đang xử lý đồng thời, thông lượng và thời gian phản hồi trung bình:

$$ teacher:5.2 $$ {#eq:throughput}

$$ teacher:5.3 $$ {#eq:little}

trong đó $L$ là số yêu cầu đang được xử lý đồng thời, $\lambda$ là thông lượng và $W$ là thời gian phản hồi trung bình. Với người dùng ảo nghỉ trung bình $\bar{Z}$ giữa hai yêu cầu, áp dụng @eq:little cho cả vòng lặp của người dùng cho $N = \lambda (W + \bar{Z})$, nên giá trị $\lambda (W + \bar{Z})$ tính từ số đo phải xấp xỉ số người dùng thật. {.noindent}

{{include: experiments/results/tables/e9_latency.md}}

@tbl:e9-latency cho thấy với {{val: e9.users}} người dùng đồng thời, độ trễ phía máy khách có p50 {{val: e9.p50_ms}} ms, p95 {{val: e9.p95_ms}} ms và p99 {{val: e9.p99_ms}} ms, thông lượng {{val: e9.throughput}} yêu cầu/giây và tỷ lệ lỗi {{val: e9.error_rate}}. Ngay cả ở {{val: e9.max_users}} người dùng, p95 chỉ {{val: e9.max_users_p95_ms}} ms và p99 {{val: e9.max_users_p99_ms}} ms, thấp hơn nhiều so với mục tiêu {{val: e9.target_ms}} ms của NFR03. Cần lưu ý rằng trong kịch bản đồng thời, mỗi người dùng ảo chờ phản hồi rồi mới nghỉ, nên thông lượng đo được là tải do người dùng ảo đặt vào, xấp xỉ $N/(W + \bar{Z})$, chứ không phải thông lượng tối đa của dịch vụ; riêng kịch bản tuần tự, không có thời gian nghỉ, cho thấy một máy khách đã đạt khoảng {{val: e9.seq_throughput}} yêu cầu/giây. Thời gian xử lý phía máy chủ có p95 {{val: e9.server_p95_ms}} ms ở {{val: e9.users}} người dùng và gần như không đổi theo tải, phù hợp với phân tích chi phí @eq:request-cost: phần lớn độ trễ phía máy khách là chi phí kết nối và chuyển tiếp cổng của Docker, không phải chi phí tính gợi ý. Giá trị $\lambda (W + \bar{Z})$ lệch tối đa {{val: e9.little_max_dev}} so với số người dùng, nên số đo thông lượng và độ trễ nhất quán với nhau. Ở kịch bản tuần tự, $L = \lambda W$ xấp xỉ 1 vì luôn chỉ có một yêu cầu đang xử lý.

![Phân bố độ trễ phía máy khách của API gợi ý](experiments/figures/fig5_9_latency_hist.png){#fig:latency-hist width=14.5}

@fig:latency-hist cho thấy phần lớn yêu cầu hoàn tất trong vài mili giây ở cả hai kịch bản. Đuôi phải thưa nhưng dài: với {{val: e9.users}} người dùng có {{val: e9.n_slow}} yêu cầu vượt {{val: e9.slow_ms}} ms, chậm nhất {{val: e9.max_ms}} ms. Khóa luận chưa đo nguyên nhân của các yêu cầu chậm này. @fig:p95-by-users cho thấy p95 phía máy khách tăng chậm khi số người dùng tăng từ 10 lên 100, còn p95 phía máy chủ đi ngang.

![Độ trễ p95 theo số người dùng đồng thời](experiments/figures/fig5_10_p95_by_users.png){#fig:p95-by-users width=14.5}

Một quan sát về môi trường cần ghi lại: phép đo gọi dịch vụ qua địa chỉ IPv4 127.0.0.1. Trên Docker Desktop cho Windows, tên localhost được phân giải ra địa chỉ IPv6 ::1 trước, và đường chuyển tiếp IPv6 cộng thêm khoảng {{val: e9.localhost_overhead_ms}} ms cho mỗi yêu cầu (dòng "Tuần tự (localhost, ::1)" của @tbl:e9-latency có p95 {{val: e9.localhost_seq_p95_ms}} ms, trong khi thời gian xử lý phía máy chủ không đổi). Trình duyệt mở http://localhost:8080 cũng đi qua đường này nhưng vẫn đạt mục tiêu 100 ms. Khóa luận chỉ đo trên Docker Desktop cho Windows; độ trễ chuyển tiếp cổng khi triển khai trên máy chủ Linux có thể khác và cần được đo lại.

Như vậy RQ4 được trả lời: trong kịch bản tuần tự và đồng thời được mô tả, dịch vụ gợi ý đạt yêu cầu độ trễ p95 dưới 100 ms với 50 người dùng đồng thời với khoảng dư lớn. Kết quả chỉ phản ánh môi trường thử nghiệm cục bộ, trong đó máy khách và dịch vụ chạy trên cùng một máy.

## Tiểu kết chương 5

Chương 5 đã trình bày việc hiện thực hóa BasketRec: kiến trúc một container gồm dịch vụ Express, bản build React và kho luật SQLite chỉ đọc; API REST có đặc tả OpenAPI; giao diện cửa hàng có khung gợi ý kèm giải thích luật và trang quản trị luật, cấu hình; đóng gói Docker chạy được trên máy khác bằng một lệnh hoặc từ tệp ảnh không cần mạng. Năm mươi sáu ca kiểm thử tự động đều đạt, trong đó có ca đối chiếu cho thấy dịch vụ trả đúng kết quả của notebook thực nghiệm trên 300 giỏ hàng thật. Thí nghiệm E9 cho p95 {{val: e9.p95_ms}} ms với {{val: e9.users}} người dùng đồng thời, đạt mục tiêu NFR03. Chương 6 tổng kết kết quả, trả lời các câu hỏi nghiên cứu và nêu hướng phát triển.
