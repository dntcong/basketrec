# Kịch bản demo BasketRec

Tài liệu gồm bốn phần: chuẩn bị máy trước buổi bảo vệ, demo trực tiếp 90 giây ở slide 28, xử lý sự cố khi demo, và phân cảnh của video demo `Demo.mp4` (4 phút 22 giây, phụ đề tiếng Việt, nhóm tự lồng tiếng), dùng cho gói nộp và làm phương án dự phòng khi demo.

## 1. Chuẩn bị trước buổi bảo vệ

Làm xong trước giờ bảo vệ ít nhất 30 phút, trên đúng máy sẽ cắm máy chiếu.

| # | Việc cần làm | Cách kiểm tra |
|---|---|---|
| 1 | Chạy ứng dụng: `docker compose -f web/docker-compose.yml up -d`. Nếu cổng 8080 bận, đặt `APP_PORT` (ví dụ PowerShell: `$env:APP_PORT=8095`) rồi chạy lại lệnh | Mở `http://127.0.0.1:8080/api/v1/health` (hoặc cổng đã đặt) thấy `"status":"ok"` và `"active_config":"fp_0.0005_0.01"` |
| 2 | Máy không có mạng: nạp ảnh đóng gói `docker load -i basketrec-web.tar` trước bước 1 | `docker images` có `basketrec-web:1.0.0` |
| 3 | Cấu hình đang dùng là mặc định | "Quản trị" > "Cấu hình luật": thẻ `fp_0.0005_0.01` có nhãn "Đang dùng" |
| 4 | Giỏ hàng trống | Trang "Giỏ hàng" > "Xóa hết" |
| 5 | Mở sẵn ba tab theo thứ tự: cửa hàng `/`, "Cấu hình luật" `/admin/configs`, "Tài liệu API" `/api/docs/` | Chuyển tab bằng Ctrl+Tab |
| 6 | Trình duyệt toàn màn hình (F11), thu phóng 110–125% để Hội đồng đọc được chữ | Nhìn từ cuối phòng thấy rõ tên sản phẩm |
| 7 | Tắt thông báo của hệ điều hành, ứng dụng chat, cập nhật tự động | Bật chế độ "Không làm phiền" |
| 8 | Mở sẵn `Demo.mp4` trong trình phát video, tạm dừng ở 1:09 (đầu phần ứng dụng web) | Phương án dự phòng, xem mục 3 |

Dùng `127.0.0.1` thay cho `localhost`: trên Docker Desktop, tên localhost có thể đi qua IPv6 và chậm thêm khoảng 40 ms mỗi lần gọi.

## 2. Demo trực tiếp ở slide 28 (khoảng 90 giây)

Công vừa nói vừa thao tác. Cường đứng cạnh máy, theo dõi màn hình và chuyển sang video ngay nếu có sự cố.

| Bước | Thao tác | Trên màn hình | Lời nói gợi ý | Giây |
|---|---|---|---|---|
| 1 | Tab cửa hàng, giỏ trống | Khung "Thường được mua cùng" ghi "Giỏ đang trống - đây là các sản phẩm được mua nhiều nhất", mọi gợi ý mang nhãn "Phổ biến" | "Khi giỏ trống, hệ thống chưa có luật nào để dùng nên gợi ý sản phẩm bán chạy." | 10 |
| 2 | Gõ `raspberries` vào ô tìm kiếm, Enter, bấm "Thêm vào giỏ" ở Organic Raspberries. Gõ `hass avocado`, Enter, thêm Organic Hass Avocado | Giỏ có hai món; khung gợi ý chuyển sang 10 gợi ý "Theo luật", Bag of Organic Bananas đứng đầu | "Thêm hai món, khung gợi ý cập nhật ngay: cả 10 gợi ý đều đến từ luật, mỗi gợi ý có lift." | 20 |
| 3 | Bấm dòng "Vì giỏ có …" dưới Bag of Organic Bananas | Hộp thoại "Vì sao gợi ý Bag of Organic Bananas?": 275 đơn, confidence 41,1%, lift 3,52 | "Đây là luật ở slide 3: 275 đơn mua cùng, 41,1% số giỏ có hai món này có thêm chuối, cao gấp 3,52 lần mức trung bình." | 20 |
| 4 | Đóng hộp thoại. Sang tab "Cấu hình luật", bấm "Dùng cấu hình này" ở `fp_0.01_0.1`. Bấm "Xem gợi ý trong cửa hàng" | Thông báo "Đã chuyển sang fp_0.01_0.1 … 25 luật"; về cửa hàng, cùng giỏ hàng chỉ còn 3 gợi ý "Theo luật", phần còn lại là "Phổ biến" | "Chuyển sang cấu hình của bản báo cáo trước, ngưỡng support 0,01, chỉ còn 25 luật: cùng giỏ hàng chỉ còn 3 gợi ý theo luật. Đây là lý do nhóm hạ ngưỡng." | 25 |
| 5 | Sang tab "Tài liệu API", mở POST `/recommend`, "Try it out", "Execute" với ví dụ có sẵn | Phản hồi JSON có `source: "rule"` và `evidence` với support, confidence, lift | "Mọi chức năng đều qua API có tài liệu; mỗi gợi ý trả về kèm luật bằng chứng." | 15 |

