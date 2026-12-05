# Kịch bản thuyết trình bảo vệ khóa luận

<!-- Tệp này sinh tự động từ presentation/build_slides.js. Sửa lời thoại trong script rồi chạy lại npm run build. -->

Bộ slide: 32 slide (31 slide trình bày và 1 slide dự phòng). Tổng thời lượng dự kiến 18 phút 30 giây, nằm trong khung 15–20 phút; phần demo chiếm khoảng 1 phút 30 giây.

| Người trình bày | Thời lượng |
|---|---|
| Đặng Nguyễn Thành Công | 9 phút 45 giây |
| Phạm Tấn Cường | 8 phút 35 giây |
| Cả nhóm | 0 phút 10 giây |

Lời thoại dưới đây cũng nằm trong phần ghi chú của từng slide (Notes) để xem ở chế độ Presenter View.

## Mở đầu

### Slide 1. Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp – phân tích giỏ hàng

*Đặng Nguyễn Thành Công, khoảng 15 giây.*

Kính chào quý thầy cô trong Hội đồng. Nhóm em gồm Đặng Nguyễn Thành Công và Phạm Tấn Cường, dưới sự hướng dẫn của cô TS. Lê Thị Vĩnh Thanh, xin trình bày khóa luận "Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp – phân tích giỏ hàng". Sản phẩm của đề tài là hệ thống BasketRec: gợi ý sản phẩm theo giỏ hàng, mỗi gợi ý kèm luật giải thích.

### Slide 2. Nội dung trình bày

*Đặng Nguyễn Thành Công, khoảng 15 giây.*

Bài trình bày gồm sáu phần. Em trình bày bài toán, mục tiêu và cơ sở lý thuyết; bạn Cường trình bày phương pháp và kết quả thực nghiệm; sau đó em trình bày hệ thống BasketRec và demo; cuối cùng bạn Cường tổng kết và em nêu hạn chế, hướng phát triển.

### Slide 3. Giỏ hàng gợi ý món khách cần tiếp theo

*Đặng Nguyễn Thành Công, khoảng 35 giây.*

Khi mua sắm trực tuyến, khung "Thường được mua cùng" là nơi cửa hàng gợi ý món tiếp theo cho khách. Ví dụ bên phải là một luật thật nhóm em khai phá được: khách đã có Organic Raspberries và Organic Hass Avocado trong giỏ thì 41,1% số đơn như vậy có thêm Bag of Organic Bananas, cao gấp 3,52 lần mức trung bình. Đề tài đặt ra hai yêu cầu: gợi ý chỉ dựa vào giỏ hàng hiện tại, không cần lịch sử người dùng; và mỗi gợi ý phải kèm lý do đọc được.

### Slide 4. Bài toán và năm câu hỏi nghiên cứu

*Đặng Nguyễn Thành Công, khoảng 45 giây.*

Bài toán được phát biểu như sau: đầu vào là giỏ hàng hiện tại, có thể rỗng, và số gợi ý N; hệ thống tìm các luật có vế trái nằm trong giỏ, tính điểm cho từng sản phẩm, và lấp đầy bằng sản phẩm phổ biến khi luật không đủ; đầu ra là N sản phẩm chưa có trong giỏ, mỗi sản phẩm ghi rõ nguồn và luật giải thích. Ràng buộc vận hành là p95 độ trễ dưới 100 ms. Từ đó nhóm đặt năm câu hỏi nghiên cứu: RQ1 về thuật toán khai phá, RQ2 về ảnh hưởng của ngưỡng, RQ3 về chất lượng so với các đối chứng, RQ4 về độ trễ và RQ5 về các trường hợp thất bại.

### Slide 5. Bốn đóng góp chính

*Đặng Nguyễn Thành Công, khoảng 35 giây.*

Sáu mục tiêu MT1 đến MT6 của khóa luận dẫn tới bốn đóng góp. Một là giao thức đánh giá chống rò rỉ dữ liệu. Hai là ba thuật toán Apriori, FP-Growth, ECLAT do nhóm tự cài đặt và đối chiếu với thư viện mlxtend. Ba là hàm điểm và cơ chế lai, giúp luật vượt Top-Popular 36,7% về NDCG@10 và làm rõ đánh đổi với Item-kNN. Bốn là hệ thống BasketRec chạy bằng Docker với 56 ca kiểm thử tự động.

## Cơ sở lý thuyết

### Slide 6. Luật kết hợp và ba độ đo đánh giá luật

*Đặng Nguyễn Thành Công, khoảng 45 giây.*

