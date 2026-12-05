# BasketRec – Kế hoạch triển khai

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Hoàn thiện khóa luận BasketRec gồm báo cáo .docx (≥ 80 trang, theo góp ý của cô), notebook thực nghiệm Chương 4 và web demo React + Node.js chạy bằng Docker, số liệu ba phần khớp nhau.

**Architecture:** Notebook (Python) là nguồn số liệu duy nhất: chạy E1–E8, ghi `experiments/results/` (CSV, JSON, bảng Markdown đã định dạng kiểu Việt Nam) và xuất kho luật `web/data/basketrec.db`. Web (Express + React, 1 container) chỉ đọc kho luật. Báo cáo dựng bằng script từ Markdown, nhúng thẳng bảng và số liệu từ `experiments/results/` nên không chép tay.

**Tech Stack:** Python 3.12.10 (.venv, uv), numpy, pandas, scipy, matplotlib, networkx, mlxtend 0.25.0, jupytext, nbconvert, locust; python-docx, lxml, latex2mathml, MML2OMML.XSL (Office), PlantUML MIT 1.2026.10 (Java 17); Node.js 24, Express 5, better-sqlite3, zod, swagger-ui-express, node:test, supertest; React 19 + Vite; Docker (node:24-bookworm-slim).

**Spec:** `docs/superpowers/specs/2026-11-11-basketrec-design.md`

## Global Constraints

- Báo cáo khổ A4, lề trái 3 cm, phải 2 cm, trên 2,5 cm, dưới 2,5 cm; Times New Roman 13; giãn dòng 1,5; tiêu đề "CHƯƠNG n.", "n.m.", "n.m.k."; header "Khóa luận tốt nghiệp".
- Công thức hiển thị là Equation Word, căn giữa, số "(c.n)" lề phải; 48 công thức của cô sao chép nguyên OMML.
- Tên file, biến, hàm, URI tiếng Anh; chú thích tiếng Việt ngắn, không icon.
- Tham số nằm trong `experiments/config.yaml` và biến môi trường của web (`web/.env.example`), không hardcode.
- Seed: 42 (lấy mẫu, chia tập), 43 (tách B/H), E7 dùng {42, 44, 45, 46, 47}.
- Lưới: min_support {0,0005; 0,001; 0,002; 0,005; 0,01; 0,03; 0,05}; min_confidence {0,01; 0,05; 0,1; 0,2; 0,3}; max_len 3 (E6: 2, 3); M = 5.000 (E6: 1.000; 2.000; 5.000; 10.000); K {5; 10; 20}; Item-kNN k {20; 50; 100}.
- Chia 100.000 đơn: 70.000 train / 10.000 validation / 20.000 test; chọn trên validation; mô hình cuối khai phá trên 80.000 đơn; test chạy một lần.
- Số trong báo cáo dùng dấu phẩy thập phân và dấu chấm phân nghìn (0,624; 18.281; 13,14%).
- Bìa: MSSV, Lớp là `[..]`; tháng nộp 12/2026. Lời cam đoan theo mẫu thường.
- Ngày tháng trong tài liệu là ngày làm việc thật; commit sau mỗi giai đoạn.

## Review Focus

1. **Rò rỉ dữ liệu khi chọn tham số:** Top-Popular, vocabulary và độ tương đồng Item-kNN dùng ở giai đoạn chọn phải tính từ 70.000 đơn train, không lẫn validation/test. Kiểm bằng ô `assert_no_leakage` ở Task B1/B5.
2. **Giỏ chỉ gồm sản phẩm ngoài vocabulary hoặc mã không tồn tại:** API phải trả 200, gợi ý từ danh sách phổ biến, báo các mã không biết trong `unknown_items`. Kiểm ở Task C2 (`TC04b`).
3. **Số thứ tự hình/bảng/công thức do Word tính lệch với số trình dựng dùng cho tham chiếu chéo:** đọc lại docx sau khi Word cập nhật để so. Kiểm ở Task A4 (`test_word_numbers_match_builder` trong `check_report.py`).
4. **Container chạy trên máy sạch:** clone mới, build, chạy được mà không cần notebook hay thư mục Data/. Thiếu tệp CSDL thì dừng ngay với thông báo rõ. Kiểm ở Task C7.
5. **Định dạng số:** bảng sinh từ notebook không được lẫn dấu chấm thập phân kiểu Anh. Kiểm ở Task B1 (`test_fmt_vi`) và `check_report.py`.

---

## Phần A – Trình dựng báo cáo và báo cáo bản 1 (bước 2 của yêu cầu)

### Task 1 (A1): Môi trường Python và bộ phân tích Markdown mở rộng

**Files:**
- Create: `requirements-report.txt` (python-docx, lxml, latex2mathml, pyyaml, pymupdf, pytest – ghim phiên bản sau khi cài)
- Create: `report/tools/mdparse.py`
- Test: `report/tools/tests/test_mdparse.py`

