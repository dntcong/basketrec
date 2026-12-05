# CƠ SỞ LÝ THUYẾT VÀ TỔNG QUAN NGHIÊN CỨU {#sec:theory}

Chương này trình bày nền tảng lý thuyết cho toàn bộ khóa luận: quy trình khám phá tri thức, các nhóm phương pháp khuyến nghị, phân tích giỏ hàng, định nghĩa và các độ đo của luật kết hợp, ba thuật toán khai phá tập mục phổ biến Apriori, FP-Growth và ECLAT, các cách dùng luật để gợi ý, các độ đo đánh giá danh sách Top-N và tổng quan nghiên cứu liên quan. Phần cuối chương giới thiệu các công nghệ được dùng để xây dựng hệ thống.

## Khai phá dữ liệu và quy trình KDD {#sec:kdd}

Khai phá dữ liệu là quá trình tìm ra các mẫu, quy luật hoặc mô hình có ích, chưa biết trước và có thể hiểu được từ khối lượng dữ liệu lớn [@han2011]. Fayyad, Piatetsky-Shapiro và Smyth phân biệt hai khái niệm: khám phá tri thức trong cơ sở dữ liệu (Knowledge Discovery in Databases – KDD) là toàn bộ quy trình biến dữ liệu thô thành tri thức, còn khai phá dữ liệu chỉ là một bước trong quy trình đó, nơi các thuật toán được áp dụng để trích xuất mẫu [@fayyad1996].

Quy trình KDD gồm năm bước chính, minh họa ở @fig:kdd:

- **Chọn lọc dữ liệu:** xác định nguồn và tập con dữ liệu phục vụ mục tiêu phân tích.
- **Tiền xử lý:** làm sạch dữ liệu, xử lý giá trị thiếu, loại bản ghi trùng và nhiễu.
- **Biến đổi:** đưa dữ liệu về dạng mà thuật toán khai phá sử dụng được, ví dụ mã hóa, rút gọn chiều hoặc gom nhóm.
- **Khai phá dữ liệu:** áp dụng thuật toán để tìm mẫu, như luật kết hợp, cụm hay mô hình phân lớp.
- **Diễn giải và đánh giá:** kiểm tra mẫu tìm được theo các tiêu chí độ chính xác, độ thú vị và tính hữu ích, sau đó trình bày cho người dùng.