Luật kết hợp có dạng X suy ra Y, với X và Y là hai tập sản phẩm rời nhau. Lấy luật thật ở slide trước: support bằng 0,0034, tức 275 trên 80.000 đơn có đủ cả ba sản phẩm; confidence bằng 0,4111, nghĩa là 41,1% số giỏ có Raspberries và Avocado cũng có Bag of Organic Bananas; lift bằng 3,52, tức khả năng mua chuối cao gấp 3,52 lần mức trung bình. Support và confidence dùng làm hai ngưỡng khai phá; hệ thống chỉ giữ luật có lift lớn hơn 1.

### Slide 7. Ba thuật toán khai phá tập mục phổ biến

*Đặng Nguyễn Thành Công, khoảng 40 giây.*

Để sinh luật, trước hết phải tìm các tập mục phổ biến. Apriori sinh ứng viên theo từng độ dài và quét lại dữ liệu ở mỗi mức, đơn giản nhưng tốn bộ nhớ khi ngưỡng thấp. FP-Growth nén giao dịch vào cây FP-tree rồi khai phá đệ quy, không cần sinh ứng viên. ECLAT lưu mỗi tập mục bằng tập mã giao dịch và tìm theo chiều sâu bằng phép giao. Cả ba được nhóm tự cài đặt trên cùng đầu vào và cho kết quả trùng với thư viện mlxtend ở mọi ngưỡng, nên so sánh thời gian và bộ nhớ ở phần thực nghiệm là công bằng.

### Slide 8. Đánh giá danh sách gợi ý Top-N

*Đặng Nguyễn Thành Công, khoảng 40 giây.*

Chất lượng gợi ý được đo trên danh sách Top-N. Ví dụ bên trái: khách thật sự mua thêm một món, và món đó nằm ở vị trí thứ 5 trong 10 gợi ý. Precision@10 bằng 1 trên 10; Recall@10 bằng 1 vì đã tìm thấy món bị che; HitRate@10 bằng 1 vì có ít nhất một gợi ý đúng; NDCG@10 bằng 1 chia log cơ số 2 của 6, khoảng 0,387, vì món đúng nằm ở vị trí 5 chứ không phải vị trí 1. Kết quả là trung bình trên mọi truy vấn kiểm thử, lấy K bằng 10 làm mốc chính.

## Phương pháp đề xuất

### Slide 9. Kiến trúc hai giai đoạn

*Phạm Tấn Cường, khoảng 30 giây.*

Em xin trình bày phần phương pháp. Hệ thống chia thành hai giai đoạn. Giai đoạn ngoại tuyến chạy trong notebook Python: tiền xử lý dữ liệu Instacart, khai phá bằng FP-Growth, sinh luật, đánh giá và chọn cấu hình. Kết quả được xuất vào kho luật SQLite. Giai đoạn trực tuyến là dịch vụ Express: nạp cấu hình đang phục vụ thành chỉ mục ngược, nhận giỏ hàng qua API và trả gợi ý cho giao diện React. Nhờ tách hai giai đoạn, phần nặng chạy một lần, còn mỗi yêu cầu gợi ý chỉ là tra chỉ mục.

### Slide 10. Dữ liệu Instacart và cách chia dữ liệu

*Phạm Tấn Cường, khoảng 35 giây.*

Nhóm dùng bộ dữ liệu Instacart gồm 3.421.083 đơn hàng của 206.209 khách, 49.688 sản phẩm, trung bình khoảng 10,1 sản phẩm mỗi đơn. Nhóm lấy mẫu 100.000 đơn và chia theo mã đơn hàng: 70.000 đơn để khai phá, 10.000 đơn để chọn tham số và 20.000 đơn để kiểm thử. Sau khi chọn xong tham số, mô hình cuối được khai phá lại trên 80.000 đơn và kiểm thử đúng một lần, nên không có thông tin nào của tập kiểm thử lọt vào quá trình chọn.

### Slide 11. Che một phần giỏ hàng để đánh giá

*Phạm Tấn Cường, khoảng 35 giây.*

Để đánh giá ngoại tuyến, với mỗi đơn kiểm thử nhóm giữ các sản phẩm thuộc tập hỗ trợ, rồi che ngẫu nhiên 20% làm đáp án H; phần còn lại là giỏ quan sát B được gửi vào hệ thống. Hệ thống chỉ thấy B và phải đoán ra H. Seed cố định nên mọi phương pháp nhận đúng cùng các cặp B, H. Tập kiểm thử có 18.270 truy vấn; trung bình mỗi truy vấn chỉ bị che 1,62 sản phẩm. Ngoài ra 18,7% lượt mua thuộc sản phẩm ngoài tập hỗ trợ, hệ thống không thể gợi ý các sản phẩm này.

