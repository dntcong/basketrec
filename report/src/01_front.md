{{section: front}}

#! LỜI CAM ĐOAN

Chúng tôi xin cam đoan khóa luận tốt nghiệp với đề tài “Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp – Phân tích giỏ hàng” là công trình nghiên cứu của nhóm, được thực hiện dưới sự hướng dẫn của TS. Lê Thị Vĩnh Thanh, Khoa Công nghệ Thông tin, Trường Đại học Công nghiệp Thành phố Hồ Chí Minh.

Các số liệu và kết quả thực nghiệm trình bày trong khóa luận được tạo ra từ chương trình do nhóm cài đặt và chạy trên bộ dữ liệu công khai Instacart Online Grocery Shopping Dataset 2017. Mã nguồn, tệp cấu hình và tệp kết quả được lưu kèm khóa luận để có thể kiểm tra và chạy lại. Các nội dung kế thừa từ công trình của tác giả khác đều được trích dẫn đầy đủ trong danh mục tài liệu tham khảo.

Nếu có bất kỳ sai phạm nào, chúng tôi xin hoàn toàn chịu trách nhiệm trước Khoa và Nhà trường.

TP. Hồ Chí Minh, tháng 12 năm 2026 {.right}

**Sinh viên thực hiện** {.right}

(Ký và ghi rõ họ tên) {.right}

\pagebreak

#! LỜI CẢM ƠN

Trước hết, nhóm xin gửi lời cảm ơn chân thành đến TS. Lê Thị Vĩnh Thanh, giảng viên hướng dẫn, đã định hướng đề tài, đọc kỹ từng bản báo cáo và góp ý cụ thể về thiết kế thực nghiệm, cách trình bày công thức và cách lập luận khoa học. Những góp ý của cô giúp nhóm nhận ra các hạn chế trong thiết kế thực nghiệm ban đầu, đặc biệt là việc chọn ngưỡng support quá cao, và hoàn thiện khóa luận theo hướng chặt chẽ hơn.

Nhóm xin cảm ơn quý thầy cô Khoa Công nghệ Thông tin, Trường Đại học Công nghiệp Thành phố Hồ Chí Minh đã truyền đạt kiến thức về cấu trúc dữ liệu và giải thuật, cơ sở dữ liệu, khai phá dữ liệu và công nghệ phần mềm trong suốt quá trình học tập. Đây là nền tảng để nhóm thực hiện khóa luận.

Nhóm cũng cảm ơn gia đình và bạn bè đã luôn động viên, tạo điều kiện để nhóm tập trung hoàn thành khóa luận.

Mặc dù đã cố gắng, khóa luận không tránh khỏi thiếu sót. Nhóm rất mong nhận được ý kiến đóng góp của quý thầy cô để hoàn thiện hơn.

TP. Hồ Chí Minh, tháng 12 năm 2026 {.right}

Nhóm sinh viên thực hiện {.right}

#! NHẬN XÉT CỦA GIẢNG VIÊN HƯỚNG DẪN

Họ và tên giảng viên: TS. Lê Thị Vĩnh Thanh {.noindent}

