# Bộ câu hỏi phản biện dự kiến

Tài liệu chuẩn bị cho phần hỏi đáp sau khi trình bày. Người trả lời chính được chia theo phân công trong báo cáo: Phạm Tấn Cường trả lời về dữ liệu, khai phá luật và thí nghiệm E1–E8; Đặng Nguyễn Thành Công trả lời về hệ thống, API, giao diện, Docker và E9. Người còn lại bổ sung khi cần. Mọi số liệu lấy từ `experiments/results/summary.json` và báo cáo cuối.

## Cách trả lời

- Nghe hết câu hỏi, ghi lại vào mẫu ghi nhận góp ý (`feedback-log-template.md`), cảm ơn rồi mới trả lời.
- Trả lời trong 30–60 giây: câu đầu là kết luận, sau đó một hoặc hai số liệu, cuối cùng chỉ chỗ trong báo cáo (mục, bảng, hình).
- Với điểm yếu đã biết (độ bao phủ thấp, thua Item-kNN, dữ liệu Mỹ), thừa nhận ngay rồi nêu hướng khắc phục đã viết trong mục 6.3, 6.4. Không né tránh.
- Câu hỏi chưa chuẩn bị: nói rõ phần nào nhóm đã làm, phần nào chưa, và ghi nhận để bổ sung. Không đoán số liệu.

## Số liệu cần nhớ

| Nội dung | Giá trị |
|---|---|
| Dữ liệu gốc | 3.421.083 đơn, 206.209 khách, 49.688 sản phẩm, 21 ngành hàng |
| Mẫu nghiên cứu | 100.000 đơn: 70.000 khai phá, 10.000 kiểm định, 20.000 kiểm thử; mô hình cuối khai phá trên 80.000 đơn |
| Tập hỗ trợ, truy vấn | 5.000 sản phẩm phổ biến nhất; 18.270 truy vấn kiểm thử; 18,7% lượt mua ngoài tập hỗ trợ |
| Cấu hình chọn | min_support 0,0005 (tối thiểu 40 đơn), min_confidence 0,01, hàm điểm tổng có trọng số; 15.362 luật |
| Kích hoạt luật | 90,2% truy vấn có luật; 9,8% phải dùng hoàn toàn danh sách phổ biến |
| NDCG@10 | Luật + lai 0,0810; Luật thuần 0,0767; Item-kNN 0,0904; Top-Popular 0,0592; Random 0,0009 |
| HitRate@10 | Luật + lai 0,1817; Item-kNN 0,2055; Top-Popular 0,1452 |
| So sánh | Luật + lai hơn Top-Popular 36,7% NDCG@10 (khoảng tin cậy 95% của chênh lệch [0,0197; 0,0237]), thấp hơn Item-kNN 10,4%; 5/5 seed có ý nghĩa |
| Độ bao phủ, Gini@10 | Luật + lai 4,4%, 0,995; Item-kNN 90,8%, 0,880 |
| E1 ở support 0,0005 | 11.188 tập mục; FP-Growth 3,32 s, 142,1 MB; Apriori 9,43 s, 863,0 MB; ECLAT 23,68 s, 51,4 MB |
| E9 | p95 phía máy khách 5,0 ms (50 người dùng), 5,3 ms (100 người dùng); phía máy chủ 0,55 ms; 0% lỗi; mục tiêu 100 ms |
| Kiểm thử | 56 ca tự động đạt; TC01–TC20 đạt; TC14 đối chiếu 300 giỏ thật với notebook |
| Luật minh họa | {Organic Raspberries, Organic Hass Avocado} → {Bag of Organic Bananas}: 275 đơn, confidence 41,1%, lift 3,52 |

## A. Bài toán, đóng góp và phạm vi

### A1. Luật kết hợp đã có từ năm 1993, đóng góp mới của khóa luận là gì?

**Trả lời:** Công · **Tham chiếu:** slide 5, mục 1.9, 6.1.1