### Slide 12. Hàm điểm và cơ chế lai

*Phạm Tấn Cường, khoảng 40 giây.*

Với mỗi sản phẩm y, điểm bằng tổng trọng số của mọi luật có vế trái nằm trong giỏ và vế phải là y. Trọng số w của một luật là tích của ba thành phần: confidence; log cơ số 2 của 1 cộng lift, để ưu tiên liên kết mạnh nhưng không để luật hiếm có lift rất lớn lấn át; và log cơ số 10 của 1 cộng số đơn ủng hộ, để ưu tiên luật có nhiều bằng chứng. Hàm tổng có trọng số này được chọn trên tập kiểm định trong sáu hàm điểm của thí nghiệm E5. Cơ chế lai bảo đảm luôn trả đủ N gợi ý: lấy trước các sản phẩm điểm cao nhất từ luật, phần còn thiếu lấp bằng sản phẩm phổ biến nhất chưa có trong giỏ; nếu không có luật nào khớp thì toàn bộ danh sách là phổ biến.

### Slide 13. Chín thí nghiệm trả lời năm câu hỏi

*Phạm Tấn Cường, khoảng 20 giây.*

Chín thí nghiệm E1 đến E9 được thiết kế để trả lời năm câu hỏi nghiên cứu như bảng này. Toàn bộ tham số được chọn trên tập kiểm định; tập kiểm thử 18.270 truy vấn chỉ dùng đúng một lần. Sau đây em trình bày các kết quả chính.

## Kết quả thực nghiệm

### Slide 14. E1: FP-Growth nhanh nhất ở ngưỡng thấp

*Phạm Tấn Cường, khoảng 40 giây.*

Thí nghiệm E1 so sánh ba thuật toán trên 80.000 đơn. Ở ngưỡng thấp nhất 0,0005, với 11.188 tập mục phổ biến, FP-Growth chạy 3,32 giây, nhanh hơn Apriori 2,84 lần và dùng ít bộ nhớ hơn 6,07 lần. ECLAT ít bộ nhớ nhất nhưng chậm nhất vì phải giao tập mã giao dịch của rất nhiều ứng viên. Khi ngưỡng tăng lên 0,05, chỉ còn 6 tập mục và ECLAT lại nhanh nhất. Vậy ưu thế phụ thuộc ngưỡng; hệ thống gợi ý cần ngưỡng thấp nên nhóm chọn FP-Growth. Thí nghiệm E2 cho thấy thời gian cả ba tăng gần tuyến tính theo số giao dịch.

### Slide 15. E3: ngưỡng support quyết định số luật

*Phạm Tấn Cường, khoảng 35 giây.*

Thí nghiệm E3 quét lưới 35 cặp ngưỡng trên tập kiểm định. Bảng bên trái giữ min_confidence bằng 0,01 và thay đổi min_support. Lưới của bản báo cáo trước bắt đầu từ 0,01: chỉ có vài chục luật, dưới một nửa số truy vấn kích hoạt được luật, nên kết quả gần như trùng Top-Popular; từ 0,03 trở lên không còn luật nào. Hạ min_support xuống 0,0005 cho khoảng mười lăm nghìn luật và hơn 90% truy vấn kích hoạt luật. Mô hình cuối khai phá lại trên 80.000 đơn có 15.362 luật, kích hoạt luật cho 90,2% truy vấn kiểm thử. Ngưỡng confidence ảnh hưởng ít hơn nhiều, vì luật có confidence thấp chỉ nhận trọng số nhỏ trong hàm điểm.

### Slide 16. E4: Luật + lai vượt Top-Popular 36,7%

*Phạm Tấn Cường, khoảng 50 giây.*

Đây là kết quả chính. Trên 18.270 truy vấn kiểm thử, Luật + lai đạt NDCG@10 bằng 0,0810 và HitRate@10 bằng 0,1817, cao hơn Top-Popular 36,7% về NDCG@10 và 25,1% về HitRate@10. Bootstrap ghép cặp 10.000 lần cho khoảng tin cậy 95% của chênh lệch NDCG@10 là từ 0,0197 đến 0,0237, không chứa 0, nên khác biệt có ý nghĩa thống kê. Cơ chế lai cũng tốt hơn luật thuần. Tuy nhiên, Item-kNN đạt 0,0904, cao hơn Luật + lai 10,4%; nhóm sẽ phân tích nguyên nhân và đánh đổi ở các slide sau.