**Interfaces:**
- Produces: `parse_markdown(text: str, base_dir: Path, values: dict) -> list[Block]`. Các lớp dataclass `Heading(level, text, label, numbered)`, `Paragraph(inlines, style)`, `ListBlock(ordered, items)`, `Table(caption, label, header, rows, widths, font_size)`, `Figure(path, caption, label, width_cm)`, `Equation(latex, teacher_ref, label)`, `Algorithm(title, label, lines)`, `CodeBlock(lang, text, caption, label)`, `PageBreak()`. Inline gồm `Text`, `Bold`, `Italic`, `Code`, `Math(latex)`, `Cite(keys)`, `XRef(label)`.
- Cú pháp: `# Tiêu đề {#sec:x}` (đánh số), `#! TIÊU ĐỀ` (không đánh số), `Table: Tiêu đề {#tbl:x widths=2,8 font=11}` ngay trên bảng pipe, `![Tiêu đề](path){#fig:x width=15}`, `$$ latex $$ {#eq:x}`, `$$ teacher:2.5 $$ {#eq:x}`, `::: algorithm {#algo:x title="..."}` … `:::`, khối ```` ```lang ````, `[@a; @b]`, `@fig:x`, `{{include: path}}`, `{{val: a.b.c}}`, `\pagebreak`.

- [ ] **Step 1: Tạo .venv và cài gói báo cáo.** Run: `py -3.12 -m uv venv .venv` rồi `uv pip install --python .venv/Scripts/python.exe -r requirements-report.txt`. Expected: `.venv/Scripts/python.exe -c "import docx, lxml, latex2mathml, fitz"` không lỗi.
- [ ] **Step 2: Viết test thất bại** `test_heading_levels_and_labels`, `test_paragraph_inline_tokens` (chuỗi `Luật $X \to Y$ có **conf** cao [@agrawal1993] (xem @fig:lattice).` cho đúng 9 token theo thứ tự trên), `test_table_with_caption`, `test_figure`, `test_display_equation_latex_and_teacher`, `test_algorithm_block`, `test_code_block`, `test_lists`, `test_include_directive`, `test_value_placeholder_missing_key_raises` (KeyError có tên khóa).
- [ ] **Step 3: Chạy** `.venv/Scripts/python.exe -m pytest report/tools/tests/test_mdparse.py -q`. Expected: FAIL (module chưa có).
- [ ] **Step 4: Cài đặt `parse_markdown`** bằng duyệt từng dòng, nhận dạng khối trước rồi tách inline bằng regex; `{{include}}` đọc tệp tương đối so với gốc repo và phân tích đệ quy.
- [ ] **Step 5: Chạy lại test.** Expected: PASS.
- [ ] **Step 6: Commit** `feat(report): bo phan tich markdown mo rong`.

### Task 2 (A2): Đánh số, tham chiếu chéo, trích dẫn IEEE

**Files:**
- Create: `report/tools/numbering.py`, `report/tools/citations.py`
- Test: `report/tools/tests/test_numbering.py`, `report/tools/tests/test_citations.py`

**Interfaces:**
- Consumes: các Block của Task A1.
- Produces: `assign_numbers(chapters: list[list[Block]]) -> Registry` (`Registry.label_text(label) -> str`, `Registry.number(label) -> str`); `CitationRegistry(refs: dict)`, `.cite(keys) -> str`, `.ordered() -> list[dict]`, `.check_all_cited()`; `format_ieee(ref: dict, n: int) -> str`.

- [ ] **Step 1: Test thất bại.** `test_numbers_reset_per_chapter` (hình thứ 2 của Chương 2 là "2.2" dù Chương 1 có 3 hình); `test_xref_texts` (`@fig` → "Hình 2.3", `@tbl` → "Bảng 2.1", `@eq` → "(2.5)", `@sec` mức 2 → "mục 3.7", `@algo` → "Thuật toán 2.1"); `test_unknown_xref_raises`; `test_order_of_first_appearance` (trích b, a, b, c → b=1, a=2, c=3); `test_range_compression` ([1,2,3,5] → "[1]–[3], [5]"); `test_uncited_reference_raises`; `test_missing_reference_raises`; `test_ieee_format_examples` (một bài hội nghị, một bài tạp chí có DOI, một sách, một trang web có ngày truy cập, khớp chuỗi chính xác).
- [ ] **Step 2: Chạy, xác nhận FAIL.**
- [ ] **Step 3: Cài đặt.** Đánh số theo chương cho hình, bảng, công thức, thuật toán; phụ lục đánh "A.1", "B.1".
- [ ] **Step 4: Chạy, xác nhận PASS.**
- [ ] **Step 5: Commit** `feat(report): danh so, tham chieu cheo, trich dan IEEE`.

### Task 3 (A3): Công thức Word (OMML)

**Files:**
- Create: `report/tools/math_omml.py`
- Test: `report/tools/tests/test_math.py`

**Interfaces:**
- Produces: `latex_to_omml(latex: str) -> lxml.etree._Element` (gốc `m:oMath`); `load_teacher_equations(docx_path: Path) -> dict[str, _Element]` khóa "1.1" … "5.3".

- [ ] **Step 1: Test thất bại.** `test_latex_to_omml_returns_omath`; `test_teacher_equations_extracted` (đúng 48 khóa, có "1.1", "2.22", "3.15", "4.6", "5.3"); `test_teacher_equation_has_no_number_text` (OMML trả về không chứa chuỗi "(2.5)").
- [ ] **Step 2: Chạy, FAIL.**
- [ ] **Step 3: Cài đặt.** latex2mathml → XSLT `C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL` (đường dẫn đọc từ biến môi trường `MML2OMML_XSL`, có mặc định). Khóa công thức của cô lấy từ nhãn "(c.n)" trong cùng đoạn của file góp ý gốc.
- [ ] **Step 4: Chạy, PASS.**
- [ ] **Step 5: Commit** `feat(report): chuyen cong thuc sang OMML`.

### Task 4 (A4): Ghi DOCX, hoàn thiện bằng Word, kiểm tra tự động

**Files:**
- Create: `report/tools/docx_writer.py`, `report/tools/build_report.py`, `report/tools/word_finalize.ps1`, `report/tools/check_report.py`, `report/tools/render_pages.py`
- Create: `report/tools/tests/fixtures/mini/` (2 chương nhỏ, 1 hình, 1 bảng, 1 công thức, 2 trích dẫn, metadata.yaml, references.yaml)
- Test: `report/tools/tests/test_build_integration.py`

**Interfaces:**
- Consumes: A1–A3.
- Produces: CLI `python report/tools/build_report.py --src report/src --out report/build/report.docx`; `word_finalize.ps1 -InputDocx -OutputDocx -OutputPdf` in ra `PAGES=<n>`; `check_report.py --docx --pdf --src` trả mã 0 khi đạt; `render_pages.py --pdf --pages 1-12 --out dir`.
- Nội dung `report/src/`: `metadata.yaml`, `order.yaml` (thứ tự tệp), `00_front.md`, `ch1.md` … `ch6.md`, `progress.md`, `appendix.md`, `references.yaml`.

- [ ] **Step 1: Test thất bại** `test_build_mini_document`: dựng fixture rồi đọc bằng python-docx; khổ 21,0 × 29,7 cm; lề 3/2/2,5/2,5 cm; có đoạn kiểu "Caption Figure" và "Caption Table"; đoạn công thức chứa `m:oMath` và trường `SEQ Equation`; mục "TÀI LIỆU THAM KHẢO" liệt kê đúng 2 mục theo thứ tự trích; các section: bìa không số trang, phần đầu `lowerRoman`, nội dung `decimal` bắt đầu 1.
- [ ] **Step 2: Chạy, FAIL.**
- [ ] **Step 3: Cài đặt `docx_writer.py`.** Mở file góp ý gốc làm mẫu (giữ styles, numbering "CHƯƠNG %1.", header), xóa toàn bộ thân, đặt A4 và lề cho mọi section. Thêm kiểu: "Front Heading" (in hoa, giữa, đậm 14, mức đề cương 0, không đánh số), "Caption Figure", "Caption Table", "Equation" (tab giữa 4535 twip, tab phải 9071 twip), "Code Block" (Consolas 9,5), "Algorithm". Chú thích dạng `Hình {STYLEREF 1 \s}.{SEQ Hình \* ARABIC \s 1}. …` (đã kiểm: `STYLEREF 1 \s` trả về số chương). Công thức: tab, `m:oMath`, tab, `({STYLEREF 1 \s}.{SEQ Equation \* ARABIC \s 1})`. Trường ghi sẵn kết quả do trình dựng tính để file hiển thị đúng cả trước khi Word cập nhật. Mục lục `TOC \o "1-3" \h \z \u`; danh mục hình/bảng `TOC \h \z \t "Caption Figure,1"` / `"Caption Table,1"`. Danh sách dùng định nghĩa numbering riêng (gạch đầu dòng "–" và "1."). Bảng dùng "Table Grid", hàng tiêu đề đậm nền xám nhạt `ShadingType.CLEAR`, chữ 12, có thể tùy cỡ. Bìa chính (tiếng Việt) và bìa phụ (tiếng Anh) dựng từ `metadata.yaml`, logo lấy từ `word/media/image1.png` của file gốc.
- [ ] **Step 4: Cài đặt `word_finalize.ps1`** (cập nhật mọi trường, mục lục, danh mục; lưu; xuất PDF; in số trang; luôn `Quit` Word trong `finally`) và `check_report.py`: không còn "Cô góp ý"; `[..]` chỉ ở dòng MSSV/Lớp; mọi hình và bảng có ít nhất một tham chiếu trong văn bản; mọi tài liệu được trích; số trang PDF ≥ 80 (tham số `--min-pages`); `test_word_numbers_match_builder`: số hình, bảng, công thức đọc từ kết quả trường sau khi Word cập nhật trùng với số trình dựng đã dùng.
- [ ] **Step 5: Chạy test, PASS;** chạy finalize và check trên fixture (bỏ ngưỡng trang), mở 2 trang PNG để soát bằng mắt.
- [ ] **Step 6: Commit** `feat(report): ghi docx, cap nhat bang Word, kiem tra tu dong`.

### Task 5 (A5): Hình sơ đồ và hình minh họa thuật toán

**Files:**
- Create: `report/tools/fetch_plantuml.py` (tải `plantuml-mit-1.2026.10.jar` từ Maven Central vào `report/tools/bin/`, đã gitignore), `report/tools/render_diagrams.py`
- Create: `report/diagrams/*.puml`: `research_process` (1.3), `problem_io` (1.2), `kdd_process` (2.1), `recsys_taxonomy` (2.2), `apriori_flow` (2.4), `client_server` (2.10), `use_case` (3.1), `two_stage_architecture` (3.2), `preprocessing_flow` (3.3), `data_split` (3.4), `inverted_index` (3.5), `recommend_flow` (3.6), `recommend_sequence` (3.7), `hybrid_fill` (3.8), `deployment` (5.1), `database_schema` (5.2)
- Create: `report/tools/concept_figures.py` → `report/assets/concepts/`: `basket_example` (1.1), `itemset_lattice` (2.3), `apriori_steps` (2.5), `fp_tree` (2.6), `conditional_tree` (2.7), `eclat_tidsets` (2.8), `ranking_metrics_example` (2.9)
- Test: `report/tools/tests/test_concepts.py`

**Interfaces:**
- Produces: PNG 200 dpi trong `report/assets/diagrams/` và `report/assets/concepts/`, tên trùng tên nguồn.

- [ ] **Step 1: Test thất bại** cho phần tính toán của hình minh họa (dữ liệu Bảng 2.2: Sữa, Bánh mì, Trứng, Bơ; σ_min = 2): `test_toy_apriori_levels` (L1 có 4 mục; L2 = {BM,S}:3, {BM,T}:2, {BM,Bơ}:2, {S,T}:2; C3 sau cắt tỉa chỉ còn {BM,S,T} với σ = 1 nên L3 rỗng); `test_toy_fp_tree` (thứ tự BM:5, S:4, T:3, Bơ:2; nhánh gốc BM:5 → S:3 → Bơ:1; cơ sở mẫu điều kiện của Bơ = {BM,S}:1, {BM}:1); `test_toy_ndcg` (H = {a, b}, Rec5 = [c, a, d, e, b] → NDCG@5 = 0,6241 ± 1e-4).
- [ ] **Step 2: Chạy, FAIL. Step 3: Cài đặt; Step 4: PASS.**
- [ ] **Step 5: Viết 16 tệp .puml** (dùng `!pragma layout smetana`, phông Times New Roman, nhãn tiếng Việt) và dựng toàn bộ. Expected: 16 PNG + 7 PNG, mở từng ảnh soát chữ không tràn, không lỗi font tiếng Việt.
- [ ] **Step 6: Commit** `feat(report): so do PlantUML va hinh minh hoa thuat toan`.

### Task 6 (A6): Phần đầu và Chương 1

**Files:** Create `report/src/metadata.yaml`, `report/src/order.yaml`, `report/src/00_front.md`, `report/src/ch1.md`, `report/src/references.yaml` (từ `references_verified.json` của agent tra cứu, chỉ giữ mục đã kiểm chứng).

- [ ] **Step 1: metadata.yaml:** tên đề tài tiếng Việt; tiếng Anh "BUILDING A PRODUCT RECOMMENDATION SYSTEM USING ASSOCIATION RULES FOR MARKET BASKET ANALYSIS"; "Major: Computer Science"; sinh viên Phạm Tấn Cường, Đặng Nguyễn Thành Công, MSSV `[..]`; Lớp `[..]`; GVHD TS. Lê Thị Vĩnh Thanh; "THÀNH PHỐ HỒ CHÍ MINH, THÁNG 12 NĂM 2026" / "HO CHI MINH CITY, DECEMBER 2026".
- [ ] **Step 2: 00_front.md:** lời cam đoan (mẫu thường), lời cảm ơn, mẫu nhận xét GVHD và GVPB (dòng kẻ), tóm tắt và abstract (số liệu dùng `{{val:…}}`, tạm có giá trị chờ ở bản 1), danh mục từ viết tắt (bảng cô gợi ý + Express, SQLite, REST, OOV…), danh mục ký hiệu.
- [ ] **Step 3: ch1.md** đủ 12 mục: 1.1 Bối cảnh và lý do (số liệu TMĐT có nguồn, ba lý do, Hình 1.1); 1.2 Vấn đề và phát biểu hình thức (1.1), (1.2), Hình 1.2; 1.3 Mục tiêu (mục tiêu 3 và 4 viết lại theo góp ý) + Bảng 1.1 (cột "Trình bày tại" dùng `@sec:` nên tự khớp số mục); 1.4 RQ1–RQ5 (RQ3 viết lại); 1.5; 1.6 (phạm vi thời gian 15/08/2026 – 12/2026); 1.7 Phương pháp (3 ý, Hình 1.3, đoạn về validation và bootstrap); 1.8 Sản phẩm; 1.9 Đóng góp; 1.10 Ý nghĩa; 1.11 Cấu trúc 6 chương; 1.12 Tiểu kết. "BasketRec" chỉ định nghĩa một lần.
- [ ] **Step 4: Dựng thử, chạy check (bỏ ngưỡng trang), soát PNG các trang Chương 1. Commit** `docs(report): phan dau va chuong 1`.

### Task 7 (A7): Chương 2

**Files:** Create `report/src/ch2.md`.

- [ ] **Step 1:** Viết 13 mục theo bố cục cô đề xuất: 2.1 KDD (Hình 2.1); 2.2 Hệ khuyến nghị ((2.1), FPMC, DREAM, GRU4Rec, TIFU-KNN, NBR reality check, Bảng 2.1, Hình 2.2); 2.3 Phân tích giỏ hàng ((2.2)); 2.4 Luật và độ đo ((2.3)–(2.11), Bảng 2.2, 2.3, 2.4); 2.5 Bài toán tập phổ biến ((2.12), (2.13), C(5000,3) ≈ 2,08 × 10¹⁰); 2.6 Apriori ((2.14), (2.15), Thuật toán 2.1, Hình 2.3–2.5, chạy tay σ_min = 2, độ phức tạp, sinh luật 2^|Z| − 2); 2.7 FP-Growth (Hình 2.6, 2.7, Thuật toán 2.2, chạy tay); 2.8 ECLAT ((2.16), Hình 2.8, Bảng 2.5); 2.9 Dùng luật cho khuyến nghị (luật confidence lớn nhất, tổng hợp có trọng số, support thích nghi của Lin và cộng sự, Mobasher và cộng sự; không lặp hàm điểm của Chương 3); 2.10 Độ đo Top-N ((2.17)–(2.22), Hình 2.9, ví dụ tính tay); 2.11 Nghiên cứu liên quan (3 nhánh + khoảng trống; Bảng 2.6 thêm cột "Dữ liệu" và "Kết quả chính"); 2.12 Công nghệ (Python, pandas, NumPy, mlxtend dùng để đối chiếu, Node.js, Express so với Fastify/NestJS, SQLite so với PostgreSQL/Redis, React, Docker; Bảng 2.7 phiên bản thật; Hình 2.10); 2.13 Tiểu kết.
- [ ] **Step 2: Dựng, check, soát PNG. Commit** `docs(report): chuong 2`.

### Task 8 (A8): Chương 3

**Files:** Create `report/src/ch3.md`.

- [ ] **Step 1:** Câu mở đầu có chủ ngữ; 3.1 yêu cầu (Bảng FR01–FR09, Hình 3.1, Bảng NFR01–NFR05 có tiêu chí đo được, ví dụ NFR03: p95 < 100 ms với 50 người dùng đồng thời trên máy thực nghiệm); 3.2 đầu vào/đầu ra (JSON mẫu, Bảng request, Bảng response có `source`, `score`, `config_id`, `fallback_used`, `latency_ms`, `unknown_items`); 3.3 kiến trúc (Hình 3.2, (3.1), (3.2), Hình 3.5, Hình 3.7 React → Express → RuleIndex → Ranker → Fallback → JSON); 3.4 thiết kế dữ liệu (70/10/20, khai phá lại trên 80.000 đơn, (3.3)–(3.5) với |H| = max(1, ⌊0,2·|T′|⌋) đúng như code, Hình 3.4); 3.5 tiền xử lý (Hình 3.3, bảng số dòng sau từng bước bằng `{{include}}`, (3.6)); 3.6 mô hình khai phá (lưới mới, cài đặt tự viết, đối chiếu mlxtend, |Y| = 1, 1 + 5 lượt, tracemalloc); 3.7 sinh và xếp hạng ((3.7)–(3.10), lý do chọn log₂/log₁₀, Thuật toán 3.1, Hình 3.6, 3.8); 3.8 baseline (Random, Top-Popular (3.11), Item-kNN (3.12)); 3.9 tiêu chí đánh giá (Bảng chỉ số tham chiếu (2.17)–(2.22), (3.13)–(3.15)); 3.10 tiểu kết.
- [ ] **Step 2: Dựng, check, soát PNG. Commit** `docs(report): chuong 3`.

### Task 9 (A9): Khung Chương 4–6, tiến độ, phụ lục; dựng bản 1

**Files:** Create `report/src/ch4.md` (4.1, 4.3 giao thức và mục "Lưu trữ và tái lập kết quả" đã viết đầy đủ; các mục kết quả để khung với `{{include}}` trỏ tới tệp kết quả sẽ có), `ch5.md`, `ch6.md` (khung đề mục), `progress.md` (bảng tiến độ: các dòng trước 11/11 theo lịch cô gợi ý, cột người thực hiện theo phân công), `appendix.md` (khung A–E).

- [ ] **Step 1:** Trình dựng có cờ `--allow-missing-includes` để bản 1 chèn dòng "[Chờ kết quả thực nghiệm]" thay vì báo lỗi; bản cuối không dùng cờ này.
- [ ] **Step 2:** Dựng → finalize → check → soát PNG toàn bộ Chương 1–3. Expected: không lỗi tham chiếu; mục lục và danh mục có số trang.
- [ ] **Step 3: Commit** `docs(report): bao cao ban 1 (chuong 1-3, khung chuong 4-6)`.

## Phần B – Notebook thực nghiệm (bước 3)

Notebook viết dưới dạng script jupytext `experiments/src/01_basketrec_experiments.py` (định dạng percent), chuyển sang `.ipynb` rồi chạy bằng `jupyter nbconvert --execute`. Mọi hàm nằm trong cell. Kiểm thử là các cell `assert`: notebook dừng ngay khi một kiểm tra sai.

### Task 10 (B1): Cấu hình, nạp dữ liệu, EDA, chia tập

**Files:** Create `experiments/requirements.txt`, `experiments/config.yaml`, `experiments/src/01_basketrec_experiments.py` (phần 0–2), `experiments/build_notebooks.ps1` (jupytext + nbconvert).

**Interfaces:**
- Produces (cell): `load_config(path) -> dict` (profile `full`/`quick`, quick dùng 20.000 đơn và lưới rút gọn); `load_instacart(data_dir) -> dict[str, DataFrame]`; `sample_and_split(prior, n_orders, ratios, seed) -> dict[str, np.ndarray]` (khóa train, valid, test là mảng order_id); `build_transactions(prior, order_ids) -> dict[int, tuple[int,...]]`; `build_vocab(transactions, size) -> list[int]` (chỉ nhận giao dịch train); `encode(transactions, vocab) -> tuple[list[tuple[int,...]], int]` (danh sách giao dịch theo chỉ số và N tính cả giao dịch rỗng); `fmt_vi(x, decimals, percent=False) -> str`; `write_md_table(df, path)`.
- Ghi: `results/environment.json` (CPU, số nhân, RAM, Windows build, phiên bản thư viện), `results/eda_full.json`, `results/tables/preprocessing_steps.md`, `results/tables/eda_sample.md`, `figures/fig4_1_basket_size.png` … `fig4_4_departments.png`.

- [ ] **Step 1: Cell kiểm tra viết trước:** `test_fmt_vi` (`fmt_vi(0.6241, 3) == "0,624"`; `fmt_vi(18281, 0) == "18.281"`; `fmt_vi(0.1314, 2, percent=True) == "13,14%"`; `fmt_vi(2.08e10, 2)` dùng dấu chấm phân nghìn); `assert_no_leakage(splits)` (ba tập order_id rời nhau, tổng 100.000, đúng 70.000/10.000/20.000); số liệu bộ gốc khớp đếm DuckDB đã thấy (32.434.489 dòng prior; 3.214.874 đơn prior; 3.421.083 đơn trong orders.csv; 49.688 sản phẩm).
- [ ] **Step 2: Cài đặt các hàm, chạy profile quick bằng `python experiments/src/01_basketrec_experiments.py --profile quick`**, xác nhận các assert đạt; chạy full phần 0–2 và mở 4 hình.
- [ ] **Step 3: Commit** `feat(experiments): cau hinh, EDA, chia tap`.

### Task 11 (B2): Ba thuật toán khai phá và sinh luật

**Interfaces:**
- Produces: `apriori(transactions, n_items, min_count, max_len, deadline=None) -> dict[tuple[int,...], int]`; `fpgrowth(...)`, `eclat(...)` cùng chữ ký; `generate_rules(itemsets, n_transactions, min_confidence) -> DataFrame` (cột antecedent, consequent, support_count, support, confidence, lift; |Y| = 1; chỉ giữ lift > 1); `measure_run(fn, kwargs, warmup, runs) -> dict` (trung vị, Q1, Q3 thời gian; lượt riêng `tracemalloc` cho đỉnh bộ nhớ; ghi `timeout` khi quá hạn chót); `MiningTimeout(Exception)`.

- [ ] **Step 1: Cell kiểm tra viết trước** trên Bảng 2.2: cả ba thuật toán trả đúng 8 itemset {BM:5, S:4, T:3, Bơ:2, BM+S:3, BM+T:2, BM+Bơ:2, S+T:2}; luật Sữa→Bánh mì conf 0,75 lift 0,90 bị loại vì lift ≤ 1; Bơ→Bánh mì conf 1,00 lift 1,20; Bánh mì→Bơ conf 0,40 lift 1,20; `deadline` đã qua thì ném `MiningTimeout`.
- [ ] **Step 2: Cài đặt.** Apriori: sinh ứng viên theo (2.14) (nối tiền tố + cắt tỉa), đếm bằng liệt kê tập con k phần tử của từng giao dịch đã lọc theo L1. FP-Growth: FP-tree + header, đệ quy trên cơ sở mẫu điều kiện, dừng ở độ dài max_len. ECLAT: tidset là số nguyên Python dạng bitset, `int.bit_count()`, duyệt theo chiều sâu.
- [ ] **Step 3: Cell đối chiếu mlxtend** trên dữ liệu thật (profile quick, support 0,005 và 0,01): tập itemset và số đếm của ba thuật toán trùng `mlxtend.fpgrowth`. Expected: assert đạt.
- [ ] **Step 4: Commit** `feat(experiments): Apriori, FP-Growth, ECLAT va sinh luat`.

### Task 12 (B3): E1 và E2

- [ ] **Step 1:** E1 trên 80.000 đơn (train + validation, vocabulary 5.000 từ chính tập này) với 7 mức support; ghi `results/e1_mining.csv` (thuật toán, support, σ_min, số itemset theo độ dài 1/2/3, thời gian mã hóa, trung vị, Q1, Q3, đỉnh bộ nhớ MB, trạng thái); `results/tables/e1_itemset_check.md` (ba thuật toán + mlxtend, cột "Khớp"); `results/tables/e1_mining.md` có Speedup và MemRatio (4.1); `figures/fig4_5_time.png`, `fig4_6_memory.png` (trục y log).
- [ ] **Step 2:** E2 với N ∈ {10.000; 50.000; 100.000; 200.000; 500.000}, support 0,002 → `results/e2_scalability.csv`, `figures/fig4_7_scalability.png`.
- [ ] **Step 3:** Chạy full riêng hai phần này (có thể chạy nền), xem hình. **Commit** `feat(experiments): E1, E2`.

### Task 13 (B4): Bộ gợi ý, độ đo, truy vấn đánh giá

**Interfaces:**
- Produces: `make_queries(transactions, vocab, target_ratio, min_basket, seed) -> list[Query]` (Query có order_id, basket, targets; |H| = max(1, ⌊0,2·|T′|⌋)); `oov_rate(test_transactions, vocab) -> float` (3.5); lớp `RuleRecommender(rules_df, popular, scoring, fill)` với `.recommend(basket, n) -> list[tuple[int, float, str]]` (str là "rule"/"popular") và `.rule_hit(basket) -> bool`; `TopPopular(popular)`, `RandomRecommender(vocab, seed)`, `ItemKNN(transactions, vocab, k, popular, fill=True)`; điểm `conf`, `lift`, `conf_lift`, `weighted_max` (3.7), `weighted_sum` (3.8), `noisy_or` (3.9); phân xử hòa: confidence giảm, support_count giảm, product_id tăng; `evaluate(recommender, queries, ks) -> DataFrame` (một dòng mỗi truy vấn: P, R, HR, NDCG mỗi K, rule_hit); `summarize(per_query) -> dict`; `catalog_coverage`, `arp` (4.5), `gini` (4.6); `paired_bootstrap(a, b, n_resamples, ci, seed) -> dict` (mean_diff, low, high).

- [ ] **Step 1: Cell kiểm tra viết trước:** ví dụ Hình 2.9 (P@5 = 0,4; R@5 = 1; HR@5 = 1; NDCG@5 = 0,6241); `RuleRecommender` với luật chỉ cho 1 ứng viên và `fill=True` trả đủ N, phần tử đầu `source == "rule"`, còn lại "popular", không trùng giỏ; với `fill=False` trả 1 phần tử; không bao giờ gợi ý sản phẩm đã có trong giỏ; `noisy_or` của hai luật conf 0,5 và 0,4 bằng 0,7; bootstrap của hai mảng giống nhau cho khoảng [0, 0].
- [ ] **Step 2: Cài đặt; chạy profile quick đến hết phần này. Commit** `feat(experiments): bo goi y, do do, bootstrap`.

### Task 14 (B5): E3, chọn tham số, E4, E5

- [ ] **Step 1:** Giai đoạn chọn: khai phá FP-Growth trên 70.000 đơn train (vocabulary và Top-Popular cũng từ train); `assert_no_leakage` kiểm vocabulary/Top-Popular không dùng order_id của validation/test. E3 lưới support × confidence trên validation → `results/e3_grid.csv`, `figures/fig4_8_heatmaps.png` (số luật, RuleHitRate, coverage, NDCG@10 của Luật + lai).
- [ ] **Step 2:** Chọn theo NDCG@10 trên validation: (a) ngưỡng cho Luật + lai với `weighted_max`; (b) hàm điểm tốt nhất trong 6 biến thể; (c) k của Item-kNN. Ghi `results/selection.json`.
- [ ] **Step 3:** Mô hình cuối: khai phá lại trên 80.000 đơn; E4 trên test cho Random, Top-Popular, Item-kNN, Luật thuần, Luật + lai; K = 5, 10, 20; thêm bảng trên tập con truy vấn có luật kích hoạt; bootstrap các cặp (Luật + lai so với Top-Popular, so với Item-kNN; Luật thuần so với Top-Popular) → `results/e4_methods.csv`, `results/tables/e4_methods.md`, `results/tables/e4_rule_subset.md`, `results/tables/e4_bootstrap.md`, `figures/fig4_11_methods.png`. Lưu điểm từng truy vấn `results/per_query_test.parquet`.
- [ ] **Step 4:** E5 sáu hàm điểm trên validation và test → `results/tables/e5_scoring.md`, `figures/fig4_13_ablation.png`.
- [ ] **Step 5: Commit** `feat(experiments): E3, chon tham so, E4, E5`.

### Task 15 (B6): E6, E7, E8, trực quan luật

- [ ] **Step 1:** E6 (validation): M × max_len → `results/tables/e6_sensitivity.md`, `figures/fig4_14_sensitivity.png`.
- [ ] **Step 2:** E7: 5 seed chia tập, mỗi seed chạy lại quy trình cuối với tham số đã chọn → `results/tables/e7_stability.md` (trung bình ± độ lệch chuẩn).
- [ ] **Step 3:** E8 trên test: theo |B| (1; 2–3; 4–7; ≥ 8), theo ngành hàng, theo nhóm phổ biến (đầu/giữa/đuôi theo tần suất train); ARP, Gini, coverage từng phương pháp → `results/tables/e8_*.md`, `figures/fig4_12_by_basket_size.png`; 5 truy vấn ví dụ (trúng, trượt, giỏ 1 sản phẩm, toàn sản phẩm đuôi dài, có OOV) → `results/tables/e8_examples.md`.
- [ ] **Step 4:** Trực quan: `figures/fig4_9_scatter.png`, `figures/fig4_10_network.png` (networkx, top luật theo lift, độ dày cạnh theo lift), `results/tables/top10_lift.md`, `results/tables/top50_rules.md` (Phụ lục E).
- [ ] **Step 5: Commit** `feat(experiments): E6, E7, E8, truc quan luat`.

### Task 16 (B7): Xuất cho web, tổng hợp, chạy trọn notebook

**Interfaces:**
- Produces: `web/data/basketrec.db` với lược đồ:
  - `departments(department_id INTEGER PRIMARY KEY, department TEXT NOT NULL)`
  - `aisles(aisle_id INTEGER PRIMARY KEY, aisle TEXT NOT NULL)`
  - `products(product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL, aisle_id INTEGER NOT NULL, department_id INTEGER NOT NULL, train_count INTEGER NOT NULL, in_vocab INTEGER NOT NULL)`
  - `mining_configs(config_id TEXT PRIMARY KEY, algorithm TEXT, min_support REAL, min_confidence REAL, max_len INTEGER, vocab_size INTEGER, n_transactions INTEGER, scoring TEXT, n_rules INTEGER, is_default INTEGER, description TEXT, created_at TEXT)`
  - `rules(rule_id INTEGER PRIMARY KEY, config_id TEXT, antecedent_key TEXT, consequent_key TEXT, antecedent_len INTEGER, support_count INTEGER, support REAL, confidence REAL, lift REAL)` + chỉ mục `(config_id, antecedent_key)`; `antecedent_key` là các product_id tăng dần nối bằng dấu phẩy
  - `popular_items(config_id TEXT, rank INTEGER, product_id INTEGER, count INTEGER, PRIMARY KEY(config_id, rank))`
  - `config_id` dạng `fp_<support>_<confidence>` (ví dụ `fp_0.001_0.05`). Một cấu hình `is_default = 1` (đã chọn); thêm 3 cấu hình đối chứng: `fp_0.01_0.1` (cấu hình của bản cũ), một cấu hình support thấp hơn và một cấu hình support cao hơn cấu hình chọn.
- `results/summary.json` (mọi số dùng trong tóm tắt, Chương 4, 6; đã định dạng kiểu Việt Nam), `results/api_benchmark_carts.json` (2.000 giỏ test, seed cố định, cho E9).

- [ ] **Step 1: Cell kiểm tra viết trước:** đọc lại DB: số luật mỗi cấu hình khớp DataFrame; mọi `antecedent_key` đã sắp tăng; với một luật bất kỳ, gọi `RuleRecommender` trên giỏ = tiền đề thì hệ quả nằm trong danh sách.
- [ ] **Step 2:** Chạy `experiments/build_notebooks.ps1` (jupytext → .ipynb → nbconvert execute, không giới hạn thời gian). Expected: `experiments/01_basketrec_experiments.ipynb` có đủ output, không ô lỗi; mọi tệp kết quả có mặt.
- [ ] **Step 3: Commit** `feat(experiments): notebook chuong 4 hoan chinh va kho luat cho web` (kèm .ipynb, results, figures, basketrec.db).

## Phần C – Web demo và Docker (bước 3)

### Task 17 (C1): Backend – cấu hình, CSDL, danh mục sản phẩm

**Files:** Create `web/backend/package.json` (type module; scripts `start`, `test`), `web/backend/src/config.js`, `src/db.js`, `src/catalog.js`, `src/app.js`, `src/server.js`, `src/routes/products.js`, `test/fixtures/buildFixtureDb.js`, `test/products.test.js`, `web/.env.example`.

**Interfaces:**
- Produces: `loadConfig(env) -> {port, dbPath, staticDir, imagesDir, defaultTopN: 10, maxTopN: 50, maxCartItems: 100, pageSize: 24}` (giá trị mặc định chỉ đặt ở đây; thiếu tệp CSDL thì ném lỗi có đường dẫn); `openDatabase(path)` (chỉ đọc); `createCatalog(db, imagesDir)` với `get(id)`, `search({q, departmentId, aisleId, page})`, `popular(configId, limit)`, `imageUrl(product)` (ảnh sản phẩm nếu có, không thì ảnh quầy hàng); `createApp({config, db}) -> express.Application`.
- Fixture: 6 sản phẩm (1 Milk, 2 Bread, 3 Eggs, 4 Butter, 5 Rare Item, 6 Banana); cấu hình `toy_a` (mặc định, `weighted_max`): luật Butter→Bread (σ 2, conf 1,0, lift 1,2), Bread→Butter (σ 2, conf 0,4, lift 1,2), {Bread, Milk}→Eggs (σ 2, conf 0,67, lift 1,33); cấu hình `toy_b`: Eggs→Milk (σ 2, conf 0,67, lift 1,0001); popular: 2, 1, 3, 4, 6.

- [ ] **Step 1: Test thất bại:** `GET /api/v1/products?q=bre` trả Bread; phân trang `page=2` rỗng; `department_id` lọc đúng; `GET /api/v1/products/popular?limit=3` trả [2, 1, 3]; `GET /api/v1/departments`, `/aisles` trả danh sách; `loadConfig` với đường dẫn CSDL không tồn tại ném lỗi chứa đường dẫn.
- [ ] **Step 2: `npm test` → FAIL. Step 3: Cài đặt. Step 4: `npm test` → PASS.**
- [ ] **Step 5: Commit** `feat(web): backend danh muc san pham`.

### Task 18 (C2): Backend – gợi ý

**Files:** Create `web/backend/src/ruleIndex.js`, `src/ranker.js`, `src/routes/recommend.js`, `src/validation.js`, `test/recommend.test.js`.

**Interfaces:**
- Produces: `buildRuleIndex(rules) -> {byItem: Map<number, Rule[]>, count}`; `recommend({cart, topN, index, popular, scoring}) -> {items: [{productId, score, source, rule}], fallbackUsed}`, đúng Thuật toán 3.1 (lọc X ⊆ B và lift > 1, tính điểm, phân xử hòa, lấp đầy (3.10)); `POST /api/v1/recommend` nhận `{cart_items: int[], top_n?: int}` và trả `{recommendations, fallback_used, config_id, latency_ms, unknown_items}`; lỗi kiểu dữ liệu trả 422 `{error: {code: "VALIDATION_ERROR", message, details}}`.

- [ ] **Step 1: Test thất bại (theo bảng ca kiểm thử của cô):** `TC01` giỏ rỗng → toàn "popular", `fallback_used` true; `TC02` [4] → phần tử đầu là 2, `source` "rule", `evidence` có antecedent [4], consequent [2], confidence 1, lift 1,2; `TC03` [5] (không khớp luật) → `fallback_used` true; `TC04` [999999] → 200, `unknown_items` [999999]; `TC04b` [5, 999999] → 200, gợi ý từ "popular"; `TC05` [2, 2] → không lỗi, 2 không có trong kết quả; `TC06` ["abc"] → 422; `TC07` top_n 1000 → 422; `TC08` giỏ chứa 2 → 2 không xuất hiện; `TC09` [4] với top_n 4 → đủ 4 phần tử, phần tử đầu "rule", còn lại "popular", `fallback_used` false; `[1, 2]` → luật hai tiền đề {Bread, Milk}→Eggs được kích hoạt; quá 100 mã trong giỏ → 422; thân yêu cầu không phải JSON → 400.
- [ ] **Step 2–4: FAIL → cài đặt → PASS. Step 5: Commit** `feat(web): API goi y theo luat ket hop`.

### Task 19 (C3): Backend – luật, cấu hình, sức khỏe, Swagger

**Files:** Create `web/backend/src/routes/rules.js`, `src/routes/configs.js`, `src/routes/system.js`, `web/backend/openapi.yaml`, `test/rules.test.js`, `test/configs.test.js`, `test/system.test.js`, `test/realdb.smoke.test.js` (bỏ qua khi chưa có `web/data/basketrec.db`).

- [ ] **Step 1: Test thất bại:** `GET /rules?sort=lift` giảm dần theo lift, có tên sản phẩm; `min_lift=1.25` lọc đúng; `GET /rules/graph?limit=2` trả `nodes` và `edges` (2 cạnh); `GET /configs` có 2 cấu hình, `toy_a` active; `POST /configs/toy_b/activate` → sau đó `/recommend` [3] gợi ý 1 với `source` "rule"; `POST /configs/khong_co/activate` → 404; `GET /health` → `{status: "ok"}`; `GET /stats` có `active_config`, `n_rules`, `n_products`; `GET /api/docs` → 200 HTML; smoke DB thật: lấy ngẫu nhiên 20 luật, gửi giỏ = tiền đề, hệ quả nằm trong top_n 10.
- [ ] **Step 2–4: FAIL → cài đặt (kích hoạt cấu hình giữ trong bộ nhớ, khởi động lại quay về `is_default`) → PASS. Step 5: Commit** `feat(web): API luat, cau hinh, suc khoe va Swagger`.

### Task 20 (C4): Ảnh sản phẩm

**Files:** Create `web/tools/fetch_images.py`, `web/data/images/products/*.webp`, `web/data/images/aisles/*.webp`, `web/data/images/credits.json`.

- [ ] **Step 1:** Script lấy 250 sản phẩm phổ biến nhất của cấu hình mặc định và 134 quầy hàng từ `basketrec.db`; tìm ảnh qua API công khai không cần khóa (Wikimedia Commons, Openverse, Open Food Facts), chỉ nhận giấy phép CC0, CC BY, CC BY-SA hoặc public domain; resize 320 px WebP; ghi nguồn, tác giả, giấy phép vào credits.json. User-Agent chung, không chứa thông tin cá nhân.
- [ ] **Step 2:** Chạy; soát bằng mắt một bảng ghép 48 ảnh ngẫu nhiên, loại ảnh sai chủ đề (ghi vào danh sách loại trừ trong script và chạy lại). Expected: 134/134 ảnh quầy hàng; ≥ 70% sản phẩm có ảnh riêng.
- [ ] **Step 3: Commit** `feat(web): anh san pham nguon mo kem ghi nguon`.

### Task 21 (C5): Frontend – cửa hàng, giỏ hàng, gợi ý, giải thích

**Files:** Create `web/frontend/` (Vite React): `src/api/client.js` (gốc API từ `import.meta.env.VITE_API_BASE`, mặc định `/api/v1`), `src/hooks/useCart.js` (localStorage), `src/pages/HomePage.jsx`, `src/pages/SearchPage.jsx`, `src/components/CartPanel.jsx`, `src/components/RecommendationList.jsx`, `src/components/RuleExplainDialog.jsx`, `src/components/ProductCard.jsx`, `src/App.jsx`.

- [ ] **Step 1:** Đọc và áp dụng kỹ năng `design-taste-frontend` và `ux_writing_master_directive` trước khi viết giao diện.
- [ ] **Step 2:** Cài đặt các màn hình: trang chủ theo ngành hàng; tìm kiếm và lọc; khung giỏ hàng với "Thường được mua cùng" gọi `/recommend` mỗi lần giỏ đổi (chặn gọi dồn 250 ms); nhãn "Theo luật" và "Phổ biến" khác nhau; hộp thoại giải thích hiển thị X → Y, support, confidence, lift dạng số kiểu Việt Nam; trạng thái đang tải, lỗi, giỏ trống có câu chữ rõ ràng.
- [ ] **Step 3:** Chạy backend (DB thật) + `npm run dev`; dùng Playwright chụp 1440 px và 390 px các luồng: thêm Organic Hass Avocado và Organic Raspberries → gợi ý cập nhật; mở hộp giải thích; xóa hết giỏ → nhãn "Phổ biến". Soát và sửa đến khi đạt.
- [ ] **Step 4: Commit** `feat(web): giao dien cua hang, gio hang va goi y`.

### Task 22 (C6): Frontend – trang quản trị

**Files:** Create `web/frontend/src/pages/AdminRulesPage.jsx`, `src/pages/AdminConfigsPage.jsx`, `src/components/RuleNetwork.jsx`.

- [ ] **Step 1:** Bảng luật có lọc theo tên, min lift, sắp xếp, phân trang; đồ thị mạng luật (thư viện đồ thị mã nguồn mở, uy tín) từ `/rules/graph`; trang cấu hình liệt kê và kích hoạt.
- [ ] **Step 2:** Playwright chụp, soát, sửa. Kích hoạt cấu hình `fp_0.01_0.1` rồi quay lại giỏ hàng thấy gợi ý thay đổi.
- [ ] **Step 3: Commit** `feat(web): trang quan tri luat va cau hinh`.

### Task 23 (C7): Docker

**Files:** Create `web/Dockerfile` (giai đoạn 1 build React; giai đoạn 2 `node:24-bookworm-slim`, `npm ci --omit=dev`, chép backend, `frontend/dist`, `data/`; chạy bằng user `node`; `HEALTHCHECK` gọi `/api/v1/health`), `web/docker-compose.yml` (1 dịch vụ `basketrec`, cổng `${APP_PORT:-8080}:8080`, `env_file`), `web/.dockerignore`, `README.md` (hai cách chạy: build từ mã nguồn; `docker load -i basketrec-web.tar` không cần mạng).

- [ ] **Step 1:** `docker compose -f web/docker-compose.yml up -d --build`; Expected: `curl -s localhost:8080/api/v1/health` → `{"status":"ok"...}`; POST `/recommend` thật trả 200; Playwright mở trang chủ.
- [ ] **Step 2:** Kiểm thử máy sạch: `git clone` repo sang thư mục tạm, build image từ bản clone, chạy ở cổng 8090, gọi health. Đổi tên `basketrec.db` trong một container thử → container dừng với thông báo nêu đường dẫn thiếu.
- [ ] **Step 3:** `docker save` ra `release/basketrec-web.tar` (đã gitignore), ghi kích thước vào README.
- [ ] **Step 4: Commit** `feat(web): dong goi Docker`.

### Task 24 (C8): Notebook 02 – đo độ trễ API (E9)

**Files:** Create `experiments/src/02_api_benchmark.py` (jupytext), `experiments/locustfile.py` (ghi độ trễ từng yêu cầu ra CSV qua sự kiện `request`).

- [ ] **Step 1: Cell kiểm tra viết trước:** hàm phân vị theo (3.15) trên [1..100] cho p50 = 50, p95 = 95; dịch vụ trả 200 cho `/health` trước khi đo.
- [ ] **Step 2:** Kịch bản tuần tự 100 khởi động + 1.000 đo; Locust không giao diện 10, 50, 100 người dùng, 2 phút mỗi mức; độ trễ máy khách và `latency_ms` máy chủ ghi riêng; kiểm định luật Little (5.3) → `results/e9_latency.csv`, `results/tables/e9_latency.md`, `figures/fig5_9_latency_hist.png`, `figures/fig5_10_p95_by_users.png`; cập nhật `results/summary.json`.
- [ ] **Step 3:** Chạy với container của Task C7. **Commit** `feat(experiments): E9 do do tre API`.

## Phần D – Hoàn thiện báo cáo (bước 4)

### Task 25 (D1): Chương 4–6, tóm tắt, phụ lục, tiến độ

**Files:** Modify `report/src/ch4.md`, `ch5.md`, `ch6.md`, `00_front.md`, `appendix.md`, `progress.md`; Create `report/assets/screenshots/*.png` (Playwright: trang chủ, tìm kiếm, giỏ hàng + gợi ý, hộp giải thích, quản trị luật, trang Swagger), `docs/feedback-checklist.md`.

- [ ] **Step 1:** Chương 4 đầy đủ theo 11 mục, mọi bảng nhúng từ `results/tables`, mọi số trong văn bản dùng `{{val:}}`; phân tích nguyên nhân (Δ% (4.2), cận trên Precision (4.3), bootstrap (4.4)); thảo luận so sánh với Li và cộng sự, Ferrari Dacrema và cộng sự, Lin và cộng sự; mối đe dọa tính hợp lệ.
- [ ] **Step 2:** Chương 5: kiến trúc triển khai (Hình 5.1, bảng thành phần, cây thư mục thật), CSDL (Hình 5.2, (5.1)), API (bảng, Hình 5.3, đoạn mã `recommend` trích đúng từ `ranker.js`), giao diện (Hình 5.4–5.8, mỗi hình 4–6 dòng mô tả gắn FR), Docker, kiểm thử chức năng (bảng TC lấy kết quả thật từ `npm test`), hiệu năng (E9, (5.2), (5.3), Hình 5.9, 5.10), tiểu kết.
- [ ] **Step 3:** Chương 6 trả lời RQ1–RQ5 bằng số liệu, bảng mức độ đạt mục tiêu, hạn chế, hướng phát triển. Tóm tắt và abstract 250–350 từ với số thật. Phụ lục A–E (A hướng dẫn cài đặt; B bảng đầy đủ E1–E8; C mã nguồn chính; D API và hướng dẫn giao diện; E top-50 luật). Bảng tiến độ: các mốc từ 11/11/2026 lấy theo `git log --date=short`.
- [ ] **Step 4:** `docs/feedback-checklist.md` ghi từng góp ý của cô (theo thứ tự trong file gốc) → vị trí xử lý trong bản mới.
- [ ] **Step 5: Commit** `docs(report): hoan thien chuong 4-6, tom tat, phu luc`.

### Task 26 (D2): Dựng bản cuối và nghiệm thu

- [ ] **Step 1:** Dựng không dùng `--allow-missing-includes` → `word_finalize.ps1` → `37_BaoCaoKhoaLuan_TanCuong_ThanhCong_Final.docx` và `.pdf` ở gốc repo.
- [ ] **Step 2:** `check_report.py --min-pages 80`. Expected: mã 0; in số trang, số hình (≥ 25), số bảng, số tài liệu (25–35, ≥ 8 từ 2019).
- [ ] **Step 3:** Render toàn bộ trang sang PNG, soát bằng mắt từng trang (tràn bảng, hình mờ, dòng mồ côi đầu trang, công thức lệch số). Sửa và dựng lại đến khi sạch.
- [ ] **Step 4:** Một reviewer độc lập (subagent) đối chiếu: số liệu trong văn bản với `experiments/results`, mô tả API với `openapi.yaml`, Thuật toán 3.1 với `ranker.js`, danh sách góp ý với `docs/feedback-checklist.md`. Sửa các điểm được xác nhận.
- [ ] **Step 5:** README đủ ba phần: chạy notebook (tạo .venv, profile quick/full), chạy web bằng Docker (hai cách), dựng lại báo cáo. **Commit** `docs(report): ban cuoi khoa luan`.
