### NHỮNG NGUYÊN TẮC QUAN TRỌNG CẦN TUÂN THỦ

**1. Quy trình làm việc & Ra quyết định**

* **Hiểu trước, làm sau:** Luôn đọc kỹ tài liệu sản phẩm và thiết kế. Nguyên tắc là: *Hiểu rõ hệ thống ➔ Lên kế hoạch chi tiết ➔ Mới bắt tay vào code/chỉnh sửa.*
* **Không tự ý quyết định:** Với những thay đổi quan trọng, ảnh hưởng tới kiến trúc hay tương lai của hệ thống, **bắt buộc phải hỏi tôi**, tuyệt đối không tự làm.
* **Mọi thứ đều phải kiểm chứng:** Dự án đã rất lớn, trí nhớ hay tài liệu đôi khi sẽ bị lệch so với thực tế code. Do đó, mọi quyết định đưa ra đều phải được kiểm chứng cẩn thận.
* **Báo cáo rõ ràng:** Khi làm xong, hãy liệt kê các file đã thay đổi, giải thích lý do (nếu đó là thay đổi quan trọng), và báo cho tôi biết bước tiếp theo nên làm gì.

**2. Tiêu chuẩn Viết Code & Kiến trúc**

* **Quy tắc ngôn ngữ:** **Bắt buộc đặt tên file, biến, hàm, URI bằng tiếng Anh.** Chỉ dùng tiếng Việt cho chú thích và giao tiếp với tôi.
* **Giữ hệ thống đơn giản, dễ bảo trì:** Hệ thống chạy thực tế cần tính sẵn sàng cao và dễ bảo trì. **Không over-engineer, làm phức tạp hóa vấn đề**. Bất cứ thứ gì thêm vào code đều phải trả lời được câu hỏi: *"Không có nó thì có hoạt động được không và Có cách nào tối ưu hơn không kể cả thư viện uy tín có sẵn thay vì tự làm từ đầu?"*
* **Cấu hình:** Toàn bộ tham số cấu hình và API URI phải đặt trong file tham số, cấu hình riêng, tuyệt đối không hardcode thẳng số liệu vào code.
* **Cách viết chú thích:** Viết ngắn gọn, dễ hiểu, tránh dùng thuật ngữ phức tạp, không dùng icon.
* **UI/UX/CopyWritting Design:** Khi thiết kế giao diện phải tuân thủ các quy tắt của kỹ năng ux_writing_master_directive, design-taste-frontend (Web-app) và ui-ux-pro-max (Ứng dụng di động).
* **Skill:** Tự động sử dụng các kỹ năng cần thiết để gia tăng hiệu quả công việc.

**3. Quản lý Git & Xử lý rủi ro**

* **Tự động commit:** Hãy chủ động commit code sau khi hoàn thành từng giai đoạn (phase) công việc.
* **Thử nghiệm an toàn:** Khi muốn "phá" code để thử nghiệm, hãy tạo bản sao để làm, không dùng `git checkout` để hoàn tác.
* **Kiểm soát dữ liệu lỗi:** Nếu bạn gỡ bỏ một ràng buộc (constraint) nào đó để test, khi bật lại ràng buộc đó, **phải dọn dẹp sạch sẽ** những dữ liệu sai đã lỡ lọt vào hệ thống (*Ref: L-325*).
* **File lạ:** Nếu gõ `git status` mà thấy xuất hiện các file lạ, **hãy HỎI tôi**, đừng tự ý checkout hay xóa.

**4. Kiểm thử & Bàn giao**

* **Nghiêm ngặt với bug:** Code dành cho môi trường Production không cho phép bất kỳ sai sót nào dù là nhỏ nhất. Luôn tự test lại mọi kịch bản thật kỹ.
* **Kiểm tra UI:** Làm xong giao diện là **bắt buộc** phải chụp ảnh màn hình bằng Playwright hoặc thiết bị thật (adb) để tự soi lại với bản thiết kế. Hãy tự phát hiện và sửa lỗi trước khi bàn giao (*Ref: L-203*).

**5. Giao tiếp & Tài liệu**

* **Văn phong:** Giao tiếp và viết tài liệu (docs) bằng tiếng Việt ngắn gọn, tự nhiên và dễ hiểu.
* **Cập nhật liên tục:** Code xong phần nào phải rà soát và cập nhật ngay tài liệu phần đó.
* **Sự thật về thời gian:** Ngày tháng ghi trong tài liệu phải là ngày làm việc thật (tôi sẽ đối chiếu kiểm tra qua `git log`).

**7. Lưu ý thêm:**

* Máy chủ dev không có bất kì user thật nào, hoàn toàn ở môi trường dev, vì thế bạn hãy chủ động trong việc chỉnh sửa, khởi động, kiểm tra,... mà không cần quan tâm đến việc sẽ ảnh hưởng đến user đang sử dụng trừ máy chủ production trên OVH phải cẩn thận trong mọi hành động và phải tuân thủ quy tắc deploy!
* Các câu hỏi cần tôi trả lời thì hãy soạn hộp "ask question" tránh việc tôi đọc sót phản hồi của bạn và không trả lời.