### Slide 17. Đọc đúng ý nghĩa các con số

*Phạm Tấn Cường, khoảng 45 giây.*

Các con số như Precision@10 bằng 0,0194 hay NDCG@10 bằng 0,0810 thoạt nhìn có vẻ thấp, nhưng cần đọc đúng giao thức. Mỗi truy vấn chỉ bị che 20% giỏ hàng, trung bình 1,62 sản phẩm, 65,1% truy vấn chỉ che một món. Khi chỉ có một món đúng, 10 gợi ý trúng tối đa một, nên trần lý thuyết của Precision@10 trên tập kiểm thử chỉ là 0,162; Luật + lai đạt khoảng 12% mức trần đó. Mỗi lần chọn, hệ thống phải chọn trong toàn bộ 5.000 sản phẩm, không lấy mẫu tập ứng viên nhỏ. HitRate@10 bằng 0,1817 nghĩa là cứ khoảng 5,5 giỏ thì có một giỏ được gợi ý đúng món khách thật sự mua. Vì vậy mức tăng 36,7% NDCG@10 trên 18.270 truy vấn là cải thiện đáng kể.

### Slide 18. E5–E7: hàm điểm và độ ổn định

*Phạm Tấn Cường, khoảng 30 giây.*

Thí nghiệm E5 so sánh sáu hàm điểm. Tổng có trọng số tốt nhất trên cả tập kiểm định và tập kiểm thử, đạt 0,0810; dùng riêng lift kém nhất, chỉ 0,0451, vì lift ưu tiên các luật hiếm. Thí nghiệm E7 lặp lại toàn bộ quy trình với năm seed lấy mẫu khác nhau: Luật + lai vượt Top-Popular có ý nghĩa ở cả 5 trên 5 seed, chênh lệch NDCG@10 là 0,0223 ± 0,0013. Thí nghiệm E6 cho thấy mở rộng tập hỗ trợ làm giảm tỷ lệ sản phẩm ngoài tập hỗ trợ, nhưng mục tiêu khó đoán hơn nên NDCG giảm.

### Slide 19. Hai tình huống minh họa cơ chế và giới hạn

*Phạm Tấn Cường, khoảng 40 giây.*

Hai ví dụ từ tập kiểm thử minh họa cơ chế và giới hạn của phương pháp. Bên trái, giỏ có chuối, xà lách, cà chua và kem sữa hữu cơ; chuỗi luật giữa các sản phẩm tươi đưa đúng mục tiêu Organic Raspberries vào vị trí thứ 5, cả năm gợi ý đều từ luật. Bên phải, giỏ gồm ba loại nước vitamin ít phổ biến và mục tiêu là Zero Vitamin Water, một sản phẩm đuôi dài. Không có luật nào vượt ngưỡng support chung, nên danh sách lấy hoàn toàn từ sản phẩm phổ biến và trượt; trong khi Item-kNN, vốn dùng cả các cặp đồng xuất hiện hiếm, xếp đúng mục tiêu ở vị trí thứ 4. Đây chính là giới hạn của ngưỡng support toàn cục.

### Slide 20. Gợi ý từ luật thiên về sản phẩm phổ biến

*Phạm Tấn Cường, khoảng 30 giây.*

Phân tích theo độ phổ biến cho thấy gợi ý từ luật tập trung vào nhóm sản phẩm bán chạy. Độ bao phủ danh mục của Luật + lai chỉ 4,4%, trong khi Item-kNN là 90,8%; hệ số Gini là 0,995 so với 0,880. Với 100 sản phẩm phổ biến nhất, luật trúng tốt nhất; nhưng với nhóm hạng 1.001 đến 5.000, luật gần như không trúng, còn Item-kNN vẫn trúng khoảng 5%. Nguyên nhân là một ngưỡng support chung cho mọi sản phẩm.

### Slide 21. Luật kết hợp và Item-kNN: một sự đánh đổi

*Phạm Tấn Cường, khoảng 40 giây.*