![Quy trình khám phá tri thức trong cơ sở dữ liệu (theo Fayyad và cộng sự [@fayyad1996])](report/assets/diagrams/kdd_process.png){#fig:kdd width=15.5}

Các bài toán khai phá dữ liệu thường gặp gồm phân lớp, hồi quy, phân cụm, phát hiện bất thường, khai phá mẫu tuần tự và khai phá mẫu phổ biến. Khai phá mẫu phổ biến tìm các tập mục, chuỗi hay cấu trúc xuất hiện thường xuyên trong dữ liệu và là cơ sở của khai phá luật kết hợp [@han2011; @luna2019]. Khóa luận đi theo đúng quy trình KDD: bước chọn lọc là lấy mẫu 100.000 đơn hàng Instacart; tiền xử lý gồm kiểm tra thiếu, trùng và chia dữ liệu; biến đổi là mã hóa đơn hàng thành tập chỉ số sản phẩm; khai phá là chạy Apriori, FP-Growth, ECLAT và sinh luật; diễn giải và đánh giá là đo chất lượng gợi ý và phân tích các luật tiêu biểu.

## Hệ thống khuyến nghị {#sec:recsys}

### Khái niệm

Hệ thống khuyến nghị là phần mềm đề xuất cho người dùng những đối tượng có khả năng phù hợp với nhu cầu của họ, như sản phẩm, bài viết hay bộ phim [@ricci2022]. Adomavicius và Tuzhilin mô tả bài toán khuyến nghị dưới dạng một hàm tiện ích đo mức phù hợp giữa người dùng và đối tượng; hệ thống cần ước lượng hàm này cho các cặp chưa quan sát và đề xuất những đối tượng có tiện ích ước lượng cao nhất [@adomavicius2005]. Trong thương mại điện tử, đầu ra thường là một danh sách có thứ tự gồm $N$ sản phẩm, gọi là gợi ý Top-N [@ricci2022]. Các phương pháp khuyến nghị được chia thành bốn nhóm, tóm tắt ở @fig:recsys-taxonomy.

![Phân loại các nhóm phương pháp khuyến nghị](report/assets/diagrams/recsys_taxonomy.png){#fig:recsys-taxonomy width=15.5}

### Lọc theo nội dung

Lọc theo nội dung đề xuất những đối tượng có thuộc tính giống với các đối tượng người dùng đã quan tâm, chẳng hạn cùng ngành hàng, cùng thương hiệu hay mô tả gần nhau [@adomavicius2005]. Phương pháp này cần thuộc tính mô tả đầy đủ cho sản phẩm và hồ sơ sở thích cho người dùng. Ưu điểm là gợi ý được sản phẩm mới ngay khi có mô tả; nhược điểm là khó đề xuất sản phẩm khác loại nhưng thường được dùng cùng nhau, như bánh mì và bơ.

### Lọc cộng tác

Lọc cộng tác dựa trên hành vi của cộng đồng người dùng thay vì thuộc tính sản phẩm. Biến thể dựa trên người dùng tìm những người có lịch sử tương tác giống người dùng hiện tại rồi đề xuất những gì họ đã chọn. Biến thể dựa trên sản phẩm tính độ tương đồng giữa các sản phẩm từ ma trận tương tác, rồi đề xuất những sản phẩm giống với sản phẩm người dùng đang quan tâm [@sarwar2001]. Cách tiếp cận dựa trên sản phẩm tính trước được bảng tương đồng nên phục vụ nhanh, và đã được Amazon.com triển khai ở quy mô công nghiệp [@linden2003].

Trong lọc cộng tác dựa trên sản phẩm, mỗi sản phẩm $i$ được biểu diễn bằng tập $T_i$ các giao dịch (hoặc người dùng) có chứa nó. Độ tương đồng cosine giữa hai sản phẩm $i$ và $j$ là:

$$ teacher:2.1 $$ {#eq:item-cosine}

Tử số đếm số giao dịch chứa cả hai sản phẩm, mẫu số chuẩn hóa theo độ phổ biến của từng sản phẩm. Công thức này là nền tảng của đối chứng Item-kNN ở Chương 3. Ngoài các phương pháp dựa trên láng giềng, nhóm mô hình nhân tố ẩn biểu diễn người dùng và sản phẩm bằng các vectơ trong một không gian ít chiều; nhóm này mạnh trên dữ liệu đánh giá nhưng khó giải thích từng đề xuất [@ricci2022].

### Phương pháp lai

Phương pháp lai kết hợp nhiều nguồn tín hiệu, ví dụ dùng nội dung để xử lý sản phẩm mới và dùng lọc cộng tác cho sản phẩm đã có lịch sử, nhằm bù nhược điểm của từng nhóm [@adomavicius2005]. Cơ chế lai trong khóa luận thuộc dạng này ở mức đơn giản: danh sách gợi ý ưu tiên sản phẩm do luật đề xuất, phần còn thiếu được lấp bằng sản phẩm phổ biến.

### Gợi ý theo phiên và gợi ý giỏ hàng kế tiếp

Một nhánh nghiên cứu khác xử lý trực tiếp dữ liệu dạng phiên và dạng giỏ. Rendle và cộng sự đề xuất FPMC, kết hợp phân rã ma trận với chuỗi Markov để dự đoán giỏ hàng kế tiếp của từng người dùng [@rendle2010]. Yu và cộng sự dùng mạng nơ-ron hồi quy trong mô hình DREAM để biểu diễn chuỗi giỏ hàng [@yu2016]. Hidasi và cộng sự dùng mạng GRU cho gợi ý theo phiên, chỉ dựa vào chuỗi thao tác trong phiên hiện tại [@hidasi2016]. Hu và cộng sự cho thấy mô hình TIFU-KNN, dựa trên tần suất mua theo thời gian của từng người dùng kết hợp láng giềng gần nhất, vượt nhiều mô hình mạng hồi quy trên các bộ dữ liệu tạp hóa trong đó có Instacart [@hu2020]. Ariannezhad và cộng sự nhấn mạnh vai trò của hành vi mua lặp lại trong dữ liệu tạp hóa với mô hình ReCANet [@ariannezhad2022].

Li và cộng sự đánh giá lại một cách có hệ thống các mô hình gợi ý giỏ kế tiếp và chỉ ra rằng phần lớn hiệu quả đến từ việc gợi ý lại những sản phẩm người dùng đã mua; các phương pháp đơn giản dựa trên tần suất là đối chứng rất mạnh mà nhiều mô hình học sâu không vượt được đáng kể [@li2023]. Kết quả này là bối cảnh quan trọng để diễn giải việc Top-Popular mạnh trong thực nghiệm của khóa luận.

Cần phân biệt hai bài toán. Gợi ý giỏ hàng kế tiếp dự đoán toàn bộ giỏ của lần mua sau dựa trên lịch sử của một người dùng. Bài toán của khóa luận là hoàn thiện giỏ hàng hiện tại: hệ thống chỉ biết các sản phẩm đã có trong giỏ đang mua và đề xuất những sản phẩm còn thiếu, không dùng lịch sử người dùng. @tbl:recsys-compare so sánh các nhóm phương pháp theo dữ liệu cần có, khả năng giải thích, khả năng xử lý trường hợp khởi đầu lạnh (cold-start) và chi phí tính toán.

Table: So sánh các nhóm phương pháp khuyến nghị {#tbl:recsys-compare widths=2.6,3.0,2.6,3.2,3.0 font=11}
| Nhóm phương pháp | Dữ liệu cần có | Khả năng giải thích | Khởi đầu lạnh | Chi phí tính toán |
|---|---|---|---|---|
| Lọc theo nội dung | Thuộc tính sản phẩm, hồ sơ sở thích | Khá: dựa trên thuộc tính trùng khớp | Xử lý được sản phẩm mới có mô tả; khó với người dùng mới | Thấp đến trung bình |
| Lọc cộng tác | Ma trận tương tác người dùng – sản phẩm | Dựa trên sản phẩm: khá; nhân tố ẩn: thấp | Khó với cả người dùng và sản phẩm mới | Trung bình đến cao |
| Phương pháp lai | Nhiều nguồn tín hiệu | Phụ thuộc các thành phần | Giảm được nhờ kết hợp | Cao hơn từng thành phần |
| Luật kết hợp | Chỉ cần lịch sử giao dịch dạng giỏ | Cao: luật $X \to Y$ kèm độ đo rõ ràng | Không cần hồ sơ người dùng; sản phẩm mới chưa có luật | Khai phá ngoại tuyến tốn kém khi support thấp; tra cứu nhanh |
| Gợi ý giỏ kế tiếp | Chuỗi giỏ hàng theo thời gian của từng người | Thấp với mô hình học sâu | Khó với người dùng mới | Cao, cần huấn luyện mô hình |

## Phân tích giỏ hàng {#sec:mba}

Phân tích giỏ hàng (Market Basket Analysis – MBA) nghiên cứu những tập sản phẩm thường được mua cùng nhau trong một giao dịch. Kết quả phân tích được dùng để gợi ý bán chéo, bố trí kệ hàng gần nhau, thiết kế gói sản phẩm và chương trình khuyến mãi, hay dự báo nhu cầu theo nhóm hàng [@han2011]. Dữ liệu đầu vào là các giao dịch; trong khóa luận, mỗi giao dịch là một đơn hàng Instacart gồm tập mã sản phẩm. Số lượng mỗi sản phẩm và thứ tự thêm vào giỏ không được sử dụng.

Mỗi ứng dụng khai thác kết quả theo một cách riêng. Với bán chéo, cửa hàng trực tuyến hiển thị các sản phẩm thường được mua cùng ngay khi khách thêm một món vào giỏ; đây chính là bài toán của khóa luận. Với bố trí kệ hàng, các nhóm hàng có quan hệ mạnh được đặt gần nhau để khách tiện lấy. Với gói sản phẩm và khuyến mãi, các tập mục phổ biến gợi ý những tổ hợp có thể bán theo combo, còn các luật có lift cao chỉ ra những cặp sản phẩm đáng thử nghiệm khuyến mãi kèm nhau. Dữ liệu giao dịch có thể lưu theo dạng ngang, mỗi dòng là một giao dịch kèm danh sách sản phẩm, hoặc dạng dọc, mỗi sản phẩm kèm danh sách mã giao dịch chứa nó; Apriori và FP-Growth đọc dạng ngang, còn ECLAT dùng dạng dọc (@sec:eclat). Khi biểu diễn thành ma trận nhị phân giao dịch × sản phẩm, dữ liệu tạp hóa rất thưa vì mỗi đơn chỉ chứa vài sản phẩm trong hàng chục nghìn mặt hàng, và độ thưa này quyết định cách chọn ngưỡng ở Chương 4.

Gọi $I = \{i_1, \ldots, i_d\}$ là tập sản phẩm và $D = \{t_1, \ldots, t_N\}$ là tập giao dịch, với mỗi $t_i \subseteq I$ như trong @eq:transactions. Một tập mục (itemset) là một tập con khác rỗng $Z \subseteq I$; tập có $k$ phần tử gọi là $k$-itemset. Một luật kết hợp là biểu thức dạng:

$$ teacher:2.2 $$ {#eq:rule}

trong đó $X$ là tiền đề (antecedent) và $Y$ là hệ quả (consequent). Luật chỉ phản ánh mức độ cùng xuất hiện trong dữ liệu quá khứ; việc khách mua $X$ không phải là nguyên nhân khiến khách mua $Y$. Vì vậy, khi diễn giải luật cần tránh đồng nhất tương quan với quan hệ nhân quả. Ngoài cách đọc từng luật riêng lẻ, Valle và cộng sự đề xuất kết hợp luật kết hợp với cây khung nhỏ nhất để nhìn quan hệ giữa các sản phẩm dưới dạng mạng, giúp phát hiện nhóm sản phẩm liên kết chặt [@valle2018]. {.noindent}

## Luật kết hợp và các độ đo {#sec:measures}

### Độ hỗ trợ, độ tin cậy và độ nâng

Số đếm hỗ trợ của tập mục $Z$ là số giao dịch chứa $Z$, còn độ hỗ trợ là tỷ lệ tương ứng trên tổng số giao dịch [@agrawal1993]:

$$ teacher:2.3 $$ {#eq:support-count}

$$ teacher:2.4 $$ {#eq:support}

Đại lượng $\sigma(Z)$ chính là trường support_count được lưu trong kho luật của BasketRec. Độ tin cậy đo tỷ lệ giao dịch chứa $Y$ trong số các giao dịch chứa $X$, và có thể hiểu là ước lượng xác suất có điều kiện $P(Y \mid X)$. Độ nâng chuẩn hóa độ tin cậy theo độ phổ biến của $Y$:

$$ teacher:2.5 $$ {#eq:confidence}

$$ teacher:2.6 $$ {#eq:lift}

Từ @eq:lift có thể thấy lift đối xứng theo $X$ và $Y$, còn confidence thì không. Lift lớn hơn 1 nghĩa là $X$ và $Y$ cùng xuất hiện nhiều hơn mức kỳ vọng nếu hai tập độc lập; lift bằng 1 tương ứng với độc lập; lift nhỏ hơn 1 nghĩa là cùng xuất hiện ít hơn kỳ vọng. Mỗi độ đo có điểm yếu riêng. Support ưu tiên mẫu phổ biến và bỏ sót sản phẩm hiếm. Confidence có thể cao chỉ vì hệ quả vốn phổ biến. Lift có thể rất cao ở các mẫu xuất hiện ít lần, nên dễ bị nhiễu khi số đếm nhỏ [@tan2002; @geng2006].

### Các độ đo độ thú vị khác

Các nghiên cứu về độ thú vị của luật đề xuất nhiều độ đo bổ sung [@tan2002; @geng2006]. Leverage đo chênh lệch tuyệt đối giữa tần suất cùng xuất hiện thực tế và tần suất kỳ vọng nếu độc lập. Conviction do Brin và cộng sự đề xuất đo mức độ $X$ làm giảm khả năng $Y$ vắng mặt; conviction bằng vô cùng khi luật luôn đúng [@brin1997]. Cosine và Jaccard là các độ đo đối xứng không phụ thuộc vào số giao dịch không chứa cả $X$ lẫn $Y$, gọi là tính bất biến với giao dịch rỗng (null-invariant). Tính chất này quan trọng với dữ liệu giỏ hàng, nơi phần lớn giao dịch không chứa một cặp sản phẩm cụ thể [@han2011]:

$$ teacher:2.7 $$ {#eq:leverage}

$$ teacher:2.8 $$ {#eq:conviction}

$$ teacher:2.9 $$ {#eq:cosine}

$$ teacher:2.10 $$ {#eq:jaccard}

Độ đo cosine @eq:cosine trùng với độ tương đồng sản phẩm @eq:item-cosine khi $X$ và $Y$ là các sản phẩm đơn. Điều này cho thấy mối liên hệ trực tiếp giữa luật kết hợp độ dài 2 và lọc cộng tác dựa trên sản phẩm. Để kiểm tra một luật có ý nghĩa thống kê hay không, có thể dùng bảng tiếp liên $2 \times 2$ với $a = \sigma(X \cup Y)$, $b = \sigma(X) - a$, $c = \sigma(Y) - a$, $d = N - a - b - c$ và thống kê khi bình phương [@webb2007]:

$$ teacher:2.11 $$ {#eq:chi-square}

Webb lưu ý rằng khi khai phá hàng nghìn mẫu, một phần trong số đó sẽ “có ý nghĩa” chỉ do ngẫu nhiên, nên cần kiểm định trên dữ liệu độc lập hoặc điều chỉnh cho nhiều phép so sánh [@webb2007].

### Ví dụ tính toán

Để minh họa, xét cơ sở dữ liệu nhỏ gồm sáu giao dịch ở @tbl:toy-db. Dữ liệu này được chọn vì nó cho thấy cái bẫy “confidence cao nhưng lift nhỏ hơn 1”.

Table: Cơ sở dữ liệu giao dịch ví dụ (N = 6) {#tbl:toy-db widths=1,4}
| Mã giao dịch | Sản phẩm |
|---|---|
| T1 | Sữa, Bánh mì, Bơ |
| T2 | Sữa, Bánh mì |
| T3 | Bánh mì, Trứng |
| T4 | Sữa, Trứng |
| T5 | Sữa, Bánh mì, Trứng |
| T6 | Bánh mì, Bơ |

Số đếm của từng sản phẩm là $\sigma(\text{Bánh mì}) = 5$, $\sigma(\text{Sữa}) = 4$, $\sigma(\text{Trứng}) = 3$ và $\sigma(\text{Bơ}) = 2$. @tbl:toy-measures trình bày các độ đo cơ bản của ba luật.

Table: Tính các độ đo cho một số luật trên dữ liệu ví dụ {#tbl:toy-measures widths=2.4,1.2,1.1,1.6,2.2,4.0 font=11.5}
| Luật | σ(X ∪ Y) | supp | conf | lift | Nhận xét |
|---|---|---|---|---|---|
| Sữa → Bánh mì | 3 | 0,50 | 3/4 = 0,75 | 0,75/(5/6) = 0,90 | Confidence cao nhưng lift < 1: không phải liên kết dương |
| Bơ → Bánh mì | 2 | 0,33 | 2/2 = 1,00 | 1,00/(5/6) = 1,20 | Liên kết dương |
| Bánh mì → Bơ | 2 | 0,33 | 2/5 = 0,40 | 0,40/(2/6) = 1,20 | Lift đối xứng, confidence không đối xứng |

Luật Sữa → Bánh mì có confidence 0,75 nhưng lift chỉ 0,90, vì Bánh mì xuất hiện trong 5/6 giao dịch: biết khách mua Sữa còn làm giảm nhẹ khả năng mua Bánh mì so với mức chung. Các độ đo khác của luật này cho cùng kết luận: leverage $= 0{,}50 - (4/6)(5/6) \approx -0{,}056$, conviction $= (1 - 5/6)/(1 - 0{,}75) \approx 0{,}667 < 1$. Ngược lại, cặp Bơ – Bánh mì có leverage $\approx +0{,}056$; conviction của Bánh mì → Bơ là $(1 - 2/6)/(1 - 0{,}40) \approx 1{,}111$, còn của Bơ → Bánh mì là vô cùng vì luật đúng trong mọi giao dịch chứa Bơ. Cosine của hai cặp lần lượt là 0,671 và 0,632, Jaccard là 0,500 và 0,400. Với sáu giao dịch, thống kê $\chi^2$ của cả hai cặp chỉ bằng 0,6, nhỏ hơn nhiều so với giá trị tới hạn 3,84 ở mức ý nghĩa 5%, cho thấy dữ liệu quá nhỏ để khẳng định bất kỳ liên kết nào. @tbl:measures-summary tổng hợp các độ đo đã trình bày.

Table: Tổng hợp các độ đo của luật kết hợp {#tbl:measures-summary widths=2.2,1.3,2.1,3.6,1.4,1.7,3.7 font=10.5}
| Độ đo | Công thức | Miền giá trị | Giá trị khi độc lập | Đối xứng | Bất biến với giao dịch rỗng | Ưu, nhược điểm |
|---|---|---|---|---|---|---|
| Support | @eq:support | [0; 1] | supp(X)·supp(Y) | Có | Không | Lọc mẫu hiếm; bỏ sót sản phẩm ít phổ biến |
| Confidence | @eq:confidence | [0; 1] | supp(Y) | Không | Không | Dễ hiểu; thiên về hệ quả phổ biến |
| Lift | @eq:lift | [0; +∞) | 1 | Có | Không | Hiệu chỉnh độ phổ biến của Y; nhiễu khi số đếm nhỏ |
| Leverage | @eq:leverage | [−0,25; 0,25] | 0 | Có | Không | Chênh lệch tuyệt đối; nhỏ với mẫu hiếm |
| Conviction | @eq:conviction | [0; +∞] | 1 | Không | Không | Phân biệt hướng luật; vô cùng khi conf = 1 |
| Cosine | @eq:cosine | [0; 1] | √(supp(X)·supp(Y)) | Có | Có | Phù hợp dữ liệu thưa; trùng độ tương đồng sản phẩm |
| Jaccard | @eq:jaccard | [0; 1] | Phụ thuộc biên | Có | Có | Đo mức trùng của hai tập giao dịch |
| χ² | @eq:chi-square | [0; N] | 0 | Có | Không | Kiểm định thống kê; cần số đếm đủ lớn |

## Bài toán khai phá tập mục phổ biến {#sec:fim}

Khai phá luật kết hợp theo cách kinh điển gồm hai bước: (1) tìm mọi tập mục có độ hỗ trợ không nhỏ hơn min_support, gọi là tập mục phổ biến; (2) từ mỗi tập phổ biến sinh các luật và giữ lại luật có độ tin cậy không nhỏ hơn min_confidence [@agrawal1994]. Bước thứ nhất tốn kém nhất. Cơ sở để giảm chi phí là tính chất phản đơn điệu (anti-monotone) của độ hỗ trợ: mọi tập con của một tập phổ biến đều phổ biến, tương đương với việc mọi tập cha của một tập không phổ biến đều không phổ biến:

$$ teacher:2.12 $$ {#eq:anti-monotone}

Tính chất này cần thiết vì không gian tìm kiếm tăng theo hàm mũ. Với $d$ sản phẩm, số tập mục khác rỗng và số luật có thể sinh ra lần lượt là:

$$ teacher:2.13 $$ {#eq:search-space}

Với bốn sản phẩm của @tbl:toy-db, đã có 15 tập mục và 50 luật. Với $d = 5.000$ như trong khóa luận, $2^d$ xấp xỉ $10^{1505}$; ngay cả khi chỉ xét tập có tối đa ba phần tử thì số 3-itemset ứng viên đã là $C(5000, 3) = 20.820.835.000 \approx 2{,}08 \times 10^{10}$. Do đó tính chất @eq:anti-monotone và ngưỡng min_support là điều kiện bắt buộc để bài toán khả thi.

Ở bước thứ hai, mỗi tập phổ biến $Z$ sinh ra $2^{|Z|} - 2$ luật ứng viên, ứng với mọi cách chia $Z$ thành hai phần khác rỗng. Khóa luận giới hạn hệ quả chỉ có một sản phẩm, nên mỗi tập phổ biến sinh $|Z|$ luật. Lựa chọn này phù hợp với bài toán gợi ý từng sản phẩm và giúp lời giải thích ngắn gọn. Ngoài tập phổ biến đầy đủ, các nghiên cứu còn đề xuất khai phá tập đóng và tập tối đại để giảm số mẫu cần lưu [@fournierviger2017; @luna2019]; khóa luận dùng tập phổ biến đầy đủ vì cần support của mọi tập con khi tính confidence.

## Thuật toán Apriori {#sec:apriori}

### Ý tưởng và sinh ứng viên

Apriori duyệt không gian tập mục theo từng mức [@agrawal1994]. Gọi $L_k$ là tập các $k$-itemset phổ biến. Ở vòng $k$, thuật toán sinh tập ứng viên $C_k$ bằng phép nối $L_{k-1}$ với chính nó: hai tập trong $L_{k-1}$ có chung $k-2$ phần tử đầu được ghép thành một ứng viên $k$ phần tử. Sau đó loại những ứng viên có một tập con $k-1$ phần tử không thuộc $L_{k-1}$, theo @eq:anti-monotone:

$$ teacher:2.14 $$ {#eq:apriori-gen size=11}

Một ứng viên $Z \in C_k$ được giữ lại trong $L_k$ nếu số đếm hỗ trợ của nó không nhỏ hơn ngưỡng tuyệt đối:

$$ teacher:2.15 $$ {#eq:min-count}

@fig:itemset-lattice minh họa dàn tập mục của bốn sản phẩm ở @tbl:toy-db với $\sigma_{min} = 2$: các tập màu xám không bao giờ phải đếm vì có tập con không phổ biến.

![Dàn tập mục và cắt tỉa của Apriori trên dữ liệu ví dụ](report/assets/concepts/itemset_lattice.png){#fig:itemset-lattice width=15.5}

### Mã giả và lưu đồ

Thuật toán đầy đủ được trình bày ở @algo:apriori và lưu đồ ở @fig:apriori-flow.

::: algorithm {#algo:apriori title="Apriori"}
**Đầu vào:** cơ sở dữ liệu giao dịch $D$, ngưỡng $\sigma_{min}$, độ dài tối đa max_len
**Đầu ra:** tập $L$ các tập mục phổ biến
1: $L_1 \gets \{\{i\} : \sigma(\{i\}) \ge \sigma_{min}\}$;  $k \gets 2$
2: **while** $L_{k-1} \neq \emptyset$ **và** $k \le$ max_len **do**
    3: $C_k \gets$ apriori_gen($L_{k-1}$)    // nối và cắt tỉa theo @eq:apriori-gen
    4: **for each** giao dịch $t \in D$ **do**
        5: **for each** $Z \in C_k$ thỏa $Z \subseteq t$ **do** $\sigma(Z) \gets \sigma(Z) + 1$
    6: $L_k \gets \{Z \in C_k : \sigma(Z) \ge \sigma_{min}\}$;  $k \gets k + 1$
7: **return** $L = \bigcup_k L_k$
:::

![Lưu đồ thuật toán Apriori](report/assets/diagrams/apriori_flow.png){#fig:apriori-flow width=10.5}

### Ví dụ chạy tay

@fig:apriori-steps trình bày các vòng của Apriori trên @tbl:toy-db với $\sigma_{min} = 2$. Vòng 1 quét dữ liệu và đếm bốn sản phẩm; cả bốn đều phổ biến nên $L_1$ có bốn tập. Vòng 2 sinh sáu cặp ứng viên; sau khi quét, hai cặp {Sữa, Bơ} (σ = 1) và {Trứng, Bơ} (σ = 0) bị loại, còn lại bốn cặp phổ biến. Vòng 3 nối các cặp phổ biến được ba ứng viên ba phần tử; {Bánh mì, Sữa, Bơ} và {Bánh mì, Trứng, Bơ} bị cắt tỉa ngay vì chứa cặp không phổ biến, chỉ {Bánh mì, Sữa, Trứng} được đếm và có σ = 1 < 2. Thuật toán dừng với tám tập mục phổ biến.

![Các vòng của Apriori trên dữ liệu ví dụ](report/assets/concepts/apriori_steps.png){#fig:apriori-steps width=15.5}

Từ bốn tập phổ biến hai phần tử, với hệ quả một sản phẩm, có tám luật. Nếu yêu cầu lift lớn hơn 1, chỉ còn hai luật Bơ → Bánh mì và Bánh mì → Bơ (lift 1,20); các cặp Bánh mì – Sữa (lift 0,90), Bánh mì – Trứng (lift 0,80) và Sữa – Trứng (lift 1,00) đều bị loại dù có confidence không thấp.

### Độ phức tạp, ưu điểm và nhược điểm

Apriori cần một lần quét cơ sở dữ liệu cho mỗi mức, tức số lần quét bằng độ dài tập phổ biến lớn nhất cộng thêm một vòng kiểm tra cuối. Ở mỗi lần quét, chi phí phụ thuộc vào số ứng viên $|C_k|$ và số tập con $k$ phần tử của mỗi giao dịch. Khi support thấp, $|C_2|$ có thể lên đến $C(|L_1|, 2)$, nên cả thời gian lẫn bộ nhớ lưu ứng viên tăng mạnh. Ưu điểm của Apriori là quy trình rõ ràng, dễ cài đặt và dễ kiểm chứng từng bước, nên thường được dùng làm thuật toán đối chứng. Nhiều cải tiến đã được đề xuất, như AprioriTid và AprioriHybrid giảm việc quét lại dữ liệu [@agrawal1994], hay đếm tập mục động (DIC) cho phép bắt đầu đếm ứng viên mới ngay giữa một lần quét [@brin1997].

## Thuật toán FP-Growth {#sec:fpgrowth}

### Cây FP-tree

FP-Growth tìm tập mục phổ biến mà không sinh tập ứng viên tường minh [@han2000]. Thuật toán chỉ quét dữ liệu hai lần. Lần thứ nhất đếm tần suất từng mục và loại các mục dưới ngưỡng. Lần thứ hai sắp các mục còn lại trong mỗi giao dịch theo tần suất giảm dần rồi chèn giao dịch vào một cây tiền tố gọi là FP-tree. Mỗi nút lưu một mục và số giao dịch đi qua nút đó; các giao dịch có chung tiền tố dùng chung đường đi, nhờ vậy dữ liệu được nén. Bảng header lưu với mỗi mục một danh sách liên kết (node-link) nối mọi nút của mục đó trong cây.

Trên @tbl:toy-db, thứ tự sắp xếp là Bánh mì (5), Sữa (4), Trứng (3), Bơ (2). Giao dịch T1 được chèn thành đường đi Bánh mì → Sữa → Bơ, T2 dùng lại đoạn Bánh mì → Sữa, T4 không chứa Bánh mì nên tạo nhánh mới Sữa → Trứng từ gốc. @fig:fp-tree là FP-tree hoàn chỉnh: sáu giao dịch được lưu trong chín nút.

![FP-tree và bảng header của dữ liệu ví dụ](report/assets/concepts/fp_tree.png){#fig:fp-tree width=15.5}

### Khai phá bằng cơ sở mẫu điều kiện

FP-Growth khai phá cây theo chiều sâu, bắt đầu từ mục ít phổ biến nhất trong bảng header. Với mỗi mục $a$, thuật toán đi theo node-link để thu thập mọi đường đi tiền tố từ gốc đến các nút của $a$, kèm số đếm của nút. Tập các đường đi này là cơ sở mẫu điều kiện của $a$. Từ cơ sở mẫu, thuật toán dựng cây FP điều kiện chỉ gồm các mục đủ phổ biến rồi đệ quy trên cây đó; mỗi tập phổ biến tìm được trong cây điều kiện, ghép thêm $a$, là một tập phổ biến của dữ liệu gốc [@han2000; @han2011].

Với mục Bơ, hai nút Bơ cho cơ sở mẫu {Bánh mì, Sữa} : 1 và {Bánh mì} : 1. Đếm lại trong cơ sở mẫu, Bánh mì đạt 2, còn Sữa chỉ đạt 1 nên bị loại. Cây điều kiện chỉ còn nút Bánh mì : 2, sinh ra hai tập phổ biến {Bơ} : 2 và {Bánh mì, Bơ} : 2 (@fig:conditional-tree). Làm tương tự với Trứng (cơ sở mẫu {Bánh mì, Sữa} : 1, {Bánh mì} : 1, {Sữa} : 1), Sữa và Bánh mì, FP-Growth tìm được đúng tám tập phổ biến như Apriori.

![Cơ sở mẫu điều kiện và cây FP điều kiện của mục Bơ](report/assets/concepts/conditional_tree.png){#fig:conditional-tree width=15.5}

::: algorithm {#algo:fpgrowth title="FP-Growth"}
**Đầu vào:** cơ sở dữ liệu $D$, ngưỡng $\sigma_{min}$, độ dài tối đa max_len
**Đầu ra:** tập các tập mục phổ biến
1: Quét $D$ lần 1, đếm $\sigma(\{i\})$; giữ các mục phổ biến, sắp giảm dần theo tần suất
2: Quét $D$ lần 2, chèn mỗi giao dịch đã lọc và sắp xếp vào FP-tree $T$; cập nhật bảng header
3: **return** FP-Mine($T$, $\emptyset$)
4: **procedure** FP-Mine($T$, $\alpha$)
    5: **for each** mục $a$ trong bảng header của $T$, theo thứ tự tần suất tăng dần **do**
        6: $\beta \gets \alpha \cup \{a\}$; xuất $\beta$ với $\sigma(\beta)$ bằng tổng số đếm các nút của $a$
        7: **if** $|\beta| <$ max_len **then**
            8: lập cơ sở mẫu điều kiện của $a$ từ các đường đi tiền tố của mọi nút $a$
            9: dựng cây điều kiện $T_\beta$ gồm các mục có số đếm $\ge \sigma_{min}$ trong cơ sở mẫu
            10: **if** $T_\beta$ khác rỗng **then** FP-Mine($T_\beta$, $\beta$)
:::

### Đánh giá

Ưu điểm chính của FP-Growth là chỉ quét dữ liệu hai lần và không phải lưu tập ứng viên lớn; Han và cộng sự báo cáo thuật toán nhanh hơn Apriori khoảng một bậc độ lớn trên các bộ dữ liệu thử nghiệm [@han2000]. Hiệu quả nén phụ thuộc vào mức độ chia sẻ tiền tố: với dữ liệu rất thưa, cây có thể gần như không nén được và chi phí dựng nhiều cây điều kiện trở nên đáng kể. Khi giới hạn độ dài tập mục bằng max_len, việc đệ quy dừng sớm, giúp giảm đáng kể thời gian; khóa luận áp dụng giới hạn này cho cả ba thuật toán.

## Thuật toán ECLAT và so sánh ba thuật toán {#sec:eclat}

ECLAT do Zaki đề xuất dùng biểu diễn dữ liệu theo chiều dọc: mỗi tập mục $X$ được gắn với tập mã các giao dịch chứa nó, gọi là tidset, ký hiệu $\mathrm{tid}(X)$ [@zaki2000]. Độ hỗ trợ của tập mở rộng được tính bằng phép giao, không cần quét lại cơ sở dữ liệu:

$$ teacher:2.16 $$ {#eq:tidset}

Trên @tbl:toy-db, $\mathrm{tid}(\text{Sữa}) = \{1, 2, 4, 5\}$ và $\mathrm{tid}(\text{Bánh mì}) = \{1, 2, 3, 5, 6\}$, nên $\mathrm{tid}(\text{Sữa}, \text{Bánh mì}) = \{1, 2, 5\}$ và $\sigma = 3$ (@fig:eclat). ECLAT chia các tập mục thành lớp tương đương theo tiền tố chung và duyệt theo chiều sâu trong từng lớp. Khi cài đặt, tidset có thể lưu dưới dạng chuỗi bit, khi đó phép giao là phép AND theo bit và số đếm là số bit 1, rất nhanh trên máy tính hiện đại. ECLAT hiệu quả khi dữ liệu thưa và tidset ngắn, nhưng tốn bộ nhớ khi tidset dài; biến thể dùng diffset lưu phần chênh lệch thay cho toàn bộ tidset để khắc phục điểm này [@fournierviger2017].

![Biểu diễn dọc (tidset) và phép giao trong ECLAT](report/assets/concepts/eclat_tidsets.png){#fig:eclat width=15.5}

@tbl:algo-compare so sánh ba thuật toán theo chiến lược duyệt, cách biểu diễn dữ liệu, số lần quét, việc sinh ứng viên, bộ nhớ và trường hợp phù hợp. Khóa luận cài đặt cả ba thuật toán trên cùng một cách biểu diễn đầu vào và đưa vào cùng thí nghiệm E1, nhờ đó so sánh được trực tiếp chi phí của ba chiến lược.

Table: So sánh ba thuật toán Apriori, FP-Growth và ECLAT {#tbl:algo-compare widths=2.4,4.4,4.4,4.4 font=11}
| Tiêu chí | Apriori | FP-Growth | ECLAT |
|---|---|---|---|
| Chiến lược duyệt | Theo chiều rộng, từng mức k | Theo chiều sâu, đệ quy trên cây điều kiện | Theo chiều sâu trong từng lớp tương đương |
| Biểu diễn dữ liệu | Ngang: danh sách giao dịch | Cây tiền tố nén FP-tree và bảng header | Dọc: tidset của từng tập mục |
| Số lần quét dữ liệu | Một lần cho mỗi mức | Hai lần | Một lần để dựng tidset, sau đó chỉ giao tập |
| Sinh ứng viên | Tường minh, lưu toàn bộ C_k | Không sinh ứng viên tường minh | Sinh trong từng lớp, đếm bằng phép giao |
| Bộ nhớ | Lớn khi support thấp vì C_2 bùng nổ | Phụ thuộc mức chia sẻ tiền tố của dữ liệu | Lớn khi tidset dài (dữ liệu dày) |
| Trường hợp phù hợp | Dữ liệu nhỏ, support cao, cần dễ kiểm chứng | Dữ liệu lớn, support thấp, nhiều tiền tố chung | Dữ liệu thưa, tidset ngắn, giao bằng bitset |

## Ứng dụng luật kết hợp cho khuyến nghị {#sec:rules-for-recsys}

Có nhiều cách dùng luật kết hợp để xếp hạng sản phẩm cho một ngữ cảnh. Cách đơn giản nhất là với mỗi sản phẩm ứng viên chọn luật được kích hoạt có confidence lớn nhất làm điểm. Cách thứ hai tổng hợp có trọng số nhiều luật cùng đề xuất một sản phẩm, coi mỗi luật là một bằng chứng. Mobasher và cộng sự dùng tập mục phổ biến khai phá từ nhật ký truy cập để cá nhân hóa trang web: các trang trong cửa sổ phiên hiện tại được đối sánh với tiền đề của luật, và các trang trong hệ quả được xếp hạng theo độ tin cậy [@mobasher2001]. Cách làm này rất gần với bài toán của khóa luận, trong đó giỏ hàng hiện tại đóng vai trò cửa sổ phiên.

Một vấn đề lớn khi dùng luật cho gợi ý là ngưỡng support toàn cục. Ngưỡng cao làm hầu hết luật chỉ xoay quanh các sản phẩm phổ biến nhất, trong khi ngưỡng thấp làm số luật và chi phí khai phá tăng mạnh. Lin, Alvarez và Ruiz đề xuất khai phá luật với support thích nghi: thay vì một ngưỡng chung, thuật toán điều chỉnh ngưỡng cho từng đối tượng cần gợi ý để có đủ số luật mong muốn [@lin2002]. Vấn đề thứ hai là luật thường thiên về sản phẩm phổ biến, khiến danh sách gợi ý ít đa dạng; hiện tượng thiên lệch độ phổ biến này được nghiên cứu rộng rãi trong hệ khuyến nghị nói chung [@abdollahpouri2019]. Vấn đề thứ ba là số luật rất lớn với nhiều luật thừa, cần lọc bằng các độ đo phù hợp hoặc kiểm định thống kê [@tan2002; @webb2007].

Như đã nhận xét ở @sec:measures, luật độ dài 2 với độ đo cosine tương đương với độ tương đồng sản phẩm trong lọc cộng tác. Điểm khác là luật kết hợp chỉ giữ những cặp vượt ngưỡng support, còn Item-kNN giữ $k$ láng giềng gần nhất của mỗi sản phẩm bất kể số đếm. So sánh hai cách này trên cùng dữ liệu cho phép đánh giá ảnh hưởng của ràng buộc ngưỡng đến chất lượng gợi ý. Hàm điểm cụ thể và cơ chế lai của BasketRec được trình bày ở @sec:ranking.

## Độ đo đánh giá hệ khuyến nghị Top-N {#sec:metrics}

Hệ khuyến nghị thường được đánh giá ngoại tuyến bằng cách che một phần dữ liệu đã biết và kiểm tra hệ thống có khôi phục được phần bị che hay không [@herlocker2004]. Với mỗi truy vấn $q$ gồm giỏ quan sát $B_q$ và tập mục tiêu $H_q$ bị che, gọi $\mathrm{Rec}_K$ là $K$ sản phẩm đầu tiên của danh sách gợi ý. Các độ đo được tính cho từng truy vấn rồi lấy trung bình trên tập truy vấn $Q$:

$$ teacher:2.17 $$ {#eq:precision}

$$ teacher:2.18 $$ {#eq:recall}

$$ teacher:2.19 $$ {#eq:hitrate}

$$ teacher:2.20 $$ {#eq:dcg}

$$ teacher:2.21 $$ {#eq:ndcg}

$$ teacher:2.22 $$ {#eq:coverage}

Precision@K đo tỷ lệ gợi ý đúng trong $K$ vị trí. Recall@K đo tỷ lệ sản phẩm mục tiêu được tìm thấy. HitRate@K là tỷ lệ truy vấn có ít nhất một gợi ý đúng. NDCG@K do Järvelin và Kekäläinen đề xuất thưởng nhiều hơn cho gợi ý đúng ở vị trí cao, chuẩn hóa về đoạn [0; 1] bằng giá trị của danh sách lý tưởng [@jarvelin2002]. Coverage đo tỷ lệ sản phẩm trong vocabulary từng xuất hiện trong danh sách gợi ý, phản ánh độ đa dạng của toàn hệ thống. Khóa luận xếp hạng trên toàn bộ tập sản phẩm được hỗ trợ, không lấy mẫu ngẫu nhiên một tập ứng viên nhỏ, để tránh làm lệch các chỉ số.

Ví dụ ở @fig:ranking-metrics xét $H = \{a, b\}$ và $\mathrm{Rec}_5 = [c, a, d, e, b]$. Có hai gợi ý đúng ở vị trí 2 và 5, nên Precision@5 = 2/5 = 0,4, Recall@5 = 2/2 = 1 và HitRate@5 = 1. DCG@5 = 1/log₂3 + 1/log₂6 ≈ 0,631 + 0,387 = 1,018; danh sách lý tưởng đặt hai sản phẩm đúng ở vị trí 1 và 2 nên IDCG@5 = 1 + 0,631 = 1,631, suy ra NDCG@5 ≈ 0,624. Ngoài các độ đo chính xác, khóa luận còn đo độ thiên lệch về sản phẩm phổ biến của danh sách gợi ý bằng ARP và hệ số Gini, định nghĩa ở Chương 4.

![Ví dụ tính các độ đo xếp hạng tại K = 5](report/assets/concepts/ranking_metrics_example.png){#fig:ranking-metrics width=15.5}

## Tổng quan nghiên cứu liên quan {#sec:related}

Các nghiên cứu liên quan được tổ chức theo ba nhánh: thuật toán khai phá tập mục phổ biến, độ đo và cách dùng luật kết hợp cho khuyến nghị, và gợi ý giỏ hàng cùng phương pháp đánh giá. @tbl:related tóm tắt các công trình tiêu biểu.

### Nhánh 1: Thuật toán khai phá

Agrawal, Imieliński và Swami phát biểu bài toán khai phá luật kết hợp trên dữ liệu bán lẻ với hai ngưỡng support và confidence [@agrawal1993]. Agrawal và Srikant đề xuất Apriori cùng các biến thể AprioriTid và AprioriHybrid, nhanh hơn các thuật toán trước đó trên dữ liệu tổng hợp [@agrawal1994]. Brin và cộng sự giảm số lần quét bằng kỹ thuật đếm tập mục động và đề xuất độ đo conviction [@brin1997]. Han, Pei và Yin đưa ra FP-tree và FP-Growth, tránh sinh ứng viên tường minh [@han2000]. Zaki đề xuất biểu diễn dọc và họ thuật toán ECLAT duyệt theo lớp tương đương [@zaki2000]. Các khảo sát của Fournier-Viger và cộng sự và của Luna, Fournier-Viger, Ventura tổng kết hơn hai mươi lăm năm phát triển của lĩnh vực, cho thấy không có thuật toán nào tốt nhất trên mọi bộ dữ liệu; lựa chọn phụ thuộc mật độ dữ liệu, ngưỡng và tài nguyên [@fournierviger2017; @luna2019].

Điểm khác nhau cốt lõi giữa các thuật toán nằm ở cách duyệt không gian tập mục và cách đếm support. Apriori duyệt theo từng mức độ dài, dùng tính chất phản đơn điệu để cắt tỉa ứng viên, nên số lần quét dữ liệu ít nhất bằng độ dài của tập phổ biến dài nhất và chi phí tăng mạnh khi ngưỡng thấp làm số ứng viên bùng nổ; AprioriTid tránh quét lại dữ liệu gốc ở các mức sau bằng cách lưu danh sách ứng viên của từng giao dịch, còn AprioriHybrid chuyển từ Apriori sang AprioriTid khi danh sách này đủ nhỏ để nằm trong bộ nhớ [@agrawal1994]. Kỹ thuật đếm động của Brin và cộng sự bắt đầu đếm ứng viên mới ngay giữa một lượt quét thay vì chờ hết lượt, nhờ đó giảm tổng số lượt quét [@brin1997]. FP-Growth nén dữ liệu vào FP-tree sau hai lượt quét rồi khai phá đệ quy trên các cơ sở mẫu điều kiện theo hướng chia để trị; các tác giả báo cáo tốc độ nhanh hơn Apriori khoảng một bậc độ lớn, rõ nhất khi ngưỡng thấp và mẫu dài [@han2000]. ECLAT đổi sang biểu diễn dọc: mỗi tập mục gắn với danh sách mã giao dịch chứa nó, support của tập mục mới là kích thước phép giao hai danh sách, và việc chia không gian theo lớp tương đương có chung tiền tố cho phép xử lý từng lớp độc lập trong bộ nhớ [@zaki2000]. Đổi lại, danh sách mã giao dịch của các mục phổ biến có thể rất dài, nên bộ nhớ của ECLAT phụ thuộc mạnh vào mật độ dữ liệu.

Các biến thể như tập mục đóng, tập mục tối đại hay mẫu tuần tự [@fournierviger2017; @luna2019] không được dùng vì luật gợi ý cần support chính xác của mọi tập con. Do hiệu năng tương đối phụ thuộc dữ liệu và ngưỡng, ba thuật toán được cài đặt trong cùng một ngôn ngữ và so sánh trên cùng dữ liệu Instacart (thí nghiệm E1) thay vì dựa vào số liệu công bố trên các bộ dữ liệu khác.

### Nhánh 2: Độ đo và luật kết hợp cho khuyến nghị

Tan, Kumar và Srivastava phân tích tính chất của nhiều độ đo độ thú vị và chỉ ra rằng các độ đo có thể xếp hạng cùng một tập mẫu rất khác nhau, nên cần chọn độ đo theo tính chất mong muốn [@tan2002]. Geng và Hamilton tổng hợp và phân loại các độ đo này [@geng2006]. Webb nhấn mạnh việc kiểm soát các mẫu “có ý nghĩa” giả do số phép so sánh lớn [@webb2007]. Ở phía ứng dụng, Mobasher và cộng sự dùng tập mục phổ biến từ dữ liệu truy cập web để cá nhân hóa nội dung [@mobasher2001]; Lin, Alvarez và Ruiz đề xuất support thích nghi để luật không chỉ tập trung vào đối tượng phổ biến [@lin2002]; Valle và cộng sự bổ sung góc nhìn mạng lưới cho phân tích giỏ hàng [@valle2018].

Từ các công trình về độ đo có thể rút ra ba nhận xét. Thứ nhất, Tan và cộng sự xem xét hai mươi mốt độ đo theo các tính chất như tính đối xứng hay mức độ bất biến khi thêm các giao dịch không chứa mẫu, và cho thấy khi đã cắt tỉa theo support, nhiều độ đo cho thứ hạng khá nhất quán với nhau [@tan2002]; điều này gợi ý rằng ở ngưỡng support thấp như bài toán gợi ý cần, việc chọn độ đo trở nên quan trọng hơn. Thứ hai, Geng và Hamilton phân các độ đo thành nhóm khách quan, chủ quan và dựa trên ngữ nghĩa [@geng2006], cho thấy lift và confidence chỉ là hai trong rất nhiều lựa chọn. Thứ ba, Webb chỉ ra rằng khi khai phá với số phép so sánh rất lớn, nhiều luật đạt ngưỡng chỉ là kết quả ngẫu nhiên, và đề xuất dùng kiểm định thống kê có hiệu chỉnh cho nhiều phép so sánh hoặc đánh giá trên dữ liệu tách riêng [@webb2007]. Khóa luận tiếp thu nhận xét thứ ba ở mức hệ thống: luật được khai phá trên dữ liệu khai phá và chất lượng gợi ý được đo trên tập kiểm thử tách riêng.

Về cách dùng luật để gợi ý, Mobasher và cộng sự lưu tập mục phổ biến trong một đồ thị tập mục để đối sánh nhanh phiên truy cập hiện tại với tiền đề luật khi phục vụ trực tuyến [@mobasher2001], một ý tưởng gần với chỉ mục ngược luật của BasketRec. Lin, Alvarez và Ruiz khai phá luật riêng cho từng đối tượng cần gợi ý, điều chỉnh ngưỡng support để số luật nằm trong một khoảng mong muốn [@lin2002]; cách làm này giải quyết đúng điểm yếu của ngưỡng chung là bỏ sót đối tượng ít phổ biến, nhưng đòi hỏi khai phá theo từng mục tiêu. Các công trình này dùng luật như một thành phần gợi ý độc lập; chúng chưa so sánh luật với các đối chứng mạnh như Item-kNN trên cùng giao thức đánh giá, và đây là điểm khóa luận bổ sung.

### Nhánh 3: Gợi ý giỏ hàng và đánh giá

Nhánh này gồm ba nhóm công trình: lọc cộng tác dựa trên sản phẩm, các mô hình gợi ý giỏ hàng kế tiếp và các nghiên cứu về phương pháp đánh giá; @tbl:related tóm tắt dữ liệu và kết quả chính của từng công trình.

Ở nhóm lọc cộng tác, Sarwar và cộng sự so sánh nhiều cách tính độ tương đồng giữa hai sản phẩm và cho thấy lọc dựa trên sản phẩm vừa cho chất lượng tốt hơn lọc dựa trên người dùng vừa cho phép tính trước bảng tương đồng [@sarwar2001]. Linden và cộng sự mô tả hệ thống của Amazon.com, trong đó bảng các sản phẩm tương tự được dựng ngoại tuyến và chi phí trực tuyến chỉ phụ thuộc số sản phẩm khách hàng đã mua, nhờ đó phục vụ được hàng chục triệu khách hàng [@linden2003]. BasketRec dùng cùng kiến trúc hai giai đoạn này, chỉ khác ở chỗ bảng tính trước là kho luật thay vì bảng tương đồng.

Các mô hình gợi ý giỏ hàng kế tiếp khai thác chuỗi các giỏ hàng của từng người dùng. FPMC phân rã ma trận chuyển tiếp riêng cho từng người dùng để kết hợp sở thích chung với quan hệ giữa giỏ trước và giỏ sau [@rendle2010]; DREAM biểu diễn mỗi giỏ bằng phép gộp các véc-tơ sản phẩm và đưa chuỗi giỏ qua mạng hồi quy [@yu2016]; GRU4Rec dùng mạng GRU với hàm mất mát xếp hạng cho gợi ý theo phiên [@hidasi2016]. Ngược với xu hướng mô hình ngày càng phức tạp, TIFU-KNN chỉ dùng véc-tơ tần suất mua có trọng số theo thời gian của từng người dùng kết hợp với các người dùng láng giềng, và vượt nhiều mô hình mạng hồi quy trên nhiều bộ dữ liệu, trong đó có Instacart [@hu2020]; ReCANet mô hình hóa riêng hành vi mua lặp lại và cho thấy tín hiệu này rất mạnh trên dữ liệu tạp hóa [@ariannezhad2022]. Li và cộng sự tách độ chính xác của các mô hình thành phần dự đoán sản phẩm mua lặp lại và phần dự đoán sản phẩm mới, và cho thấy phần lớn lợi thế của nhiều mô hình đến từ sản phẩm mua lặp lại, trong khi các phương pháp dựa trên tần suất là đối chứng rất khó vượt qua trên Instacart và các bộ dữ liệu tạp hóa khác [@li2023]. Các mô hình này đều cần lịch sử theo từng người dùng, trong khi BasketRec giải bài toán hoàn thiện giỏ hàng hiện tại chỉ từ nội dung giỏ, nên chúng là bối cảnh chứ không phải đối chứng trực tiếp.

Về đánh giá, Herlocker và cộng sự phân tích nhiệm vụ của người dùng, dữ liệu và độ đo của hệ lọc cộng tác, và nhận thấy nhiều độ đo độ chính xác tương quan mạnh với nhau, nên cần bổ sung các khía cạnh khác như độ bao phủ [@herlocker2004]. Järvelin và Kekäläinen đề xuất họ độ đo dựa trên lợi ích tích lũy có chiết khấu theo vị trí, nguồn gốc của NDCG [@jarvelin2002]. Ferrari Dacrema và cộng sự thử tái lập mười tám thuật toán công bố ở các hội nghị hàng đầu, chỉ bảy thuật toán tái lập được với công sức hợp lý và sáu trong số đó thường bị các phương pháp đơn giản như kNN vượt qua [@ferraridacrema2019]. Abdollahpouri và cộng sự cho thấy các thuật toán gợi ý thường thiên về sản phẩm phổ biến và đề xuất sắp xếp lại danh sách để tăng tỷ lệ sản phẩm đuôi dài [@abdollahpouri2019]. Từ đó, khóa luận báo cáo đồng thời độ chính xác, độ bao phủ và mức độ thiên lệch về sản phẩm phổ biến, và luôn so sánh với Top-Popular, Item-kNN đã chọn tham số trên cùng tập kiểm định.

Table: So sánh các nghiên cứu liên quan {#tbl:related widths=2.5,2.7,4.4,3.3,3.1 font=10.5}
| Công trình | Dữ liệu | Đóng góp, kết quả chính | Liên hệ với khóa luận | Giới hạn khi áp dụng |
|---|---|---|---|---|
| Agrawal và cộng sự (1993) [@agrawal1993] | Giao dịch bán lẻ | Phát biểu bài toán luật kết hợp với support và confidence | Nền tảng của bài toán | Chưa bàn đến gợi ý Top-N |
| Agrawal, Srikant (1994) [@agrawal1994] | Dữ liệu tổng hợp | Apriori, AprioriTid, AprioriHybrid; nhanh hơn các thuật toán trước đó | Thuật toán đối chứng thứ nhất | Nhiều lượt quét; bùng nổ ứng viên khi support thấp |
| Brin và cộng sự (1997) [@brin1997] | Dữ liệu điều tra dân số, dữ liệu tổng hợp | Đếm tập mục động giảm số lượt quét; độ đo conviction | Nguồn của độ đo @eq:conviction | Không nhắm đến gợi ý |
| Han, Pei, Yin (2000) [@han2000] | Dữ liệu tổng hợp và dữ liệu thực | FP-tree, FP-Growth; nhanh hơn Apriori khoảng một bậc độ lớn | Thuật toán đối chứng thứ hai | Cây ít nén khi dữ liệu rất thưa |
| Zaki (2000) [@zaki2000] | Dữ liệu tổng hợp | Biểu diễn dọc, lớp tương đương, ECLAT | Thuật toán đối chứng thứ ba | Tidset tốn bộ nhớ trên dữ liệu dày |
| Tan và cộng sự (2002) [@tan2002] | Bảng tiếp liên từ nhiều bộ dữ liệu | Phân tích tính chất của các độ đo độ thú vị, hướng dẫn chọn độ đo | Cơ sở chọn lift, cosine, Jaccard | Không đề xuất cách xếp hạng gợi ý |
| Mobasher và cộng sự (2001) [@mobasher2001] | Nhật ký truy cập website | Gợi ý cá nhân hóa từ tập mục phổ biến, đối sánh phiên với tiền đề luật | Gần nhất với cách dùng giỏ hiện tại làm ngữ cảnh | Dữ liệu web, không phải giỏ hàng tạp hóa |
| Lin và cộng sự (2002) [@lin2002] | Dữ liệu đánh giá phim | Khai phá luật với support thích nghi cho từng đối tượng cần gợi ý | Hướng khắc phục luật thiên về sản phẩm phổ biến | Khai phá theo từng mục tiêu, tốn kém khi phục vụ trực tuyến |
| Valle và cộng sự (2018) [@valle2018] | Giao dịch bán lẻ | Kết hợp luật kết hợp với cây khung nhỏ nhất để phân tích mạng sản phẩm | Gợi ý cách trực quan hóa mạng luật | Không xây dựng dịch vụ gợi ý |
| Sarwar và cộng sự (2001) [@sarwar2001] | MovieLens | Lọc cộng tác dựa trên sản phẩm, tính trước độ tương đồng | Cơ sở của đối chứng Item-kNN | Dữ liệu đánh giá tường minh |
| Linden và cộng sự (2003) [@linden2003] | Dữ liệu Amazon.com | Lọc cộng tác item-to-item ở quy mô công nghiệp | Yêu cầu phục vụ trực tuyến nhanh | Mô tả hệ thống, không công bố số liệu đánh giá |
| Rendle và cộng sự (2010) [@rendle2010] | Lịch sử mua của một nhà thuốc trực tuyến | FPMC kết hợp phân rã ma trận và chuỗi Markov | Bối cảnh gợi ý giỏ kế tiếp | Cần lịch sử theo từng người dùng |
| Yu và cộng sự (2016) [@yu2016] | Ta-Feng, T-Mall | DREAM: mạng hồi quy biểu diễn chuỗi giỏ | Bối cảnh gợi ý giỏ bằng học sâu | Cần huấn luyện mô hình, khó giải thích |
| Hu và cộng sự (2020) [@hu2020] | Instacart, Ta-Feng, Dunnhumby, ValuedShopper | TIFU-KNN dựa trên tần suất mua cá nhân, vượt nhiều mô hình mạng hồi quy | Cùng bộ Instacart; tần suất là tín hiệu mạnh | Dùng lịch sử người dùng, khóa luận không dùng |
| Ferrari Dacrema và cộng sự (2019) [@ferraridacrema2019] | Các bộ dữ liệu của bài báo gốc | Chỉ một phần nhỏ mô hình học sâu tái lập được, đa số thua đối chứng đơn giản đã tinh chỉnh | Nhắc nhở so sánh với đối chứng mạnh, chọn tham số công bằng | Không xét luật kết hợp |
| Li và cộng sự (2023) [@li2023] | TaFeng, Dunnhumby, Instacart | Đánh giá lại các mô hình giỏ kế tiếp; đối chứng dựa trên tần suất rất mạnh | Giải thích vì sao Top-Popular mạnh | Bài toán giỏ kế tiếp, khác hoàn thiện giỏ hiện tại |

### Khoảng trống nghiên cứu và định vị khóa luận

Các công trình nền tảng tập trung vào hiệu năng của thuật toán khai phá hoặc vào chất lượng của từng luật riêng lẻ. Trong khi đó, các nghiên cứu khuyến nghị gần đây thường bỏ qua luật kết hợp, hoặc chỉ dùng chúng như một đối chứng cũ mà không tinh chỉnh ngưỡng. Hiếm có công trình đánh giá đồng thời, trên cùng một giao thức chống rò rỉ dữ liệu, bốn khía cạnh: chi phí khai phá của các thuật toán; ảnh hưởng của ngưỡng đến số luật và tỷ lệ truy vấn được luật phục vụ; chất lượng xếp hạng Top-N so với các đối chứng đơn giản nhưng mạnh, có kiểm định thống kê; và độ trễ khi phục vụ trực tuyến. Khóa luận định vị đóng góp của mình ở việc đánh giá toàn bộ chuỗi này trên bộ dữ liệu Instacart, đồng thời đề xuất cơ chế lai để khắc phục độ bao phủ thấp của luật và xây dựng hệ thống có thể chạy được để kiểm chứng.

## Công nghệ và công cụ sử dụng {#sec:tools}

Phần thực nghiệm được viết bằng Python vì hệ sinh thái phân tích dữ liệu phong phú. Thư viện pandas và NumPy dùng để đọc tệp CSV và biến đổi dữ liệu; SciPy cung cấp ma trận thưa để tính độ tương đồng cho Item-kNN; matplotlib và networkx dùng để vẽ biểu đồ và đồ thị mạng luật. Ba thuật toán khai phá do nhóm tự cài đặt trên cùng một cách biểu diễn dữ liệu để so sánh công bằng; thư viện mlxtend [@raschka2018] chỉ dùng để đối chiếu, kiểm tra rằng kết quả của nhóm trùng với một cài đặt độc lập đã được công bố. Toàn bộ thí nghiệm nằm trong notebook Jupyter, đọc tham số từ một tệp cấu hình YAML.

Dịch vụ gợi ý được viết bằng Node.js với framework Express. Express được chọn vì phổ biến nhất trong hệ sinh thái Node.js, cấu trúc middleware đơn giản, tài liệu đầy đủ và dễ bảo trì. Fastify cho hiệu năng thô cao hơn và NestJS cung cấp kiến trúc nhiều tầng chặt chẽ hơn, nhưng với một dịch vụ nhỏ phần lớn thời gian xử lý nằm ở logic gợi ý trong bộ nhớ, nên ưu thế của hai framework này không đáng kể so với chi phí học và cấu hình. Dữ liệu vào được kiểm tra bằng thư viện zod, tài liệu API theo chuẩn OpenAPI được hiển thị bằng swagger-ui-express.

Kho luật dùng SQLite, truy cập qua thư viện better-sqlite3. SQLite là cơ sở dữ liệu nhúng, lưu trong một tệp duy nhất và không cần máy chủ riêng, phù hợp với kho luật chủ yếu được đọc và được ghi lại toàn bộ sau mỗi lần khai phá. PostgreSQL mạnh hơn khi nhiều tiến trình cùng ghi nhưng cần vận hành thêm một dịch vụ; Redis nhanh nhưng là kho khóa – giá trị trong bộ nhớ, không thuận tiện cho truy vấn lọc và sắp xếp luật. Khi khởi động, dịch vụ nạp luật của cấu hình đang phục vụ vào chỉ mục ngược trong bộ nhớ, nên độ trễ phục vụ không phụ thuộc vào tốc độ truy vấn đĩa.

Giao diện dùng React với công cụ build Vite, tổ chức theo thành phần và cập nhật khung gợi ý mỗi khi giỏ hàng thay đổi. Toàn bộ dịch vụ, bản build giao diện và kho luật được đóng gói thành một container Docker, nhờ đó hệ thống chạy được trên máy khác chỉ với Docker. Công cụ Locust dùng để tạo tải đồng thời khi đo độ trễ. @tbl:tools liệt kê công cụ, phiên bản và vai trò; @fig:client-server minh họa kiến trúc khách – chủ của hệ thống.

Table: Công cụ và phiên bản sử dụng {#tbl:tools widths=3.4,2.2,6.4 font=11.5}
| Công cụ | Phiên bản | Vai trò |
|---|---|---|
| Python | {{val: env.python}} | Ngôn ngữ thực nghiệm: xử lý dữ liệu, khai phá luật, đánh giá |
| pandas / NumPy / SciPy | {{val: env.pandas}} / {{val: env.numpy}} / {{val: env.scipy}} | Đọc CSV, biến đổi dữ liệu, ma trận thưa |
| mlxtend | {{val: env.mlxtend}} | Đối chiếu kết quả khai phá của ba thuật toán tự cài đặt |
| matplotlib / networkx | {{val: env.matplotlib}} / {{val: env.networkx}} | Vẽ biểu đồ, đồ thị mạng luật |
| Jupyter (nbconvert, jupytext) | {{val: env.nbconvert}} / {{val: env.jupytext}} | Notebook thực nghiệm chạy lại được |
| Node.js / Express | 24.22.2 / 5.3.0 | Dịch vụ REST gợi ý sản phẩm |
| better-sqlite3 / SQLite | 13.0.3 / 3.53.4 | Kho luật, danh mục sản phẩm |
| zod / swagger-ui-express | 4.6.7 / 5.0.1 | Kiểm tra dữ liệu vào, tài liệu API OpenAPI |
| React / Vite | 19.3.1 / 8.3.8 | Giao diện cửa hàng mô phỏng |
| Docker | 29.6.2 | Đóng gói và triển khai hệ thống |
| Locust | {{val: env.locust}} | Kiểm thử tải, đo p50, p95 |

![Kiến trúc khách – chủ của BasketRec](report/assets/diagrams/client_server.png){#fig:client-server width=15.5}

## Tiểu kết chương 2

Chương 2 đã trình bày nền tảng về quy trình KDD, các nhóm phương pháp khuyến nghị và vị trí của luật kết hợp trong đó, định nghĩa hình thức và các độ đo của luật kết hợp kèm ví dụ tính tay, ba thuật toán Apriori, FP-Growth, ECLAT cùng mã giả và ví dụ chạy tay, các cách dùng luật để gợi ý và các độ đo đánh giá danh sách Top-N. Tổng quan tài liệu cho thấy các đối chứng đơn giản dựa trên độ phổ biến và đồng xuất hiện rất mạnh trên dữ liệu giỏ hàng, và việc chọn ngưỡng support ảnh hưởng lớn đến độ bao phủ của luật. Trên cơ sở đó, Chương 3 trình bày phân tích yêu cầu, thiết kế dữ liệu và phương pháp xếp hạng của BasketRec.