**Sau khi demo xong** (lúc Hội đồng đặt câu hỏi, Cường làm): chuyển lại cấu hình `fp_0.0005_0.01` và xóa giỏ hàng, để nếu Hội đồng muốn xem lại thì hệ thống ở trạng thái mặc định. Khởi động lại container cũng đưa cấu hình về mặc định.

**Nếu Hội đồng muốn tự thử:** mời thêm một món bất kỳ, ví dụ `yogurt` hoặc `banana`, rồi mở giải thích của gợi ý đầu tiên. Giỏ chỉ có sản phẩm hiếm có thể không khớp luật nào; khi đó khung gợi ý ghi "Giỏ này chưa khớp luật nào - đang gợi ý sản phẩm phổ biến", đúng như thiết kế của cơ chế lai.

## 3. Xử lý sự cố khi demo

| Sự cố | Cách xử lý |
|---|---|
| Trang không tải, khung gợi ý báo lỗi | Bấm "Thử lại" một lần. Nếu vẫn lỗi, nói "Nhóm xin phát video demo đã quay sẵn" và chuyển sang `Demo.mp4`, không sửa lỗi trước Hội đồng |
| Container không chạy được trên máy chiếu | Dùng video; sau buổi bảo vệ có thể mời Hội đồng xem trên laptop của nhóm |
| Máy chiếu cắt mất cột phải | Giảm thu phóng về 100% hoặc 90% |
| Quên chuyển cấu hình về mặc định | Không ảnh hưởng nội dung đã trình bày; chuyển lại hoặc khởi động lại container |

## 4. Video demo (`Demo.mp4`)

Video dài 4 phút 22 giây, 1920 × 1080, không có tiếng, phụ đề tiếng Việt in sẵn trên hình. Nội dung theo yêu cầu video demo của đề tài nghiên cứu: giới thiệu bài toán và dữ liệu (cảnh 2), chạy notebook tái lập (cảnh 3), bảng so sánh với baseline và kiểm định (cảnh 4), phân tích trường hợp sai (cảnh 5), rồi demo suy luận trên ứng dụng web (cảnh 6–17).

Video được quay tự động bằng Playwright: cảnh notebook dùng bản HTML của `experiments/03_colab_reproduce.ipynb` (giữ nguyên output đã chạy), các cảnh ứng dụng chạy trên container Docker. Số liệu trong phụ đề được đọc từ `experiments/results/` và từ chính dịch vụ lúc quay (số luật, luật bằng chứng, số gợi ý theo luật). Kèm theo là tệp `Demo.srt` cùng mốc thời gian, nhập được vào phần mềm dựng phim để canh lời bình.