Tổng hợp lại, luật kết hợp và Item-kNN phù hợp với hai mục đích khác nhau. Item-kNN có chất lượng xếp hạng cao hơn và phủ rộng hơn vì dùng mọi cặp đồng xuất hiện, nhưng điểm cosine khó giải thích cho khách. Luật + lai thấp hơn 10,4% về NDCG@10, đổi lại mỗi gợi ý có lời giải thích tường minh "vì giỏ có X nên gợi ý Y" kèm support, confidence, lift; người quản lý cũng đọc được luật để thiết kế combo, khuyến mãi. Đây là một phát hiện của khóa luận và là cơ sở cho hướng kết hợp: Item-kNN xếp hạng, luật giải thích. Em xin chuyển lời cho bạn Công trình bày phần hệ thống.

## Hệ thống BasketRec

### Slide 22. Hệ thống BasketRec trong một container

*Đặng Nguyễn Thành Công, khoảng 35 giây.*

Em xin trình bày phần hệ thống. Toàn bộ BasketRec chạy trong một container Docker. Express 5 vừa phục vụ giao diện React đã build, vừa cung cấp các API gợi ý, tra cứu sản phẩm, luật và cấu hình, kèm trang tài liệu Swagger; mọi đầu vào được kiểm tra bằng Zod. Khi khởi động, dịch vụ đọc kho luật SQLite ở chế độ chỉ đọc và dựng chỉ mục ngược trong bộ nhớ. Docker kiểm tra sức khỏe dịch vụ mỗi 30 giây. Trên máy khác chỉ cần một lệnh docker run là chạy được.

### Slide 23. API gợi ý và đối chiếu với notebook

*Đặng Nguyễn Thành Công, khoảng 30 giây.*

Đây là một lời gọi API thật: gửi giỏ gồm Organic Raspberries và Organic Hass Avocado, dịch vụ trả Bag of Organic Bananas đứng đầu, nguồn là luật, kèm luật bằng chứng với support, confidence và lift. Để bảo đảm dịch vụ web cài đặt đúng thuật toán của notebook, nhóm đối chiếu trên 300 giỏ thật của tập kiểm thử: cùng tập sản phẩm, cùng nguồn và điểm sai khác dưới 10 mũ trừ 9. Các đầu vào sai được trả mã lỗi rõ ràng thay vì làm dịch vụ dừng.

### Slide 24. Cửa hàng mô phỏng và khung gợi ý

*Đặng Nguyễn Thành Công, khoảng 30 giây.*

Giao diện mô phỏng một trang mua sắm. Khi khách thêm sản phẩm vào giỏ, khung "Thường được mua cùng" bên phải cập nhật ngay. Mỗi gợi ý ghi rõ nguồn: "Theo luật" kèm lift, hoặc "Phổ biến" khi luật không đủ. Dòng "Vì giỏ có…" cho biết sản phẩm nào trong giỏ đã kích hoạt luật. Giao diện được kiểm thử ở ba độ rộng màn hình, kể cả điện thoại.

### Slide 25. Giải thích gợi ý và chuyển cấu hình luật

*Đặng Nguyễn Thành Công, khoảng 30 giây.*

Bấm vào một gợi ý sẽ mở hộp thoại giải thích: luật nào đã kích hoạt, bao nhiêu đơn mua cùng nhau, confidence và lift, viết bằng lời dễ hiểu. Bên phải là trang quản trị: kho luật có ba cấu hình, người quản trị có thể chuyển cấu hình đang phục vụ ngay lập tức mà không cần khởi động lại dịch vụ, ví dụ để so sánh với cấu hình của bản báo cáo trước.

### Slide 26. Kiểm thử tự động và kiểm thử giao diện

*Đặng Nguyễn Thành Công, khoảng 30 giây.*

Dịch vụ có 56 ca kiểm thử tự động viết bằng node:test và supertest. Hai mươi kịch bản chức năng chính, xây dựng theo khung kịch bản kiểm thử của giảng viên hướng dẫn, đều đạt, bao gồm giỏ trống, mã sản phẩm lạ, giỏ quá lớn, lấp đủ N gợi ý và chuyển cấu hình. Ca TC14 đối chiếu API với notebook trên 300 giỏ thật. Giao diện được kiểm thử theo luồng bằng Playwright ở ba độ rộng màn hình.

### Slide 27. E9: độ trễ thấp hơn mục tiêu khoảng 20 lần

*Đặng Nguyễn Thành Công, khoảng 35 giây.*