Nhóm không đề xuất thuật toán khai phá mới. Đóng góp nằm ở bốn điểm. Một, giao thức đánh giá chống rò rỉ dữ liệu: chia theo mã đơn, mọi đại lượng chỉ tính trên dữ liệu khai phá, chọn tham số trên tập kiểm định, tập kiểm thử dùng đúng một lần, kiểm định bằng bootstrap ghép cặp. Hai, ba thuật toán tự cài đặt, đối chiếu với mlxtend và đo trên cùng điều kiện. Ba, hàm điểm và cơ chế lai giúp luật vượt Top-Popular 36,7% NDCG@10, đồng thời định lượng rõ đánh đổi với Item-kNN: thấp hơn 10,4% nhưng giải thích được từng gợi ý. Bốn, hệ thống BasketRec hoàn chỉnh chạy bằng Docker, 56 ca kiểm thử, p95 khoảng 5 ms.

### A2. Vì sao chỉ dùng giỏ hàng hiện tại mà không dùng lịch sử mua của khách?

**Trả lời:** Công · **Tham chiếu:** mục 1.2, 6.3 (hạn chế 4), 6.4 (hướng 3)

Bài toán đặt ra là gợi ý ngay trong phiên mua, kể cả cho khách vãng lai, khách mới hoặc khách không đăng nhập, nên đầu vào chỉ là giỏ hàng. Luật là tri thức chung của cửa hàng, không cần định danh người dùng. Nhóm thừa nhận lịch sử mua lặp lại là tín hiệu rất mạnh với hàng tạp hóa; hướng phát triển là kết hợp tần suất mua lặp lại theo hướng TIFU-KNN, ReCANet với luật theo giỏ hiện tại.

### A3. Dữ liệu Instacart của Mỹ năm 2017 có áp dụng được cho Việt Nam không?

**Trả lời:** Công · **Tham chiếu:** mục 4.10, 6.3 (hạn chế 1)

Kết quả số không tự động áp dụng cho Việt Nam, nhóm đã ghi rõ ở mục 4.10. Nhóm chọn Instacart vì đây là bộ dữ liệu giỏ hàng công khai lớn, có thật, có cây phân loại quầy hàng và ngành hàng; hiện chưa có bộ dữ liệu bán lẻ Việt Nam công khai tương đương. Quy trình chỉ cần bảng (mã đơn, mã sản phẩm), nên áp dụng cho một cửa hàng Việt Nam bằng cách chạy lại notebook trên dữ liệu mới và xuất cấu hình mới vào kho luật, không phải sửa dịch vụ web.

### A4. Vì sao không so sánh với các mô hình học sâu?

**Trả lời:** Công · **Tham chiếu:** mục 2.11, 4.9

Phạm vi đề tài là luật kết hợp. Theo Li và cộng sự (2023), trên bài toán gợi ý giỏ hàng, các phương pháp đơn giản dựa trên tần suất và đồng xuất hiện cạnh tranh được với nhiều mô hình học sâu; Ferrari Dacrema và cộng sự (2019) cũng cảnh báo phương pháp mới thường không vượt được đối chứng đơn giản đã tinh chỉnh tốt. Vì vậy nhóm chọn hai đối chứng mạnh, dễ tái lập là Top-Popular và Item-kNN, đều tinh chỉnh trên cùng tập kiểm định. So sánh với học sâu là hướng mở rộng.

## B. Thuật toán khai phá

### B1. Vì sao chọn FP-Growth, trong khi ở ngưỡng cao ECLAT lại nhanh hơn?

**Trả lời:** Cường · **Tham chiếu:** slide 14, mục 4.4.1, Bảng E1

Ưu thế phụ thuộc ngưỡng. Ở min_support 0,0005 với 11.188 tập mục, FP-Growth chạy 3,32 giây, nhanh hơn Apriori 2,84 lần và ít bộ nhớ hơn 6,07 lần; ECLAT ít bộ nhớ nhất (51,4 MB) nhưng chậm nhất (23,68 giây) vì phải giao tidset của rất nhiều ứng viên. Ở 0,05 chỉ còn 6 tập mục, chi phí dựng FP-tree trở nên đáng kể nên ECLAT nhanh nhất (0,07 giây). Bài toán gợi ý cần ngưỡng thấp để có đủ luật, nên nhóm chọn FP-Growth. Kết quả này khớp nhận định của Fournier-Viger: không có thuật toán nào tốt nhất ở mọi ngưỡng.