Nội dung nhận xét: {.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

Điểm đánh giá: {.dotline}

TP. Hồ Chí Minh, ngày ..... tháng ..... năm 2026 {.right}

**Giảng viên hướng dẫn** {.right}

(Ký và ghi rõ họ tên) {.right}

#! NHẬN XÉT CỦA GIẢNG VIÊN PHẢN BIỆN

Họ và tên giảng viên: {.dotline}

Nội dung nhận xét: {.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

{.dotline}

Điểm đánh giá: {.dotline}

TP. Hồ Chí Minh, ngày ..... tháng ..... năm 2026 {.right}

**Giảng viên phản biện** {.right}

(Ký và ghi rõ họ tên) {.right}

#! TÓM TẮT KHÓA LUẬN

Khóa luận nghiên cứu bài toán gợi ý sản phẩm theo giỏ hàng hiện tại bằng luật kết hợp và xây dựng hệ thống BasketRec. Dữ liệu thực nghiệm là mẫu 100.000 đơn hàng của bộ Instacart 2017, chia thành 70.000 đơn huấn luyện, 10.000 đơn kiểm định và 20.000 đơn kiểm thử; tập sản phẩm được hỗ trợ gồm 5.000 sản phẩm phổ biến nhất trên các đơn ngoài tập kiểm thử.

Khóa luận tự cài đặt ba thuật toán Apriori, FP-Growth và ECLAT, đối chiếu với thư viện mlxtend và so sánh thời gian, bộ nhớ trên bảy mức support từ 0,0005 đến 0,05. Ba thuật toán cho cùng tập mục phổ biến; ở ngưỡng thấp nhất 0,0005, FP-Growth nhanh hơn Apriori {{val: e1.lowest.speedup_fpgrowth}} lần và dùng ít bộ nhớ hơn {{val: e1.lowest.memratio_fpgrowth}} lần, còn từ ngưỡng 0,005 trở lên ECLAT nhanh nhất. Để tận dụng luật, khóa luận đề xuất hàm điểm kết hợp confidence, lift và số lần xuất hiện của luật, cùng cơ chế lai bổ sung sản phẩm phổ biến khi luật không đủ ứng viên. Ngưỡng và hàm điểm được chọn trên tập kiểm định; mô hình cuối được đánh giá một lần trên tập kiểm thử với ba đối chứng Random, Top-Popular và Item-kNN.

Với ngưỡng support {{val: sel.min_support}} và confidence {{val: sel.min_confidence}}, mô hình lai đạt HitRate@10 = {{val: e4.hybrid.hr10}} và NDCG@10 = {{val: e4.hybrid.ndcg10}}, so với {{val: e4.toppop.hr10}} và {{val: e4.toppop.ndcg10}} của Top-Popular; {{val: e4.significance_text}} Đối chứng Item-kNN đồng xuất hiện đạt NDCG@10 = {{val: e4.knn.ndcg10}}, cao hơn mô hình lai, đổi lại mỗi gợi ý từ luật đều giải thích được bằng support, confidence và lift. Hệ thống BasketRec được xây dựng với Node.js (Express), SQLite và React, đóng gói bằng Docker; độ trễ p95 của API đạt {{val: e9.p95_ms}} ms với {{val: e9.users}} người dùng đồng thời. Khóa luận cũng phân tích các trường hợp thất bại (giỏ trống, sản phẩm ngoài tập hỗ trợ, luật thiên về sản phẩm phổ biến) và đề xuất hướng phát triển.

**Từ khóa:** luật kết hợp, phân tích giỏ hàng, hệ khuyến nghị, Apriori, FP-Growth, ECLAT, Instacart. {.noindent}

#! ABSTRACT

This thesis studies product recommendation for the current shopping basket using association rules and builds a system called BasketRec. Experiments use a sample of 100,000 orders from the Instacart Online Grocery Shopping Dataset 2017, split by order into 70,000 training, 10,000 validation and 20,000 test orders. The supported catalogue contains the 5,000 most frequent products, selected without using test orders.

Three frequent itemset mining algorithms, Apriori, FP-Growth and ECLAT, are implemented on the same data representation, cross-checked against the mlxtend library and compared in running time and memory at seven support levels from 0.0005 to 0.05. All three return the same frequent itemsets; at the lowest support of 0.0005, FP-Growth runs {{val: e1.lowest.speedup_fpgrowth_en}} times faster than Apriori and uses {{val: e1.lowest.memratio_fpgrowth_en}} times less memory, while ECLAT is the fastest from support 0.005 upward. To turn rules into recommendations, the thesis proposes a scoring function that combines confidence, lift and rule support count, together with a hybrid mechanism that fills the list with popular products when rules give too few candidates. Thresholds and the scoring function are tuned on the validation set; the final model is evaluated once on the test set against Random, Top-Popular and co-occurrence Item-kNN baselines.

With minimum support {{val: sel.min_support_en}} and minimum confidence {{val: sel.min_confidence_en}}, the hybrid model reaches HitRate@10 = {{val: e4.hybrid.hr10_en}} and NDCG@10 = {{val: e4.hybrid.ndcg10_en}}, compared with {{val: e4.toppop.hr10_en}} and {{val: e4.toppop.ndcg10_en}} for Top-Popular; {{val: e4.significance_text_en}} The co-occurrence Item-kNN baseline reaches NDCG@10 = {{val: e4.knn.ndcg10_en}}, higher than the hybrid model, whereas every rule-based recommendation can be explained by its support, confidence and lift. BasketRec is implemented with Node.js (Express), SQLite and React and packaged with Docker; the 95th-percentile API latency is {{val: e9.p95_ms_en}} ms with {{val: e9.users}} concurrent users. The thesis also analyses failure cases such as empty baskets, out-of-vocabulary products and rules biased toward popular items, and outlines future work.

**Keywords:** association rules, market basket analysis, recommender systems, Apriori, FP-Growth, ECLAT, Instacart. {.noindent}

{{toc}}

#! DANH MỤC HÌNH

{{list-of-figures}}

#! DANH MỤC BẢNG

{{list-of-tables}}

#! DANH MỤC TỪ VIẾT TẮT

| Viết tắt | Tiếng Anh | Tiếng Việt |
|---|---|---|
| API | Application Programming Interface | Giao diện lập trình ứng dụng |
| ARM | Association Rule Mining | Khai phá luật kết hợp |
| ARP | Average Recommendation Popularity | Độ phổ biến trung bình của sản phẩm được gợi ý |
| CF | Collaborative Filtering | Lọc cộng tác |
| CI | Confidence Interval | Khoảng tin cậy |
| CSDL | – | Cơ sở dữ liệu |
| CSV | Comma-Separated Values | Tệp dữ liệu phân tách bằng dấu phẩy |
| DCG | Discounted Cumulative Gain | Lợi ích tích lũy có chiết khấu |
| ECLAT | Equivalence Class Clustering and bottom-up Lattice Traversal | Thuật toán khai phá theo biểu diễn dọc |
| EDA | Exploratory Data Analysis | Phân tích khám phá dữ liệu |
| FP-Growth | Frequent Pattern Growth | Thuật toán tăng trưởng mẫu phổ biến |
| FP-tree | Frequent Pattern Tree | Cây mẫu phổ biến |
| HR@K | Hit Rate at K | Tỷ lệ trúng trong K gợi ý đầu |
| IDCG | Ideal Discounted Cumulative Gain | DCG của danh sách lý tưởng |
| JSON | JavaScript Object Notation | Định dạng trao đổi dữ liệu JSON |
| KDD | Knowledge Discovery in Databases | Khám phá tri thức trong cơ sở dữ liệu |
| kNN | k-Nearest Neighbors | k láng giềng gần nhất |
| MBA | Market Basket Analysis | Phân tích giỏ hàng |
| NBR | Next-Basket Recommendation | Gợi ý giỏ hàng kế tiếp |
| NDCG@K | Normalized Discounted Cumulative Gain at K | Lợi ích tích lũy có chiết khấu chuẩn hóa |
| OOV | Out-Of-Vocabulary | Ngoài tập sản phẩm được hỗ trợ |
| P@K, R@K | Precision at K, Recall at K | Độ chính xác, độ phủ tại K |
| p50, p95, p99 | 50th, 95th, 99th percentile | Phân vị 50%, 95% và 99% của độ trễ |
| REST | Representational State Transfer | Kiểu kiến trúc dịch vụ web REST |
| RQ | Research Question | Câu hỏi nghiên cứu |
| TMĐT | – | Thương mại điện tử |
| UI | User Interface | Giao diện người dùng |

#! DANH MỤC KÝ HIỆU

| Ký hiệu | Ý nghĩa |
|---|---|
| $I$, $d = \|I\|$ | Tập toàn bộ sản phẩm và số sản phẩm |
| $D$ | Tập giao dịch dùng để khai phá luật |
| $t$ | Một giao dịch (đơn hàng), $t \subseteq I$ |
| $N$ | Số giao dịch trong $D$, tính cả giao dịch rỗng sau khi lọc; riêng trong @eq:rec-objective và @eq:hybrid, $N$ là số sản phẩm cần gợi ý |
| $Z$ | Một tập mục (itemset) |
| $X$, $Y$ | Tiền đề và hệ quả của luật $X \to Y$ |
| $\sigma(Z)$ | Số giao dịch chứa $Z$ (support count) |
| $\sigma_{min}$ | Ngưỡng support tuyệt đối |
| $\mathrm{supp}$, $\mathrm{conf}$, $\mathrm{lift}$ | Độ hỗ trợ, độ tin cậy, độ nâng |
| $C_k$, $L_k$ | Tập ứng viên và tập phổ biến có $k$ phần tử |
| $V$, $M = \|V\|$ | Tập sản phẩm được hỗ trợ (vocabulary) và kích thước |
| $B$ | Giỏ quan sát, đầu vào của hệ thống |
| $H$ | Tập mục tiêu, đáp án khi đánh giá |
| $K$ | Độ dài danh sách gợi ý khi đánh giá |
| $Q$ | Tập truy vấn đánh giá |
| $\mathcal{R}$, $\mathcal{R}(B)$ | Tập luật; tập luật được kích hoạt bởi giỏ $B$ |
| $\mathcal{R}_b$ | Tập luật có sản phẩm $b$ trong tiền đề (chỉ mục ngược) |
| $\mathrm{score}(y \mid B)$ | Điểm phù hợp của sản phẩm $y$ với giỏ $B$ |
| $\mathrm{pop}(y)$ | Độ phổ biến của sản phẩm $y$ trên dữ liệu khai phá |
| $\mathrm{Rec}_K$ | $K$ sản phẩm đầu của danh sách gợi ý |
| $\rho$ | Mật độ ma trận giao dịch |
| $p_q$ | Phân vị $q$ của độ trễ |
