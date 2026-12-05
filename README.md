# BasketRec - gợi ý sản phẩm theo giỏ hàng bằng luật kết hợp

Mã nguồn của khóa luận tốt nghiệp *Xây dựng hệ thống khuyến nghị sản phẩm bằng luật kết hợp - Phân tích giỏ hàng*
(sinh viên Phạm Tấn Cường, Đặng Nguyễn Thành Công; giảng viên hướng dẫn TS. Lê Thị Vĩnh Thanh).

Hệ thống gồm hai phần dùng chung một kho luật SQLite:

- **Thực nghiệm** (`experiments/`): notebook tự cài đặt Apriori, FP-Growth, ECLAT, đối chiếu với mlxtend, chạy các thí
  nghiệm E1-E8 của Chương 4 trên bộ dữ liệu Instacart và xuất kho luật `web/data/basketrec.db`.
- **Ứng dụng web** (`web/`): API Express (Node.js) đọc kho luật và gợi ý theo Thuật toán 3.1; giao diện React gồm cửa
  hàng có giỏ hàng, gợi ý kèm giải thích luật và trang quản trị luật, cấu hình. Đóng gói trong một container Docker.

Đọc nhanh toàn bộ dự án và các luồng chạy: [docs/project-brief.md](docs/project-brief.md).

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `Data/` | Sáu tệp CSV của Instacart (lưu bằng Git LFS) |
| `experiments/` | `config.yaml` (mọi tham số), `src/*.py` (mã notebook dạng jupytext), `*.ipynb` (notebook đã chạy), `results/`, `figures/` |
| `web/backend/` | API Express 5, kiểm thử bằng `node:test` |
| `web/frontend/` | Giao diện React 19 + Vite |
| `web/data/` | `schema.sql`, kho luật `basketrec.db`, ảnh minh họa và `images/credits.json` |
| `web/tools/` | Công cụ lấy ảnh nguồn mở và sinh ca kiểm thử đối chiếu |
| `report/` | Nguồn báo cáo (Markdown mở rộng) và công cụ dựng tệp Word |
| `presentation/` | Script dựng bộ slide bảo vệ (`npm run build`) và quay video demo có phụ đề (`npm run demo`) |
| `docs/` | Hướng dẫn sử dụng, tóm tắt dự án, thiết kế, kế hoạch thực hiện; `docs/defense/` là tài liệu bảo vệ (kịch bản thuyết trình, kịch bản demo, câu hỏi phản biện, mẫu ghi nhận góp ý) |

## Chạy ứng dụng bằng Docker

Yêu cầu: Docker Desktop hoặc Docker Engine có Compose.

**Cách 1 - build từ mã nguồn** (cần mạng để tải thư viện khi build):

```bash
docker compose -f web/docker-compose.yml up -d --build
```

Mở `http://localhost:8080`. Tài liệu API ở `http://localhost:8080/api/docs/`. Đổi cổng bằng biến `APP_PORT`
(ví dụ `APP_PORT=9090 docker compose -f web/docker-compose.yml up -d`).

**Cách 2 - không cần mạng**, từ tệp ảnh đã đóng gói `basketrec-web.tar` (108 MB, SHA-256
`3d1e3029ab27e897a2104c1136f01b4467a0b09715072a58b95d56866c1d706e`):

```bash
docker load -i basketrec-web.tar
docker run -d --name basketrec -p 8080:8080 basketrec-web:1.0.0
```

Đổi cổng ngoài bằng `-p 9090:8080`. Tệp ảnh được tạo trên máy đã build bằng
`docker save -o release/basketrec-web.tar basketrec-web:1.0.0`; thư mục `release/` không đưa vào git.

Kiểm tra: `curl http://localhost:8080/api/v1/health` trả về `{"status":"ok", ...}`. Nếu thiếu kho luật, container dừng
ngay và báo đường dẫn tệp còn thiếu.

## Phát triển

```bash
# Backend: cài thư viện, chạy kiểm thử, khởi động ở cổng 8080
cd web/backend && npm install && npm test && npm start

# Frontend: máy chủ phát triển, chuyển /api và /images sang backend
cd web/frontend && npm install && npm run dev
```

Sau `npm run build` trong `web/frontend`, backend cũng phục vụ luôn giao diện ở cổng 8080 như bản Docker. Biến môi
trường của backend được mô tả trong `web/.env.example` (mặc định nằm trong `web/backend/src/config.js`). Backend đọc
danh sách ảnh khi khởi động, nên cần khởi động lại sau khi thay ảnh.

## Chạy lại thực nghiệm

Yêu cầu: Python 3.12, Git LFS (để tải `Data/*.csv`). Bản mã nguồn trong gói nộp không kèm dữ liệu: tải sáu tệp CSV
theo `Data/LinkData.txt` thay cho `git lfs pull`.

```bash
git lfs pull
python -m venv .venv && .venv/Scripts/python -m pip install -r experiments/requirements.txt
# Chạy nhanh để kiểm tra quy trình (vài phút)
powershell -File experiments/build_notebooks.ps1 -RunProfile quick
# Chạy đầy đủ như trong báo cáo (khoảng 30 phút), ghi kết quả vào experiments/results và web/data/basketrec.db
powershell -File experiments/build_notebooks.ps1 -RunProfile full
```

Sau khi xuất lại kho luật, sinh lại ca kiểm thử đối chiếu web - notebook:
`.venv/Scripts/python web/tools/make_parity_cases.py`.

Thí nghiệm E9 (độ trễ API, notebook `02_api_benchmark`) đo dịch vụ đang chạy trong container, theo mục
`api_benchmark` của `experiments/config.yaml`:

```bash
docker compose -f web/docker-compose.yml up -d --build
powershell -File experiments/build_notebooks.ps1 -Notebooks 02_api_benchmark
```

## Dựng lại báo cáo

Nội dung báo cáo nằm trong `report/src/` (Markdown mở rộng; số liệu lấy tự động từ `experiments/results/summary.json`,
bảng và hình nhúng từ `experiments/results/tables/` và `experiments/figures/`). Cần Microsoft Word trên Windows để
cập nhật mục lục và xuất PDF (chạy trong PowerShell).

```powershell
.venv/Scripts/python -m pip install -r requirements-report.txt
.venv/Scripts/python -m report.tools.build_report --out report/build/report.docx
powershell -File report/tools/word_finalize.ps1 -InputDocx report/build/report.docx `
  -OutputDocx 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.docx -OutputPdf 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.pdf
.venv/Scripts/python -m report.tools.check_report --docx 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.docx `
  --pdf 37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.pdf --manifest report/build/report.manifest.json --min-pages 80
```

`docs/feedback-checklist.md` đối chiếu từng góp ý của giảng viên hướng dẫn với vị trí xử lý trong bản mới.

## Dữ liệu và ảnh

Bộ dữ liệu *The Instacart Online Grocery Shopping Dataset 2017* thuộc Instacart và chỉ dùng cho mục đích học tập.
Ảnh minh họa sản phẩm và quầy hàng lấy từ Wikimedia Commons và Open Food Facts theo giấy phép CC0, CC BY,
CC BY-SA hoặc phạm vi công cộng; nguồn, tác giả và giấy phép của từng ảnh có trong `web/data/images/credits.json` và
trang "Nguồn ảnh" của ứng dụng. Mọi ảnh đã được soát bằng mắt; ảnh sai chủ đề nằm trong danh sách loại trừ của
`web/tools/images_config.yaml`. Kiểm tra ảnh và ghi nguồn: `.venv/Scripts/python web/tools/fetch_images.py --check`.
