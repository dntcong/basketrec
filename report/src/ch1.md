{{section: main}}

# GIỚI THIỆU ĐỀ TÀI {#sec:intro}

## Bối cảnh và lý do chọn đề tài {#sec:background}

Thương mại điện tử đã trở thành một kênh bán lẻ quan trọng ở Việt Nam. Theo Sách trắng Thương mại điện tử Việt Nam năm 2023 của Bộ Công Thương, quy mô thị trường thương mại điện tử bán lẻ năm 2023 đạt 20,5 tỷ USD, tăng khoảng 25% so với năm 2022 và chiếm khoảng 8% tổng mức bán lẻ hàng hóa và doanh thu dịch vụ tiêu dùng cả nước [@whitebook2023]. Báo cáo e-Conomy SEA 2026 của Google, Temasek và Bain & Company ước tính tổng giá trị giao dịch thương mại điện tử của Việt Nam đạt khoảng 26 tỷ USD năm 2025 và 32 tỷ USD năm 2026, tăng 22% [@economy2026]. Mỗi đơn hàng trong các hệ thống này ghi lại một tập sản phẩm được mua cùng một lần. Với hàng triệu đơn hàng, dữ liệu dạng giỏ hàng trở thành nguồn thông tin lớn về thói quen mua sắm.

Nếu cửa hàng chỉ hiển thị danh mục hoặc danh sách bán chạy, những mối liên hệ giữa các mặt hàng mà khách thường chọn cùng nhau sẽ bị bỏ qua. Phân tích giỏ hàng (Market Basket Analysis – MBA) khai thác các đồng xuất hiện này để hỗ trợ bố trí sản phẩm, thiết kế gói khuyến mãi và gợi ý bán chéo. Trên các sàn thương mại điện tử quen thuộc, khung “Thường được mua cùng” hoặc “Frequently bought together” bên cạnh giỏ hàng là ví dụ dễ thấy của gợi ý bán chéo. Linden và cộng sự mô tả cách Amazon.com triển khai gợi ý dựa trên quan hệ giữa các sản phẩm ở quy mô hàng chục triệu khách hàng [@linden2003].

Luật kết hợp là cách biểu diễn dễ hiểu cho các mẫu đồng mua. Một luật $X \to Y$ cho biết các giao dịch chứa tập sản phẩm $X$ cũng thường chứa $Y$. Luật chỉ mô tả sự đồng xuất hiện, không khẳng định $X$ là nguyên nhân dẫn đến việc mua $Y$. Agrawal, Imieliński và Swami đặt nền móng cho bài toán khai phá luật kết hợp trên dữ liệu giao dịch bán lẻ [@agrawal1993]. Thuật toán Apriori dùng tính chất “mọi tập con của tập phổ biến đều phổ biến” để cắt tỉa không gian tìm kiếm [@agrawal1994], còn FP-Growth nén dữ liệu vào cây FP-tree để không phải sinh tập ứng viên tường minh [@han2000].

Khóa luận nghiên cứu và xây dựng một hệ thống gợi ý sản phẩm theo giỏ hàng, gọi tắt là BasketRec. Hệ thống khai phá luật kết hợp từ dữ liệu đơn hàng ở giai đoạn ngoại tuyến, sau đó dùng các luật đã lưu để đề xuất những sản phẩm chưa có trong giỏ hàng hiện tại, kèm luật giải thích cho từng đề xuất.

Đề tài được lựa chọn vì ba lý do. Thứ nhất, dữ liệu giao dịch dạng giỏ hàng là loại dữ liệu mà hầu hết cửa hàng bán lẻ đều có, trong khi nhiều doanh nghiệp vừa và nhỏ không có hồ sơ người dùng, đánh giá tường minh hay hạ tầng để huấn luyện các mô hình học sâu. Một phương pháp chỉ cần lịch sử đơn hàng vì vậy dễ áp dụng hơn. Thứ hai, luật kết hợp cho kết quả có thể đọc hiểu trực tiếp dưới dạng “khách mua $X$ thường mua thêm $Y$”, giúp nhân viên kinh doanh kiểm tra và tin tưởng đề xuất của hệ thống. Thứ ba, các nghiên cứu gần đây về gợi ý giỏ hàng cho thấy những phương pháp đơn giản dựa trên tần suất và đồng xuất hiện vẫn là đối chứng rất mạnh, nhiều mô hình phức tạp không vượt được chúng một cách đáng kể [@li2023; @ferraridacrema2019]. Vì vậy, việc đánh giá nghiêm túc khi nào luật kết hợp mang lại giá trị và khi nào không, trên một bộ dữ liệu thực có quy mô lớn, vừa có ý nghĩa học thuật vừa có ý nghĩa ứng dụng.