### B2. Vì sao tự cài đặt thay vì dùng thư viện? Làm sao biết cài đặt đúng?

**Trả lời:** Cường · **Tham chiếu:** mục 3.6, 4.3.1, Bảng kiểm tra tập mục

Tự cài đặt để ba thuật toán dùng chung một biểu diễn dữ liệu và một cách đo, so sánh mới công bằng; thư viện khác nhau tối ưu khác nhau. Tính đúng được kiểm tra hai lớp: chạy tay trên dữ liệu ví dụ Bảng 2.2, và so khớp tập mục phổ biến của cả ba thuật toán với hàm fpgrowth của mlxtend trên dữ liệu thật ở mọi ngưỡng, tất cả đều trùng. Notebook có các ô assert để kiểm tra lại khi chạy.

### B3. Vì sao giới hạn max_len = 3, tức tiền đề tối đa hai sản phẩm?

**Trả lời:** Cường · **Tham chiếu:** mục 3.6, E6 (mục 4.6)

Tiền đề ngắn giúp kiểm tra "tiền đề nằm trong giỏ" rất rẻ khi phục vụ. Nhóm đã kiểm tra lại bằng E6: với 5.000 sản phẩm, max_len = 3 tăng số luật từ 10.757 lên 15.464 nhưng NDCG@10 gần như không đổi (0,0795 so với 0,0791). Phần lớn giá trị gợi ý đến từ luật một tiền đề; luật tiền đề dài hiếm khi đạt ngưỡng support.

### B4. Vì sao chỉ giữ luật có lift lớn hơn 1?

**Trả lời:** Công · **Tham chiếu:** slide 6, mục 2.4.3 (Bảng 2.3), 3.6

Lift không quá 1 nghĩa là có tiền đề trong giỏ không làm tăng khả năng mua hệ quả so với bình thường. Confidence có thể cao chỉ vì hệ quả vốn bán chạy. Ví dụ ở Bảng 2.3: luật Sữa → Bánh mì có confidence cao nhưng lift 0,90, tức mua sữa thực ra làm giảm khả năng mua bánh mì. Gợi ý theo luật kiểu này không mang thông tin gì hơn danh sách phổ biến.

## C. Thiết kế thực nghiệm

### C1. Vì sao chỉ lấy mẫu 100.000 đơn mà không dùng toàn bộ 3,4 triệu đơn?

**Trả lời:** Cường · **Tham chiếu:** mục 3.4, E2 (4.4.2), E7 (4.6)

E1 đo ba thuật toán ở bảy mức support, mỗi mức một lượt khởi động và năm lượt đo; E3 đánh giá 35 cặp ngưỡng; E7 lặp lại toàn bộ quy trình với năm seed. Làm tất cả trên 3,4 triệu đơn vượt khả năng tính toán của nhóm. Hai thí nghiệm cho thấy mẫu này đủ tin cậy. E2 tăng dần từ 10.000 đến 500.000 giao dịch: thời gian tăng gần tuyến tính, độ dốc log–log của FP-Growth là 0,96, nên phương pháp mở rộng được. E7 lặp lại toàn bộ quy trình với năm mẫu khác nhau: chênh lệch NDCG@10 so với Top-Popular là 0,0223 ± 0,0013, có ý nghĩa ở cả 5 seed.

### C2. Làm sao bảo đảm không rò rỉ thông tin từ tập kiểm thử?

**Trả lời:** Cường · **Tham chiếu:** slide 10, mục 3.4

Chia dữ liệu theo mã đơn trước khi tính bất kỳ thống kê nào. Tập hỗ trợ, độ phổ biến, luật và độ tương đồng Item-kNN chỉ tính trên dữ liệu khai phá. Mọi tham số, kể cả k của Item-kNN, được chọn trên tập kiểm định. Mô hình cuối khai phá lại trên 80.000 đơn và chạy trên tập kiểm thử đúng một lần. Kết quả của Random gần bằng 0 (NDCG@10 = 0,0009) cũng xác nhận giao thức không để lộ đáp án.

### C3. Vì sao che 20% giỏ hàng? Sao không dùng thứ tự thêm vào giỏ?

