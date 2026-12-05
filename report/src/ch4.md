# THỰC NGHIỆM VÀ ĐÁNH GIÁ {#sec:experiments}

Chương này trình bày môi trường, dữ liệu, giao thức và kết quả của chín thí nghiệm E1–E9 trên bộ Instacart Online Grocery Shopping Dataset 2017. Mọi bảng số liệu và hình trong chương được sinh từ cùng một quy trình thực nghiệm chạy với cấu hình và seed cố định (cách chạy lại được trình bày ở Phụ lục A); kết quả độ trễ dịch vụ (E9) được trình bày tại @sec:perf-test.

## Môi trường thực nghiệm {#sec:environment}

Toàn bộ thực nghiệm chạy trên một máy tính cá nhân. Thời gian và bộ nhớ chỉ có ý nghĩa khi gắn với cấu hình cụ thể, nên @tbl:environment ghi đầy đủ phần cứng, hệ điều hành và phiên bản thư viện được ghi nhận tự động tại thời điểm chạy thực nghiệm.

{{include: experiments/results/tables/environment.md}}

Ba thuật toán khai phá được tự cài đặt bằng Python, không dùng thư viện khai phá có sẵn. ECLAT biểu diễn tập mã giao dịch bằng số nguyên Python dạng chuỗi bit (dựng ban đầu bằng hàm packbits của NumPy), nên phép giao tidset là phép AND trên số nguyên lớn, một thao tác được trình thông dịch thực hiện rất nhanh. Vì vậy, so sánh thời gian phản ánh cả thuật toán lẫn cấu trúc dữ liệu được chọn trong cùng một ngôn ngữ, và chỉ có giá trị trong phạm vi cài đặt này. Thư viện mlxtend chỉ được dùng để kiểm tra kết quả, không tham gia so sánh thời gian.

## Dữ liệu và phân tích khám phá {#sec:eda}

### Thống kê bộ dữ liệu gốc và mẫu nghiên cứu

@tbl:eda-full tổng hợp quy mô bộ dữ liệu gốc. @tbl:eda-sample so sánh dữ liệu khai phá của mô hình cuối (80.000 đơn) với tập kiểm thử (20.000 đơn) sau khi lấy mẫu.

{{include: experiments/results/tables/eda_full.md}}

{{include: experiments/results/tables/eda_sample.md}}

Bộ dữ liệu gốc sạch: không có dòng thiếu mã, dòng trùng hay mã sản phẩm lạ. Sau khi lấy mẫu, dữ liệu khai phá và tập kiểm thử có kích thước giỏ, tỷ lệ OOV và support của sản phẩm phổ biến nhất gần như giống nhau, cho thấy phép chia ngẫu nhiên không làm lệch dữ liệu. Hai đặc điểm quyết định thiết kế ngưỡng là độ thưa và đuôi dài: mật độ ma trận giao dịch chỉ {{val: data.density}}, sản phẩm phổ biến nhất (Banana) có support {{val: data.banana_support}}, và chỉ khoảng một trăm sản phẩm có support từ 0,01 trở lên. Vì vậy một ngưỡng support như 0,01 chỉ giữ lại một phần rất nhỏ danh mục, điều mà các thí nghiệm E1 và E3 xác nhận định lượng.

### Phân bố kích thước giỏ hàng và tần suất sản phẩm

