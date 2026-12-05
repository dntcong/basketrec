# PHÂN TÍCH BÀI TOÁN VÀ PHƯƠNG PHÁP ĐỀ XUẤT {#sec:method}

Chương này trình bày yêu cầu, dữ liệu, kiến trúc và phương pháp xây dựng BasketRec. Hệ thống khai phá luật kết hợp trên dữ liệu giao dịch ở giai đoạn ngoại tuyến, sau đó dùng các luật đã lưu để sinh gợi ý theo giỏ hàng ở giai đoạn trực tuyến. Các quyết định về chia dữ liệu, hàm điểm, cơ chế lai và đối chứng được mô tả đủ chi tiết để có thể cài đặt lại; chương trình thực nghiệm và dịch vụ web của khóa luận cài đặt đúng các định nghĩa trong chương này.

## Phân tích yêu cầu {#sec:requirements}

### Yêu cầu chức năng

Hệ thống có hai nhóm tác nhân. Khách hàng dùng giao diện cửa hàng để tìm sản phẩm, quản lý giỏ hàng và nhận gợi ý. Quản trị viên hoặc nhà phân tích chạy pipeline khai phá luật ngoại tuyến, chọn cấu hình luật đang phục vụ và tra cứu, thống kê luật. @tbl:fr liệt kê chín yêu cầu chức năng; mã yêu cầu được dùng lại khi kiểm thử ở Chương 5. @fig:use-case là sơ đồ use case tương ứng.