**Trả lời:** Cường · **Tham chiếu:** slide 11, mục 3.4, 4.10

Che 20% mô phỏng khách đã chọn phần lớn giỏ và hệ thống cần đoán phần còn lại; seed cố định nên mọi phương pháp nhận đúng cùng các cặp giỏ quan sát và đáp án. Nhóm thừa nhận giao thức này không dùng cột add_to_cart_order, nên không mô phỏng đúng thứ tự khách thêm hàng; đã ghi ở mối đe dọa tính hợp lệ cấu trúc (4.10). Giao thức theo thứ tự là hướng mở rộng hợp lý.

### C4. Cấu hình tốt nhất nằm ở biên lưới, sao không hạ ngưỡng thấp hơn nữa?

**Trả lời:** Cường · **Tham chiếu:** mục 6.3 (hạn chế 3)

Đây là hạn chế nhóm đã nêu. Lưới được cố định trước khi chạy để tránh chọn tham số theo kết quả kiểm thử. Ở 0,0005 mỗi luật chỉ cần 40 đơn ủng hộ; hạ thấp hơn thì luật dựa trên rất ít quan sát và số tập mục tăng rất nhanh. Item-kNN có thể xem như trường hợp giới hạn khi bỏ hẳn ngưỡng: NDCG@10 là 0,0904. Vì vậy hạ ngưỡng sẽ tiến dần về phía Item-kNN nhưng đổi lại kho luật lớn hơn và luật kém tin cậy hơn; hướng đúng là support thích nghi theo từng sản phẩm.

### C5. Vì sao chọn NDCG@10 làm độ đo chính?

**Trả lời:** Cường · **Tham chiếu:** slide 8, mục 3.9

NDCG thưởng nhiều hơn khi gợi ý đúng nằm ở vị trí đầu, phù hợp với khung gợi ý mà khách đọc từ trên xuống. K = 10 khớp với 10 ô gợi ý trên giao diện. Báo cáo vẫn trình bày đủ Precision, Recall, HitRate ở K = 5, 10, 20 để tránh kết luận chỉ dựa vào một độ đo.

## D. Kết quả

### D1. Precision@10 = 0,0194 và NDCG@10 = 0,0810 có phải quá thấp không?

**Trả lời:** Cường · **Tham chiếu:** slide 17, mục 4.5.1

Cần đọc theo giao thức. Mỗi truy vấn chỉ che 20% giỏ, trung bình 1,62 sản phẩm, 65,1% truy vấn chỉ che một món. Khi chỉ có một món đúng, 10 gợi ý trúng tối đa một, nên trần Precision@10 trung bình trên tập kiểm thử chỉ là 0,162; Luật + lai đạt khoảng 12% mức trần đó. Hệ thống chọn trong toàn bộ 5.000 sản phẩm, không chọn trong một tập ứng viên nhỏ lấy mẫu sẵn. HitRate@10 = 0,1817 nghĩa là cứ khoảng 5,5 giỏ thì có một giỏ được gợi ý đúng món khách thật sự mua, và NDCG@10 gấp khoảng 90 lần Random.

### D2. Item-kNN cao hơn, vì sao nhóm vẫn dùng luật kết hợp?

**Trả lời:** Cường · **Tham chiếu:** slide 32 (dự phòng), slide 21, mục 4.9, 6.2

Trả lời theo ba luận điểm. Một, Item-kNN dùng mọi cặp đồng xuất hiện, kể cả cặp hiếm không qua ngưỡng support, nên phủ rộng hơn (90,8% so với 4,4%) và NDCG@10 cao hơn 10,4%; nhưng điểm cosine khó giải thích trực quan cho khách. Hai, Luật + lai vượt Top-Popular 36,7% NDCG@10, có ý nghĩa ở 5/5 seed, và mỗi gợi ý có lời giải thích tường minh "vì giỏ có X nên gợi ý Y" kèm support, confidence, lift; khách dễ tin, nhà quản lý dùng luật để thiết kế combo, khuyến mãi. Ba, đây là cơ sở cho hướng kết hợp: Item-kNN xếp hạng để giữ chất lượng, luật giải thích những gợi ý có luật tương ứng. Vì vậy MT4 được đánh giá là đạt: vượt Top-Popular và làm rõ đánh đổi với Item-kNN; thấp hơn Item-kNN là một phát hiện của khóa luận.