@fig:basket-example minh họa ý tưởng của BasketRec: khi giỏ hàng có Organic Hass Avocado và Organic Raspberries, hệ thống tìm luật có tiền đề nằm trong giỏ và đề xuất Bag of Organic Bananas, đồng thời hiển thị luật cùng các chỉ số support, confidence, lift làm lời giải thích. Luật trong hình là luật bằng chứng mà hệ thống thật sự trả về cho giỏ hàng này, các chỉ số tính trên dữ liệu khai phá của mô hình cuối.

![Minh họa gợi ý bán chéo theo giỏ hàng kèm luật giải thích](report/assets/concepts/basket_example.png){#fig:basket-example width=15.5}

## Vấn đề cần giải quyết {#sec:problem}

Bài toán trung tâm của khóa luận gồm hai phần: chuyển dữ liệu đơn hàng thành một tập luật kết hợp có ích, rồi dùng tập luật đó để xếp hạng những sản phẩm chưa có trong giỏ hàng. Quy trình phải xử lý được dữ liệu thực có hàng trăm nghìn đơn hàng, hạn chế những luật đúng nhưng ít giá trị, và trả kết quả đủ nhanh khi khách hàng thao tác trên giỏ.

Nhóm xác định năm khó khăn chính. Một là dữ liệu giao dịch rất thưa: mỗi đơn hàng chỉ chứa khoảng mười sản phẩm trong khi danh mục có hàng chục nghìn sản phẩm, nên số tổ hợp cần xét tăng rất nhanh. Hai là ngưỡng support và confidence cùng lúc quyết định số lượng luật, độ bao phủ và độ tin cậy; ngưỡng quá cao làm mất gần hết luật, ngưỡng quá thấp làm chi phí khai phá tăng mạnh. Ba là confidence có thể cao chỉ vì sản phẩm hệ quả vốn đã phổ biến, nên cần xét thêm lift hoặc các độ đo khác. Bốn là luật kết hợp chỉ mô tả đồng xuất hiện trong cùng đơn, không mô hình hóa thứ tự thời gian hay quan hệ nhân quả. Năm là giỏ hàng trống, sản phẩm mới hoặc giỏ không khớp với tiền đề của luật nào sẽ không nhận được gợi ý từ luật.

Để các chương sau dùng thống nhất ký hiệu, bài toán được phát biểu hình thức như sau. Gọi $I = \{i_1, i_2, \ldots, i_d\}$ là tập sản phẩm và $D$ là tập giao dịch huấn luyện, mỗi giao dịch là một tập con của $I$:

$$ teacher:1.1 $$ {#eq:transactions}

Ở giai đoạn ngoại tuyến, cần tìm tập luật $\mathcal{R} = \{X \to Y\}$ thỏa các ngưỡng min_support, min_confidence và điều kiện lift lớn hơn 1. Ở giai đoạn trực tuyến, hệ thống nhận giỏ hàng hiện tại $B \subseteq I$ và số lượng $N$, rồi trả về danh sách có thứ tự gồm $N$ sản phẩm chưa có trong giỏ sao cho tổng điểm phù hợp lớn nhất:

$$ teacher:1.2 $$ {#eq:rec-objective}

trong đó $\mathrm{score}(y \mid B)$ là hàm điểm được xây dựng từ các luật được kích hoạt bởi $B$, định nghĩa tại @sec:ranking. Vì tổng trong @eq:rec-objective tách được theo từng sản phẩm, lời giải chính là $N$ sản phẩm có điểm cao nhất. Đầu vào của hệ thống là giỏ $B$ (có thể rỗng) và $N$. Đầu ra là danh sách $N$ sản phẩm, mỗi sản phẩm kèm điểm, nguồn gợi ý (từ luật hay từ danh sách phổ biến) và luật giải thích. Ràng buộc vận hành là độ trễ phản hồi ở phân vị 95% dưới 100 ms. @fig:problem-io tóm tắt đầu vào và đầu ra của bài toán. {.noindent}

![Phát biểu bài toán: từ giỏ hàng B đến danh sách Top-N](report/assets/diagrams/problem_io.png){#fig:problem-io width=15.5}

## Mục tiêu nghiên cứu {#sec:objectives}

### Mục tiêu tổng quát

Đánh giá tính khả thi và giới hạn của việc dùng luật kết hợp để gợi ý sản phẩm theo giỏ hàng hiện tại trên dữ liệu Instacart, thông qua một hệ thống có khả năng khai phá luật từ dữ liệu giao dịch, đề xuất Top-N sản phẩm chưa có trong giỏ kèm lời giải thích và phục vụ gợi ý qua giao diện web.

### Mục tiêu cụ thể

- **MT1.** Hệ thống hóa cơ sở lý thuyết về khai phá tập mục phổ biến, luật kết hợp, các độ đo đánh giá luật và hệ khuyến nghị Top-N.
- **MT2.** Xây dựng biểu diễn dữ liệu giao dịch Instacart phù hợp với bài toán, trong đó mỗi đơn hàng là một tập mã sản phẩm, cùng quy trình chia dữ liệu chống rò rỉ thông tin.
- **MT3.** Làm rõ sự khác biệt về số tập mục phổ biến, thời gian thực thi và bộ nhớ đỉnh giữa Apriori, FP-Growth và ECLAT trong cùng điều kiện thực nghiệm, khảo sát khả năng mở rộng theo số giao dịch, từ đó chọn thuật toán cho hệ thống.
- **MT4.** Đề xuất cơ chế sinh và xếp hạng gợi ý dựa trên luật kết hợp, gồm hàm điểm kết hợp confidence, lift và số lần xuất hiện của luật, cách tổng hợp khi nhiều luật cùng đề xuất một sản phẩm, và cơ chế lai bổ sung sản phẩm phổ biến khi luật không đủ ứng viên; so sánh với các đối chứng Random, Top-Popular và Item-kNN đồng xuất hiện.
- **MT5.** Đo chất lượng xếp hạng, độ bao phủ và độ trễ của hệ thống trên dữ liệu kiểm thử, có kiểm định thống kê cho các khác biệt.
- **MT6.** Làm rõ các trường hợp hệ thống không tạo được gợi ý phù hợp, giới hạn của phương pháp trên dữ liệu Instacart và các điều kiện cần để tái lập kết quả.

@tbl:objective-map cho biết mỗi mục tiêu được kiểm chứng bằng câu hỏi nghiên cứu, thí nghiệm và chỉ số nào, và kết quả được trình bày ở đâu.

Table: Liên kết mục tiêu, câu hỏi nghiên cứu và thí nghiệm {#tbl:objective-map widths=1.2,1.0,2.4,3.6,2.0 font=11.5}
| Mục tiêu | Câu hỏi | Thí nghiệm | Chỉ số | Trình bày tại |
|---|---|---|---|---|
| MT3 | RQ1 | E1 (so sánh thuật toán), E2 (mở rộng theo số giao dịch) | Thời gian, bộ nhớ đỉnh, số tập mục phổ biến | @sec:mining-results |
| MT4, MT5 | RQ2 | E3 (lưới ngưỡng), E6 (độ nhạy) | Số luật, RuleHitRate, độ bao phủ danh mục | @sec:mining-results, @sec:sensitivity |
| MT4, MT5 | RQ3 | E4 (so sánh phương pháp), E5 (hàm điểm), E7 (độ ổn định) | P@K, R@K, HR@K, NDCG@K; khoảng tin cậy bootstrap 95% | @sec:quality-results, @sec:sensitivity |
| MT5 | RQ4 | E9 (độ trễ API tuần tự và đồng thời) | p50, p95, p99, thông lượng, tỷ lệ lỗi | @sec:perf-test |
| MT6 | RQ5 | E8 (theo kích thước giỏ, ngành hàng, sản phẩm đuôi dài) | Tỷ lệ dự phòng, tỷ lệ OOV, chỉ số theo nhóm | @sec:error-analysis |

## Câu hỏi nghiên cứu {#sec:rq}

Khóa luận trả lời năm câu hỏi nghiên cứu, mỗi câu được đo bằng các chỉ số cụ thể ở @tbl:objective-map:

- **RQ1:** Trên cùng dữ liệu và môi trường, Apriori, FP-Growth và ECLAT khác nhau thế nào về thời gian, bộ nhớ và số tập mục phổ biến khai phá được, và sự khác biệt thay đổi ra sao khi hạ ngưỡng support hoặc tăng số giao dịch?
- **RQ2:** Thay đổi min_support và min_confidence ảnh hưởng thế nào đến số lượng luật, tỷ lệ truy vấn có luật được kích hoạt và độ bao phủ danh mục?
- **RQ3:** Trong những điều kiện nào (ngưỡng support và confidence, cách tổng hợp điểm, có hay không cơ chế lai), danh sách Top-N sinh từ luật kết hợp cho chất lượng xếp hạng tốt hơn các đối chứng Top-Popular và Item-kNN đồng xuất hiện, và khác biệt đó có ý nghĩa thống kê hay không?
- **RQ4:** Dịch vụ gợi ý có đạt yêu cầu độ trễ đã đặt ra trong kịch bản tải tuần tự và đồng thời được mô tả, đo lường hay không?
- **RQ5:** Hệ thống xử lý thế nào khi giỏ hàng trống, có sản phẩm ngoài tập hỗ trợ hoặc không có luật phù hợp, và chất lượng gợi ý thay đổi ra sao theo kích thước giỏ và độ phổ biến của sản phẩm?

## Đối tượng nghiên cứu

Đối tượng nghiên cứu gồm: dữ liệu giao dịch bán lẻ dạng giỏ hàng; các thuật toán khai phá tập mục phổ biến và luật kết hợp, tập trung vào Apriori, FP-Growth và ECLAT; các độ đo đánh giá luật và độ đo xếp hạng Top-N; phương pháp chuyển luật thành danh sách gợi ý theo giỏ hàng; và kiến trúc phần mềm phục vụ gợi ý trực tuyến.

## Phạm vi nghiên cứu {#sec:scope}

### Phạm vi dữ liệu

Dữ liệu nghiên cứu là bộ Instacart Online Grocery Shopping Dataset 2017, do Instacart công bố công khai cho mục đích phi thương mại [@instacart2017a]. Bộ dữ liệu gồm sáu tệp: orders, order_products__prior, order_products__train, products, aisles và departments, với 3.421.083 đơn hàng của 206.209 người dùng, 49.688 sản phẩm, 134 quầy hàng và 21 ngành hàng. Mỗi giao dịch được xác định bởi mã đơn hàng order_id và gồm các product_id thuộc đơn đó. Khóa luận lấy mẫu ngẫu nhiên 100.000 đơn hàng từ order_products__prior để khai phá luật và đánh giá; các thống kê chi tiết được trình bày tại Chương 4.

### Phạm vi không gian

Hệ thống được xây dựng và đánh giá trên máy tính cá nhân, với ứng dụng web mô phỏng một cửa hàng tạp hóa trực tuyến chạy trong container Docker. Kết quả không tự động đại diện cho hiệu quả khi triển khai tại một doanh nghiệp hay dưới tải sản xuất thực tế.

### Phạm vi thời gian

Đề tài được thực hiện từ ngày 15/08/2026 đến tháng 12/2026, theo tiến độ trình bày trong mục Tiến độ thực hiện đề tài.

### Phạm vi nội dung

Đề tài tập trung vào gợi ý dựa trên tập sản phẩm có trong giỏ hiện tại. Phạm vi không bao gồm cá nhân hóa theo hồ sơ người dùng, đánh giá tường minh, chuỗi hành vi dài hạn, giá bán, tồn kho hay suy luận quan hệ nhân quả. Việc dùng danh sách sản phẩm phổ biến khi giỏ trống hoặc khi luật không đủ ứng viên được xem là phương án vận hành, không phải mô hình cá nhân hóa.

## Phương pháp nghiên cứu {#sec:methodology}

Khóa luận kết hợp ba phương pháp nghiên cứu; trình tự thực hiện được thể hiện ở @fig:research-process.

### Nghiên cứu lý thuyết

Nhóm tổng hợp tài liệu về khai phá dữ liệu, luật kết hợp, các thuật toán khai phá tập mục phổ biến, các độ đo độ thú vị của luật, hệ khuyến nghị và phương pháp đánh giá danh sách gợi ý Top-N. Tài liệu được chọn theo ba nhánh: thuật toán khai phá, luật kết hợp cho khuyến nghị, và gợi ý giỏ hàng cùng phương pháp đánh giá. Kết quả là cơ sở lý thuyết ở Chương 2 và các quyết định thiết kế ở Chương 3.

### Nghiên cứu thực nghiệm

Nhóm cài đặt ba thuật toán khai phá trên cùng một cách biểu diễn dữ liệu, kiểm chứng tính đúng đắn bằng dữ liệu ví dụ nhỏ và bằng cách đối chiếu với thư viện mlxtend [@raschka2018], sau đó thực hiện chín thí nghiệm E1–E9 về chi phí khai phá, ảnh hưởng của ngưỡng, chất lượng gợi ý, độ nhạy, độ ổn định, phân tích lỗi và độ trễ dịch vụ. Toàn bộ thí nghiệm được viết trong notebook Jupyter có thể chạy lại từ đầu đến cuối với cấu hình và seed cố định.

Về đánh giá, khóa luận dùng giao thức đánh giá ngoại tuyến với tập kiểm thử tách riêng theo mã đơn hàng. Ngưỡng khai phá và hàm điểm chỉ được chọn trên tập kiểm định tách ra từ dữ liệu huấn luyện; tập kiểm thử chỉ dùng một lần để báo cáo kết quả cuối. Độ ổn định được kiểm tra bằng nhiều seed chia dữ liệu, và khác biệt giữa các phương pháp được kiểm định bằng bootstrap ghép cặp với khoảng tin cậy 95% [@efron1993].

### Phát triển phần mềm

Hệ thống BasketRec được phát triển theo mô hình khách – chủ: dịch vụ REST viết bằng Node.js với framework Express, kho luật lưu trong SQLite, giao diện viết bằng React, toàn bộ đóng gói thành một container Docker để chạy được trên máy khác. Các chức năng được kiểm thử bằng bộ ca kiểm thử tự động; hiệu năng được đo bằng các kịch bản tải tuần tự và đồng thời.

![Quy trình nghiên cứu của khóa luận](report/assets/diagrams/research_process.png){#fig:research-process width=15.5}

## Sản phẩm của đề tài

Đề tài tạo ra bốn sản phẩm:

- Báo cáo khóa luận trình bày cơ sở lý thuyết, phương pháp, kết quả đo thực tế, hạn chế và hướng phát triển.
- Mã nguồn thực nghiệm dạng notebook Jupyter: notebook chính chạy toàn bộ thí nghiệm của Chương 4 và xuất kho luật cho hệ thống, notebook phụ đo độ trễ dịch vụ cho Chương 5.
- Hệ thống BasketRec gồm dịch vụ API, kho luật SQLite và giao diện web cửa hàng mô phỏng, đóng gói Docker kèm hướng dẫn cài đặt.
- Bộ tệp kết quả thực nghiệm (bảng số liệu, hình, kho luật) dùng để tái lập và kiểm tra các con số trong báo cáo.

## Đóng góp của khóa luận {#sec:contributions}

So với phiên bản báo cáo trước của nhóm (ngày 02/11/2026) và các mô tả thường gặp về phân tích giỏ hàng, khóa luận có bốn đóng góp chính:

1. Xây dựng quy trình khai phá luật kết hợp và đánh giá gợi ý theo giỏ hàng trên Instacart với giao thức chống rò rỉ dữ liệu: vocabulary, độ phổ biến, ngưỡng và hàm điểm chỉ được xác định trên dữ liệu huấn luyện và kiểm định; tập kiểm thử chỉ dùng một lần.
2. So sánh định lượng ba thuật toán Apriori, FP-Growth và ECLAT về thời gian, bộ nhớ và khả năng mở rộng trên cùng dữ liệu, cùng cách cài đặt, kèm kiểm chứng rằng ba thuật toán cho cùng tập mục phổ biến.
3. Đề xuất hàm điểm kết hợp confidence, lift và số lần xuất hiện của luật cùng cơ chế lai luật – phổ biến; phân tích ảnh hưởng của từng thành phần (ablation) và so sánh với các đối chứng mạnh như Item-kNN, có kiểm định thống kê.
4. Xây dựng hệ thống BasketRec gồm dịch vụ Node.js/Express, kho luật SQLite và giao diện React, có giải thích cho từng gợi ý, được kiểm thử chức năng, đo hiệu năng và đóng gói Docker để triển khai trên máy khác.

## Ý nghĩa khoa học và thực tiễn

### Ý nghĩa khoa học

Khóa luận hệ thống hóa quy trình từ dữ liệu giao dịch đến luật kết hợp và từ luật đến danh sách gợi ý, đồng thời cung cấp bằng chứng định lượng có kiểm định thống kê về điều kiện để luật kết hợp hữu ích trong gợi ý giỏ hàng. Kết quả so sánh ba thuật toán khai phá trên cùng cách cài đặt giúp làm rõ ảnh hưởng của ngưỡng support và quy mô dữ liệu đến chi phí khai phá.

### Ý nghĩa thực tiễn

BasketRec là một mô hình mẫu cho thấy cách khai thác dữ liệu đơn hàng sẵn có để tạo gợi ý bán chéo có giải thích, chạy được trên phần cứng phổ thông. Hệ thống hỗ trợ khảo sát cơ hội bán chéo và có thể làm điểm khởi đầu cho các cửa hàng chưa có hạ tầng khuyến nghị. Tác động thực tế đến doanh thu và trải nghiệm khách hàng cần được kiểm chứng bằng thử nghiệm trực tuyến và nằm ngoài phạm vi khóa luận.

## Cấu trúc khóa luận

Ngoài phần mở đầu, khóa luận gồm sáu chương. Chương 1 giới thiệu bối cảnh, bài toán, mục tiêu, câu hỏi nghiên cứu, phạm vi, phương pháp và đóng góp. Chương 2 trình bày cơ sở lý thuyết về khai phá dữ liệu, hệ khuyến nghị, luật kết hợp và các độ đo, ba thuật toán Apriori, FP-Growth, ECLAT, các độ đo đánh giá danh sách gợi ý và tổng quan nghiên cứu liên quan. Chương 3 phân tích yêu cầu, thiết kế dữ liệu, kiến trúc và phương pháp xếp hạng đề xuất. Chương 4 trình bày thực nghiệm, kết quả định lượng, phân tích lỗi và thảo luận. Chương 5 trình bày việc xây dựng, đóng gói và kiểm thử hệ thống BasketRec. Chương 6 kết luận, trả lời các câu hỏi nghiên cứu, nêu hạn chế và hướng phát triển. Phần phụ lục cung cấp hướng dẫn cài đặt, kết quả đầy đủ, mã nguồn chính và tài liệu API.

## Tiểu kết chương 1

Chương 1 đã trình bày bối cảnh thương mại điện tử và nhu cầu gợi ý bán chéo, lý do chọn luật kết hợp làm phương pháp chính, phát biểu hình thức của bài toán gợi ý theo giỏ hàng, sáu mục tiêu cụ thể và năm câu hỏi nghiên cứu được liên kết với các thí nghiệm. Phạm vi dữ liệu, phương pháp nghiên cứu, sản phẩm và đóng góp của khóa luận cũng đã được xác định. Chương 2 tiếp theo trình bày cơ sở lý thuyết và tổng quan các nghiên cứu liên quan làm nền tảng cho phương pháp đề xuất.
