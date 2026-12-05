Table: Số đơn hàng và số dòng còn lại sau từng bước tiền xử lý {#tbl:preprocessing-steps widths=6.4,2.4,2.6,4.4 font=11}
| Bước | Số đơn hàng | Số dòng | Ghi chú |
|---|---|---|---|
| Đọc order_products__prior | 3.214.874 | 32.434.489 |  |
| Loại dòng thiếu order_id hoặc product_id | 3.214.874 | 32.434.489 | Loại 0 dòng |
| Loại dòng trùng (order_id, product_id) | 3.214.874 | 32.434.489 | Loại 0 dòng |
| Loại dòng có product_id không có trong products.csv | 3.214.874 | 32.434.489 | Loại 0 dòng |
| Lấy mẫu ngẫu nhiên (seed 42) | 100.000 | 1.009.208 | Theo order_id |
| Tập huấn luyện (train) | 70.000 | 708.601 | Chọn tham số |
| Tập kiểm định (validation) | 10.000 | 100.971 | Chọn tham số |
| Tập kiểm thử (test) | 20.000 | 199.636 | Đánh giá một lần |
| Dữ liệu khai phá sau khi lọc 5.000 sản phẩm | 80.000 | 662.891 | Giữ 1.344 giao dịch rỗng trong mẫu số |
| Tập kiểm thử sau khi lọc vocabulary | 20.000 | 162.244 | 18.270 đơn đủ điều kiện (≥ 2 sản phẩm) |