### D3. Mức tăng 36,7% có thể do may mắn của một lần chia dữ liệu không?

**Trả lời:** Cường · **Tham chiếu:** slide 16, 18, mục 4.5.1, 4.6

Không. Bootstrap ghép cặp 10.000 lần trên 18.270 truy vấn cho khoảng tin cậy 95% của chênh lệch NDCG@10 là [0,0197; 0,0237], không chứa 0. E7 lặp lại toàn bộ quy trình với năm seed lấy mẫu: chênh lệch 0,0223 ± 0,0013, có ý nghĩa ở cả 5 seed. Vì số truy vấn lớn nên khác biệt nhỏ cũng dễ có ý nghĩa thống kê; nhóm luôn báo kèm độ lớn khác biệt theo phần trăm để phân biệt với ý nghĩa thực tế.

### D4. Cơ chế lai đóng góp bao nhiêu? Luật một mình có vượt Top-Popular không?

**Trả lời:** Cường · **Tham chiếu:** mục 3.7.2, 4.5.1

Có. Luật thuần, không lấp đầy danh sách, đã vượt Top-Popular 29,4% NDCG@10 và khác biệt có ý nghĩa thống kê. Cơ chế lai nâng tiếp từ 0,0767 lên 0,0810, khoảng 5,6%, chủ yếu ở các truy vấn có ít luật; 9,8% truy vấn không có luật nào và được lấp hoàn toàn bằng sản phẩm phổ biến. Trên tập con 16.483 truy vấn có luật kích hoạt, Luật + lai đạt 0,0860 so với 0,0620 của Top-Popular.

### D5. Vì sao chọn hàm điểm tổng có trọng số? Cơ số logarit có ý nghĩa gì?

**Trả lời:** Cường · **Tham chiếu:** slide 12, 18, mục 3.7.1, E5

E5 so sánh sáu hàm điểm; tổng có trọng số tốt nhất trên cả tập kiểm định (0,0795) và tập kiểm thử (0,0810). Dùng riêng lift kém nhất (0,0451) vì lift ưu tiên luật hiếm; luật có lift cao nhất trong kho là 375,85 giữa các vị sữa chua hạnh nhân, rất ít người mua. Các thành phần được nhân với nhau nên đổi cơ số logarit chỉ nhân mọi trọng số với một hằng số, không đổi thứ hạng; cơ số 2 và 10 chọn cho dễ đọc. Đây là hàm theo kinh nghiệm; hướng phát triển là học hàm xếp hạng từ dữ liệu.

### D6. Cộng điểm nhiều luật có bị đếm trùng, ví dụ {A} → Y và {A, B} → Y cùng kích hoạt?

**Trả lời:** Cường · **Tham chiếu:** mục 3.7.1, E5

Đúng là phép tổng cộng cả hai luật chồng lấn. Đây là lựa chọn có chủ đích: sản phẩm được nhiều món trong giỏ cùng chỉ tới thì có nhiều bằng chứng hơn. Nhóm so sánh với phép lấy lớn nhất, vốn không đếm trùng: trên tập kiểm thử, tổng đạt 0,0810, lớn nhất đạt 0,0788. Mặt trái, đã ghi ở mục 3.7.1, là phép tổng có thể thiên thêm về sản phẩm phổ biến vì chúng xuất hiện ở hệ quả của nhiều luật.

### D7. Độ bao phủ 4,4% có phải hệ thống chỉ gợi ý hàng bán chạy?

**Trả lời:** Cường · **Tham chiếu:** slide 20, mục 4.8, 6.3 (hạn chế 2), 6.4 (hướng 1)

Đúng, nhóm thừa nhận điểm này. Nguyên nhân là một ngưỡng support chung cho mọi sản phẩm: sản phẩm đuôi dài không đủ 40 đơn để tạo luật. Gini@10 là 0,995, so với 0,880 của Item-kNN. Với hàng tạp hóa, sản phẩm phổ biến cũng là thứ khách thật sự mua nhiều (chuối có mặt trong khoảng 15% số đơn), nên nhóm vẫn vượt Top-Popular rõ rệt. Hướng khắc phục: support thích nghi theo từng sản phẩm (Lin và cộng sự), luật đa cấp theo quầy hàng, ngành hàng, và bước sắp xếp lại để giảm thiên lệch.