Table: Danh sách yêu cầu chức năng {#tbl:fr widths=1.3,3.2,7.5,2.6 font=11.5}
| Mã | Tên chức năng | Mô tả | Tác nhân |
|---|---|---|---|
| FR01 | Nạp và kiểm tra dữ liệu | Đọc sáu tệp CSV, kiểm tra lược đồ, giá trị thiếu, dòng trùng | Quản trị viên (notebook) |
| FR02 | Khai phá luật | Chạy Apriori, FP-Growth hoặc ECLAT theo cấu hình, sinh luật, xuất kho luật | Quản trị viên (notebook) |
| FR03 | Quản lý cấu hình luật | Xem danh sách cấu hình và chọn cấu hình đang phục vụ | Quản trị viên |
| FR04 | Tìm kiếm sản phẩm | Tìm theo tên, lọc theo ngành hàng và quầy hàng | Khách hàng |
| FR05 | Quản lý giỏ hàng | Thêm, xóa, đổi số lượng sản phẩm trong giỏ hàng mô phỏng | Khách hàng |
| FR06 | Gợi ý Top-N | Trả về N sản phẩm chưa có trong giỏ, kèm điểm | Khách hàng |
| FR07 | Giải thích gợi ý | Hiển thị luật kích hoạt cùng support, confidence, lift | Khách hàng |
| FR08 | Dự phòng | Giỏ trống hoặc không khớp luật thì dùng Top-Popular và đánh dấu fallback | Hệ thống |
| FR09 | Tra cứu, thống kê luật | Xem danh sách luật, lọc, sắp xếp, đồ thị mạng luật | Quản trị viên |

![Sơ đồ use case của BasketRec](report/assets/diagrams/use_case.png){#fig:use-case width=14.5}

FR01 và FR02 được thực hiện bằng notebook thực nghiệm, đóng vai trò pipeline ngoại tuyến; kết quả của pipeline là tệp kho luật SQLite mà dịch vụ web đọc khi khởi động. Cách tách này giữ cho dịch vụ trực tuyến gọn nhẹ và không phụ thuộc vào môi trường Python.

### Đặc tả use case chính

Hai use case thể hiện rõ nhất giá trị của hệ thống là nhận gợi ý cho giỏ hàng (phía khách hàng) và chuyển cấu hình luật đang phục vụ (phía quản trị viên). @tbl:uc-recommend và @tbl:uc-config đặc tả hai use case này theo luồng chính và luồng thay thế; các luồng được dùng làm kịch bản kiểm thử giao diện ở Chương 5.

Table: Đặc tả use case UC01 – Nhận gợi ý cho giỏ hàng {#tbl:uc-recommend widths=3.0,13.0 font=11}
| Mục | Nội dung |
|---|---|
| Tác nhân | Khách hàng |
| Mục tiêu | Nhận danh sách sản phẩm thường được mua cùng với giỏ hàng hiện tại, kèm lời giải thích cho từng gợi ý |
| Điều kiện trước | Dịch vụ đã nạp kho luật và cấu hình mặc định khi khởi động |
| Luồng chính | (1) Khách thêm hoặc bỏ sản phẩm trong giỏ (FR05); đổi số lượng không làm đổi tập sản phẩm nên không tạo yêu cầu gợi ý mới. (2) Giao diện chờ 250 ms để gộp các thay đổi liên tiếp rồi gửi POST /recommend với các product_id của giỏ và top_n = 10. (3) Dịch vụ kiểm tra dữ liệu, loại mã trùng, tách mã không có trong danh mục. (4) Dịch vụ tra chỉ mục ngược, tính điểm, xếp hạng và lấp đầy theo @algo:recommend (FR06). (5) Giao diện hiển thị danh sách: gợi ý từ luật mang nhãn "Theo luật" kèm lift và dòng "Vì giỏ có…", gợi ý dự phòng mang nhãn "Phổ biến". (6) Khách bấm "Vì giỏ có…" để xem luật cùng support, confidence, lift (FR07), hoặc bấm "Thêm" để đưa gợi ý vào giỏ và quay lại bước 1 |
| Luồng thay thế | (1a) Giỏ đã đủ 100 sản phẩm: giao diện khóa nút thêm để giỏ luôn nằm trong giới hạn của API. (3a) Dữ liệu không hợp lệ: API trả mã lỗi kèm mô tả (@tbl:api-errors), giao diện hiện thông báo và nút "Thử lại". (4a) Giỏ trống hoặc không khớp luật nào: toàn bộ danh sách lấy từ Top-Popular và fallback_used = true (FR08) |
| Kết quả | Tối đa 10 gợi ý không trùng với giỏ hàng, mỗi gợi ý ghi rõ nguồn; gợi ý từ luật có luật bằng chứng |
| Yêu cầu liên quan | FR05–FR08, NFR03, NFR04 |

Table: Đặc tả use case UC02 – Chuyển cấu hình luật đang phục vụ {#tbl:uc-config widths=3.0,13.0 font=11}
| Mục | Nội dung |
|---|---|
| Tác nhân | Quản trị viên |
| Mục tiêu | So sánh trực tiếp gợi ý của các cấu hình luật khác nhau trên giao diện |
| Điều kiện trước | Kho luật có từ hai cấu hình trở lên |
| Luồng chính | (1) Quản trị viên mở trang "Cấu hình luật"; giao diện gọi GET /configs. (2) Trang hiển thị thông số và số luật của từng cấu hình, đánh dấu cấu hình đang phục vụ. (3) Quản trị viên bấm "Dùng cấu hình này"; giao diện gọi POST /configs/{id}/activate. (4) Dịch vụ nạp mô hình của cấu hình được chọn, dùng lại mô hình đã nạp nếu có, rồi chuyển cấu hình phục vụ; mọi yêu cầu gợi ý sau đó dùng luật của cấu hình mới |
| Luồng thay thế | (3a) Mã cấu hình không tồn tại: API trả HTTP 404 với mã NOT_FOUND, cấu hình đang phục vụ giữ nguyên |
| Kết quả | Cấu hình mới phục vụ mọi người dùng cho đến khi dịch vụ khởi động lại; khi khởi động lại, dịch vụ quay về cấu hình mặc định |
| Yêu cầu liên quan | FR03; kiểm thử ở ca TC15 |

### Yêu cầu phi chức năng

Các yêu cầu phi chức năng được đặt mã và tiêu chí đo được để kiểm chứng ở Chương 4 và Chương 5 (@tbl:nfr).

Table: Danh sách yêu cầu phi chức năng {#tbl:nfr widths=1.9,2.6,6.8,3.4 font=11.5}
| Mã | Thuộc tính | Tiêu chí | Kiểm chứng tại |
|---|---|---|---|
| NFR01 | Tính đúng đắn | Support, confidence, lift tính đúng theo @eq:support–@eq:lift; ba thuật toán và mlxtend cho cùng tập mục phổ biến | Kiểm tra trên dữ liệu ví dụ, thí nghiệm E1 |
| NFR02 | Hiệu năng ngoại tuyến | Thời gian và bộ nhớ đỉnh của ba thuật toán đo trên cùng máy, cùng dữ liệu, cùng ngưỡng; mỗi lượt chạy giới hạn 30 phút | Thí nghiệm E1, E2 |
| NFR03 | Độ trễ trực tuyến | p95 độ trễ phía máy khách dưới 100 ms với 50 người dùng đồng thời trên máy thực nghiệm | Thí nghiệm E9 |
| NFR04 | Khả năng giải thích | Mỗi gợi ý từ luật kèm tiền đề, hệ quả, support_count, support, confidence, lift; gợi ý dự phòng được đánh dấu riêng | Kiểm thử API |
| NFR05 | Khả năng tái lập | Seed cố định (42, 43; 7 cho Random; 44–47 cho E7; 2026 cho giỏ hàng E9), tham số trong tệp cấu hình, notebook chạy lại được từ đầu đến cuối | Notebook thực nghiệm |
| NFR06 | Khả năng triển khai | Hệ thống chạy trên máy khác bằng một lệnh Docker, không cần cài Python hay Node.js | Kiểm thử container |

## Đầu vào, đầu ra và đơn vị đánh giá {#sec:io}

Đầu vào ngoại tuyến là các tệp CSV của bộ dữ liệu Instacart. Một giao dịch được định nghĩa là tập các product_id khác nhau cùng thuộc một order_id. Dữ liệu được kiểm tra giá trị thiếu, dòng trùng và kích thước giao dịch; các thống kê trước và sau tiền xử lý được trình bày tại Chương 4.

Đầu vào trực tuyến là giỏ hàng $B$ gồm các product_id và số lượng gợi ý top_n. Đầu ra là danh sách tối đa top_n sản phẩm chưa có trong $B$. Mỗi phần tử gồm điểm xếp hạng, nguồn gợi ý và, nếu đến từ luật, thông tin của luật kích hoạt. @code:api-example là một ví dụ yêu cầu và phản hồi; @tbl:request và @tbl:response mô tả các trường dữ liệu.

{{include: report/src/snippets/api_example.md}}

Table: Các trường dữ liệu của yêu cầu {#tbl:request widths=2.4,3.2,8.4 font=11.5}
| Trường | Kiểu | Quy tắc |
|---|---|---|
| cart_items | Mảng số nguyên (product_id) | Có thể rỗng; tối đa 100 phần tử; mã trùng bị loại; phần tử sai kiểu bị từ chối với HTTP 422 |
| top_n | Số nguyên dương, không bắt buộc | Mặc định 10, tối đa 50; giá trị ngoài khoảng bị từ chối với HTTP 422 |

Table: Các trường dữ liệu của phản hồi {#tbl:response widths=4.9,2.6,6.9 font=11}
| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| recommendations | Mảng đối tượng | Danh sách sản phẩm chưa có trong giỏ, tối đa top_n phần tử, sắp giảm dần theo thứ hạng |
| recommendation.product_id, name, aisle_id, aisle, department_id, department, department_en, image_url | Số nguyên, chuỗi | Thông tin danh mục để giao diện hiển thị sản phẩm |
| recommendation.popularity, in_vocab | Số nguyên, logic | Số đơn chứa sản phẩm trên dữ liệu khai phá; sản phẩm có thuộc tập hỗ trợ V hay không |
| recommendation.score | Số thực | Điểm theo hàm điểm đang dùng; với gợi ý dự phòng là độ phổ biến pop(y) |
| recommendation.source | Chuỗi | "rule" nếu do luật đề xuất, "popular" nếu lấy từ danh sách phổ biến |
| recommendation.evidence | Đối tượng hoặc null | Tiền đề, hệ quả, support_count, support, confidence, lift của luật có trọng số lớn nhất |
| fallback_used | Logic | true khi không có luật nào được kích hoạt và toàn bộ danh sách lấy từ Top-Popular |
| config_id | Chuỗi | Mã cấu hình luật đang phục vụ |
| unknown_items | Mảng số nguyên | Các mã sản phẩm không có trong danh mục, đã bị bỏ qua |
| latency_ms | Số thực | Thời gian xử lý phía máy chủ, tính bằng mili giây |

## Kiến trúc tổng thể hệ thống {#sec:architecture}

BasketRec gồm hai giai đoạn (@fig:two-stage). Ở giai đoạn ngoại tuyến, notebook đọc dữ liệu, chia tập, xác định tập sản phẩm được hỗ trợ, khai phá tập mục phổ biến, sinh luật, đánh giá và xuất luật cùng cấu hình vào kho SQLite. Ở giai đoạn trực tuyến, dịch vụ Express nạp cấu hình đang phục vụ vào bộ nhớ, nhận giỏ hàng, tìm luật phù hợp, xếp hạng và trả kết quả dạng JSON cho giao diện React. Hai giai đoạn chỉ giao tiếp qua tệp kho luật, nên có thể khai phá lại mà không phải sửa dịch vụ.

![Kiến trúc hai giai đoạn ngoại tuyến – trực tuyến của BasketRec](report/assets/diagrams/two_stage_architecture.png){#fig:two-stage width=15.5}

Để tra luật nhanh, dịch vụ dựng một chỉ mục ngược khi khởi động. Với tập luật $\mathcal{R}$, chỉ mục ánh xạ mỗi sản phẩm $b$ đến tập luật có $b$ trong tiền đề; với giỏ $B$, tập luật ứng viên là hợp các danh sách tương ứng:

$$ teacher:3.1 $$ {#eq:inverted-index}

Sau đó chỉ giữ lại các luật thật sự được kích hoạt, có liên kết dương và còn đề xuất được sản phẩm chưa có trong giỏ:

$$ teacher:3.2 $$ {#eq:activated-rules}

Việc kiểm tra $X_r \subseteq B$ dùng tập băm nên tốn thời gian tỷ lệ với độ dài tiền đề, tối đa hai phần tử khi max_len = 3. Nhờ chỉ mục ngược, mỗi truy vấn chỉ duyệt các luật liên quan đến sản phẩm trong giỏ thay vì toàn bộ $\mathcal{R}$ (@fig:inverted-index). Luồng xử lý một yêu cầu gợi ý giữa các thành phần được thể hiện ở @fig:sequence.

![Chỉ mục ngược từ sản phẩm đến luật và ví dụ truy vấn](report/assets/diagrams/inverted_index.png){#fig:inverted-index width=15.5}

![Sơ đồ tuần tự xử lý một yêu cầu gợi ý](report/assets/diagrams/recommend_sequence.png){#fig:sequence width=14.5}

## Thiết kế bộ dữ liệu {#sec:data-design}

Bộ dữ liệu Instacart gồm các bảng đơn hàng, sản phẩm trong đơn, sản phẩm, quầy hàng và ngành hàng [@instacart2017a]. Tệp order_products__prior chứa sản phẩm của các đơn lịch sử; tệp order_products__train chứa sản phẩm của các đơn thuộc phân hoạch train của cuộc thi gốc; tệp orders.csv mô tả order_id, user_id, eval_set và thứ tự đơn. Trong orders.csv còn 75.000 đơn thuộc phân hoạch test của cuộc thi, nhưng sản phẩm của các đơn này không được công bố. @tbl:data-dictionary mô tả sáu tệp; số dòng được nhóm đếm trực tiếp trên dữ liệu. Khóa luận chỉ dùng order_products__prior làm nguồn giao dịch để mọi đơn có cùng phân phối; các đơn của order_products__train được dùng cho thống kê mô tả.

Table: Mô tả các tệp dữ liệu Instacart {#tbl:data-dictionary widths=5.0,4.6,2.2,4.2 font=11}
| Tệp | Các cột chính | Số dòng | Vai trò trong khóa luận |
|---|---|---|---|
| orders.csv | order_id, user_id, eval_set, order_number, order_dow, order_hour_of_day, days_since_prior_order | 3.421.083 | Thống kê theo người dùng và thời điểm đặt hàng |
| order_products__prior.csv | order_id, product_id, add_to_cart_order, reordered | 32.434.489 | Nguồn giao dịch để lấy mẫu, khai phá và đánh giá |
| order_products__train.csv | order_id, product_id, add_to_cart_order, reordered | 1.384.617 | Thống kê mô tả, không dùng để khai phá |
| products.csv | product_id, product_name, aisle_id, department_id | 49.688 | Tên sản phẩm, quầy hàng, ngành hàng cho giao diện |
| aisles.csv | aisle_id, aisle | 134 | Lọc sản phẩm theo quầy hàng |
| departments.csv | department_id, department | 21 | Lọc sản phẩm theo ngành hàng, phân tích theo nhóm |

**Lấy mẫu và chia tập.** Để giới hạn chi phí tính toán, khóa luận lấy ngẫu nhiên không lặp 100.000 order_id từ order_products__prior bằng bộ sinh số ngẫu nhiên với seed 42. Mẫu được chọn theo mã đơn hàng chứ không theo thứ tự dòng của tệp. Sau đó các đơn được hoán vị ngẫu nhiên (cùng seed) và chia thành 70.000 đơn huấn luyện $D_{train}$, 10.000 đơn kiểm định $D_{valid}$ và 20.000 đơn kiểm thử $D_{test}$. Đơn vị chia là order_id; các đơn của cùng một user_id có thể nằm ở nhiều tập vì mô hình chỉ dùng giỏ hàng hiện tại, không dùng định danh người dùng. Do đó phép đánh giá đo khả năng khái quát sang đơn hàng chưa thấy, không đo khả năng gợi ý cho người dùng hoàn toàn mới.

**Hai giai đoạn dùng dữ liệu.** Ở giai đoạn chọn tham số, mọi đại lượng phụ thuộc dữ liệu (vocabulary, độ phổ biến, luật, độ tương đồng Item-kNN) chỉ được tính trên $D_{train}$ và chất lượng được đo trên $D_{valid}$. Khi đã chọn xong ngưỡng, hàm điểm và tham số đối chứng, mô hình cuối được khai phá lại trên $D_{dev} = D_{train} \cup D_{valid}$ gồm 80.000 đơn và được đánh giá đúng một lần trên $D_{test}$. Cách làm này tránh thiên lệch do chọn tham số trên tập kiểm thử, đồng thời tận dụng toàn bộ 80.000 đơn cho mô hình cuối; thí nghiệm E1 so sánh thuật toán cũng chạy trên 80.000 giao dịch này (@fig:data-split).

**Tập sản phẩm được hỗ trợ.** Để giới hạn không gian tìm kiếm, vocabulary $V$ gồm $M = 5.000$ sản phẩm có tần suất cao nhất trên dữ liệu khai phá (hòa tần suất thì ưu tiên product_id nhỏ hơn); tần suất trên tập đánh giá không được dùng:

$$ teacher:3.3 $$ {#eq:vocab}

trong đó $\sigma_{train}(i)$ là số đơn chứa sản phẩm $i$ trên dữ liệu khai phá: $D_{train}$ khi chọn tham số và $D_{dev}$ khi xây dựng mô hình cuối. {.noindent}

**Truy vấn đánh giá.** Với mỗi đơn đánh giá $T$, chỉ phần sản phẩm thuộc vocabulary $T' = T \cap V$ được xét. Đơn đủ điều kiện nếu $|T'| \ge 2$. Tập mục tiêu $H$ gồm $\max(1, \lfloor 0{,}2 \cdot |T'| \rfloor)$ sản phẩm chọn ngẫu nhiên từ $T'$ (làm tròn xuống, dùng seed 43, các đơn được duyệt theo order_id tăng dần); phần còn lại là giỏ quan sát $B$:

$$ teacher:3.4 $$ {#eq:holdout}

Chỉ $B$ được đưa vào hệ thống; $H$ là đáp án để tính các độ đo. Sản phẩm ngoài vocabulary (out-of-vocabulary – OOV) không thể được gợi ý bằng luật nên bị loại khỏi cả $B$ và $H$; tỷ lệ lượt mua thuộc các sản phẩm này được báo riêng:

$$ teacher:3.5 $$ {#eq:oov}

![Sơ đồ chia dữ liệu train/validation/test và tách giỏ quan sát – tập mục tiêu](report/assets/diagrams/data_split.png){#fig:data-split width=15.5}

## Tiền xử lý dữ liệu {#sec:preprocess}

Quy trình tiền xử lý được thể hiện ở @fig:preprocessing gồm các bước:

- Đọc sáu tệp CSV với kiểu dữ liệu cố định (số nguyên 32 bit cho các mã), nối orders với order_products bằng order_id khi cần phân tích eval_set hoặc user_id, kiểm tra mọi product_id có trong products.csv.
- Loại các dòng thiếu order_id hoặc product_id và các dòng trùng theo cặp (order_id, product_id), ghi nhận số dòng bị loại. Các tệp không có trường trạng thái hủy đơn nên không áp dụng bước lọc đơn hủy.
- Lấy mẫu và chia tập trước khi tính bất kỳ tần suất nào; mọi bước chọn vocabulary và tính độ phổ biến chỉ dùng dữ liệu khai phá của giai đoạn tương ứng.
- Lọc mỗi giao dịch theo vocabulary. Giao dịch trở thành rỗng hoặc chỉ còn một sản phẩm vẫn được giữ trong mẫu số $N$ khi tính support, để support phản ánh đúng tỷ lệ trên toàn bộ đơn hàng; số giao dịch rỗng và đơn lẻ được thống kê riêng.
- Mã hóa mỗi giao dịch thành bộ chỉ số sản phẩm sắp tăng dần, dùng chung cho cả ba thuật toán, kèm bảng ánh xạ giữa chỉ số và product_id.

![Lưu đồ tiền xử lý dữ liệu](report/assets/diagrams/preprocessing_flow.png){#fig:preprocessing width=11}

Số dòng còn lại sau từng bước được tổng hợp ở @tbl:preprocessing-steps (tổng hợp từ quy trình tiền xử lý dữ liệu).

{{include: experiments/results/tables/preprocessing_steps.md}}

Dữ liệu giỏ hàng rất thưa. Mức độ thưa được đo bằng mật độ của ma trận giao dịch – sản phẩm sau khi lọc vocabulary:

$$ teacher:3.6 $$ {#eq:density}

## Mô hình khai phá luật đề xuất {#sec:mining-model}

Apriori, FP-Growth và ECLAT được nhóm tự cài đặt trên cùng một cách biểu diễn đầu vào: danh sách giao dịch, mỗi giao dịch là bộ chỉ số sản phẩm đã sắp. Cả ba nhận cùng tham số gồm ngưỡng tuyệt đối $\sigma_{min} = \lceil \text{min\_support} \times N \rceil$ theo @eq:min-count và độ dài tập mục tối đa max_len = 3, trả về cùng một kiểu kết quả là ánh xạ từ tập mục phổ biến đến số đếm. Apriori sinh ứng viên theo @eq:apriori-gen và đếm bằng cách liệt kê tập con $k$ phần tử của từng giao dịch; FP-Growth dựng FP-tree và đệ quy trên cây điều kiện, dừng khi đạt max_len; ECLAT lưu tidset dưới dạng chuỗi bit và duyệt theo chiều sâu. Tính đúng đắn được kiểm tra bằng hai cách: chạy trên dữ liệu ví dụ của @tbl:toy-db và so khớp kết quả với hàm fpgrowth của thư viện mlxtend trên dữ liệu thật [@raschka2018].

Luật được sinh từ mỗi tập phổ biến $Z$ có ít nhất hai phần tử. Với mỗi $y \in Z$, luật $(Z \setminus \{y\}) \to \{y\}$ có support $= \sigma(Z)/N$, confidence $= \sigma(Z)/\sigma(Z \setminus \{y\})$ và lift $= \mathrm{conf}/\mathrm{supp}(\{y\})$; số đếm của mọi tập con đều có sẵn nhờ tính chất @eq:anti-monotone. Luật được giữ nếu confidence không nhỏ hơn min_confidence và lift lớn hơn 1. Hệ quả chỉ gồm một sản phẩm nên tiền đề có tối đa hai sản phẩm.

Bản báo cáo trước dùng lưới min_support {0,01; 0,03; 0,05}. Với dữ liệu tạp hóa gồm 5.000 sản phẩm, sản phẩm phổ biến nhất chỉ xuất hiện trong khoảng 15% số đơn và đa số sản phẩm có support dưới 0,1%, nên lưới này cho rất ít luật. Khóa luận mở rộng lưới xuống min_support ∈ {0,0005; 0,001; 0,002; 0,005; 0,01; 0,03; 0,05}, tương ứng $\sigma_{min}$ = 40; 80; 160; 400; 800; 2.400; 4.000 với $N = 80.000$, và min_confidence ∈ {0,01; 0,05; 0,1; 0,2; 0,3}. Thời gian khai phá được đo riêng với thời gian mã hóa dữ liệu; mỗi cấu hình chạy một lượt khởi động không tính và năm lượt đo (thí nghiệm E2 về quy mô dữ liệu dùng ba lượt đo cho mỗi kích thước), báo trung vị kèm khoảng tứ phân vị. Bộ nhớ đỉnh được đo ở một lượt riêng bằng mô-đun tracemalloc của Python, tức là lượng bộ nhớ do thuật toán cấp phát, đã loại phần nền của trình thông dịch và dữ liệu đầu vào.

Ba lựa chọn thiết kế của mô hình khai phá cần được giải thích. Thứ nhất, độ dài tập mục tối đa max_len = 3, tức tiền đề có tối đa hai sản phẩm: kiểm tra $X_r \subseteq B$ khi phục vụ vì vậy có chi phí rất nhỏ, và thí nghiệm E6 kiểm tra lại lựa chọn này bằng cách so sánh với max_len = 2. Thứ hai, hệ quả chỉ gồm một sản phẩm: mỗi luật là bằng chứng cho đúng một ứng viên, nên điểm của sản phẩm được tổng hợp trực tiếp từ các luật có sản phẩm đó ở hệ quả và lời giải thích luôn chỉ ra một sản phẩm cụ thể. Thứ ba, chỉ giữ luật có lift lớn hơn 1: luật có lift không quá 1 cho biết tiền đề không làm tăng khả năng mua hệ quả so với khi không biết gì về giỏ, nên không có giá trị gợi ý dù confidence có thể cao do hệ quả vốn phổ biến. Kho luật lưu tiền đề dưới dạng chuỗi product_id đã sắp tăng dần (antecedent_key), nên mỗi luật có một biểu diễn duy nhất và chỉ mục ngược @eq:inverted-index được dựng lại nhanh khi dịch vụ khởi động.

## Sinh và xếp hạng khuyến nghị {#sec:ranking}

### Hàm điểm

Với giỏ $B$, mỗi luật kích hoạt $r \in \mathcal{R}(B)$ là một bằng chứng cho sản phẩm hệ quả của nó. Điểm của sản phẩm $y$ là trọng số lớn nhất trong các luật kích hoạt có $y$ ở hệ quả, với trọng số kết hợp ba thành phần là độ tin cậy, độ nâng và số lần xuất hiện của luật:

$$ teacher:3.7 $$ {#eq:score-max size=11}

Gọi $w(r) = \mathrm{conf}(r) \cdot \log_2(1 + \mathrm{lift}(r)) \cdot \log_{10}(1 + \sigma(X_r \cup Y_r))$ là trọng số của luật $r$, tức biểu thức bên trong phép lấy lớn nhất của @eq:score-max. Mỗi thành phần có vai trò riêng. Confidence đo xác suất có điều kiện mua $y$ khi đã có tiền đề trong giỏ. Thành phần $\log_2(1 + \mathrm{lift})$ tăng theo lift nhưng bị nén lại, để một luật hiếm có lift rất lớn không lấn át luật đáng tin; với lift tiến về 1 (gần độc lập) thành phần này xấp xỉ 1. Thành phần $\log_{10}(1 + \sigma)$ ưu tiên luật có nhiều quan sát, giảm ảnh hưởng của luật dựa trên vài chục đơn hàng. Vì các thành phần được nhân với nhau, đổi cơ số logarit hoặc chuẩn hóa $\sigma$ bằng $\log(1 + \sigma)/\log(1 + N)$ chỉ nhân mọi trọng số với một hằng số, nên không làm thay đổi thứ hạng; cơ số 2 và 10 được chọn để giá trị dễ đọc. Đây là hàm điểm theo kinh nghiệm (heuristic), không phải xác suất đã hiệu chuẩn; vì vậy khóa luận so sánh nó với các biến thể khác trong thí nghiệm E5.

Phép lấy giá trị lớn nhất bỏ qua bằng chứng từ các luật còn lại khi nhiều luật cùng đề xuất một sản phẩm. Hai cách tổng hợp thay thế được xét là tổng trọng số và phép “noisy-OR”, diễn giải như xác suất $y$ được mua nếu mỗi luật là một bằng chứng độc lập:

$$ teacher:3.8 $$ {#eq:score-sum}

$$ teacher:3.9 $$ {#eq:score-noisy-or}

Thí nghiệm E5 so sánh sáu hàm điểm: chỉ confidence, chỉ lift, tích confidence × lift (ba hàm này dùng phép lấy lớn nhất), @eq:score-max, @eq:score-sum và @eq:score-noisy-or. Khi hai sản phẩm có cùng điểm, thứ tự được phân xử theo confidence giảm dần, rồi support_count giảm dần, rồi product_id tăng dần, để kết quả luôn xác định.

Để thấy sự khác nhau giữa ba cách tổng hợp, giả sử sản phẩm $y$ được hai luật đề xuất: $r_1$ có confidence 0,5, lift 2,0, support_count 120 và $r_2$ có confidence 0,4, lift 1,5, support_count 300. Khi đó $w(r_1) \approx 1{,}651$ và $w(r_2) \approx 1{,}311$; phép lấy lớn nhất cho 1,651, phép tổng cho 2,961, còn noisy-OR cho $1 - (1 - 0{,}5)(1 - 0{,}4) = 0{,}7$. Phép tổng và noisy-OR thưởng cho sản phẩm có nhiều bằng chứng độc lập, nhưng cũng có thể thiên về sản phẩm phổ biến vì sản phẩm phổ biến xuất hiện trong hệ quả của nhiều luật.

**Ví dụ tính tay.** Dùng luật sinh từ dữ liệu ví dụ @tbl:toy-db với min_confidence = 0,3 và điều kiện lift > 1, chỉ còn hai luật: Bơ → Bánh mì (confidence 1,00; lift 1,20; support_count 2) và Bánh mì → Bơ (confidence 0,40; lift 1,20; support_count 2). Trọng số tương ứng là $w = 1{,}00 \cdot \log_2(2{,}2) \cdot \log_{10}(3) \approx 0{,}543$ và $w = 0{,}40 \cdot \log_2(2{,}2) \cdot \log_{10}(3) \approx 0{,}217$. Danh sách phổ biến theo thứ tự là Bánh mì (5), Sữa (4), Trứng (3), Bơ (2). @tbl:toy-ranking cho kết quả với $N = 3$ trên ba giỏ hàng.

Table: Ví dụ xếp hạng với cơ chế lai trên dữ liệu ví dụ (N = 3) {#tbl:toy-ranking widths=2.4,3.4,5.6,2.4 font=11.5}
| Giỏ B | Luật được kích hoạt | Danh sách gợi ý (nguồn) | fallback_used |
|---|---|---|---|
| {Bơ} | Bơ → Bánh mì, w ≈ 0,543 | Bánh mì (luật), Sữa (phổ biến), Trứng (phổ biến) | false |
| {Bánh mì, Sữa} | Bánh mì → Bơ, w ≈ 0,217 | Bơ (luật), Trứng (phổ biến) | false |
| {Sữa} | Không có (Sữa → Bánh mì có lift 0,90) | Bánh mì, Trứng, Bơ (đều từ phổ biến) | true |

Ở giỏ {Bánh mì, Sữa}, sau khi loại các sản phẩm đã có trong giỏ và sản phẩm do luật đề xuất, danh sách phổ biến chỉ còn Trứng, nên danh sách có hai phần tử dù $N = 3$; điều này chỉ xảy ra với dữ liệu ví dụ quá nhỏ. Ở giỏ {Sữa}, luật duy nhất có tiền đề Sữa bị loại vì lift nhỏ hơn 1, nên hệ thống trả danh sách phổ biến và bật cờ fallback_used.

### Cơ chế lai

Khi luật chỉ đề xuất được $n_r < N$ sản phẩm, danh sách từ luật ngắn hơn $N$ vị trí và các độ đo như Precision, Recall, HitRate chắc chắn bất lợi so với một danh sách đầy đủ. Bản báo cáo trước không lấp đầy danh sách nên so sánh với Top-Popular chưa công bằng. Khóa luận đề xuất cơ chế lai: lấy $n_r$ sản phẩm điểm cao nhất từ luật, sau đó lấp đầy bằng các sản phẩm phổ biến nhất chưa có trong giỏ và chưa được luật đề xuất:

$$ teacher:3.10 $$ {#eq:hybrid}

trong đó $\oplus$ là phép nối danh sách, $n_r = \min(N, \text{số ứng viên từ luật})$ và $B' = B \cup \mathrm{Rec}^{rule}$ là giỏ hàng cùng các sản phẩm đã được luật đề xuất. Mỗi phần tử ghi rõ source = "rule" hoặc "popular" để giao diện hiển thị nhãn khác nhau và để thống kê riêng. Khi không có luật nào được kích hoạt, toàn bộ danh sách lấy từ Top-Popular và fallback_used = true (@fig:hybrid). Phiên bản không lấp đầy, gọi là "Luật thuần", được giữ làm đối chứng trong E4 để đo riêng đóng góp của luật. {.noindent}

![Cơ chế lai: phần đầu từ luật, phần còn lại từ Top-Popular](report/assets/diagrams/hybrid_fill.png){#fig:hybrid width=15.5}

### Thuật toán gợi ý

@algo:recommend tổng hợp toàn bộ quy trình gợi ý; @fig:recommend-flow là lưu đồ tương ứng. Đóng góp $v(r)$ của một luật là $w(r)$ với @eq:score-max và @eq:score-sum, là $\mathrm{conf}(r)$ với @eq:score-noisy-or; ba biến thể còn lại của E5 dùng trực tiếp confidence, lift hoặc tích confidence × lift. Phép gộp agg ở dòng 7 là lấy lớn nhất, cộng hoặc noisy-OR tùy hàm điểm của cấu hình. Với mỗi sản phẩm, luật bằng chứng $E[y]$ là luật kích hoạt có bộ ($v$, confidence, support_count) lớn nhất theo thứ tự từ điển; luật này được trả về cùng gợi ý làm lời giải thích và cung cấp confidence, support_count để phân xử hòa ở dòng 9. Dịch vụ Express ở Chương 5 cài đặt đúng thuật toán này.

::: algorithm {#algo:recommend title="Recommend(B, N)"}
**Đầu vào:** giỏ hàng $B$, số lượng $N$, chỉ mục ngược index, danh sách phổ biến popular
**Đầu ra:** danh sách $L$ gồm tối đa $N$ sản phẩm kèm điểm, nguồn và luật bằng chứng (với sản phẩm từ luật); cờ fallback_used
1: **if** $B = \emptyset$ **then return** Top-Popular($N$), fallback_used $\gets$ true
2: $C \gets \bigcup_{b \in B}$ index[$b$]    // @eq:inverted-index
3: $S, E \gets$ hai ánh xạ rỗng    // điểm và luật bằng chứng của từng sản phẩm
4: **for each** $r \in C$ **do**
    5: **if** $X_r \subseteq B$ **and** lift($r$) $> 1$ **then**
        6: **for each** $y \in Y_r \setminus B$ **do**
            7: $S[y] \gets \mathrm{agg}(S[y], v(r))$    // @eq:score-max, @eq:score-sum, @eq:score-noisy-or
            8: $E[y] \gets$ luật có ($v$, confidence, support_count) lớn hơn giữa $E[y]$ và $r$
9: $L \gets$ sắp $S$ giảm dần (hòa: confidence ↓, support_count ↓ của $E[y]$, product_id ↑), lấy tối đa $N$
10: **if** $|L| < N$ **then** $L \gets L \oplus$ Top-Popular($V \setminus (B \cup L)$, $N - |L|$)    // @eq:hybrid
11: **return** $L$ kèm $E[y]$ của các sản phẩm từ luật, fallback_used $\gets (S = \emptyset)$
:::

![Lưu đồ thuật toán gợi ý](report/assets/diagrams/recommend_flow.png){#fig:recommend-flow width=10.5}

## Baseline đối chứng {#sec:baselines}

Đối chứng thuật toán khai phá gồm Apriori, FP-Growth và ECLAT, chạy trên cùng dữ liệu và cấu hình; các đại lượng so sánh là thời gian thực thi, bộ nhớ đỉnh và số tập mục phổ biến. Đối chứng cho chất lượng gợi ý gồm ba phương pháp, cùng được đánh giá trên đúng các cặp $(B, H)$ như BasketRec.

**Random** chọn ngẫu nhiên $N$ sản phẩm trong $V \setminus B$ với seed cố định. Đây là cận dưới của chất lượng.

**Top-Popular** sắp sản phẩm theo độ phổ biến trên dữ liệu khai phá, loại sản phẩm đã có trong giỏ và trả về $N$ sản phẩm đầu:

$$ teacher:3.11 $$ {#eq:popularity}

với $\sigma_{train}$ hiểu như ở @eq:vocab, tức số đếm trên dữ liệu khai phá. {.noindent}

**Item-kNN đồng xuất hiện** cộng độ tương đồng cosine @eq:item-cosine giữa sản phẩm ứng viên và từng sản phẩm trong giỏ:

$$ teacher:3.12 $$ {#eq:knn-score}

trong đó $\mathrm{sim}(b, y)$ tính trên dữ liệu khai phá và chỉ giữ $k$ láng giềng gần nhất của mỗi sản phẩm, với $k \in \{20, 50, 100\}$ chọn trên tập kiểm định. Item-kNN dùng cùng thông tin đồng xuất hiện từng cặp như luật kết hợp độ dài 2 nhưng không cần ngưỡng support, nên giúp trả lời câu hỏi: khi bỏ ràng buộc ngưỡng, thông tin đồng xuất hiện có vượt được Top-Popular hay không. Để so sánh công bằng với "Luật + lai", danh sách của Item-kNN cũng được lấp đầy bằng Top-Popular khi có ít hơn $N$ ứng viên. {.noindent}

**Luật thuần** là bộ gợi ý dùng luật nhưng không lấp đầy (@sec:ranking): danh sách chỉ gồm các sản phẩm do luật đề xuất nên có thể ngắn hơn $N$. So sánh Luật thuần với Luật + lai đo riêng đóng góp của cơ chế lai; so sánh Luật + lai với Top-Popular đo giá trị của luật so với việc chỉ gợi ý sản phẩm bán chạy. @tbl:methods tóm tắt các phương pháp được so sánh.

Table: Các phương pháp gợi ý được so sánh {#tbl:methods widths=2.6,4.2,3.3,3.2,2.7 font=11}
| Phương pháp | Thông tin sử dụng | Tham số chọn trên tập kiểm định | Khả năng giải thích | Đủ N phần tử |
|---|---|---|---|---|
| Random | Không dùng dữ liệu | – | Không | Có |
| Top-Popular | Tần suất của từng sản phẩm | – | Thấp: chỉ cho biết sản phẩm bán chạy | Có |
| Item-kNN | Đồng xuất hiện của mọi cặp sản phẩm, không ngưỡng | k ∈ {20; 50; 100} | Trung bình: độ tương đồng giữa hai sản phẩm | Có, lấp bằng Top-Popular |
| Luật thuần | Luật kết hợp đạt ngưỡng | min_support, min_confidence, hàm điểm | Cao: luật kèm support, confidence, lift | Không |
| Luật + lai | Luật kết hợp và Top-Popular | Như Luật thuần | Cao với phần gợi ý từ luật | Có |

Mọi phương pháp dùng cùng vocabulary $V$, cùng tập truy vấn và cùng độ dài danh sách, và mọi đại lượng phụ thuộc dữ liệu của chúng được tính trên cùng dữ liệu khai phá; vì vậy khác biệt giữa các phương pháp chỉ đến từ cách chúng dùng thông tin trong giỏ hàng. Item-kNN được chọn làm đối chứng mạnh vì lọc cộng tác dựa trên sản phẩm đã được kiểm chứng rộng rãi trong thực tế [@sarwar2001; @linden2003], và các phương pháp dựa trên đồng xuất hiện, tần suất thường là đối chứng khó vượt trên dữ liệu giỏ hàng [@li2023].

## Tiêu chí và quy trình đánh giá {#sec:eval-criteria}

Hệ thống được đánh giá theo bốn nhóm chỉ số: chi phí khai phá, chất lượng xếp hạng, độ bao phủ và độ trễ phục vụ (@tbl:eval-criteria).

Table: Các nhóm chỉ số đánh giá BasketRec {#tbl:eval-criteria widths=2.4,6.4,5.2 font=11.5}
| Nhóm | Chỉ số và cách đo | Cách diễn giải |
|---|---|---|
| Khai phá | Thời gian bằng time.perf_counter, bộ nhớ đỉnh bằng tracemalloc, số tập mục phổ biến theo độ dài, số luật | So sánh thuật toán ở cùng cấu hình; nêu rõ máy và số lượt chạy |
| Chất lượng xếp hạng | Precision@K, Recall@K, HitRate@K, NDCG@K theo @eq:precision–@eq:ndcg với K ∈ {5; 10; 20} | So sánh các phương pháp trên cùng cặp (B, H); kiểm định bootstrap ghép cặp |
| Độ bao phủ | Coverage theo @eq:coverage; tỷ lệ dự phòng @eq:fallback-rate và tỷ lệ luật được kích hoạt @eq:rule-hit-rate; tỷ lệ OOV @eq:oov | Báo riêng phần do luật phục vụ và phần dự phòng |
| Dịch vụ | Độ trễ phía máy khách và phía máy chủ, phân vị theo @eq:percentile, thông lượng, tỷ lệ lỗi | Mục tiêu p95 dưới 100 ms chỉ được kết luận đạt khi phép đo xác nhận |

Với mỗi truy vấn $q$, hệ thống chỉ nhận giỏ quan sát $B_q$; tập $H_q$ dùng làm đáp án. Tỷ lệ truy vấn phải dùng dự phòng và tỷ lệ truy vấn có ít nhất một luật được kích hoạt là:

$$ teacher:3.13 $$ {#eq:fallback-rate}

$$ teacher:3.14 $$ {#eq:rule-hit-rate}

Hai đại lượng này cần thiết vì chỉ số chất lượng của "Luật + lai" là tổng hợp của phần do luật phục vụ và phần dự phòng; RuleHitRate thấp nghĩa là chất lượng đo được chủ yếu phản ánh Top-Popular. Vì vậy Chương 4 báo thêm kết quả trên tập con các truy vấn có luật được kích hoạt.

Các thí nghiệm chất lượng (E3–E8) đi theo cùng một quy trình năm bước. (1) Dựng tập truy vấn: với mỗi đơn của tập đánh giá, tách giỏ quan sát $B$ và tập mục tiêu $H$ theo @eq:holdout với seed cố định, nên mọi phương pháp nhận đúng cùng các cặp $(B, H)$. (2) Huấn luyện: vocabulary, độ phổ biến, luật và láng giềng của Item-kNN được tính trên dữ liệu khai phá của giai đoạn tương ứng. (3) Sinh danh sách: mỗi phương pháp trả một danh sách dài 20 cho mỗi truy vấn; độ đo tại K = 5, 10 và 20 được tính từ cùng danh sách này. (4) Tổng hợp: lấy trung bình độ đo trên mọi truy vấn; Coverage, RuleHitRate và FallbackRate tính trên toàn bộ truy vấn. (5) So sánh: khác biệt giữa hai phương pháp được kiểm định bằng bootstrap ghép cặp, lấy mẫu lại có hoàn lại các truy vấn 10.000 lần và lấy khoảng tin cậy phân vị 95% của chênh lệch trung bình (@eq:bootstrap); khác biệt được coi là có ý nghĩa khi khoảng này không chứa 0.

Việc chọn tham số tuân theo thứ tự cố định để tránh chọn trên tập kiểm thử. Trước hết, 35 cấu hình ngưỡng (bảy mức min_support nhân năm mức min_confidence) được khai phá trên $D_{train}$ và đánh giá trên $D_{valid}$ với hàm điểm mặc định @eq:score-max; cấu hình có NDCG@10 cao nhất được chọn. Tại ngưỡng đã chọn, sáu hàm điểm của E5 và ba giá trị $k$ của Item-kNN được so sánh theo cùng tiêu chí; khi hòa, ưu tiên hàm điểm mặc định và $k$ nhỏ hơn. Sau khi mọi lựa chọn đã cố định, mô hình cuối được khai phá lại trên $D_{dev}$ và đánh giá đúng một lần trên $D_{test}$.

Độ trễ dịch vụ được đo trên cùng máy thực nghiệm sau khi kho luật đã được nạp, gồm kịch bản gửi yêu cầu tuần tự và kịch bản nhiều người dùng đồng thời. Phân vị độ trễ được định nghĩa theo cách chọn phần tử thứ $\lceil q n \rceil$ của dãy đã sắp:

$$ teacher:3.15 $$ {#eq:percentile}

trong đó $x_{(i)}$ là độ trễ thứ $i$ sau khi sắp tăng dần $n$ phép đo, không tính các yêu cầu khởi động. Kết quả chỉ phản ánh môi trường thử nghiệm cục bộ và không được suy rộng trực tiếp sang môi trường sản xuất. {.noindent}

## Tiểu kết chương 3

Chương 3 đã phân tích chín yêu cầu chức năng và sáu yêu cầu phi chức năng có tiêu chí đo được, mô tả đầu vào và đầu ra của API, kiến trúc hai giai đoạn với chỉ mục ngược luật, thiết kế dữ liệu với giao thức chia train/validation/test và tách giỏ quan sát – tập mục tiêu, quy trình tiền xử lý, mô hình khai phá với lưới ngưỡng mở rộng, hàm điểm cùng hai biến thể tổng hợp, cơ chế lai và ba đối chứng. Chương 4 trình bày các thí nghiệm kiểm chứng phương pháp này.