**Quay lại khi giao diện hoặc kết quả thay đổi.** Chạy ứng dụng (mục 1), rồi trong thư mục `presentation/`: `npm install` (lần đầu), sau đó `npm run demo`. Nếu ứng dụng không chạy ở cổng 8080, đặt biến `BASKETREC_URL` (ví dụ PowerShell: `$env:BASKETREC_URL="http://127.0.0.1:8095"`). Script cần Microsoft Edge, ffmpeg và môi trường Python `.venv` của dự án (có `nbconvert` theo `experiments/requirements.txt`; đổi bằng biến `PYTHON` nếu dùng môi trường khác). Kết quả ghi vào `presentation/build/Demo.mp4` và `Demo.srt`. Mốc thời gian có thể lệch vài phần trăm giây giữa các lần quay.

| Cảnh | Thời điểm | Nội dung trên hình | Phụ đề | Lời bình gợi ý |
|---|---|---|---|---|
| 1 | 0:00–0:07 | Màn hình tiêu đề | BasketRec - Demo hệ thống gợi ý sản phẩm bằng luật kết hợp | "Sau đây nhóm em giới thiệu đề tài 37: hệ thống gợi ý sản phẩm bằng luật kết hợp BasketRec." |
| 2 | 0:07–0:23 | Thẻ bài toán và dữ liệu | Dữ liệu Instacart: 3.421.083 đơn hàng, 49.688 sản phẩm; kiểm thử trên 18.270 truy vấn | "Bài toán: từ giỏ hàng hiện tại, gợi ý mười sản phẩm nên mua thêm, mỗi gợi ý kèm luật giải thích. Dữ liệu Instacart có hơn 3,4 triệu đơn hàng; nhóm khai phá luật trên 80 nghìn đơn và kiểm thử trên 20 nghìn đơn, mỗi giỏ che 20% sản phẩm làm đáp án." |
| 3 | 0:23–0:38 | Notebook 03: ô tính lại Bảng 4.10 | Notebook tái lập Bảng 4.10: so sánh với Random, Top-Popular, Item-kNN | "Notebook tái lập chạy được trên Google Colab. Ô này tính lại Bảng 4.10 từ kết quả từng truy vấn, so sánh luật thuần và luật kết hợp phổ biến với ba baseline." |
| 4 | 0:38–0:53 | Notebook 03: Bảng 4.11 bootstrap, biểu đồ so sánh phương pháp | Luật + lai vượt Top-Popular 36,7% NDCG@10, khác biệt có ý nghĩa thống kê | "Bootstrap ghép cặp cho thấy phương pháp lai vượt Top-Popular 36,7% NDCG@10, khoảng tin cậy 95% không chứa 0. So với Item-kNN, phương pháp lai thấp hơn khoảng 10%, đổi lại mỗi gợi ý có luật giải thích rõ ràng." |
| 5 | 0:53–1:09 | Notebook 03: ví dụ "Mục tiêu toàn hàng đuôi dài" của Bảng 4.20 | Trường hợp sai: mục tiêu thuộc hàng đuôi dài, không có luật nào được kích hoạt (Bảng 4.20) | "Một trường hợp sai: giỏ toàn nước vitamin ít người mua, không luật nào được kích hoạt nên cả năm gợi ý đều lấy từ sản phẩm phổ biến và không trúng. Đây là giới hạn của luật kết hợp với sản phẩm hiếm." |
| 6 | 1:09–1:21 | Cửa hàng, giỏ trống | Giỏ trống: hệ thống gợi ý sản phẩm bán chạy nhất | "Tiếp theo là ứng dụng web chạy trong Docker. Khi giỏ còn trống, khung Thường được mua cùng hiển thị các sản phẩm phổ biến nhất." |
| 7 | 1:21–1:35 | Tìm và thêm Organic Raspberries | Thêm sản phẩm thứ nhất: Organic Raspberries | "Khách tìm và thêm Organic Raspberries. Gợi ý cập nhật ngay và chuyển sang gợi ý theo luật." |
| 8 | 1:35–1:51 | Tìm và thêm Organic Hass Avocado | Thêm Organic Hass Avocado: 10 gợi ý đến từ luật | "Thêm Organic Hass Avocado, cả mười gợi ý đều đến từ luật, mỗi gợi ý ghi lift và sản phẩm đã kích hoạt luật." |
| 9 | 1:51–2:09 | Hộp thoại giải thích Bag of Organic Bananas | Mỗi gợi ý kèm luật giải thích: 275 đơn, confidence 41,1%, lift 3,52 | "Bấm vào một gợi ý để xem lý do: 275 đơn mua cùng, 41,1% số giỏ có hai món này mua thêm chuối, cao gấp 3,52 lần mức trung bình." |
| 10 | 2:09–2:21 | Thêm Bag of Organic Bananas từ khung gợi ý | Thêm nhanh gợi ý vào giỏ, danh sách gợi ý tự cập nhật | "Khách có thể thêm gợi ý vào giỏ chỉ bằng một lần bấm; sản phẩm đã có trong giỏ không bao giờ được gợi ý lại." |
| 11 | 2:21–2:35 | Trang Giỏ hàng: tăng số lượng Organic Hass Avocado, xóa Bag of Organic Bananas | Trang giỏ hàng: đổi số lượng, xóa từng món | "Trang giỏ hàng cho phép đổi số lượng và xóa từng món. Gợi ý chỉ phụ thuộc tập sản phẩm nên đổi số lượng không gọi lại API." |
| 12 | 2:35–2:57 | Quản trị > Luật kết hợp: lọc "bananas", lift từ 2, sắp theo confidence, mạng luật | Tra cứu 15.362 luật theo tên sản phẩm, lift, confidence | "Người quản lý tra cứu kho luật theo tên sản phẩm, lift tối thiểu, sắp xếp theo lift, confidence hoặc số đơn, và xem mạng các luật mạnh nhất." |
| 13 | 2:57–3:11 | Quản trị > Cấu hình luật: chuyển sang `fp_0.01_0.1` | Chuyển cấu hình ngay, không cần khởi động lại | "Kho luật có ba cấu hình. Chuyển sang cấu hình của bản báo cáo trước, ngưỡng support 0,01, chỉ có 25 luật." |
| 14 | 3:11–3:25 | Về cửa hàng với giỏ Organic Raspberries, Organic Hass Avocado | Cấu hình cũ: cùng giỏ hàng chỉ còn 3 gợi ý theo luật | "Cùng giỏ hàng giờ chỉ còn ba gợi ý theo luật, còn lại phải lấy từ sản phẩm phổ biến. Đây là lý do nhóm hạ ngưỡng xuống 0,0005." |
| 15 | 3:25–3:34 | Chuyển lại cấu hình mặc định | Quay lại cấu hình mặc định 15.362 luật | "Nhóm chuyển lại cấu hình mặc định." |
| 16 | 3:34–3:58 | Trang Swagger, gọi POST `/recommend` với cùng giỏ hàng | API có tài liệu Swagger; mỗi gợi ý trả về kèm luật bằng chứng | "Mọi chức năng đều qua API REST có tài liệu Swagger. Phản hồi ghi rõ nguồn của từng gợi ý và luật bằng chứng." |
| 17 | 3:58–4:14 | Giao diện điện thoại (390 px) | Giao diện dùng được trên điện thoại | "Giao diện cũng dùng được trên điện thoại." |
| 18 | 4:14–4:22 | Màn hình kết thúc | Mã nguồn, notebook và hướng dẫn: github.com/BeatBlue/shopping_cart-analysis | "Mã nguồn, notebook tái lập và hướng dẫn sử dụng có trong kho mã của nhóm. Cảm ơn quý thầy cô đã theo dõi." |

**Lồng tiếng.** Có thể dùng Clipchamp (có sẵn trên Windows 11) hoặc CapCut: kéo `Demo.mp4` vào, ghi âm từng cảnh theo cột lời bình, xuất MP4 1080p. Giữ nguyên phụ đề trên hình để người xem không có loa vẫn theo dõi được. Bản đã lồng tiếng thay cho `Demo.mp4` trong gói nộp; nếu tệp quá lớn để gửi kèm, tải lên Google Drive và ghi đường dẫn vào `LinkDemo.txt`.