### D8. 18,7% lượt mua nằm ngoài 5.000 sản phẩm thì xử lý thế nào?

**Trả lời:** Cường · **Tham chiếu:** slide 18, E6, mục 6.3

Hệ thống không gợi ý được các sản phẩm này; API nhận mã lạ mà không báo lỗi và trả lại trong unknown_items. E6 cho thấy đây là đánh đổi: mở rộng lên 10.000 sản phẩm thì tỷ lệ ngoài tập hỗ trợ giảm còn 9,4%, nhưng NDCG@10 giảm vì các mục tiêu thêm vào là sản phẩm ít phổ biến, khó đoán. Khoảng cách giữa luật và Top-Popular gần như giữ nguyên ở mọi kích thước.

### D9. Giỏ chỉ có một sản phẩm thì hệ thống làm việc ra sao?

**Trả lời:** Cường · **Tham chiếu:** mục 4.8, Bảng E8 theo kích thước giỏ

Giỏ một sản phẩm khó nhất: chỉ 49,0% truy vấn loại này kích hoạt được luật, NDCG@10 của Luật + lai là 0,0638 (Top-Popular 0,0469). Giỏ từ 8 sản phẩm trở lên kích hoạt luật ở 99,8% truy vấn. Chất lượng tăng theo kích thước giỏ vì giỏ lớn kích hoạt nhiều luật hơn.

### D10. Sản phẩm mới chưa có lịch sử bán thì sao?

**Trả lời:** Công · **Tham chiếu:** mục 6.4 (hướng 5)

Sản phẩm mới chưa có luật nên chưa được gợi ý theo luật cho tới lần khai phá lại tiếp theo; khi nằm trong giỏ, nó không kích hoạt luật và hệ thống dùng các món còn lại hoặc danh sách phổ biến. Khách mới thì không bị ảnh hưởng vì hệ thống không cần lịch sử người dùng. Cập nhật kho luật tăng dần khi có đơn mới là hướng phát triển.

## E. Hệ thống BasketRec

### E1. Vì sao chọn SQLite và Express? Hệ thống có mở rộng được không?

**Trả lời:** Công · **Tham chiếu:** slide 22, mục 2.12 (Bảng 2.7), 5.1

Kho luật chỉ đọc, gói gọn trong một tệp và đi kèm ảnh Docker, nên SQLite đủ dùng và không cần máy chủ cơ sở dữ liệu riêng. Khi khởi động, dịch vụ nạp luật vào chỉ mục ngược trong bộ nhớ; mỗi yêu cầu gợi ý không đọc đĩa. Express 5 phổ biến, có hệ sinh thái lớn; với thời gian xử lý phía máy chủ 0,55 ms, framework không phải nút thắt. Vì kho luật chỉ đọc nên mở rộng bằng cách chạy nhiều bản sao container sau bộ cân bằng tải. Mục 2.12 so sánh với Fastify, NestJS, PostgreSQL, Redis.

### E2. Độ trễ 5 ms đo thế nào, có thực tế không?

**Trả lời:** Công · **Tham chiếu:** slide 27, mục 5.6.2

Gửi các giỏ quan sát thật của tập kiểm thử tới container qua 127.0.0.1, theo hai kịch bản: tuần tự 1.000 yêu cầu, và đồng thời bằng Locust với 10, 50, 100 người dùng ảo, mỗi mức 2 phút. p95 phía máy khách 5,0 ms với 50 người dùng, 5,3 ms với 100 người dùng, 0% lỗi; phía máy chủ 0,55 ms và gần như không đổi theo tải. Nhóm thừa nhận máy khách và dịch vụ chạy cùng máy nên chưa có độ trễ mạng thật; nhưng phần chi phí của thuật toán là thời gian phía máy chủ và rất nhỏ so với mục tiêu 100 ms. Trong lúc đo, nhóm phát hiện gọi qua tên localhost bị cộng thêm khoảng 41 ms do đường IPv6 của Docker Desktop, nên tách riêng thời gian phía máy chủ để kiểm tra chéo.