![Phân bố kích thước giỏ hàng trong dữ liệu khai phá](experiments/figures/fig4_1_basket_size.png){#fig:basket-size width=14.5}

@fig:basket-size cho thấy kích thước giỏ lệch phải: phần lớn giỏ có dưới mười sản phẩm, trung vị 8, nhưng có giỏ tới vài chục sản phẩm. Giỏ càng nhỏ thì giỏ quan sát càng ít sản phẩm để kích hoạt luật, điểm được phân tích ở E8.

![Phân bố tần suất sản phẩm trên thang log–log](experiments/figures/fig4_2_product_frequency.png){#fig:product-frequency width=14.5}

@fig:product-frequency vẽ số đơn chứa mỗi sản phẩm theo hạng tần suất trên thang log–log. Đường gần thẳng là dấu hiệu của phân bố đuôi dài: một nhóm nhỏ sản phẩm chiếm phần lớn lượt mua, còn hàng nghìn sản phẩm chỉ xuất hiện trong vài chục đến vài trăm đơn, dưới ngưỡng $\sigma_{min}$ của hầu hết các mức support khảo sát.

![Hai mươi sản phẩm phổ biến nhất trong dữ liệu khai phá](experiments/figures/fig4_3_top_products.png){#fig:top-products width=15}

@fig:top-products cho thấy nhóm sản phẩm phổ biến nhất gần như toàn là rau củ quả tươi, đứng đầu là chuối và chuối hữu cơ, tiếp theo là dâu tây, rau chân vịt, bơ. @fig:departments xác nhận rau củ quả và sữa, trứng chiếm tỷ lệ lớn nhất trong các dòng đơn hàng. Đặc điểm này giải thích vì sao các luật có support cao chủ yếu xoay quanh vài sản phẩm tươi phổ biến, và vì sao Top-Popular là một đối chứng khó vượt trên dữ liệu này.

![Tỷ lệ lượt mua theo ngành hàng trong dữ liệu khai phá](experiments/figures/fig4_4_departments.png){#fig:departments width=15}

## Cài đặt và giao thức đánh giá {#sec:protocol}

### Cài đặt và kiểm chứng tính đúng đắn

Ba thuật toán nhận cùng đầu vào là danh sách giao dịch đã mã hóa và trả về cùng một kiểu kết quả là ánh xạ từ tập mục phổ biến đến số đếm, như mô tả tại @sec:mining-model. Trước khi chạy trên dữ liệu thật, notebook kiểm tra cả ba thuật toán trên dữ liệu ví dụ của @tbl:toy-db: kết quả phải đúng tám tập mục phổ biến với số đếm như @fig:apriori-steps, các luật Sữa → Bánh mì, Bơ → Bánh mì, Bánh mì → Bơ phải có confidence và lift như @tbl:toy-measures, và ví dụ @fig:ranking-metrics phải cho NDCG@5 ≈ 0,624. Trên dữ liệu thật, tập mục phổ biến và số đếm của ba thuật toán được so khớp với hàm fpgrowth của mlxtend ở mọi mức support (@tbl:e1-itemset-check).

{{include: experiments/results/tables/e1_itemset_check.md}}

### Thiết kế các thí nghiệm

@tbl:experiments liệt kê chín thí nghiệm và @tbl:param-grid là không gian tham số. Thí nghiệm E1–E3 đo chi phí khai phá và ảnh hưởng của ngưỡng; E4–E5 đo chất lượng gợi ý; E6–E7 kiểm tra độ nhạy và độ ổn định; E8 phân tích lỗi theo nhóm truy vấn; E9 đo độ trễ dịch vụ.

Table: Thiết kế các thí nghiệm {#tbl:experiments widths=1.1,3.0,6.3,5.0 font=11}
| Mã | Thí nghiệm | Thiết lập | Kết quả trình bày |
|---|---|---|---|
| E1 | So sánh Apriori, FP-Growth, ECLAT | 80.000 giao dịch, 7 mức min_support từ 0,0005 đến 0,05, max_len = 3; 1 lượt khởi động + 5 lượt đo; giới hạn 30 phút mỗi lượt | Bảng thời gian, bộ nhớ, số tập mục; @fig:mining-time, @fig:mining-memory |
| E2 | Khả năng mở rộng | N ∈ {10.000; 50.000; 100.000; 200.000; 500.000} đơn, min_support = 0,002 | @fig:scalability |
| E3 | Ảnh hưởng của ngưỡng | Lưới support × confidence trên tập kiểm định | Heatmap số luật, RuleHitRate, coverage, NDCG@10 (@fig:threshold-heatmaps) |
| E4 | So sánh phương pháp | Random, Top-Popular, Item-kNN, Luật thuần, Luật + lai; K ∈ {5; 10; 20} | Bảng P, R, HR, NDCG; @fig:method-comparison |
| E5 | Ablation hàm điểm | conf; lift; conf × lift; @eq:score-max; @eq:score-sum; @eq:score-noisy-or | Bảng và @fig:scoring-ablation |
| E6 | Độ nhạy | M ∈ {1.000; 2.000; 5.000; 10.000}; max_len ∈ {2; 3} | Bảng và @fig:sensitivity |
| E7 | Độ ổn định | 5 seed chia dữ liệu {42; 44; 45; 46; 47} | Trung bình ± độ lệch chuẩn; khoảng tin cậy bootstrap 95% |
| E8 | Phân tích theo nhóm | Theo kích thước giỏ, ngành hàng, độ phổ biến của sản phẩm mục tiêu | @fig:by-basket-size; ARP, Gini; ví dụ truy vấn |
| E9 | Độ trễ dịch vụ | Tuần tự 1.000 yêu cầu; đồng thời 10, 50, 100 người dùng | p50, p95, thông lượng, tỷ lệ lỗi (@sec:perf-test) |

Table: Không gian tham số của thí nghiệm {#tbl:param-grid widths=3.2,7.0,4.8 font=11.5}
| Tham số | Giá trị khảo sát | Ghi chú |
|---|---|---|
| Thuật toán khai phá | Apriori; FP-Growth; ECLAT | Cùng dữ liệu, cùng cách biểu diễn đầu vào |
| min_support | 0,0005; 0,001; 0,002; 0,005; 0,01; 0,03; 0,05 | σ_min = 40; 80; 160; 400; 800; 2.400; 4.000 với N = 80.000 |
| min_confidence | 0,01; 0,05; 0,1; 0,2; 0,3 | Chọn trên tập kiểm định |
| max_len | 3 (E6: 2; 3) | Tiền đề tối đa hai sản phẩm |
| Hàm điểm | conf; lift; conf × lift; max (3.7); sum (3.8); noisy-OR (3.9) | E5 |
| Lấp đầy danh sách | Không (Luật thuần); Có (Luật + lai) | E4 |
| Item-kNN k | 20; 50; 100 | Chọn trên tập kiểm định |
| K | 5; 10; 20 | Độ dài danh sách khi đánh giá |

### Giao thức đánh giá chất lượng gợi ý

Mỗi phương pháp được đánh giá trên cùng tập truy vấn: với mỗi đơn đủ điều kiện, giỏ quan sát $B$ được đưa vào phương pháp, danh sách 20 sản phẩm đầu được so với tập mục tiêu $H$, và các độ đo @eq:precision–@eq:ndcg được tính tại K = 5, 10, 20 từ cùng danh sách đó. Kết quả từng truy vấn được lưu lại để kiểm định ghép cặp. Giai đoạn chọn tham số dùng tập kiểm định; mô hình cuối, sau khi khai phá lại trên 80.000 đơn, được đánh giá đúng một lần trên tập kiểm thử. Tiêu chí chọn là NDCG@10 vì độ đo này xét cả việc trúng lẫn vị trí của sản phẩm đúng.

Các khác biệt giữa hai phương pháp được kiểm định bằng bootstrap ghép cặp trên các truy vấn của tập kiểm thử với 10.000 lần lấy mẫu lại [@efron1993]; công thức khoảng tin cậy @eq:bootstrap, độ thay đổi tương đối @eq:relative-change và cận trên của Precision @eq:precision-bound được trình bày cùng kết quả tại @sec:quality-results.

### Lưu trữ và tái lập kết quả

Toàn bộ tham số thực nghiệm được khai báo trong tệp experiments/config.yaml, gồm đường dẫn dữ liệu, seed, lưới ngưỡng, max_len, các hàm điểm, giá trị K, số lượt đo và giới hạn thời gian. Notebook đọc tệp này ở cell đầu tiên; muốn chạy lại với tham số khác chỉ cần sửa cấu hình, không sửa code. Mỗi thí nghiệm ghi kết quả vào thư mục experiments/results dưới dạng tệp CSV (số liệu thô), tệp JSON (số liệu tóm tắt) và tệp Markdown (bảng đã định dạng để đưa vào báo cáo); các hình được lưu vào experiments/figures. Kết quả từng truy vấn của tập kiểm thử được lưu riêng để có thể tính lại các kiểm định ghép cặp. Phiên bản thư viện được ghim trong experiments/requirements.txt, mã nguồn được quản lý bằng Git; báo cáo được dựng tự động từ các tệp kết quả, nên mọi con số trong chương này trùng với lần chạy notebook gần nhất.

Notebook có hai chế độ chạy. Chế độ quick dùng mẫu 20.000 đơn và lưới rút gọn để kiểm tra nhanh toàn bộ quy trình trong vài phút; chế độ full chạy đầy đủ chín thí nghiệm như mô tả. Các số liệu trong khóa luận đều lấy từ chế độ full.

## Kết quả khai phá (E1–E3) {#sec:mining-results}

### So sánh ba thuật toán (E1)

{{include: experiments/results/tables/e1_mining.md}}

Để so sánh chi phí giữa hai thuật toán, khóa luận dùng tỷ số tăng tốc và tỷ số bộ nhớ, tính từ trung vị thời gian và bộ nhớ đỉnh:

$$ teacher:4.1 $$ {#eq:speedup}

@tbl:e1-mining và @fig:mining-time cho thấy ba thuật toán phản ứng khác nhau khi hạ ngưỡng. Ở min_support {{val: e1.lowest.support}} ($\sigma_{min}$ = {{val: e1.lowest.min_count}}, {{val: e1.lowest.n_itemsets}} tập mục phổ biến), FP-Growth mất {{val: e1.lowest.fpgrowth_s}} s so với {{val: e1.lowest.apriori_s}} s của Apriori, tức tỷ số tăng tốc {{val: e1.lowest.speedup_fpgrowth}} theo @eq:speedup, vì FP-Growth không sinh ứng viên tường minh và chỉ quét dữ liệu hai lần. ECLAT chậm nhất ở ngưỡng này ({{val: e1.lowest.eclat_s}} s) do phải giao tập mã giao dịch cho rất nhiều cặp ứng viên. Khi ngưỡng tăng, tình hình đảo ngược: từ min_support 0,005, số tập mục chỉ còn vài trăm trở xuống, chi phí dựng FP-tree lớn hơn phần tiết kiệm được, nên FP-Growth chậm hơn Apriori và ECLAT nhanh nhất; ở min_support {{val: e1.highest.support}} chỉ còn {{val: e1.highest.n_itemsets}} tập mục và ECLAT mất {{val: e1.highest.eclat_s}} s so với {{val: e1.highest.apriori_s}} s của Apriori và {{val: e1.highest.fpgrowth_s}} s của FP-Growth. Trên toàn lưới, tỷ số tăng tốc của FP-Growth so với Apriori dao động trong khoảng {{val: e1.speedup_range}}. Không lượt chạy nào vượt giới hạn 30 phút.

![Thời gian khai phá theo min_support (trục tung thang log)](experiments/figures/fig4_5_mining_time.png){#fig:mining-time width=14.5}

Về bộ nhớ (@fig:mining-memory), ở ngưỡng thấp nhất Apriori tốn nhiều nhất ({{val: e1.lowest.apriori_mb}} MB) vì giữ toàn bộ ứng viên và bộ đếm của mỗi mức; FP-Growth tốn ít hơn {{val: e1.lowest.memratio_fpgrowth}} lần nhờ cây nén, và ECLAT tốn ít nhất ({{val: e1.lowest.eclat_mb}} MB) vì chỉ giữ tập mã giao dịch của các nhánh đang duyệt. Thứ tự này chỉ đúng ở các ngưỡng thấp: ECLAT tốn ít bộ nhớ nhất đến min_support 0,002, còn FP-Growth chỉ tốn ít hơn Apriori ở 0,0005 và 0,001. Từ 0,002 trở lên, số ứng viên của Apriori giảm nhanh nên Apriori tốn ít bộ nhớ hơn FP-Growth, và từ 0,005 trở lên Apriori tốn ít nhất trong ba thuật toán, trong khi FP-Growth luôn phải dựng cây cho toàn bộ giao dịch (@tbl:e1-mining). Kết quả này cho thấy không thể kết luận một thuật toán luôn tốt hơn: ưu thế của FP-Growth chỉ rõ ở ngưỡng thấp, mà đây lại là vùng ngưỡng bài toán gợi ý cần (E3). Vì ba thuật toán cho cùng kết quả, các thí nghiệm E3–E8 dùng FP-Growth.

![Bộ nhớ đỉnh theo min_support (trục tung thang log)](experiments/figures/fig4_6_mining_memory.png){#fig:mining-memory width=14.5}

### Khả năng mở rộng theo số giao dịch (E2)

@fig:scalability đo thời gian khai phá tại min_support {{val: e2.support}} khi số giao dịch tăng từ {{val: e2.n_min}} lên {{val: e2.n_max}}. Trên thang log–log, độ dốc của đường thời gian là {{val: e2.apriori.slope}} với Apriori, {{val: e2.fpgrowth.slope}} với FP-Growth và {{val: e2.eclat.slope}} với ECLAT. Độ dốc bằng 1 nghĩa là thời gian tỷ lệ thuận với số giao dịch: FP-Growth và ECLAT mở rộng xấp xỉ tuyến tính, còn Apriori tăng chậm hơn tuyến tính, có thể do phần chi phí không phụ thuộc số giao dịch như sinh ứng viên chiếm tỷ lệ lớn hơn ở mẫu nhỏ. Vì ngưỡng là tỷ lệ, số tập mục phổ biến thay đổi ít khi N tăng, nên chi phí chủ yếu đến từ số lần duyệt giao dịch; với {{val: e2.n_max}} giao dịch, thời gian khai phá của Apriori, FP-Growth và ECLAT lần lượt là {{val: e2.apriori.time_max_s}} s, {{val: e2.fpgrowth.time_max_s}} s và {{val: e2.eclat.time_max_s}} s. Như vậy, với cỡ dữ liệu lớn nhất đã đo ({{val: e2.n_max}} trên khoảng 3,2 triệu đơn của order_products__prior), cả ba thuật toán chạy xong trong thời gian chấp nhận được ở mức ngưỡng này. Nếu xu hướng trên được giữ, có thể kỳ vọng toàn bộ dữ liệu cũng khai phá được, nhưng khóa luận chưa đo trực tiếp trường hợp này.

![Thời gian khai phá theo số giao dịch tại min_support = 0,002](experiments/figures/fig4_7_scalability.png){#fig:scalability width=14.5}

### Ảnh hưởng của ngưỡng support và confidence (E3)

{{include: experiments/results/tables/e3_grid.md}}

![Số luật, RuleHitRate, coverage và NDCG@10 theo ngưỡng trên tập kiểm định](experiments/figures/fig4_8_threshold_heatmaps.png){#fig:threshold-heatmaps width=15.5}

@tbl:e3-grid và @fig:threshold-heatmaps cho thấy support là tham số quyết định. Ở min_support 0,03 và 0,05, lưới không sinh luật nào nên NDCG@10 bằng đúng Top-Popular ({{val: sel.valid_toppop}}); khi hạ ngưỡng, số luật, RuleHitRate và độ bao phủ danh mục tăng đều, kéo NDCG@10 lên {{val: sel.valid_metric}} ở ngưỡng thấp nhất. Ngược lại, min_confidence 0,01 và 0,05 cho kết quả gần như trùng nhau vì các luật bị lọc thêm có confidence rất thấp nên đóng góp nhỏ vào điểm; từ 0,2 trở lên, ngưỡng confidence loại cả những luật hữu ích và làm giảm NDCG@10. Toàn bộ 35 cấu hình có ở Phụ lục B.

{{include: experiments/results/tables/selection.md}}

Các tham số được chọn theo NDCG@10 trên tập kiểm định (@tbl:selection) nằm ở biên của lưới: support và confidence đều ở mức thấp nhất. Điều này gợi ý hạ ngưỡng hơn nữa có thể còn cải thiện chất lượng, nhưng số tập mục phổ biến và chi phí khai phá tăng rất nhanh khi ngưỡng giảm (@tbl:e1-itemset-check), nên khóa luận giữ lưới đã đặt ra và ghi nhận đây là một hạn chế (@sec:validity). Với hàm điểm, tổng có trọng số @eq:score-sum tốt nhất; với Item-kNN, k = {{val: sel.knn_k}} tốt nhất.

## Kết quả chất lượng gợi ý (E4–E5) {#sec:quality-results}

### So sánh các phương pháp (E4)

Để mô tả độ lớn của khác biệt giữa một phương pháp và đối chứng, khóa luận dùng độ thay đổi tương đối:

$$ teacher:4.2 $$ {#eq:relative-change}

Khi đọc Precision@K cần lưu ý rằng giá trị tuyệt đối bị chặn bởi kích thước tập mục tiêu: với $|H|$ nhỏ, Precision@K không thể vượt quá

$$ teacher:4.3 $$ {#eq:precision-bound}

Ví dụ với $|H| = 2$ thì Precision@10 không vượt quá 20%; vì vậy Precision cần được đọc cùng Recall, HitRate và NDCG. Các khác biệt nhỏ cần được kiểm định trước khi kết luận. Khóa luận dùng bootstrap ghép cặp: lấy mẫu có hoàn lại $|Q|$ truy vấn, tính hiệu trung bình của chỉ số giữa hai phương pháp trên mẫu, lặp lại 10.000 lần và lấy phân vị 2,5% và 97,5% làm khoảng tin cậy 95%:

$$ teacher:4.4 $$ {#eq:bootstrap}

trong đó $m_q^A$, $m_q^B$ là chỉ số của hai phương pháp trên cùng truy vấn $q$ và $\bar{d}^*$ là trung bình trên một mẫu bootstrap. Nếu khoảng tin cậy không chứa 0, khác biệt có ý nghĩa ở mức 5%. {.noindent}

{{include: experiments/results/tables/e4_methods.md}}

@tbl:e4-methods và @fig:method-comparison cho thấy ba nhóm kết quả rõ rệt. Random gần như không trúng, xác nhận giao thức không bị rò rỉ thông tin từ tập mục tiêu. Ở K = 10, Luật + lai đạt Precision {{val: e4.hybrid.p10}}, Recall {{val: e4.hybrid.r10}}, HitRate {{val: e4.hybrid.hr10}} và NDCG {{val: e4.hybrid.ndcg10}}, cao hơn Top-Popular ở cả bốn độ đo; theo @eq:relative-change, mức tăng là {{val: e4_bootstrap.hybrid_vs_toppop.hr.relative}} về HitRate@10 và {{val: e4_bootstrap.hybrid_vs_toppop.ndcg.relative}} về NDCG@10. Item-kNN đạt NDCG@10 = {{val: e4.knn.ndcg10}}, cao nhất trong năm phương pháp ở mọi K. Giá trị tuyệt đối của Precision thấp là do bản chất giao thức chứ không do mô hình kém: tập mục tiêu chỉ chiếm 20% giỏ hàng, nên trên {{val: e4.n_test_queries}} truy vấn kiểm thử $|H|$ trung bình chỉ là 1,62 sản phẩm (65,1% truy vấn chỉ bị che một sản phẩm, 84,3% bị che không quá hai). Theo @eq:precision-bound, trung bình cận trên của Precision@10 trên tập kiểm thử chỉ là 0,162, nên Precision@10 = {{val: e4.hybrid.p10}} của Luật + lai tương ứng khoảng 12% mức trần này. Thêm vào đó, mỗi phương pháp phải chọn 10 sản phẩm trong toàn bộ 5.000 sản phẩm của tập hỗ trợ chứ không chọn trong một tập ứng viên nhỏ được lấy mẫu sẵn. Vì vậy HitRate@10 = {{val: e4.hybrid.hr10}} có ý nghĩa thực tế rõ hơn: cứ khoảng 5,5 giỏ hàng thì có một giỏ mà danh sách 10 gợi ý chứa đúng sản phẩm khách đã thực sự mua.

![Chất lượng gợi ý của các phương pháp trên tập kiểm thử](experiments/figures/fig4_11_method_comparison.png){#fig:method-comparison width=15}

{{include: experiments/results/tables/e4_bootstrap.md}}

Bootstrap ghép cặp (@tbl:e4-bootstrap) cho thấy mọi khác biệt giữa Luật + lai với Top-Popular, giữa Luật thuần với Top-Popular và giữa Luật + lai với Item-kNN đều có ý nghĩa ở mức 5%: khoảng tin cậy 95% không chứa 0. Với NDCG@10 giữa Luật + lai và Top-Popular, {{val: e4.significance_text}}

Có ba nguyên nhân khiến luật vượt Top-Popular. Thứ nhất, ở ngưỡng thấp, luật kích hoạt cho {{val: e4.rule_hit_rate}} số truy vấn và đưa vào danh sách những sản phẩm liên quan đến giỏ hàng cụ thể chứ không chỉ sản phẩm bán chạy nhất; trên tập con các truy vấn có luật được kích hoạt (@tbl:e4-rule-subset), khoảng cách với Top-Popular còn lớn hơn trên toàn tập. Thứ hai, hàm điểm @eq:score-sum cộng bằng chứng của nhiều luật cùng đề xuất một sản phẩm, nên sản phẩm được nhiều món trong giỏ cùng chỉ tới được xếp cao. Thứ ba, cơ chế lai @eq:hybrid bảo đảm danh sách luôn đủ K phần tử, khắc phục điểm yếu của Luật thuần khi luật chỉ sinh vài ứng viên: Luật + lai cao hơn Luật thuần ở mọi K. Ngược lại, Item-kNN vượt luật vì không cần ngưỡng support: mọi cặp sản phẩm cùng xuất hiện, kể cả cặp hiếm dưới $\sigma_{min}$, đều đóng góp vào độ tương tự, nên Item-kNN phủ được nhiều sản phẩm hơn hẳn (độ bao phủ {{val: e4.knn.coverage}} so với {{val: e4.hybrid.coverage}}) và trúng được những mục tiêu ít phổ biến mà luật bỏ sót (@sec:error-analysis).

{{include: experiments/results/tables/e4_rule_subset.md}}

### Ablation hàm điểm (E5)

{{include: experiments/results/tables/e5_scoring.md}}

@tbl:e5-scoring và @fig:scoring-ablation so sánh sáu hàm điểm trên cùng tập luật của cấu hình được chọn. Tổng có trọng số @eq:score-sum tốt nhất trên cả hai tập ({{val: e5.weighted_sum.valid}} trên tập kiểm định và {{val: e5.weighted_sum.test}} trên tập kiểm thử), tiếp theo là lấy lớn nhất @eq:score-max và chỉ confidence. Thứ tự các hàm điểm gần như giữ nguyên giữa hai tập, nên việc chọn hàm điểm trên tập kiểm định không bị quá khớp. Dùng riêng lift cho kết quả kém nhất ({{val: e5.lift.test}}) vì lift ưu tiên luật giữa các sản phẩm hiếm, như các vị sữa chua hạnh nhân ở @tbl:top10-lift, vốn ít khi là thứ khách hàng mua tiếp. Kết quả cho thấy độ đo dùng cho từng luật ảnh hưởng lớn nhất: chuyển từ lift sang trọng số $w(r)$ nâng NDCG@10 kiểm định từ {{val: e5.lift.valid}} lên {{val: e5.weighted_max.valid}}. Cách tổng hợp nhiều luật chỉ làm thay đổi ở chữ số thập phân thứ ba: tổng @eq:score-sum cao hơn lấy lớn nhất một chút ({{val: e5.weighted_sum.valid}} so với {{val: e5.weighted_max.valid}}), còn noisy-OR thấp hơn lấy lớn nhất của cùng độ đo confidence ({{val: e5.noisy_or.valid}} so với {{val: e5.conf.valid}}).

![So sánh các hàm điểm trên tập kiểm định và tập kiểm thử](experiments/figures/fig4_13_scoring_ablation.png){#fig:scoring-ablation width=14.5}

## Độ nhạy và độ ổn định (E6–E7) {#sec:sensitivity}

{{include: experiments/results/tables/e6_sensitivity.md}}

@tbl:e6-sensitivity và @fig:sensitivity cho thấy kích thước vocabulary M ảnh hưởng mạnh hơn max_len. Khi M tăng từ 1.000 lên 10.000, tỷ lệ lượt mua thuộc sản phẩm ngoài tập hỗ trợ trên tập kiểm định (@eq:oov) giảm từ {{val: e6.m1000_len3.oov}} xuống {{val: e6.m10000_len3.oov}}, nhưng NDCG@10 giảm vì các mục tiêu được thêm vào là sản phẩm ít phổ biến, khó dự đoán; Top-Popular giảm theo cùng xu hướng nên khoảng cách tương đối giữa luật và Top-Popular gần như giữ nguyên. Cần lưu ý mỗi giá trị M dùng một tập truy vấn khác nhau vì mục tiêu được giới hạn trong vocabulary, nên chỉ so sánh các phương pháp trong cùng một dòng. Với M = 5.000, max_len = 3 tăng số luật từ {{val: e6.m5000_len2.rules}} lên {{val: e6.m5000_len3.rules}} nhưng NDCG@10 gần như không đổi ({{val: e6.m5000_len3.ndcg}} so với {{val: e6.m5000_len2.ndcg}}): phần lớn giá trị gợi ý đến từ luật một tiền đề.

![Ảnh hưởng của kích thước vocabulary và max_len](experiments/figures/fig4_14_sensitivity.png){#fig:sensitivity width=14.5}

{{include: experiments/results/tables/e7_stability.md}}

@tbl:e7-stability lặp lại toàn bộ quy trình lấy mẫu, chia dữ liệu, khai phá và đánh giá với năm seed khác nhau, giữ nguyên tham số đã chọn. Độ lệch chuẩn của mọi độ đo nhỏ hơn nhiều lần khoảng cách giữa các phương pháp, thứ tự trung bình Item-kNN, Luật + lai, Luật thuần, Top-Popular không đổi, và chênh lệch NDCG@10 giữa Luật + lai và Top-Popular ({{val: e7.diff_ndcg}}) có ý nghĩa thống kê ở {{val: e7.n_significant}}/{{val: e7.n_seeds}} seed. Kết luận của E4 vì vậy không phụ thuộc vào một lần chia dữ liệu cụ thể.

## Phân tích các luật tiêu biểu và trực quan hóa {#sec:rule-analysis}

Mô hình cuối có {{val: rules.n_rules}} luật, trong đó {{val: rules.share_len2}} có tiền đề hai sản phẩm. @tbl:top10-lift liệt kê mười luật có lift cao nhất. Tất cả đều là luật giữa các biến thể của cùng một dòng sản phẩm (các vị sữa chua hạnh nhân, sữa chua Hy Lạp, đồ ăn dặm Stage 1), với support rất thấp và lift hàng trăm: khách mua một vị thường mua thêm vị khác cùng dòng. Các luật này đúng nhưng chỉ áp dụng cho một nhóm khách rất nhỏ, nên ít giá trị gợi ý; đây cũng là lý do lift đơn lẻ là hàm điểm kém nhất ở E5. Danh sách 50 luật có lift cao nhất ở @tbl:top50-rules (Phụ lục E).

{{include: experiments/results/tables/top10_lift.md}}

![Phân bố support và confidence của các luật, tô màu theo lift](experiments/figures/fig4_9_rule_scatter.png){#fig:rule-scatter width=14.5}

@fig:rule-scatter cho thấy đa số luật có support rất thấp và confidence dưới 0,3; các luật có lift cao tập trung ở vùng support thấp, còn các luật support cao giữa các sản phẩm tươi phổ biến có lift chỉ từ khoảng 1,4 đến 3. Nhóm luật support cao này được kích hoạt thường xuyên vì tiền đề là sản phẩm phổ biến, nhưng riêng chúng chưa đủ tạo khác biệt: ở min_support 0,01, lưới chỉ sinh vài chục luật như vậy (@tbl:e3-grid-full) và NDCG@10 gần như bằng Top-Popular (@tbl:e3-grid); chất lượng chỉ tăng rõ khi hạ ngưỡng để có thêm nhiều luật support thấp. @fig:rule-network vẽ các luật lift cao nhất: các cụm tách rời tương ứng với từng dòng sản phẩm, xác nhận nhận xét ở trên.

![Đồ thị mạng các luật có lift cao nhất](experiments/figures/fig4_10_rule_network.png){#fig:rule-network width=15.5}

## Phân tích lỗi (E8) {#sec:error-analysis}

Để đo mức độ danh sách gợi ý tập trung vào sản phẩm phổ biến, khóa luận dùng độ phổ biến trung bình của sản phẩm được gợi ý (ARP) và hệ số Gini của tần suất xuất hiện các sản phẩm trong danh sách gợi ý [@abdollahpouri2019]:

$$ teacher:4.5 $$ {#eq:arp}

$$ teacher:4.6 $$ {#eq:gini}

trong đó $p_{(j)}$ là tỷ lệ số lần sản phẩm thứ $j$ được gợi ý, sắp tăng dần. Hệ số Gini gần 1 nghĩa là gợi ý tập trung vào rất ít sản phẩm, gần 0 nghĩa là các sản phẩm được gợi ý đồng đều. {.noindent}

Trước khi đi vào từng nhóm, cần nhắc lại hai trường hợp hệ thống không thể gợi ý bằng luật. Thứ nhất, {{val: e4.oov_rate}} lượt mua trong tập kiểm thử thuộc sản phẩm ngoài tập hỗ trợ (@eq:oov). Các sản phẩm này bị loại khỏi giỏ quan sát B và tập mục tiêu H trước khi đánh giá nên không làm thay đổi các độ đo, nhưng hệ thống cũng không bao giờ gợi ý được chúng. Thứ hai, {{val: e4.fallback_rate}} số truy vấn không kích hoạt luật nào; với các truy vấn này Luật + lai trả đúng danh sách Top-Popular và đánh dấu fallback_used.

{{include: experiments/results/tables/e8_basket_size.md}}

@tbl:e8-basket-size và @fig:by-basket-size cho thấy RuleHitRate tăng nhanh theo kích thước giỏ quan sát: với giỏ chỉ một sản phẩm, khoảng một nửa số truy vấn có luật được kích hoạt và Luật + lai phải dựa nhiều vào danh sách phổ biến; với giỏ từ tám sản phẩm, gần như mọi truy vấn đều có luật. NDCG@10 của mọi phương pháp tăng theo $|B|$, và khoảng cách giữa Luật thuần với Luật + lai thu hẹp dần khi luật đủ ứng viên để lấp danh sách. Ở giỏ một sản phẩm, Luật thuần còn thấp hơn Top-Popular; cơ chế lai là điều kiện để luật không thua đối chứng trong trường hợp này.

![Chất lượng gợi ý theo kích thước giỏ quan sát](experiments/figures/fig4_12_by_basket_size.png){#fig:by-basket-size width=14.5}

{{include: experiments/results/tables/e8_department.md}}

Theo ngành hàng của sản phẩm mục tiêu (@tbl:e8-department), luật trúng tốt nhất với rau củ quả, ngành có nhiều mục tiêu nhất và cũng là ngành của hầu hết sản phẩm phổ biến. Ở các ngành như gia vị, thịt, đồ ăn sáng, luật gần như không trúng trong khi Item-kNN vẫn trúng được một phần nhỏ; Top-Popular chỉ trúng ở hai ngành có sản phẩm nằm trong danh sách phổ biến. Đáng chú ý, Item-kNN trúng tốt ở các ngành có hành vi mua theo dòng sản phẩm như mẹ và bé, đồ uống có cồn, nơi các cặp sản phẩm hiếm không đạt ngưỡng support nên luật gần như không có.

{{include: experiments/results/tables/e8_popularity.md}}

Theo độ phổ biến (@tbl:e8-popularity), mọi phương pháp trừ Random trúng tốt nhóm 100 sản phẩm phổ biến nhất. Với nhóm hạng 1.001–5.000, luật gần như không trúng, còn Item-kNN vẫn trúng khoảng 5% mục tiêu. Độ phổ biến trung bình @eq:arp và hệ số Gini @eq:gini xác nhận gợi ý từ luật thiên mạnh về sản phẩm phổ biến: Gini@10 của Luật + lai là {{val: e8.gini.hybrid}}, gần với {{val: e8.gini.toppop}} của Top-Popular và cao hơn {{val: e8.gini.knn}} của Item-kNN. Đây là hạn chế cố hữu của luật kết hợp với ngưỡng support chung cho mọi sản phẩm.

{{include: experiments/results/tables/e8_examples.md}}

@tbl:e8-examples minh họa năm tình huống trên năm đơn khác nhau của tập kiểm thử. Ở tình huống thứ nhất, chuỗi luật giữa các sản phẩm tươi đưa đúng mục tiêu Organic Raspberries vào vị trí thứ năm. Ở tình huống thứ hai, luật được kích hoạt và lấp đủ năm vị trí đầu nhưng mục tiêu Orange Bell Pepper không nằm trong số đó. Ở tình huống thứ ba, đơn có tám sản phẩm ngoài tập hỗ trợ nên giỏ quan sát chỉ còn một sản phẩm, không kích hoạt luật nào và danh sách hoàn toàn lấy từ Top-Popular. Ở tình huống thứ tư, mục tiêu Zero Vitamin Water thuộc nhóm đuôi dài và giỏ gồm các loại nước vitamin ít phổ biến, không có luật nào đạt ngưỡng nên Luật + lai trượt; trong khi đó Item-kNN, vốn dùng cả các cặp đồng xuất hiện hiếm, xếp đúng mục tiêu ở vị trí thứ tư. Ở tình huống cuối, một sản phẩm của đơn nằm ngoài tập hỗ trợ và bị loại; luật đề xuất Organic Strawberries trong khi mục tiêu là Strawberries, hai phiên bản của cùng một loại quả được coi là hai sản phẩm khác nhau nên gợi ý gần đúng vẫn bị tính là trượt. Ở truy vấn này, các gợi ý từ luật còn đẩy Strawberries từ vị trí thứ chín của Top-Popular xuống vị trí 16, tức luật có thể làm kết quả của một truy vấn xấu đi so với danh sách phổ biến.

## Thảo luận và so sánh với nghiên cứu liên quan {#sec:discussion}

Kết quả của khóa luận phù hợp với các nhận định trong tài liệu. Về thuật toán, ở các ngưỡng thấp nhất FP-Growth vừa nhanh hơn vừa tiết kiệm bộ nhớ hơn Apriori do không sinh ứng viên tường minh và nén dữ liệu bằng FP-tree [@han2000], còn ECLAT với biểu diễn dọc tốn ít bộ nhớ nhất ở các ngưỡng đến 0,002 [@zaki2000]. Ở ngưỡng cao, khi số tập mục rất nhỏ, chi phí cố định của việc dựng cây làm FP-Growth mất ưu thế, đúng với nhận xét rằng không có thuật toán khai phá tập mục phổ biến nào tốt nhất trên mọi bộ dữ liệu và mọi ngưỡng [@fournierviger2017]. Kết quả này không mâu thuẫn với các công bố gốc mà làm rõ điều kiện áp dụng: ưu thế của FP-Growth chỉ rõ khi ngưỡng thấp, đúng vùng ngưỡng mà bài toán gợi ý cần.

Về chất lượng gợi ý, việc Top-Popular là đối chứng mạnh và một phương pháp đơn giản dựa trên đồng xuất hiện như Item-kNN vượt luật phù hợp với kết quả của Li và cộng sự [@li2023], nơi các phương pháp đơn giản dựa trên tần suất cạnh tranh được với nhiều mô hình học sâu trong bài toán gợi ý giỏ hàng tiếp theo, và với cảnh báo của Ferrari Dacrema và cộng sự [@ferraridacrema2019] rằng phương pháp mới thường không vượt được các đối chứng đơn giản được tinh chỉnh tốt. Khóa luận vì vậy tinh chỉnh cả đối chứng (k của Item-kNN) trên cùng tập kiểm định như phương pháp đề xuất. Hiện tượng luật tập trung vào sản phẩm phổ biến ở ngưỡng support cao, và việc phải hạ ngưỡng rất thấp mới có đủ luật cho sản phẩm ít phổ biến, đã được Lin, Alvarez và Ruiz chỉ ra [@lin2002]; nhóm tác giả đề xuất khai phá với support thích nghi theo từng sản phẩm, một hướng có thể áp dụng trực tiếp cho BasketRec.

Kết quả của cơ chế lai @eq:hybrid cho thấy lấp đầy danh sách bằng sản phẩm phổ biến là cách đơn giản và hiệu quả để luật không bị thiệt ở các truy vấn có ít luật: Luật + lai cao hơn Luật thuần ở mọi K và vượt Top-Popular có ý nghĩa thống kê, ổn định qua năm seed. Điểm mạnh riêng của luật so với Item-kNN là khả năng giải thích: mỗi gợi ý đi kèm một luật với support, confidence và lift mà người dùng hiểu được (@fig:ui-explain), trong khi điểm tương đồng cosine của Item-kNN khó diễn giải hơn với khách hàng. Trong bối cảnh khóa luận, lựa chọn giữa hai phương pháp vì vậy là đánh đổi giữa NDCG@10 thấp hơn Item-kNN (Δ% = {{val: e4_bootstrap.hybrid_vs_knn.ndcg.relative}}) và khả năng giải thích từng gợi ý.

## Mối đe dọa tính hợp lệ {#sec:validity}

**Tính hợp lệ nội tại.** Thời gian và bộ nhớ phụ thuộc cách cài đặt bằng Python, kể cả cấu trúc dữ liệu được chọn cho từng thuật toán, và tải của máy. Khóa luận giảm thiểu bằng một lượt khởi động và năm lượt đo lấy trung vị (ba lượt ở E2), đo bộ nhớ ở một lượt riêng, dùng cùng biểu diễn dữ liệu cho ba thuật toán và kiểm tra tính đúng đắn bằng mlxtend. Chất lượng gợi ý của mọi phương pháp được tính bởi cùng một hàm, trên cùng tập truy vấn; tham số được chọn trên tập kiểm định và tập kiểm thử chỉ dùng một lần.

**Tính hợp lệ bên ngoài.** Dữ liệu là đơn hàng tạp hóa tại Mỹ năm 2017, chỉ dùng mẫu 100.000 đơn và 5.000 sản phẩm phổ biến; kết quả không tự động suy rộng sang ngành hàng khác hay thị trường Việt Nam. Cấu hình tối ưu nằm ở biên lưới ngưỡng, nên kết luận về ngưỡng chỉ đúng trong phạm vi đã khảo sát.

**Tính hợp lệ cấu trúc.** Giao thức che 20% giỏ hàng là xấp xỉ của tình huống khách đang mua; nó không mô phỏng thứ tự thêm sản phẩm vào giỏ, và đánh giá ngoại tuyến không đo được tác động lên doanh thu hay hành vi thật của khách hàng. Các độ đo xếp hạng đo việc đoán đúng phần còn lại của giỏ, chưa đo tính mới lạ hay độ hài lòng.

**Tính hợp lệ của kết luận thống kê.** Các so sánh chính dùng bootstrap ghép cặp với 10.000 lần lấy mẫu lại trên {{val: e4.n_test_queries}} truy vấn và được lặp lại với năm seed (E7). Với số truy vấn lớn, cả những khác biệt nhỏ cũng có thể có ý nghĩa thống kê; vì vậy khóa luận luôn báo kèm độ lớn khác biệt theo @eq:relative-change để phân biệt ý nghĩa thống kê với ý nghĩa thực tế.

## Tiểu kết chương 4

Chương 4 đã trình bày dữ liệu, môi trường, giao thức đánh giá và kết quả tám thí nghiệm E1–E8; thí nghiệm E9 về độ trễ được trình bày ở Chương 5. Ba thuật toán cho cùng tập mục phổ biến; ở các ngưỡng thấp, FP-Growth nhanh nhất và ở hai ngưỡng thấp nhất còn dùng ít bộ nhớ hơn Apriori nhiều lần, nhưng mất ưu thế khi ngưỡng tăng, khi đó ECLAT nhanh nhất. Ngưỡng support quyết định số luật và khả năng kích hoạt luật; cấu hình tốt nhất trên tập kiểm định là min_support {{val: sel.min_support}}, min_confidence {{val: sel.min_confidence}} với hàm điểm tổng có trọng số. Trên tập kiểm thử, Luật + lai vượt Top-Popular có ý nghĩa thống kê ({{val: e4_bootstrap.hybrid_vs_toppop.ndcg.relative}} về NDCG@10) và ổn định qua năm seed, nhưng thấp hơn Item-kNN; gợi ý từ luật thiên về sản phẩm phổ biến và không phục vụ được sản phẩm ngoài tập hỗ trợ. Chương 5 trình bày việc xây dựng và kiểm thử hệ thống BasketRec dựa trên cấu hình được chọn.