Thí nghiệm E9 đo độ trễ của dịch vụ trong container bằng Locust, mỗi mức tải chạy 2 phút. p95 độ trễ phía máy khách là 5,0 ms với 50 người dùng đồng thời và 5,3 ms với 100 người dùng, không có yêu cầu lỗi, thấp hơn khoảng 20 lần so với mục tiêu 100 ms. Thời gian xử lý phía máy chủ chỉ 0,55 ms. Một lưu ý về đo đạc: gọi qua tên localhost trên Docker Desktop bị cộng thêm khoảng 41 ms do đường IPv6, nên nhóm đo qua 127.0.0.1 và tách riêng thời gian phía máy chủ để phát hiện sai lệch này.

### Slide 28. Demo hệ thống

*Đặng Nguyễn Thành Công, khoảng 90 giây.*

Sau đây em demo nhanh hệ thống theo năm bước trên slide. Một, mở cửa hàng với giỏ trống: khung gợi ý hiện các sản phẩm phổ biến. Hai, thêm Organic Raspberries và Organic Hass Avocado: khung gợi ý chuyển sang 10 gợi ý theo luật. Ba, mở giải thích của Bag of Organic Bananas: 275 đơn mua cùng, confidence 41,1%, lift 3,52. Bốn, vào trang quản trị, chuyển sang cấu hình của bản báo cáo trước: cùng giỏ hàng chỉ còn 3 gợi ý theo luật, minh họa vai trò của ngưỡng support. Năm, gọi thử API trên trang tài liệu. Nếu máy trình chiếu không chạy được, nhóm phát video demo đã quay sẵn.

## Kết luận

### Slide 29. Kết luận

*Phạm Tấn Cường, khoảng 45 giây.*

Em xin tổng kết câu trả lời cho năm câu hỏi. RQ1: FP-Growth nhanh nhất ở ngưỡng thấp, nhưng ưu thế thay đổi theo ngưỡng. RQ2: hạ min_support xuống 0,0005 cho 15.362 luật và 90,2% truy vấn kích hoạt luật. RQ3: Luật + lai vượt Top-Popular 36,7% NDCG@10, ổn định qua năm seed; thấp hơn Item-kNN nhưng giải thích được. RQ4: p95 độ trễ khoảng 5 ms, thấp hơn nhiều so với mục tiêu. RQ5: hệ thống luôn trả đủ gợi ý; giới hạn lớn nhất là sản phẩm ngoài tập hỗ trợ và sản phẩm đuôi dài.

### Slide 30. Hạn chế và hướng phát triển

*Đặng Nguyễn Thành Công, khoảng 35 giây.*

Khóa luận còn một số hạn chế: ngưỡng support chung làm độ bao phủ thấp; mô hình chỉ dùng giỏ hiện tại, chưa dùng lịch sử mua lặp lại; đánh giá ngoại tuyến trên dữ liệu Mỹ năm 2017 và chưa thử A/B; hệ thống chạy trên một máy. Hướng phát triển tương ứng là support thích nghi theo từng sản phẩm hoặc luật đa cấp theo quầy, ngành hàng; kết hợp Item-kNN để xếp hạng và luật để giải thích; cá nhân hóa bằng tần suất mua lặp lại; triển khai trên đám mây và thử nghiệm với dữ liệu bán lẻ Việt Nam.

### Slide 31. Cảm ơn quý thầy cô đã lắng nghe

*Cả nhóm, khoảng 10 giây.*

Phần trình bày của nhóm em đến đây là kết thúc. Nhóm em xin cảm ơn quý thầy cô đã lắng nghe và rất mong nhận được câu hỏi, góp ý của Hội đồng.

## Dự phòng

### Slide 32. Vì sao dùng luật khi Item-kNN cao hơn?

*Slide dự phòng, dùng khi Hội đồng hỏi.*

Câu hỏi dự kiến: vì sao Luật + lai có NDCG@10 bằng 0,0810, thấp hơn Item-kNN 0,0904, mà nhóm vẫn dùng luật kết hợp? Trả lời theo ba ý. Một, Item-kNN dùng mọi cặp đồng xuất hiện, kể cả cặp hiếm không qua ngưỡng support, nên phủ rộng hơn: 90,8% so với 4,4%; nhưng điểm cosine khó giải thích trực quan cho khách hàng. Hai, Luật + lai vượt Top-Popular 36,7% NDCG@10, có ý nghĩa ở 5/5 seed, đồng thời mỗi gợi ý có lời giải thích tường minh "vì giỏ có X nên gợi ý Y" kèm support, confidence, lift, giúp khách tin tưởng và giúp nhà quản lý thiết kế combo, khuyến mãi. Ba, đây là cơ sở cho hướng phát triển kết hợp: Item-kNN xếp hạng để giữ chất lượng, luật giải thích những gợi ý có luật tương ứng.