### E3. Làm sao bảo đảm dịch vụ web cài đặt đúng thuật toán của notebook?

**Trả lời:** Công · **Tham chiếu:** slide 23, 26, mục 5.6.1 (TC14)

Ca kiểm thử TC14 chạy chính mã gợi ý của notebook trên kho luật thật cho 300 giỏ hàng của tập kiểm thử, rồi so với API: cùng tập sản phẩm, cùng nguồn, điểm sai khác dưới 10⁻⁹. Nhóm cũng kiểm tra độ nhạy của ca này: sửa một hằng số trong công thức trọng số của ranker.js thì ca kiểm thử thất bại ngay.

### E4. Khi có dữ liệu mới, cập nhật luật thế nào?

**Trả lời:** Công · **Tham chiếu:** slide 25, mục 5.3 (POST /configs/{id}/activate), 6.4 (hướng 5)

Chạy lại notebook ngoại tuyến (FP-Growth khai phá 80.000 đơn trong khoảng 3 giây) và xuất cấu hình mới vào kho luật. Trang "Cấu hình luật" cho phép chuyển cấu hình đang phục vụ ngay, không cần khởi động lại dịch vụ. Cập nhật tăng dần chưa được cài đặt.

### E5. Dịch vụ xử lý đầu vào sai và bảo mật thế nào?

**Trả lời:** Công · **Tham chiếu:** mục 5.3, Bảng mã lỗi API, TC06, TC07, TC11, TC18, TC19

Mọi đầu vào được kiểm tra bằng Zod: giỏ tối đa 100 mã, top_n từ 1 đến 50, thân yêu cầu tối đa 100 KB. Lỗi trả mã rõ ràng: 400 cho JSON hỏng, 413 khi thân quá lớn, 415 khi sai kiểu nội dung, 422 khi sai kiểu hoặc ngoài giới hạn; mã sản phẩm lạ không gây lỗi mà được trả lại. Đường dẫn cố đi ra ngoài thư mục ảnh bị chặn với mã 403 (TC19). Kho luật mở ở chế độ chỉ đọc.

### E6. Lời giải thích hiển thị cho khách có dễ hiểu không?

**Trả lời:** Công · **Tham chiếu:** slide 25, mục 5.4

Hộp thoại viết bằng lời thường thay vì công thức: "Trong các đơn có Organic Raspberries và Organic Hass Avocado, 41,1% có thêm Bag of Organic Bananas" và "Khả năng mua … cao gấp 3,52 lần mức trung bình", kèm số đơn mua cùng nhau. Gợi ý không đến từ luật được gắn nhãn "Phổ biến", không giả là có luật.

## F. Quá trình thực hiện

### F1. Phân công công việc giữa hai thành viên?

**Trả lời:** cả hai, mỗi người nói phần của mình · **Tham chiếu:** mục Tiến độ thực hiện đề tài

Cường phụ trách dữ liệu, cài đặt thuật toán khai phá, sinh luật, hàm điểm và các thí nghiệm E1–E8. Công phụ trách API, giao diện, đóng gói Docker, kiểm thử và thí nghiệm E9. Cả nhóm cùng tìm hiểu tài liệu, viết báo cáo, rà soát và chỉnh sửa theo góp ý của giảng viên hướng dẫn.

### F2. Nếu làm lại, nhóm sẽ thay đổi điều gì?

**Trả lời:** Cường mở đầu, Công bổ sung · **Tham chiếu:** mục 6.1.2 Bài học rút ra

Ba điều. Một, thiết kế lưới tham số trên cơ sở phân phối dữ liệu ngay từ đầu: bản báo cáo trước dùng min_support từ 0,01 nên gần như không có luật, và kết luận "luật không hơn Top-Popular" là do lưới chứ không do phương pháp. Hai, đưa các đối chứng mạnh như Item-kNN vào từ sớm. Ba, kiểm tra chéo mọi phép đo hiệu năng, như trường hợp 41 ms của localhost.
