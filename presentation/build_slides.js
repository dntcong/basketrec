// Dung bo slide bao ve khoa luan BasketRec bang pptxgenjs.
// So lieu doc tu experiments/results (summary.json, eda_full.json, cac tep CSV), thong tin bia doc tu
// report/src/metadata.yaml. Loi thoai cua tung slide ghi vao ghi chu nguoi trinh bay va xuat ra
// docs/defense/presentation-script.md de hai ban luon khop nhau.
// Cach dung: cd presentation && npm install && npm run build
"use strict";
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const YAML = require("yaml");
const { applyTheme } = require("./vendor/apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const PATHS = {
  results: path.join(ROOT, "experiments", "results"),
  metadata: path.join(ROOT, "report", "src", "metadata.yaml"),
  screens: path.join(ROOT, "report", "assets", "screens"),
  outDir: path.join(__dirname, "build"),
  pptx: path.join(__dirname, "build", "BasketRec_slides.pptx"),
  script: path.join(ROOT, "docs", "defense", "presentation-script.md"),
};
const DECK = {
  date: "Tháng 12/2026",
  footer: "Khóa luận tốt nghiệp · Đề tài 37 · BasketRec",
  repo: "github.com/BeatBlue/shopping_cart-analysis",
  speakers: { cuong: "Phạm Tấn Cường", cong: "Đặng Nguyễn Thành Công" },
};
const THEME = {
  name: "BasketRec",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1C2421", lt1: "FFFFFF", dk2: "1F4D3A", lt2: "EEF4F0",
    accent1: "2E7D4F", accent2: "C8641A", accent3: "8DBF9F", accent4: "98A29D",
    accent5: "CDD3D0", accent6: "3B6E8F", hlink: "2E7D4F", folHlink: "1F4D3A",
  },
};
const P = THEME.colors;
const MUTED = "5E6A64";
const HEAD = "+mj-lt"; // font tieu de cua theme
const BODY = "+mn-lt"; // font noi dung cua theme
const MONO = "Courier New";

// ---------- Du lieu ----------
const S = JSON.parse(fs.readFileSync(path.join(PATHS.results, "summary.json"), "utf8"));
const EDA = JSON.parse(fs.readFileSync(path.join(PATHS.results, "eda_full.json"), "utf8"));
const META = YAML.parse(fs.readFileSync(PATHS.metadata, "utf8"));

function parseCsv(text) {
  const rows = text.trim().split(/\r?\n/).map((line) => {
    const cells = [];
    let cur = "";
    let quoted = false;
    for (const ch of line) {
      if (ch === '"') quoted = !quoted;
      else if (ch === "," && !quoted) { cells.push(cur); cur = ""; }
      else cur += ch;
    }
    cells.push(cur);
    return cells;
  });
  const [head, ...body] = rows;
  return body.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}
const csv = (name) => parseCsv(fs.readFileSync(path.join(PATHS.results, name), "utf8"));

// Dinh dang so kieu Viet Nam: dau phay thap phan, dau cham hang nghin
const vi = (x, digits = 0) => Number(x).toLocaleString("vi-VN", { minimumFractionDigits: digits, maximumFractionDigits: digits });
const pct = (x, digits = 1) => `${vi(Number(x) * 100, digits)}%`;
// Doc lai so da dinh dang kieu Viet Nam trong summary.json, vi du "15.362" hoac "0,0005"
const fromVi = (v) => Number(String(v).replace(/\./g, "").replace(",", "."));
const titleCase = (s) => s.split(" ").map((w) => (w.endsWith(".") ? w : w[0] + w.slice(1).toLocaleLowerCase("vi"))).join(" ");
const sentenceCase = (s) => { const t = s.toLocaleLowerCase("vi"); return t[0].toLocaleUpperCase("vi") + t.slice(1); };

const E1 = csv("e1_mining.csv").filter((r) => Number(r.min_support) === fromVi(S.e1.lowest.support));
const e1 = Object.fromEntries(E1.map((r) => [r.algorithm, r]));
const E3 = csv("e3_grid.csv").filter((r) => Number(r.min_confidence) === fromVi(S.sel.min_confidence));
const E5 = csv("e5_scoring.csv");
const E8POP = Object.fromEntries(csv("e8_popularity.csv").map((r) => [r.method, r]));
const E9 = csv("e9_latency.csv").filter((r) => r.kind !== "sequential_localhost");
const RULE = S.figure_1_1_rule;
const confPct = pct(fromVi(RULE.confidence), 1);

// ---------- Bo slide va bo cuc ----------
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,333 x 7,5 inch
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = sentenceCase(META.title_vi);
pres.subject = "Slide bảo vệ khóa luận tốt nghiệp";
pres.author = META.students.map((s) => s.name_title).join(", ");
pres.company = META.university;
const C = pres.SchemeColor;
const X0 = 0.6;
const CW = 12.13;

pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: P.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.75, w: 7.1, h: 2.4, fontSize: 34, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: P.lt1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: X0, y: 0.35, w: CW, h: 0.8, fontSize: 32, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: DECK.footer, options: { x: X0, y: 7.0, w: 8, h: 0.28, fontSize: 10, color: MUTED, margin: 0 } } },
  ],
  slideNumber: { x: 12.13, y: 7.0, w: 0.6, h: 0.28, fontSize: 10, color: MUTED, align: "right" },
});

const SCRIPT = [];
let currentSection = null;
function section(title) {
  pres.addSection({ title });
  currentSection = title;
}
function newSlide({ title, speaker, seconds, notes, master = "CONTENT", backup = false }) {
  const slide = pres.addSlide({ masterName: master, sectionTitle: currentSection });
  if (title) slide.addText(title, { placeholder: "title" });
  SCRIPT.push({ no: SCRIPT.length + 1, title, section: currentSection, speaker, seconds, notes, backup });
  slide.addNotes(`${speaker}${seconds ? `, khoảng ${seconds} giây` : ""}.\n\n${notes}`);
  return slide;
}

// ---------- Ham ve dung chung ----------
function text(slide, value, o) {
  slide.addText(value, { isTextBox: true, margin: 0, fontSize: 16, color: C.text1, valign: "top", ...o });
}
function panel(slide, x, y, w, h, fill = C.background2, extra = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { type: "none" }, ...extra });
}
function frame(slide, x, y, w, h, color = P.accent4) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { type: "none" }, line: { color, width: 1.25 } });
}
function arrow(slide, x1, y1, x2, y2, { color = MUTED, both = false, width = 2 } = {}) {
  slide.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color, width, endArrowType: "triangle", ...(both ? { beginArrowType: "triangle" } : {}) },
  });
}
function badge(slide, x, y, d, label, fill = C.accent1, fontSize = 14) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" } });
  text(slide, label, { x, y, w: d, h: d, align: "center", valign: "middle", fontSize, bold: true, color: C.background1 });
}
function stat(slide, x, y, w, value, label, { color = C.accent1, size = 40, labelSize = 15, labelH = 0.9 } = {}) {
  const h = (size / 72) * 1.25;
  text(slide, value, { x, y, w, h, fontSize: size, bold: true, color, fontFace: HEAD, valign: "bottom" });
  text(slide, label, { x, y: y + h + 0.06, w, h: labelH, fontSize: labelSize });
}
function bullets(slide, items, o) {
  const runs = [];
  items.forEach((item, i) => {
    const parts = typeof item === "string" ? [{ text: item }] : item;
    parts.forEach((p, j) => {
      runs.push({
        text: p.text,
        options: {
          ...(p.options || {}),
          ...(j === 0 ? { bullet: { indent: 18 }, paraSpaceAfter: o.gap ?? 10 } : {}),
          ...(j === parts.length - 1 && i < items.length - 1 ? { breakLine: true } : {}),
        },
      });
    });
  });
  const { gap, ...rest } = o;
  text(slide, runs, rest);
}
const b = (t) => ({ text: t, options: { bold: true } });
const t = (s) => ({ text: s });
const sub = (s) => ({ text: s, options: { subscript: true } });
function screenshot(slide, file, x, y, w, h) {
  slide.addShape(pres.shapes.RECTANGLE, { x: x - 0.03, y: y - 0.03, w: w + 0.06, h: h + 0.06, fill: { color: P.accent5 }, line: { type: "none" } });
  slide.addImage({ path: path.join(PATHS.screens, file), x, y, w, h, altText: file });
}
// Hien mot vung [px, py, pw, ph] (tinh theo diem anh) cua anh chup man hinh 1440 x 1000, rong w inch
function croppedShot(slide, file, [px, py, pw, ph], x, y, w, [imgW, imgH] = [1440, 1000]) {
  const k = w / pw;
  const h = ph * k;
  slide.addShape(pres.shapes.RECTANGLE, { x: x - 0.03, y: y - 0.03, w: w + 0.06, h: h + 0.06, fill: { color: P.accent5 }, line: { type: "none" } });
  slide.addImage({ path: path.join(PATHS.screens, file), x, y, w: imgW * k, h: imgH * k, sizing: { type: "crop", x: px * k, y: py * k, w, h }, altText: file });
  return h;
}
function barChart(slide, { x, y, w, h, title, labels, values, colors, maxVal }) {
  slide.addChart(pres.charts.BAR, [{ name: title, labels, values }], {
    x, y, w, h, barDir: "bar", barGapWidthPct: 45,
    chartColors: colors,
    showTitle: true, title, titleFontSize: 16, titleColor: P.dk1, titleFontFace: BODY,
    showLegend: false, showValue: false,
    valAxisHidden: true, valAxisMinVal: 0, ...(maxVal ? { valAxisMaxVal: maxVal } : {}),
    valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisOrientation: "maxMin", catAxisLabelFontSize: 14, catAxisLabelColor: P.dk1, catAxisLabelFontFace: BODY,
    catAxisLineShow: false,
  });
}
function table(slide, header, rows, o) {
  const head = header.map((h) => ({ text: h, options: { bold: true, color: P.lt1, fill: { color: P.dk2 } } }));
  const body = rows.map((r, i) => r.map((c) => {
    const fill = { fill: { color: i % 2 ? P.lt1 : P.lt2 } };
    return typeof c === "object" ? { text: c.text, options: { ...fill, ...c.options } } : { text: String(c), options: fill };
  }));
  slide.addTable([head, ...body], {
    fontSize: 15, color: P.dk1, fontFace: BODY, valign: "middle", margin: [0.06, 0.1, 0.06, 0.1],
    border: { type: "solid", pt: 0.75, color: P.accent5 }, ...o,
  });
}
const hl = (s, extra = {}) => ({ text: String(s), options: { bold: true, fill: { color: "D7E9DD" }, ...extra } });

// ======================================================================
section("Mở đầu");
{
  const s = newSlide({
    master: "TITLE_DARK", title: sentenceCase(META.title_vi), speaker: DECK.speakers.cong, seconds: 15,
    notes: `Kính chào quý thầy cô trong Hội đồng. Nhóm em gồm ${DECK.speakers.cong} và ${DECK.speakers.cuong}, dưới sự hướng dẫn của cô ${titleCase(META.supervisor_vi)}, xin trình bày khóa luận "${sentenceCase(META.title_vi)}". Sản phẩm của đề tài là hệ thống BasketRec: gợi ý sản phẩm theo giỏ hàng, mỗi gợi ý kèm luật giải thích.`,
  });
  text(s, [{ text: META.university, options: { breakLine: true } }, t(`${META.faculty} · ${META.thesis_label_vi}`)],
    { x: 0.8, y: 0.6, w: 7.4, h: 0.7, fontSize: 13, color: P.accent3, bold: true });
  text(s, "BasketRec: gợi ý theo giỏ hàng, mỗi gợi ý kèm luật giải thích", { x: 0.8, y: 4.3, w: 7.1, h: 0.8, fontSize: 20, color: P.accent3 });
  text(s, [
    { text: `Giảng viên hướng dẫn: ${titleCase(META.supervisor_vi)}`, options: { breakLine: true } },
    { text: `Sinh viên: ${META.students.map((x) => x.name_title).join(", ")}`, options: { breakLine: true } },
    t(DECK.date),
  ], { x: 0.8, y: 5.45, w: 7.4, h: 1.2, fontSize: 15, color: C.background1, paraSpaceAfter: 4 });
  screenshot(s, "shop_cart.png", 8.35, 1.75, 4.4, 3.06);
}
{
  const s = newSlide({
    title: "Nội dung trình bày", speaker: DECK.speakers.cong, seconds: 15,
    notes: `Bài trình bày gồm sáu phần. Em trình bày bài toán, mục tiêu và cơ sở lý thuyết; bạn Cường trình bày phương pháp và kết quả thực nghiệm; sau đó em trình bày hệ thống BasketRec và demo; cuối cùng bạn Cường tổng kết và em nêu hạn chế, hướng phát triển.`,
  });
  const parts = [
    ["01", "Bài toán và mục tiêu", "Bối cảnh, câu hỏi nghiên cứu, đóng góp", DECK.speakers.cong],
    ["02", "Cơ sở lý thuyết", "Luật kết hợp, thuật toán khai phá, độ đo Top-N", DECK.speakers.cong],
    ["03", "Phương pháp đề xuất", "Kiến trúc, dữ liệu, giao thức đánh giá, hàm điểm", DECK.speakers.cuong],
    ["04", "Kết quả thực nghiệm", "Thí nghiệm E1–E8 và phân tích lỗi", DECK.speakers.cuong],
    ["05", "Hệ thống BasketRec", "API, giao diện, kiểm thử, độ trễ, demo", DECK.speakers.cong],
    ["06", "Kết luận", "Trả lời năm câu hỏi, hạn chế, hướng phát triển", "Cả nhóm"],
  ];
  const w = (CW - 0.6) / 3;
  parts.forEach(([no, name, desc, who], i) => {
    const x = X0 + (i % 3) * (w + 0.3);
    const y = 1.55 + Math.floor(i / 3) * 2.65;
    panel(s, x, y, w, 2.35);
    text(s, no, { x: x + 0.3, y: y + 0.2, w: 1.2, h: 0.65, fontSize: 36, bold: true, color: C.accent1, fontFace: HEAD });
    text(s, name, { x: x + 0.3, y: y + 0.9, w: w - 0.6, h: 0.42, fontSize: 20, bold: true });
    text(s, desc, { x: x + 0.3, y: y + 1.35, w: w - 0.6, h: 0.55, fontSize: 14 });
    text(s, who, { x: x + 0.3, y: y + 1.95, w: w - 0.6, h: 0.3, fontSize: 13, color: MUTED });
  });
}
{
  const s = newSlide({
    title: "Giỏ hàng gợi ý món khách cần tiếp theo", speaker: DECK.speakers.cong, seconds: 35,
    notes: `Khi mua sắm trực tuyến, khung "Thường được mua cùng" là nơi cửa hàng gợi ý món tiếp theo cho khách. Ví dụ bên phải là một luật thật nhóm em khai phá được: khách đã có Organic Raspberries và Organic Hass Avocado trong giỏ thì ${confPct} số đơn như vậy có thêm Bag of Organic Bananas, cao gấp ${RULE.lift} lần mức trung bình. Đề tài đặt ra hai yêu cầu: gợi ý chỉ dựa vào giỏ hàng hiện tại, không cần lịch sử người dùng; và mỗi gợi ý phải kèm lý do đọc được.`,
  });
  bullets(s, [
    "Khung “Thường được mua cùng” giúp khách thêm nhanh món còn thiếu và tăng giá trị đơn hàng",
    "Chỉ dựa vào giỏ hàng hiện tại: không cần đăng nhập hay lịch sử mua",
    "Mỗi gợi ý kèm lý do mà người mua và người quản lý đều đọc được",
  ], { x: X0, y: 1.7, w: 5.0, h: 4.6, fontSize: 19, gap: 18 });
  const [a1, a2] = RULE.antecedent;
  text(s, "Giỏ hàng", { x: 6.1, y: 1.55, w: 2.7, h: 0.35, fontSize: 14, bold: true, color: MUTED });
  [a1, a2].forEach((name, i) => {
    panel(s, 6.1, 1.95 + i * 0.85, 2.75, 0.7);
    text(s, name, { x: 6.2, y: 1.95 + i * 0.85, w: 2.55, h: 0.7, fontSize: 15, align: "center", valign: "middle" });
  });
  text(s, "luật", { x: 9.0, y: 2.25, w: 0.85, h: 0.3, fontSize: 13, color: MUTED, align: "center" });
  arrow(s, 9.0, 2.65, 9.85, 2.65);
  text(s, "Gợi ý", { x: 10.0, y: 1.55, w: 2.7, h: 0.35, fontSize: 14, bold: true, color: MUTED });
  panel(s, 10.0, 1.95, 2.73, 1.55, C.accent1);
  text(s, [{ text: RULE.consequent, options: { bold: true, breakLine: true, fontSize: 16 } }, { text: "Theo luật", options: { fontSize: 13 } }],
    { x: 10.15, y: 1.95, w: 2.45, h: 1.55, color: C.background1, align: "center", valign: "middle" });
  panel(s, 6.1, 3.95, 6.63, 2.3);
  text(s, `{${a1}, ${a2}} → {${RULE.consequent}}`, { x: 6.35, y: 4.15, w: 6.2, h: 0.65, fontSize: 15, bold: true });
  [[`${RULE.support_count} đơn`, "mua cùng nhau"], [confPct, "confidence"], [RULE.lift, "lift"]].forEach(([v, l], i) => {
    stat(s, 6.35 + i * 2.1, 4.95, 1.95, v, l, { size: 30, labelSize: 14, labelH: 0.35 });
  });
}
{
  const s = newSlide({
    title: "Bài toán và năm câu hỏi nghiên cứu", speaker: DECK.speakers.cong, seconds: 45,
    notes: `Bài toán được phát biểu như sau: đầu vào là giỏ hàng hiện tại, có thể rỗng, và số gợi ý N; hệ thống tìm các luật có vế trái nằm trong giỏ, tính điểm cho từng sản phẩm, và lấp đầy bằng sản phẩm phổ biến khi luật không đủ; đầu ra là N sản phẩm chưa có trong giỏ, mỗi sản phẩm ghi rõ nguồn và luật giải thích. Ràng buộc vận hành là p95 độ trễ dưới 100 ms. Từ đó nhóm đặt năm câu hỏi nghiên cứu: RQ1 về thuật toán khai phá, RQ2 về ảnh hưởng của ngưỡng, RQ3 về chất lượng so với các đối chứng, RQ4 về độ trễ và RQ5 về các trường hợp thất bại.`,
  });
  const flow = [
    ["Đầu vào", "Giỏ hàng B (có thể rỗng), số gợi ý N", C.background2, C.text1],
    ["BasketRec", "Tìm luật X → y với X ⊆ B, tính điểm, lấp đầy bằng sản phẩm phổ biến", C.accent1, C.background1],
    ["Đầu ra", "N sản phẩm chưa có trong giỏ, kèm nguồn gợi ý và luật giải thích", C.background2, C.text1],
  ];
  flow.forEach(([head, body, fill, color], i) => {
    const y = 1.55 + i * 1.6;
    panel(s, X0, y, 4.9, 1.25, fill);
    text(s, [{ text: head, options: { bold: true, breakLine: true, fontSize: 15 } }, { text: body, options: { fontSize: 15 } }],
      { x: X0 + 0.25, y, w: 4.4, h: 1.25, color, valign: "middle" });
    if (i < flow.length - 1) arrow(s, X0 + 2.45, y + 1.27, X0 + 2.45, y + 1.58);
  });
  text(s, "Ràng buộc: p95 độ trễ dưới 100 ms", { x: X0, y: 6.4, w: 4.9, h: 0.35, fontSize: 14, color: MUTED });
  const rq = [
    "Apriori, FP-Growth và ECLAT khác nhau thế nào về thời gian, bộ nhớ khi đổi ngưỡng và cỡ dữ liệu?",
    "min_support và min_confidence ảnh hưởng ra sao đến số luật và tỷ lệ truy vấn kích hoạt luật?",
    "Khi nào gợi ý từ luật tốt hơn Top-Popular và Item-kNN, và khác biệt có ý nghĩa thống kê không?",
    "Dịch vụ gợi ý có đạt p95 dưới 100 ms khi gọi tuần tự và đồng thời?",
    "Hệ thống xử lý thế nào khi giỏ trống, có sản phẩm lạ hoặc không có luật phù hợp?",
  ];
  rq.forEach((q, i) => {
    const y = 1.55 + i * 1.03;
    badge(s, 6.0, y + 0.1, 0.66, `RQ${i + 1}`, C.accent1, 13);
    text(s, q, { x: 6.9, y, w: 5.83, h: 0.86, fontSize: 16, valign: "middle" });
  });
}
{
  const s = newSlide({
    title: "Bốn đóng góp chính", speaker: DECK.speakers.cong, seconds: 35,
    notes: `Sáu mục tiêu MT1 đến MT6 của khóa luận dẫn tới bốn đóng góp. Một là giao thức đánh giá chống rò rỉ dữ liệu. Hai là ba thuật toán Apriori, FP-Growth, ECLAT do nhóm tự cài đặt và đối chiếu với thư viện mlxtend. Ba là hàm điểm và cơ chế lai, giúp luật vượt Top-Popular ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} về NDCG@10 và làm rõ đánh đổi với Item-kNN. Bốn là hệ thống BasketRec chạy bằng Docker với 56 ca kiểm thử tự động.`,
  });
  const items = [
    ["Giao thức đánh giá chống rò rỉ", "Chia theo mã đơn; chọn tham số trên tập kiểm định; tập kiểm thử dùng một lần; so sánh bằng bootstrap ghép cặp"],
    ["Ba thuật toán tự cài đặt", "Apriori, FP-Growth, ECLAT cho cùng kết quả với mlxtend ở mọi ngưỡng; đo thời gian và bộ nhớ trên cùng máy"],
    ["Hàm điểm và cơ chế lai", `Vượt Top-Popular +${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} NDCG@10 và định lượng rõ đánh đổi với Item-kNN`],
    ["Hệ thống BasketRec", "API Express, giao diện React có lời giải thích, đóng gói Docker, 56 ca kiểm thử tự động"],
  ];
  const w = (CW - 0.9) / 4;
  items.forEach(([head, body], i) => {
    const x = X0 + i * (w + 0.3);
    panel(s, x, 1.55, w, 4.15);
    text(s, `0${i + 1}`, { x: x + 0.25, y: 1.75, w: 1.2, h: 0.75, fontSize: 40, bold: true, color: C.accent1, fontFace: HEAD });
    text(s, head, { x: x + 0.25, y: 2.65, w: w - 0.5, h: 0.9, fontSize: 19, bold: true, color: C.text2 });
    text(s, body, { x: x + 0.25, y: 3.6, w: w - 0.5, h: 2.0, fontSize: 16 });
  });
  text(s, "Sáu mục tiêu MT1–MT6 đều đạt; MT4 đạt ở mức vượt Top-Popular có ý nghĩa thống kê và làm rõ đánh đổi với Item-kNN",
    { x: X0, y: 6.0, w: CW, h: 0.7, fontSize: 16, bold: true, color: C.text2 });
}

// ======================================================================
section("Cơ sở lý thuyết");
{
  const s = newSlide({
    title: "Luật kết hợp và ba độ đo đánh giá luật", speaker: DECK.speakers.cong, seconds: 45,
    notes: `Luật kết hợp có dạng X suy ra Y, với X và Y là hai tập sản phẩm rời nhau. Lấy luật thật ở slide trước: support bằng ${RULE.support}, tức ${RULE.support_count} trên ${S.data.n_dev} đơn có đủ cả ba sản phẩm; confidence bằng ${RULE.confidence}, nghĩa là ${confPct} số giỏ có Raspberries và Avocado cũng có Bag of Organic Bananas; lift bằng ${RULE.lift}, tức khả năng mua chuối cao gấp ${RULE.lift} lần mức trung bình. Support và confidence dùng làm hai ngưỡng khai phá; hệ thống chỉ giữ luật có lift lớn hơn 1.`,
  });
  const [a1, a2] = RULE.antecedent;
  text(s, `{${a1}, ${a2}} → {${RULE.consequent}}`, { x: X0, y: 1.5, w: CW, h: 0.5, fontSize: 21, bold: true, color: C.text2 });
  text(s, `Một luật thật trong kho luật, khai phá từ ${S.data.n_dev} đơn hàng`, { x: X0, y: 2.0, w: CW, h: 0.35, fontSize: 14, color: MUTED });
  const cards = [
    ["Support", "supp(X → Y) = σ(X ∪ Y) / N", RULE.support, `${RULE.support_count} trên ${S.data.n_dev} đơn`, "Mức phổ biến của cả luật; dùng làm ngưỡng min_support"],
    ["Confidence", "conf(X → Y) = σ(X ∪ Y) / σ(X)", RULE.confidence, `${confPct} số giỏ có X cũng có Y`, "Độ tin cậy của luật; dùng làm ngưỡng min_confidence"],
    ["Lift", "lift = conf(X → Y) / supp(Y)", RULE.lift, `Gấp ${RULE.lift} lần mức trung bình`, "Lift lớn hơn 1: X và Y đi cùng nhau nhiều hơn ngẫu nhiên"],
  ];
  const w = (CW - 0.6) / 3;
  cards.forEach(([name, formula, value, note, meaning], i) => {
    const x = X0 + i * (w + 0.3);
    panel(s, x, 2.6, w, 3.55);
    text(s, name, { x: x + 0.3, y: 2.8, w: w - 0.6, h: 0.45, fontSize: 22, bold: true, color: C.text2, fontFace: HEAD });
    text(s, formula, { x: x + 0.3, y: 3.3, w: w - 0.6, h: 0.4, fontSize: 15 });
    text(s, value, { x: x + 0.3, y: 3.85, w: w - 0.6, h: 0.75, fontSize: 40, bold: true, color: C.accent1, fontFace: HEAD });
    text(s, note, { x: x + 0.3, y: 4.65, w: w - 0.6, h: 0.35, fontSize: 14, color: MUTED });
    text(s, meaning, { x: x + 0.3, y: 5.2, w: w - 0.6, h: 1.2, fontSize: 15 });
  });
}
{
  const s = newSlide({
    title: "Ba thuật toán khai phá tập mục phổ biến", speaker: DECK.speakers.cong, seconds: 40,
    notes: `Để sinh luật, trước hết phải tìm các tập mục phổ biến. Apriori sinh ứng viên theo từng độ dài và quét lại dữ liệu ở mỗi mức, đơn giản nhưng tốn bộ nhớ khi ngưỡng thấp. FP-Growth nén giao dịch vào cây FP-tree rồi khai phá đệ quy, không cần sinh ứng viên. ECLAT lưu mỗi tập mục bằng tập mã giao dịch và tìm theo chiều sâu bằng phép giao. Cả ba được nhóm tự cài đặt trên cùng đầu vào và cho kết quả trùng với thư viện mlxtend ở mọi ngưỡng, nên so sánh thời gian và bộ nhớ ở phần thực nghiệm là công bằng.`,
  });
  const algos = [
    ["Apriori", "Agrawal và Srikant, 1994", "Sinh ứng viên theo từng độ dài, quét lại dữ liệu ở mỗi mức; tỉa ứng viên nhờ tính chất phản đơn điệu", "Đơn giản, dễ kiểm chứng", "Nhiều ứng viên, tốn bộ nhớ khi ngưỡng thấp"],
    ["FP-Growth", "Han, Pei và Yin, 2000", "Nén giao dịch vào cây FP-tree, khai phá đệ quy trên cây điều kiện, không sinh ứng viên", "Nhanh khi có nhiều tập mục", "Tốn chi phí dựng cây khi ngưỡng cao"],
    ["ECLAT", "Zaki, 2000", "Lưu mỗi tập mục bằng tập mã giao dịch (tidset), duyệt theo chiều sâu bằng phép giao", "Ít bộ nhớ nhất", "Chậm khi phải giao nhiều tidset"],
  ];
  const w = (CW - 0.6) / 3;
  algos.forEach(([name, cite, how, plus, minus], i) => {
    const x = X0 + i * (w + 0.3);
    panel(s, x, 1.55, w, 4.65);
    text(s, name, { x: x + 0.3, y: 1.75, w: w - 0.6, h: 0.5, fontSize: 24, bold: true, color: C.text2, fontFace: HEAD });
    text(s, cite, { x: x + 0.3, y: 2.25, w: w - 0.6, h: 0.32, fontSize: 13, color: MUTED });
    text(s, how, { x: x + 0.3, y: 2.75, w: w - 0.6, h: 1.65, fontSize: 15 });
    badge(s, x + 0.3, 4.55, 0.4, "+", C.accent1, 16);
    text(s, plus, { x: x + 0.85, y: 4.5, w: w - 1.15, h: 0.5, fontSize: 15, valign: "middle" });
    badge(s, x + 0.3, 5.3, 0.4, "−", C.accent2, 16);
    text(s, minus, { x: x + 0.85, y: 5.25, w: w - 1.15, h: 0.62, fontSize: 15, valign: "middle" });
  });
  text(s, "Cả ba được nhóm tự cài đặt trên cùng đầu vào (max_len = 3) và cho kết quả trùng với thư viện mlxtend ở mọi ngưỡng",
    { x: X0, y: 6.35, w: CW, h: 0.4, fontSize: 14, color: MUTED });
}
{
  const s = newSlide({
    title: "Đánh giá danh sách gợi ý Top-N", speaker: DECK.speakers.cong, seconds: 40,
    notes: `Chất lượng gợi ý được đo trên danh sách Top-N. Ví dụ bên trái: khách thật sự mua thêm một món, và món đó nằm ở vị trí thứ 5 trong 10 gợi ý. Precision@10 bằng 1 trên 10; Recall@10 bằng 1 vì đã tìm thấy món bị che; HitRate@10 bằng 1 vì có ít nhất một gợi ý đúng; NDCG@10 bằng 1 chia log cơ số 2 của 6, khoảng 0,387, vì món đúng nằm ở vị trí 5 chứ không phải vị trí 1. Kết quả là trung bình trên mọi truy vấn kiểm thử, lấy K bằng 10 làm mốc chính.`,
  });
  text(s, "Ví dụ: |H| = 1 món, gợi ý đúng nằm ở vị trí 5", { x: X0, y: 1.7, w: 5.6, h: 0.4, fontSize: 17, bold: true });
  for (let i = 0; i < 10; i++) {
    const x = X0 + i * 0.56;
    const hit = i === 4;
    panel(s, x, 2.35, 0.48, 0.75, hit ? C.accent1 : C.background2);
    text(s, String(i + 1), { x, y: 2.35, w: 0.48, h: 0.75, fontSize: 17, bold: hit, align: "center", valign: "middle", color: hit ? C.background1 : C.text1 });
  }
  text(s, "trúng", { x: X0 + 4 * 0.56 - 0.1, y: 3.18, w: 0.68, h: 0.3, fontSize: 14, bold: true, color: C.accent1, align: "center" });
  text(s, "Danh sách 10 gợi ý, xếp theo điểm giảm dần", { x: X0, y: 3.6, w: 5.6, h: 0.35, fontSize: 15, color: MUTED });
  panel(s, X0, 4.45, 5.55, 1.45);
  text(s, `Báo cáo lấy trung bình các độ đo trên ${S.data.eligible_test} truy vấn kiểm thử; K = 10 là mốc chính`,
    { x: X0 + 0.3, y: 4.45, w: 4.95, h: 1.45, fontSize: 16, valign: "middle" });
  table(s, ["Độ đo", "Ý nghĩa", "Ví dụ"], [
    ["Precision@K", "Tỷ lệ gợi ý đúng trong K gợi ý đầu", "1/10 = 0,1"],
    ["Recall@K", "Tỷ lệ sản phẩm bị che được tìm thấy", "1/1 = 1"],
    ["HitRate@K", "Có ít nhất một gợi ý đúng hay không", "1"],
    ["NDCG@K", "Thưởng nhiều hơn khi gợi ý đúng ở vị trí cao", "1/log₂(6) ≈ 0,387"],
  ], { x: 6.5, y: 1.6, w: 6.23, colW: [1.6, 3.0, 1.63], rowH: 0.75 });
}

// ======================================================================
section("Phương pháp đề xuất");
{
  const s = newSlide({
    title: "Kiến trúc hai giai đoạn", speaker: DECK.speakers.cuong, seconds: 30,
    notes: `Em xin trình bày phần phương pháp. Hệ thống chia thành hai giai đoạn. Giai đoạn ngoại tuyến chạy trong notebook Python: tiền xử lý dữ liệu Instacart, khai phá bằng FP-Growth, sinh luật, đánh giá và chọn cấu hình. Kết quả được xuất vào kho luật SQLite. Giai đoạn trực tuyến là dịch vụ Express: nạp cấu hình đang phục vụ thành chỉ mục ngược, nhận giỏ hàng qua API và trả gợi ý cho giao diện React. Nhờ tách hai giai đoạn, phần nặng chạy một lần, còn mỗi yêu cầu gợi ý chỉ là tra chỉ mục.`,
  });
  frame(s, X0, 1.5, 4.6, 5.25);
  text(s, "Ngoại tuyến · notebook Python", { x: X0 + 0.25, y: 1.6, w: 4.1, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
  ["Dữ liệu Instacart (6 tệp CSV)", "Tiền xử lý, chia train / validation / test", "Khai phá FP-Growth, sinh luật X → y", "Đánh giá E1–E8, chọn cấu hình phục vụ"].forEach((label, i) => {
    const y = 2.15 + i * 1.12;
    panel(s, X0 + 0.25, y, 4.1, 0.8);
    text(s, label, { x: X0 + 0.4, y, w: 3.8, h: 0.8, fontSize: 15, valign: "middle" });
    if (i < 3) arrow(s, X0 + 2.3, y + 0.82, X0 + 2.3, y + 1.1, { width: 1.5 });
  });
  s.addShape(pres.shapes.CAN, { x: 5.75, y: 3.15, w: 1.85, h: 1.75, fill: { color: C.accent1 }, line: { type: "none" } });
  text(s, [{ text: "Kho luật SQLite", options: { bold: true, breakLine: true } }, t("basketrec.db")], { x: 5.75, y: 3.45, w: 1.85, h: 1.35, fontSize: 15, color: C.background1, align: "center", valign: "middle" });
  arrow(s, 5.25, 4.05, 5.72, 4.05);
  arrow(s, 7.63, 4.05, 8.1, 4.05);
  frame(s, 8.13, 1.5, 4.6, 5.25);
  text(s, "Trực tuyến · Express và React", { x: 8.38, y: 1.6, w: 4.1, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
  ["Nạp cấu hình đang phục vụ thành chỉ mục ngược RuleIndex", "API /api/v1/recommend: lọc X ⊆ B, tính điểm, lấp đầy", "Giao diện React: giỏ hàng và khung “Thường được mua cùng”"].forEach((label, i) => {
    const y = 2.15 + i * 1.5;
    panel(s, 8.38, y, 4.1, 1.1);
    text(s, label, { x: 8.53, y, w: 3.8, h: 1.1, fontSize: 15, valign: "middle" });
    if (i < 2) arrow(s, 10.43, y + 1.12, 10.43, y + 1.48, { width: 1.5 });
  });
}
{
  const s = newSlide({
    title: "Dữ liệu Instacart và cách chia dữ liệu", speaker: DECK.speakers.cuong, seconds: 35,
    notes: `Nhóm dùng bộ dữ liệu Instacart gồm ${vi(EDA.n_orders)} đơn hàng của ${vi(EDA.n_users)} khách, ${vi(EDA.n_products)} sản phẩm, trung bình khoảng ${vi(EDA.avg_basket_prior, 1)} sản phẩm mỗi đơn. Nhóm lấy mẫu 100.000 đơn và chia theo mã đơn hàng: 70.000 đơn để khai phá, 10.000 đơn để chọn tham số và 20.000 đơn để kiểm thử. Sau khi chọn xong tham số, mô hình cuối được khai phá lại trên ${S.data.n_dev} đơn và kiểm thử đúng một lần, nên không có thông tin nào của tập kiểm thử lọt vào quá trình chọn.`,
  });
  [[vi(EDA.n_orders), "đơn hàng"], [vi(EDA.n_users), "khách hàng"], [vi(EDA.n_products), `sản phẩm, ${EDA.n_departments} ngành hàng`], [vi(EDA.avg_basket_prior, 1), "sản phẩm trung bình mỗi đơn"]].forEach(([v, l], i) => {
    stat(s, X0 + i * 3.08, 1.45, 2.9, v, l, { size: 34, labelSize: 15, labelH: 0.4 });
  });
  text(s, "Mẫu 100.000 đơn, chia theo mã đơn hàng (seed 42)", { x: X0, y: 3.15, w: CW, h: 0.4, fontSize: 17, bold: true });
  const parts = [["Train: 70.000 đơn", 0.7, C.accent1, C.background1], ["10.000", 0.1, C.accent3, C.text1], ["Test: 20.000 đơn", 0.2, C.accent2, C.background1]];
  let x = X0;
  parts.forEach(([label, share, fill, color]) => {
    const w = CW * share - 0.04;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 3.65, w, h: 0.7, fill: { color: fill }, line: { type: "none" } });
    text(s, label, { x, y: 3.65, w, h: 0.7, fontSize: 16, bold: true, align: "center", valign: "middle", color });
    x += w + 0.04;
  });
  text(s, "Validation", { x: X0 + CW * 0.7, y: 4.4, w: CW * 0.1, h: 0.3, fontSize: 13, color: MUTED, align: "center" });
  bullets(s, [
    [b("Chọn tham số: "), t("khai phá và tính độ phổ biến trên Train, đánh giá trên Validation")],
    [b("Mô hình cuối: "), t(`khai phá lại trên ${S.data.n_dev} đơn (Train ∪ Validation), kiểm thử một lần trên Test`)],
    [b("Tập hỗ trợ V: "), t("5.000 sản phẩm phổ biến nhất của dữ liệu khai phá")],
  ], { x: X0, y: 4.9, w: CW, h: 1.85, fontSize: 16, gap: 8 });
}
{
  const s = newSlide({
    title: "Che một phần giỏ hàng để đánh giá", speaker: DECK.speakers.cuong, seconds: 35,
    notes: `Để đánh giá ngoại tuyến, với mỗi đơn kiểm thử nhóm giữ các sản phẩm thuộc tập hỗ trợ, rồi che ngẫu nhiên 20% làm đáp án H; phần còn lại là giỏ quan sát B được gửi vào hệ thống. Hệ thống chỉ thấy B và phải đoán ra H. Seed cố định nên mọi phương pháp nhận đúng cùng các cặp B, H. Tập kiểm thử có ${S.data.eligible_test} truy vấn; trung bình mỗi truy vấn chỉ bị che 1,62 sản phẩm. Ngoài ra ${S.e4.oov_rate} lượt mua thuộc sản phẩm ngoài tập hỗ trợ, hệ thống không thể gợi ý các sản phẩm này.`,
  });
  text(s, "Với mỗi đơn kiểm thử T: giữ sản phẩm thuộc V (T′ = T ∩ V), che ngẫu nhiên 20% làm đáp án", { x: X0, y: 1.55, w: CW, h: 0.45, fontSize: 18 });
  for (let i = 0; i < 10; i++) {
    const hidden = i >= 8;
    const x = X0 + i * 1.12;
    panel(s, x, 2.3, 1.0, 0.8, hidden ? C.accent2 : C.background2);
    text(s, `y${i + 1}`, { x, y: 2.3, w: 1.0, h: 0.8, fontSize: 18, bold: true, align: "center", valign: "middle", color: hidden ? C.background1 : C.text1 });
  }
  text(s, "Giỏ quan sát B: gửi vào hệ thống", { x: X0, y: 3.2, w: 8.9, h: 0.4, fontSize: 16, bold: true, color: C.accent1, align: "center" });
  text(s, "Tập mục tiêu H: đáp án", { x: X0 + 8 * 1.12, y: 3.2, w: 2.3, h: 0.4, fontSize: 16, bold: true, color: C.accent2, align: "center" });
  panel(s, X0, 3.9, CW, 0.75);
  text(s, "|H| = max(1, ⌊0,2 · |T′|⌋), chỉ xét đơn có |T′| ≥ 2; seed cố định nên mọi phương pháp nhận cùng các cặp (B, H)",
    { x: X0 + 0.3, y: 3.9, w: CW - 0.6, h: 0.75, fontSize: 16, valign: "middle" });
  [[S.data.eligible_test, "truy vấn kiểm thử"], ["1,62", "sản phẩm bị che trung bình mỗi truy vấn"], [S.e4.oov_rate, "lượt mua ngoài tập hỗ trợ (OOV), không thể gợi ý"]].forEach(([v, l], i) => {
    stat(s, X0 + i * 4.1, 4.95, 3.8, v, l, { size: 36, labelSize: 15, labelH: 0.6 });
  });
}
{
  const s = newSlide({
    title: "Hàm điểm và cơ chế lai", speaker: DECK.speakers.cuong, seconds: 40,
    notes: `Với mỗi sản phẩm y, điểm bằng tổng trọng số của mọi luật có vế trái nằm trong giỏ và vế phải là y. Trọng số w của một luật là tích của ba thành phần: confidence; log cơ số 2 của 1 cộng lift, để ưu tiên liên kết mạnh nhưng không để luật hiếm có lift rất lớn lấn át; và log cơ số 10 của 1 cộng số đơn ủng hộ, để ưu tiên luật có nhiều bằng chứng. Hàm tổng có trọng số này được chọn trên tập kiểm định trong sáu hàm điểm của thí nghiệm E5. Cơ chế lai bảo đảm luôn trả đủ N gợi ý: lấy trước các sản phẩm điểm cao nhất từ luật, phần còn thiếu lấp bằng sản phẩm phổ biến nhất chưa có trong giỏ; nếu không có luật nào khớp thì toàn bộ danh sách là phổ biến.`,
  });
  panel(s, X0, 1.5, CW, 1.75);
  text(s, [
    t("score(y | B) = Σ w(r),  với mọi luật r = X → y mà X ⊆ B"),
  ], { x: X0 + 0.35, y: 1.65, w: CW - 0.7, h: 0.6, fontSize: 21, fontFace: HEAD, valign: "middle" });
  text(s, [t("w(r) = conf(r) × log"), sub("2"), t("(1 + lift(r)) × log"), sub("10"), t("(1 + σ(r))")],
    { x: X0 + 0.35, y: 2.4, w: CW - 0.7, h: 0.6, fontSize: 21, fontFace: HEAD, valign: "middle" });
  const parts = [
    [[b("conf(r)")], "xác suất có y khi giỏ đã có X"],
    [[b("log"), { text: "2", options: { bold: true, subscript: true } }, b("(1 + lift)")], "ưu tiên liên kết mạnh nhưng không để luật hiếm lấn át"],
    [[b("log"), { text: "10", options: { bold: true, subscript: true } }, b("(1 + σ)")], "ưu tiên luật có nhiều đơn hàng làm bằng chứng"],
  ];
  const w = (CW - 0.6) / 3;
  parts.forEach(([head, body], i) => {
    const x = X0 + i * (w + 0.3);
    frame(s, x, 3.45, w, 1.05, P.accent3);
    text(s, [...head.map((r, j) => (j === head.length - 1 ? { ...r, options: { ...r.options, breakLine: true } } : r)), t(body)],
      { x: x + 0.2, y: 3.45, w: w - 0.4, h: 1.05, fontSize: 15, valign: "middle" });
  });
  text(s, "Cơ chế lai: luôn trả đủ N gợi ý", { x: X0, y: 4.75, w: CW, h: 0.4, fontSize: 17, bold: true });
  for (let i = 0; i < 10; i++) {
    const rule = i < 4;
    const x = X0 + i * 1.12;
    panel(s, x, 5.25, 1.0, 0.65, rule ? C.accent1 : C.accent5);
    text(s, String(i + 1), { x, y: 5.25, w: 1.0, h: 0.65, fontSize: 16, bold: true, align: "center", valign: "middle", color: rule ? C.background1 : C.text1 });
  }
  text(s, "Từ luật: điểm cao nhất", { x: X0, y: 6.0, w: 4.36, h: 0.35, fontSize: 15, bold: true, color: C.accent1, align: "center" });
  text(s, "Phổ biến: sản phẩm bán chạy nhất chưa có trong giỏ", { x: X0 + 4 * 1.12, y: 6.0, w: 6.6, h: 0.35, fontSize: 15, bold: true, color: MUTED, align: "center" });
  text(s, "Không luật nào khớp: cả danh sách là phổ biến và đánh dấu fallback_used", { x: X0, y: 6.4, w: CW, h: 0.35, fontSize: 14, color: MUTED });
}
{
  const s = newSlide({
    title: "Chín thí nghiệm trả lời năm câu hỏi", speaker: DECK.speakers.cuong, seconds: 20,
    notes: `Chín thí nghiệm E1 đến E9 được thiết kế để trả lời năm câu hỏi nghiên cứu như bảng này. Toàn bộ tham số được chọn trên tập kiểm định; tập kiểm thử ${S.data.eligible_test} truy vấn chỉ dùng đúng một lần. Sau đây em trình bày các kết quả chính.`,
  });
  table(s, ["Câu hỏi", "Thí nghiệm", "Độ đo chính"], [
    ["RQ1", "E1 so sánh ba thuật toán · E2 mở rộng theo số giao dịch", "Thời gian, bộ nhớ đỉnh, số tập mục"],
    ["RQ2", "E3 lưới 35 cặp ngưỡng · E6 độ nhạy theo tập hỗ trợ", "Số luật, tỷ lệ truy vấn kích hoạt luật, độ bao phủ"],
    ["RQ3", "E4 so sánh năm phương pháp · E5 sáu hàm điểm · E7 năm seed", "Precision, Recall, HitRate, NDCG@10; bootstrap 95%"],
    ["RQ4", "E9 độ trễ API tuần tự và đồng thời", "p50, p95, p99, thông lượng, tỷ lệ lỗi"],
    ["RQ5", "E8 phân tích theo kích thước giỏ, ngành hàng, độ phổ biến", "Tỷ lệ dự phòng, OOV, chỉ số theo nhóm"],
  ].map((r) => r.map((c, j) => (j === 0 ? { text: c, options: { bold: true, color: P.accent1 } } : c))), { x: X0, y: 1.6, w: CW, colW: [1.4, 5.8, 4.93], rowH: 0.78 });
  text(s, `Tham số chọn trên tập kiểm định; tập kiểm thử ${S.data.eligible_test} truy vấn dùng đúng một lần`, { x: X0, y: 6.4, w: CW, h: 0.35, fontSize: 14, color: MUTED });
}

// ======================================================================
section("Kết quả thực nghiệm");
{
  const L = S.e1.lowest;
  const s = newSlide({
    title: "E1: FP-Growth nhanh nhất ở ngưỡng thấp", speaker: DECK.speakers.cuong, seconds: 40,
    notes: `Thí nghiệm E1 so sánh ba thuật toán trên ${S.data.n_dev} đơn. Ở ngưỡng thấp nhất ${L.support}, với ${L.n_itemsets} tập mục phổ biến, FP-Growth chạy ${L.fpgrowth_s} giây, nhanh hơn Apriori ${L.speedup_fpgrowth} lần và dùng ít bộ nhớ hơn ${L.memratio_fpgrowth} lần. ECLAT ít bộ nhớ nhất nhưng chậm nhất vì phải giao tập mã giao dịch của rất nhiều ứng viên. Khi ngưỡng tăng lên ${S.e1.highest.support}, chỉ còn ${S.e1.highest.n_itemsets} tập mục và ECLAT lại nhanh nhất. Vậy ưu thế phụ thuộc ngưỡng; hệ thống gợi ý cần ngưỡng thấp nên nhóm chọn FP-Growth. Thí nghiệm E2 cho thấy thời gian cả ba tăng gần tuyến tính theo số giao dịch.`,
  });
  text(s, `min_support = ${L.support} · ${S.data.n_dev} đơn · ${L.n_itemsets} tập mục phổ biến · trung vị các lần chạy`, { x: X0, y: 1.45, w: CW, h: 0.38, fontSize: 15, color: MUTED });
  const algoColor = { apriori: P.accent4, fpgrowth: P.accent1, eclat: P.accent6 };
  const algoName = { apriori: "Apriori", fpgrowth: "FP-Growth", eclat: "ECLAT" };
  const byTime = ["fpgrowth", "apriori", "eclat"];
  barChart(s, { x: X0, y: 1.95, w: 4.1, h: 3.75, title: "Thời gian chạy",
    labels: byTime.map((a) => `${algoName[a]}  ${vi(e1[a].median_s, 2)} s`), values: byTime.map((a) => Number(e1[a].median_s)), colors: byTime.map((a) => algoColor[a]) });
  const byMem = ["eclat", "fpgrowth", "apriori"];
  barChart(s, { x: 4.95, y: 1.95, w: 4.1, h: 3.75, title: "Bộ nhớ đỉnh",
    labels: byMem.map((a) => `${algoName[a]}  ${vi(e1[a].peak_mb, 1)} MB`), values: byMem.map((a) => Number(e1[a].peak_mb)), colors: byMem.map((a) => algoColor[a]) });
  panel(s, 9.3, 1.95, 3.43, 3.75);
  stat(s, 9.55, 2.1, 3.0, `${L.speedup_fpgrowth}×`, `FP-Growth nhanh hơn Apriori, ít bộ nhớ hơn ${L.memratio_fpgrowth} lần`, { size: 40, labelH: 0.8 });
  text(s, `Ở ngưỡng ${S.e1.highest.support} (${S.e1.highest.n_itemsets} tập mục), ECLAT nhanh nhất: ${S.e1.highest.eclat_s} s`, { x: 9.55, y: 3.85, w: 3.0, h: 0.8, fontSize: 15 });
  text(s, "E2: thời gian tăng gần tuyến tính theo số giao dịch", { x: 9.55, y: 4.75, w: 3.0, h: 0.8, fontSize: 15 });
  text(s, "Ưu thế phụ thuộc ngưỡng; hệ thống cần ngưỡng thấp nên chọn FP-Growth", { x: X0, y: 6.0, w: CW, h: 0.45, fontSize: 18, bold: true, color: C.text2 });
}
{
  const s = newSlide({
    title: "E3: ngưỡng support quyết định số luật", speaker: DECK.speakers.cuong, seconds: 35,
    notes: `Thí nghiệm E3 quét lưới 35 cặp ngưỡng trên tập kiểm định. Bảng bên trái giữ min_confidence bằng 0,01 và thay đổi min_support. Lưới của bản báo cáo trước bắt đầu từ 0,01: chỉ có vài chục luật, dưới một nửa số truy vấn kích hoạt được luật, nên kết quả gần như trùng Top-Popular; từ 0,03 trở lên không còn luật nào. Hạ min_support xuống 0,0005 cho khoảng mười lăm nghìn luật và hơn 90% truy vấn kích hoạt luật. Mô hình cuối khai phá lại trên ${S.data.n_dev} đơn có ${S.rules.n_rules} luật, kích hoạt luật cho ${S.e4.rule_hit_rate} truy vấn kiểm thử. Ngưỡng confidence ảnh hưởng ít hơn nhiều, vì luật có confidence thấp chỉ nhận trọng số nhỏ trong hàm điểm.`,
  });
  const rows = E3.map((r) => {
    const sel = Number(r.min_support) === fromVi(S.sel.min_support);
    const cells = [vi(r.min_support, String(r.min_support).split(".")[1].length), vi(r.n_rules), pct(r.RuleHitRate), vi(r["NDCG@10"], 4)];
    return sel ? cells.map((c) => hl(c)) : cells;
  });
  table(s, ["min_support", "Số luật", "Truy vấn kích hoạt luật", "NDCG@10"], rows, { x: X0, y: 1.55, w: 7.3, colW: [1.7, 1.6, 2.4, 1.6], rowH: 0.52, align: "center" });
  text(s, `Tập kiểm định ${S.sel.n_valid_queries} truy vấn, min_confidence = ${S.sel.min_confidence}; Top-Popular đạt NDCG@10 = ${S.sel.valid_toppop}`,
    { x: X0, y: 5.85, w: 7.3, h: 0.6, fontSize: 13, color: MUTED });
  stat(s, 8.4, 1.45, 4.33, `${S.export["fp_0.01_0.1"].n_rules} luật`, "Cấu hình của bản báo cáo trước (0,01; 0,1): gần như trùng Top-Popular", { color: C.accent4, size: 36, labelH: 0.6 });
  stat(s, 8.4, 3.15, 4.33, `${S.rules.n_rules} luật`, `Cấu hình chọn (${S.sel.min_support}; ${S.sel.min_confidence}), khai phá lại trên ${S.data.n_dev} đơn`, { size: 36, labelH: 0.6 });
  stat(s, 8.4, 4.85, 4.33, S.e4.rule_hit_rate, "truy vấn kiểm thử kích hoạt ít nhất một luật", { size: 36, labelH: 0.6 });
}
{
  const s = newSlide({
    title: `E4: Luật + lai vượt Top-Popular ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative}`, speaker: DECK.speakers.cuong, seconds: 50,
    notes: `Đây là kết quả chính. Trên ${S.e4.n_test_queries} truy vấn kiểm thử, Luật + lai đạt NDCG@10 bằng ${S.e4.hybrid.ndcg10} và HitRate@10 bằng ${S.e4.hybrid.hr10}, cao hơn Top-Popular ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} về NDCG@10 và ${S.e4_bootstrap.hybrid_vs_toppop.hr.relative} về HitRate@10. Bootstrap ghép cặp 10.000 lần cho khoảng tin cậy 95% của chênh lệch NDCG@10 là từ ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.low} đến ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.high}, không chứa 0, nên khác biệt có ý nghĩa thống kê. Cơ chế lai cũng tốt hơn luật thuần. Tuy nhiên, Item-kNN đạt ${S.e4.knn.ndcg10}, cao hơn Luật + lai ${S.e4_bootstrap.hybrid_vs_knn.ndcg.relative.replace("−", "")}; nhóm sẽ phân tích nguyên nhân và đánh đổi ở các slide sau.`,
  });
  const order = ["hybrid", "pure", "knn", "toppop", "random"];
  const name = { hybrid: "Luật + lai", pure: "Luật thuần", knn: "Item-kNN", toppop: "Top-Popular", random: "Random" };
  const color = { hybrid: P.accent1, pure: P.accent3, knn: P.accent6, toppop: P.accent4, random: P.accent5 };
  barChart(s, { x: X0, y: 1.5, w: 4.2, h: 4.2, title: "NDCG@10",
    labels: order.map((m) => `${name[m]}  ${S.e4[m].ndcg10}`), values: order.map((m) => fromVi(S.e4[m].ndcg10)), colors: order.map((m) => color[m]) });
  barChart(s, { x: 5.0, y: 1.5, w: 4.2, h: 4.2, title: "HitRate@10",
    labels: order.map((m) => `${name[m]}  ${S.e4[m].hr10}`), values: order.map((m) => fromVi(S.e4[m].hr10)), colors: order.map((m) => color[m]) });
  const bt = S.e4_bootstrap;
  panel(s, 9.45, 1.55, 3.28, 2.45);
  stat(s, 9.7, 1.65, 2.85, `+${bt.hybrid_vs_toppop.ndcg.relative}`, "NDCG@10 so với Top-Popular", { size: 40, labelH: 0.35 });
  text(s, `Khoảng tin cậy 95% của chênh lệch: [${bt.hybrid_vs_toppop.ndcg.low}; ${bt.hybrid_vs_toppop.ndcg.high}]`, { x: 9.7, y: 2.95, w: 2.85, h: 0.9, fontSize: 14, color: MUTED });
  panel(s, 9.45, 4.2, 3.28, 1.5);
  stat(s, 9.7, 4.25, 2.85, bt.hybrid_vs_knn.ndcg.relative, "so với Item-kNN, cũng có ý nghĩa thống kê", { color: C.accent6, size: 32, labelSize: 14, labelH: 0.55 });
  text(s, `${S.e4.n_test_queries} truy vấn kiểm thử · bootstrap ghép cặp 10.000 lần · K = 10`, { x: X0, y: 6.0, w: CW, h: 0.4, fontSize: 14, color: MUTED });
}
{
  const s = newSlide({
    title: "Đọc đúng ý nghĩa các con số", speaker: DECK.speakers.cuong, seconds: 45,
    notes: `Các con số như Precision@10 bằng ${S.e4.hybrid.p10} hay NDCG@10 bằng ${S.e4.hybrid.ndcg10} thoạt nhìn có vẻ thấp, nhưng cần đọc đúng giao thức. Mỗi truy vấn chỉ bị che 20% giỏ hàng, trung bình 1,62 sản phẩm, 65,1% truy vấn chỉ che một món. Khi chỉ có một món đúng, 10 gợi ý trúng tối đa một, nên trần lý thuyết của Precision@10 trên tập kiểm thử chỉ là 0,162; Luật + lai đạt khoảng 12% mức trần đó. Mỗi lần chọn, hệ thống phải chọn trong toàn bộ 5.000 sản phẩm, không lấy mẫu tập ứng viên nhỏ. HitRate@10 bằng ${S.e4.hybrid.hr10} nghĩa là cứ khoảng 5,5 giỏ thì có một giỏ được gợi ý đúng món khách thật sự mua. Vì vậy mức tăng ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} NDCG@10 trên ${S.e4.n_test_queries} truy vấn là cải thiện đáng kể.`,
  });
  const cols = [
    ["1,62", "sản phẩm bị che trung bình mỗi truy vấn; 65,1% truy vấn chỉ che 1 món"],
    ["0,162", "mức trần của Precision@10: 10 gợi ý chỉ trúng được tối đa |H| món"],
    ["12%", `Precision@10 = ${S.e4.hybrid.p10} của Luật + lai so với mức trần`],
    ["5.000", "sản phẩm ứng viên cho mỗi lần chọn, không lấy mẫu tập ứng viên nhỏ"],
  ];
  cols.forEach(([v, l], i) => stat(s, X0 + i * 3.08, 1.5, 2.85, v, l, { size: 44, labelH: 1.1 }));
  panel(s, X0, 3.95, CW, 2.4);
  bullets(s, [
    [b(`HitRate@10 = ${S.e4.hybrid.hr10}: `), t("cứ khoảng 5,5 giỏ hàng thì có 1 giỏ được gợi ý đúng món khách thật sự mua")],
    [b(`+${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} NDCG@10`), t(` so với Top-Popular trên ${S.e4.n_test_queries} truy vấn: cải thiện có ý nghĩa thống kê`)],
  ], { x: X0 + 0.35, y: 4.05, w: CW - 0.7, h: 2.2, fontSize: 20, gap: 18, valign: "middle" });
}
{
  const s = newSlide({
    title: "E5–E7: hàm điểm và độ ổn định", speaker: DECK.speakers.cuong, seconds: 30,
    notes: `Thí nghiệm E5 so sánh sáu hàm điểm. Tổng có trọng số tốt nhất trên cả tập kiểm định và tập kiểm thử, đạt ${S.e5.weighted_sum.test}; dùng riêng lift kém nhất, chỉ ${S.e5.lift.test}, vì lift ưu tiên các luật hiếm. Thí nghiệm E7 lặp lại toàn bộ quy trình với năm seed lấy mẫu khác nhau: Luật + lai vượt Top-Popular có ý nghĩa ở cả ${S.e7.n_significant} trên ${S.e7.n_seeds} seed, chênh lệch NDCG@10 là ${S.e7.diff_ndcg}. Thí nghiệm E6 cho thấy mở rộng tập hỗ trợ làm giảm tỷ lệ sản phẩm ngoài tập hỗ trợ, nhưng mục tiêu khó đoán hơn nên NDCG giảm.`,
  });
  const label = { weighted_sum: "Σ w(r), tổng có trọng số", weighted_max: "max w(r)", conf: "Chỉ confidence", noisy_or: "Noisy-OR", conf_lift: "confidence × lift", lift: "Chỉ lift" };
  const rows = [...E5].sort((a, b2) => Number(b2["test_NDCG@10"]) - Number(a["test_NDCG@10"]));
  barChart(s, { x: X0, y: 1.5, w: 6.7, h: 4.9, title: "E5: NDCG@10 trên tập kiểm thử theo hàm điểm",
    labels: rows.map((r) => `${label[r.scoring]}  ${vi(r["test_NDCG@10"], 4)}`), values: rows.map((r) => Number(r["test_NDCG@10"])),
    colors: rows.map((r) => (r.scoring === "weighted_sum" ? P.accent1 : P.accent4)) });
  stat(s, 7.75, 1.55, 4.98, `${S.e7.n_significant}/${S.e7.n_seeds} seed`, `E7: Luật + lai vượt Top-Popular có ý nghĩa ở mọi lần lấy mẫu lại; chênh lệch NDCG@10 = ${S.e7.diff_ndcg}`, { size: 40, labelH: 1.0 });
  stat(s, 7.75, 3.95, 4.98, `${S.e6.m1000_len3.oov} → ${S.e6.m10000_len3.oov}`, "E6: tăng tập hỗ trợ từ 1.000 lên 10.000 sản phẩm làm giảm OOV nhưng mục tiêu khó đoán hơn; max_len 3 gần như không khác max_len 2",
    { color: C.accent6, size: 32, labelH: 1.3 });
}
{
  const s = newSlide({
    title: "Hai tình huống minh họa cơ chế và giới hạn", speaker: DECK.speakers.cuong, seconds: 40,
    notes: `Hai ví dụ từ tập kiểm thử minh họa cơ chế và giới hạn của phương pháp. Bên trái, giỏ có chuối, xà lách, cà chua và kem sữa hữu cơ; chuỗi luật giữa các sản phẩm tươi đưa đúng mục tiêu Organic Raspberries vào vị trí thứ 5, cả năm gợi ý đều từ luật. Bên phải, giỏ gồm ba loại nước vitamin ít phổ biến và mục tiêu là Zero Vitamin Water, một sản phẩm đuôi dài. Không có luật nào vượt ngưỡng support chung, nên danh sách lấy hoàn toàn từ sản phẩm phổ biến và trượt; trong khi Item-kNN, vốn dùng cả các cặp đồng xuất hiện hiếm, xếp đúng mục tiêu ở vị trí thứ 4. Đây chính là giới hạn của ngưỡng support toàn cục.`,
  });
  const cases = [
    { tag: "Trúng nhờ luật", fill: C.accent1, basket: "Bag of Organic Bananas, Organic Romaine, Roma Tomato, Organic Half & Half", target: "Organic Raspberries",
      top: ["Organic Hass Avocado", "Organic Strawberries", "Banana", "Organic Baby Spinach", "Organic Raspberries"], rule: true, hit: 4,
      outcome: "Chuỗi luật giữa các sản phẩm tươi đưa đúng mục tiêu vào vị trí 5" },
    { tag: "Mục tiêu thuộc hàng đuôi dài", fill: C.accent2, basket: "Energy Tropical Citrus Vitamin Water Drink, VitaminWater Zero™ XXX Acai Blueberry Pomegranate, Zero Rise Orange", target: "Zero Vitamin Water",
      top: ["Banana", "Bag of Organic Bananas", "Organic Strawberries", "Organic Baby Spinach", "Organic Hass Avocado"], rule: false, hit: -1,
      outcome: "Không luật nào vượt ngưỡng support chung nên cả danh sách là phổ biến; Item-kNN xếp đúng mục tiêu ở vị trí 4" },
  ];
  const w = (CW - 0.3) / 2;
  cases.forEach((c, i) => {
    const x = X0 + i * (w + 0.3);
    const y = 1.5;
    panel(s, x, y, w, 5.3);
    panel(s, x + 0.25, y + 0.2, Math.min(w - 0.5, c.tag.length * 0.12 + 0.5), 0.42, c.fill);
    text(s, c.tag, { x: x + 0.25, y: y + 0.2, w: Math.min(w - 0.5, c.tag.length * 0.12 + 0.5), h: 0.42, fontSize: 15, bold: true, color: C.background1, align: "center", valign: "middle" });
    text(s, "Giỏ quan sát B", { x: x + 0.25, y: y + 0.8, w: w - 0.5, h: 0.28, fontSize: 13, bold: true, color: MUTED });
    text(s, c.basket, { x: x + 0.25, y: y + 1.08, w: w - 0.5, h: 0.62, fontSize: 14 });
    text(s, [b("Mục tiêu H: "), t(c.target)], { x: x + 0.25, y: y + 1.8, w: w - 0.5, h: 0.32, fontSize: 15 });
    text(s, "5 gợi ý đầu của Luật + lai", { x: x + 0.25, y: y + 2.25, w: w - 0.5, h: 0.28, fontSize: 13, bold: true, color: MUTED });
    c.top.forEach((name, j) => {
      const ry = y + 2.58 + j * 0.34;
      const hit = j === c.hit;
      text(s, `${j + 1}. ${name}`, { x: x + 0.25, y: ry, w: w - 2.0, h: 0.32, fontSize: 14, bold: hit, color: hit ? C.accent1 : C.text1 });
      text(s, hit ? "luật · trúng" : c.rule ? "luật" : "phổ biến", { x: x + w - 1.75, y: ry, w: 1.5, h: 0.32, fontSize: 13, bold: hit, color: hit ? C.accent1 : MUTED, align: "right" });
    });
    text(s, c.outcome, { x: x + 0.25, y: y + 4.42, w: w - 0.5, h: 0.75, fontSize: 14, bold: true, color: C.text2 });
  });
}
{
  const s = newSlide({
    title: "Gợi ý từ luật thiên về sản phẩm phổ biến", speaker: DECK.speakers.cuong, seconds: 30,
    notes: `Phân tích theo độ phổ biến cho thấy gợi ý từ luật tập trung vào nhóm sản phẩm bán chạy. Độ bao phủ danh mục của Luật + lai chỉ ${S.e4.hybrid.coverage}, trong khi Item-kNN là ${S.e4.knn.coverage}; hệ số Gini là ${S.e8.gini.hybrid} so với ${S.e8.gini.knn}. Với 100 sản phẩm phổ biến nhất, luật trúng tốt nhất; nhưng với nhóm hạng 1.001 đến 5.000, luật gần như không trúng, còn Item-kNN vẫn trúng khoảng 5%. Nguyên nhân là một ngưỡng support chung cho mọi sản phẩm.`,
  });
  text(s, "Độ bao phủ danh mục (Coverage@10)", { x: X0, y: 1.5, w: 4.8, h: 0.35, fontSize: 15, bold: true, color: MUTED });
  stat(s, X0, 1.85, 2.3, S.e4.hybrid.coverage, "Luật + lai", { size: 40, labelH: 0.35 });
  stat(s, X0 + 2.5, 1.85, 2.3, S.e4.knn.coverage, "Item-kNN", { color: C.accent6, size: 40, labelH: 0.35 });
  text(s, "Gini@10 (càng gần 1 càng tập trung)", { x: X0, y: 3.4, w: 4.8, h: 0.35, fontSize: 15, bold: true, color: MUTED });
  stat(s, X0, 3.75, 2.3, S.e8.gini.hybrid, "Luật + lai", { size: 40, labelH: 0.35 });
  stat(s, X0 + 2.5, 3.75, 2.3, S.e8.gini.knn, "Item-kNN", { color: C.accent6, size: 40, labelH: 0.35 });
  const tiers = [["Hạng 1–100", "Hạng 1–100 (8.230 mục tiêu)"], ["Hạng 101–1.000", "Hạng 101–1.000 (11.225)"], ["Hạng 1.001–5.000", "Hạng 1.001–5.000 (10.100)"]];
  table(s, ["Nhóm độ phổ biến", "Top-Popular", "Item-kNN", "Luật + lai"],
    tiers.map(([key, label]) => [label, pct(E8POP["Top-Popular"][key]), pct(E8POP["Item-kNN"][key]), hl(pct(E8POP["Luật + lai"][key]), { fill: { color: P.lt2 } })]),
    { x: 5.8, y: 1.55, w: 6.93, colW: [2.9, 1.35, 1.34, 1.34], rowH: 0.7, align: "center" });
  text(s, "Tỷ lệ mục tiêu nằm trong 10 gợi ý đầu, theo hạng tần suất của sản phẩm mục tiêu", { x: 5.8, y: 4.45, w: 6.93, h: 0.6, fontSize: 13, color: MUTED });
  panel(s, X0, 5.55, CW, 0.95);
  text(s, "Nguyên nhân: một ngưỡng support chung cho mọi sản phẩm nên liên kết giữa các sản phẩm ít phổ biến không thành luật",
    { x: X0 + 0.3, y: 5.55, w: CW - 0.6, h: 0.95, fontSize: 17, bold: true, color: C.text2, valign: "middle" });
}
{
  const s = newSlide({
    title: "Luật kết hợp và Item-kNN: một sự đánh đổi", speaker: DECK.speakers.cuong, seconds: 40,
    notes: `Tổng hợp lại, luật kết hợp và Item-kNN phù hợp với hai mục đích khác nhau. Item-kNN có chất lượng xếp hạng cao hơn và phủ rộng hơn vì dùng mọi cặp đồng xuất hiện, nhưng điểm cosine khó giải thích cho khách. Luật + lai thấp hơn ${S.e4_bootstrap.hybrid_vs_knn.ndcg.relative.replace("−", "")} về NDCG@10, đổi lại mỗi gợi ý có lời giải thích tường minh "vì giỏ có X nên gợi ý Y" kèm support, confidence, lift; người quản lý cũng đọc được luật để thiết kế combo, khuyến mãi. Đây là một phát hiện của khóa luận và là cơ sở cho hướng kết hợp: Item-kNN xếp hạng, luật giải thích. Em xin chuyển lời cho bạn Công trình bày phần hệ thống.`,
  });
  const head = (label, color) => ({ text: label, options: { bold: true, color: P.lt1, fill: { color } } });
  const rows = [
    ["Chất lượng xếp hạng", `NDCG@10 = ${S.e4.hybrid.ndcg10}`, `NDCG@10 = ${S.e4.knn.ndcg10}`],
    ["Độ bao phủ danh mục", S.e4.hybrid.coverage, S.e4.knn.coverage],
    ["Lời giải thích", "“Vì giỏ có X → gợi ý Y” kèm support, confidence, lift", "Điểm cosine giữa sản phẩm, khó giải thích cho khách"],
    ["Dữ liệu sử dụng", "Chỉ tập mục vượt ngưỡng support", "Mọi cặp sản phẩm cùng xuất hiện, kể cả cặp hiếm"],
    ["Giá trị cho cửa hàng", "Luật đọc được để thiết kế combo, khuyến mãi", "Danh sách gợi ý đa dạng hơn"],
  ].map((r, i) => r.map((c, j) => ({ text: c, options: { bold: j === 0, fill: { color: i % 2 ? P.lt1 : P.lt2 } } })));
  s.addTable([[head("Tiêu chí", P.dk2), head("Luật + lai", P.accent1), head("Item-kNN", P.accent6)], ...rows], {
    x: X0, y: 1.5, w: CW, colW: [2.75, 4.69, 4.69], rowH: 0.72, fontSize: 15, color: P.dk1, fontFace: BODY, valign: "middle",
    margin: [0.06, 0.12, 0.06, 0.12], border: { type: "solid", pt: 0.75, color: P.accent5 },
  });
  panel(s, X0, 6.0, CW, 0.75);
  text(s, "Hướng tiếp theo: Item-kNN xếp hạng, luật giải thích những gợi ý có luật tương ứng", { x: X0 + 0.3, y: 6.0, w: CW - 0.6, h: 0.75, fontSize: 17, bold: true, color: C.text2, valign: "middle" });
}

// ======================================================================
section("Hệ thống BasketRec");
{
  const s = newSlide({
    title: "Hệ thống BasketRec trong một container", speaker: DECK.speakers.cong, seconds: 35,
    notes: `Em xin trình bày phần hệ thống. Toàn bộ BasketRec chạy trong một container Docker. Express 5 vừa phục vụ giao diện React đã build, vừa cung cấp các API gợi ý, tra cứu sản phẩm, luật và cấu hình, kèm trang tài liệu Swagger; mọi đầu vào được kiểm tra bằng Zod. Khi khởi động, dịch vụ đọc kho luật SQLite ở chế độ chỉ đọc và dựng chỉ mục ngược trong bộ nhớ. Docker kiểm tra sức khỏe dịch vụ mỗi 30 giây. Trên máy khác chỉ cần một lệnh docker run là chạy được.`,
  });
  panel(s, X0, 2.3, 3.0, 2.6);
  text(s, [{ text: "Trình duyệt", options: { bold: true, breakLine: true, fontSize: 18 } }, t("Cửa hàng, giỏ hàng, trang quản trị (React 19, Vite)")],
    { x: X0 + 0.25, y: 2.3, w: 2.5, h: 2.6, fontSize: 15, valign: "middle" });
  text(s, "HTTP, JSON", { x: 3.65, y: 3.15, w: 0.7, h: 0.3, fontSize: 12, color: MUTED, align: "center" });
  arrow(s, 3.65, 3.6, 4.35, 3.6, { both: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 4.4, y: 1.5, w: 8.33, h: 4.85, rectRadius: 0.06, fill: { type: "none" }, line: { color: P.dk2, width: 1.5, dashType: "dash" } });
  text(s, "Docker container · node:24 bookworm-slim", { x: 4.65, y: 1.6, w: 7.8, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
  panel(s, 4.65, 2.15, 4.2, 3.4, C.accent1);
  text(s, [
    { text: "Express 5", options: { bold: true, fontSize: 19, breakLine: true } },
    { text: "Phục vụ giao diện đã build", options: { bullet: { indent: 14 }, breakLine: true } },
    { text: "/api/v1/recommend, products, rules, configs", options: { bullet: { indent: 14 }, breakLine: true } },
    { text: "Tài liệu API Swagger", options: { bullet: { indent: 14 }, breakLine: true } },
    { text: "Kiểm tra đầu vào bằng Zod", options: { bullet: { indent: 14 } } },
  ], { x: 4.9, y: 2.3, w: 3.8, h: 3.1, fontSize: 16, color: C.background1, paraSpaceAfter: 8, valign: "middle" });
  arrow(s, 8.87, 2.8, 9.18, 2.8);
  panel(s, 9.2, 2.15, 3.28, 1.35);
  text(s, [{ text: "RuleIndex", options: { bold: true, breakLine: true } }, t("chỉ mục ngược luật trong bộ nhớ")], { x: 9.4, y: 2.15, w: 2.9, h: 1.35, fontSize: 15, valign: "middle" });
  arrow(s, 10.84, 3.52, 10.84, 3.82);
  s.addShape(pres.shapes.CAN, { x: 9.2, y: 3.85, w: 3.28, h: 1.7, fill: { color: C.accent3 }, line: { type: "none" } });
  text(s, [{ text: "basketrec.db", options: { bold: true, breakLine: true } }, t("SQLite chỉ đọc, 3 cấu hình luật")], { x: 9.3, y: 4.15, w: 3.08, h: 1.3, fontSize: 15, align: "center", valign: "middle" });
  text(s, "HEALTHCHECK gọi /api/v1/health mỗi 30 giây · chạy bằng người dùng node, không dùng root", { x: 4.65, y: 5.7, w: 7.85, h: 0.4, fontSize: 14, color: MUTED });
  text(s, "docker run -p 8080:8080 basketrec-web:1.0.0", { x: X0, y: 6.5, w: CW, h: 0.35, fontSize: 14, fontFace: MONO, color: C.text2 });
}
{
  const s = newSlide({
    title: "API gợi ý và đối chiếu với notebook", speaker: DECK.speakers.cong, seconds: 30,
    notes: `Đây là một lời gọi API thật: gửi giỏ gồm Organic Raspberries và Organic Hass Avocado, dịch vụ trả Bag of Organic Bananas đứng đầu, nguồn là luật, kèm luật bằng chứng với support, confidence và lift. Để bảo đảm dịch vụ web cài đặt đúng thuật toán của notebook, nhóm đối chiếu trên 300 giỏ thật của tập kiểm thử: cùng tập sản phẩm, cùng nguồn và điểm sai khác dưới 10 mũ trừ 9. Các đầu vào sai được trả mã lỗi rõ ràng thay vì làm dịch vụ dừng.`,
  });
  panel(s, X0, 1.5, 6.55, 5.25, "F3F5F4");
  text(s, [
    'POST /api/v1/recommend',
    '{ "cart_items": [27966, 47209], "top_n": 10 }',
    '',
    '200 OK',
    '{ "recommendations": [',
    '    { "product_id": 13176,',
    '      "name": "Bag of Organic Bananas",',
    '      "score": 5.41, "source": "rule",',
    '      "evidence": {',
    '        "antecedent": [27966, 47209],',
    '        "support_count": 275,',
    '        "confidence": 0.411, "lift": 3.52 } },',
    '    ... ],',
    '  "fallback_used": false,',
    '  "config_id": "fp_0.0005_0.01",',
    '  "unknown_items": [] }',
  ].map((line, i, all) => ({ text: line || " ", options: { breakLine: i < all.length - 1, bold: i === 0 || i === 3 } })),
  { x: X0 + 0.3, y: 1.7, w: 6.0, h: 4.9, fontSize: 13, fontFace: MONO });
  stat(s, 7.55, 1.5, 5.18, "300 giỏ", "giỏ hàng thật của tập kiểm thử: API và notebook cho cùng sản phẩm, nguồn và điểm (sai khác dưới 10⁻⁹)", { size: 40, labelH: 0.95 });
  text(s, "Xử lý đầu vào sai", { x: 7.55, y: 3.45, w: 5.18, h: 0.35, fontSize: 15, bold: true, color: MUTED });
  bullets(s, [
    [b("Mã sản phẩm lạ: "), t("bỏ qua, trả lại trong unknown_items")],
    [b("Sai kiểu, quá 100 mã, top_n ngoài khoảng: "), t("HTTP 422")],
    [b("Thân JSON hỏng: "), t("HTTP 400; sai Content-Type: HTTP 415")],
  ], { x: 7.55, y: 3.85, w: 5.18, h: 2.5, fontSize: 16, gap: 10 });
}
{
  const s = newSlide({
    title: "Cửa hàng mô phỏng và khung gợi ý", speaker: DECK.speakers.cong, seconds: 30,
    notes: `Giao diện mô phỏng một trang mua sắm. Khi khách thêm sản phẩm vào giỏ, khung "Thường được mua cùng" bên phải cập nhật ngay. Mỗi gợi ý ghi rõ nguồn: "Theo luật" kèm lift, hoặc "Phổ biến" khi luật không đủ. Dòng "Vì giỏ có…" cho biết sản phẩm nào trong giỏ đã kích hoạt luật. Giao diện được kiểm thử ở ba độ rộng màn hình, kể cả điện thoại.`,
  });
  const [x, y, w, h] = [X0, 1.5, 7.6, 5.28];
  screenshot(s, "shop_cart.png", x, y, w, h);
  const mark = [[1, 250, 454], [2, 1047, 410], [3, 1047, 541]];
  mark.forEach(([n, px, py]) => badge(s, x + (px / 1440) * w - 0.16, y + (py / 1000) * h - 0.16, 0.32, String(n), C.accent2, 13));
  const notes = [
    "Thêm sản phẩm vào giỏ: khung gợi ý cập nhật ngay",
    "Nhãn nguồn “Theo luật” hoặc “Phổ biến”, kèm lift của luật",
    "Dòng “Vì giỏ có …” cho biết sản phẩm nào trong giỏ kích hoạt luật",
  ];
  notes.forEach((n, i) => {
    badge(s, 8.6, 1.6 + i * 1.3, 0.45, String(i + 1), C.accent2, 16);
    text(s, n, { x: 9.25, y: 1.55 + i * 1.3, w: 3.48, h: 1.05, fontSize: 16 });
  });
  text(s, "Kiểm thử ở 1.440, 1.100 và 390 px; bản điện thoại gập thanh danh mục", { x: 8.6, y: 5.6, w: 4.13, h: 0.9, fontSize: 14, color: MUTED });
}
{
  const s = newSlide({
    title: "Giải thích gợi ý và chuyển cấu hình luật", speaker: DECK.speakers.cong, seconds: 30,
    notes: `Bấm vào một gợi ý sẽ mở hộp thoại giải thích: luật nào đã kích hoạt, bao nhiêu đơn mua cùng nhau, confidence và lift, viết bằng lời dễ hiểu. Bên phải là trang quản trị: kho luật có ba cấu hình, người quản trị có thể chuyển cấu hình đang phục vụ ngay lập tức mà không cần khởi động lại dịch vụ, ví dụ để so sánh với cấu hình của bản báo cáo trước.`,
  });
  const dialog = [440, 255, 560, 490];
  const configs = [240, 60, 1200, 840];
  const h = (CW - 0.35) / (dialog[2] / dialog[3] + configs[2] / configs[3]);
  const w1 = h * (dialog[2] / dialog[3]);
  const w2 = h * (configs[2] / configs[3]);
  croppedShot(s, "explain_dialog.png", dialog, X0, 1.5, w1);
  croppedShot(s, "admin_configs.png", configs, X0 + w1 + 0.35, 1.5, w2);
  text(s, "Hộp thoại “Vì sao gợi ý…?”: luật, số đơn mua cùng, confidence, lift", { x: X0, y: 1.65 + h, w: w1, h: 0.75, fontSize: 15 });
  text(s, "Trang quản trị: ba cấu hình luật; đổi cấu hình đang phục vụ không cần khởi động lại", { x: X0 + w1 + 0.35, y: 1.65 + h, w: w2, h: 0.75, fontSize: 15 });
}
{
  const s = newSlide({
    title: "Kiểm thử tự động và kiểm thử giao diện", speaker: DECK.speakers.cong, seconds: 30,
    notes: `Dịch vụ có 56 ca kiểm thử tự động viết bằng node:test và supertest. Hai mươi kịch bản chức năng chính, xây dựng theo khung kịch bản kiểm thử của giảng viên hướng dẫn, đều đạt, bao gồm giỏ trống, mã sản phẩm lạ, giỏ quá lớn, lấp đủ N gợi ý và chuyển cấu hình. Ca TC14 đối chiếu API với notebook trên 300 giỏ thật. Giao diện được kiểm thử theo luồng bằng Playwright ở ba độ rộng màn hình.`,
  });
  const cells = [["56", "ca kiểm thử tự động (node:test, supertest)"], ["20/20", "kịch bản chức năng chính đều đạt"], ["300", "giỏ thật đối chiếu API với notebook (TC14)"], ["3", "độ rộng màn hình kiểm thử bằng Playwright"]];
  cells.forEach(([v, l], i) => {
    const x = X0 + (i % 2) * 3.1;
    const y = 1.5 + Math.floor(i / 2) * 2.55;
    panel(s, x, y, 2.85, 2.3);
    stat(s, x + 0.25, y + 0.2, 2.4, v, l, { size: 44, labelH: 0.9 });
  });
  table(s, ["Ca", "Kết quả mong đợi"], [
    ["TC01", "Giỏ trống: danh sách phổ biến, fallback_used = true"],
    ["TC04", "Mã ngoài danh mục: bỏ qua, trả trong unknown_items"],
    ["TC08", "Không gợi ý lại sản phẩm đã có trong giỏ"],
    ["TC09", "Lấp đủ N gợi ý: luật trước, phổ biến sau"],
    ["TC11", "Giỏ quá 100 mã: HTTP 422"],
    ["TC15", "Chuyển cấu hình: gợi ý theo luật của cấu hình mới"],
  ], { x: 6.95, y: 1.5, w: 5.78, colW: [0.95, 4.83], rowH: 0.66, fontSize: 14 });
}
{
  const s = newSlide({
    title: "E9: độ trễ thấp hơn mục tiêu khoảng 20 lần", speaker: DECK.speakers.cong, seconds: 35,
    notes: `Thí nghiệm E9 đo độ trễ của dịch vụ trong container bằng Locust, mỗi mức tải chạy ${S.e9.duration.replace("m", " phút")}. p95 độ trễ phía máy khách là ${S.e9.p95_ms} ms với ${S.e9.users} người dùng đồng thời và ${S.e9.max_users_p95_ms} ms với ${S.e9.max_users} người dùng, không có yêu cầu lỗi, thấp hơn khoảng 20 lần so với mục tiêu ${S.e9.target_ms} ms. Thời gian xử lý phía máy chủ chỉ ${S.e9.server_p95_ms} ms. Một lưu ý về đo đạc: gọi qua tên localhost trên Docker Desktop bị cộng thêm khoảng ${S.e9.localhost_overhead_ms} ms do đường IPv6, nên nhóm đo qua 127.0.0.1 và tách riêng thời gian phía máy chủ để phát hiện sai lệch này.`,
  });
  const label = { sequential: "Tuần tự (1 luồng)" };
  const rows = E9.map((r) => [`${label[r.kind] || r.scenario}  ${vi(r.client_p95_ms, 1)} ms`, Number(r.client_p95_ms)]);
  rows.push([`Mục tiêu  ${S.e9.target_ms} ms`, Number(S.e9.target_ms)]);
  barChart(s, { x: X0, y: 1.5, w: 7.2, h: 4.3, title: "p95 độ trễ phía máy khách",
    labels: rows.map((r) => r[0]), values: rows.map((r) => r[1]), colors: rows.map((r, i) => (i === rows.length - 1 ? P.accent5 : P.accent1)) });
  stat(s, 8.3, 1.5, 4.43, `${S.e9.server_p95_ms} ms`, "p95 thời gian xử lý phía máy chủ", { size: 40, labelH: 0.4 });
  stat(s, 8.3, 2.95, 4.43, S.e9.error_rate.replace(",00", ""), "yêu cầu lỗi ở mọi mức tải", { size: 40, labelH: 0.4 });
  stat(s, 8.3, 4.4, 4.43, `≈ ${vi(E9.find((r) => Number(r.users) === Number(S.e9.max_users)).throughput_rps, 0)}`, `yêu cầu mỗi giây với ${S.e9.max_users} người dùng`, { size: 40, labelH: 0.4 });
  text(s, `Đo bằng Locust, gọi qua 127.0.0.1; gọi qua tên localhost trên Docker Desktop cộng thêm khoảng ${S.e9.localhost_overhead_ms} ms do đường IPv6, không do dịch vụ`,
    { x: X0, y: 6.05, w: CW, h: 0.6, fontSize: 14, color: MUTED });
}
{
  const s = newSlide({
    title: "Demo hệ thống", speaker: DECK.speakers.cong, seconds: 90,
    notes: `Sau đây em demo nhanh hệ thống theo năm bước trên slide. Một, mở cửa hàng với giỏ trống: khung gợi ý hiện các sản phẩm phổ biến. Hai, thêm Organic Raspberries và Organic Hass Avocado: khung gợi ý chuyển sang 10 gợi ý theo luật. Ba, mở giải thích của Bag of Organic Bananas: ${RULE.support_count} đơn mua cùng, confidence ${confPct}, lift ${RULE.lift}. Bốn, vào trang quản trị, chuyển sang cấu hình của bản báo cáo trước: cùng giỏ hàng chỉ còn 3 gợi ý theo luật, minh họa vai trò của ngưỡng support. Năm, gọi thử API trên trang tài liệu. Nếu máy trình chiếu không chạy được, nhóm phát video demo đã quay sẵn.`,
  });
  const steps = [
    "Giỏ trống: khung gợi ý hiện các sản phẩm phổ biến",
    "Thêm Organic Raspberries và Organic Hass Avocado: 10 gợi ý theo luật",
    `Mở “Vì sao gợi ý Bag of Organic Bananas?”: ${RULE.support_count} đơn, confidence ${confPct}, lift ${RULE.lift}`,
    "Quản trị, chuyển sang cấu hình của bản báo cáo trước: cùng giỏ chỉ còn 3 gợi ý theo luật",
    "Gọi thử /api/v1/recommend trên trang tài liệu API",
  ];
  steps.forEach((st, i) => {
    badge(s, X0, 1.6 + i * 1.0, 0.5, String(i + 1), C.accent1, 16);
    text(s, st, { x: X0 + 0.75, y: 1.55 + i * 1.0, w: 6.6, h: 0.85, fontSize: 17, valign: "middle" });
  });
  text(s, "Dự phòng: video Demo.mp4 trong hồ sơ nộp", { x: X0, y: 6.4, w: 7.3, h: 0.35, fontSize: 14, color: MUTED });
  screenshot(s, "phone_shop_cart.png", 8.5, 1.55, 4.2, 4.2 / (876 / 892));
}

// ======================================================================
section("Kết luận");
{
  const s = newSlide({
    title: "Kết luận", speaker: DECK.speakers.cuong, seconds: 45,
    notes: `Em xin tổng kết câu trả lời cho năm câu hỏi. RQ1: FP-Growth nhanh nhất ở ngưỡng thấp, nhưng ưu thế thay đổi theo ngưỡng. RQ2: hạ min_support xuống ${S.sel.min_support} cho ${S.rules.n_rules} luật và ${S.e4.rule_hit_rate} truy vấn kích hoạt luật. RQ3: Luật + lai vượt Top-Popular ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} NDCG@10, ổn định qua năm seed; thấp hơn Item-kNN nhưng giải thích được. RQ4: p95 độ trễ khoảng 5 ms, thấp hơn nhiều so với mục tiêu. RQ5: hệ thống luôn trả đủ gợi ý; giới hạn lớn nhất là sản phẩm ngoài tập hỗ trợ và sản phẩm đuôi dài.`,
  });
  const L = S.e1.lowest;
  const answers = [
    `FP-Growth nhanh nhất ở ngưỡng thấp: ${L.fpgrowth_s} s, nhanh hơn Apriori ${L.speedup_fpgrowth} lần; ưu thế thay đổi theo ngưỡng`,
    `Hạ min_support xuống ${S.sel.min_support}: ${S.rules.n_rules} luật, ${S.e4.rule_hit_rate} truy vấn kích hoạt luật; confidence ảnh hưởng ít`,
    `Luật + lai vượt Top-Popular +${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} NDCG@10 (${S.e7.n_significant}/${S.e7.n_seeds} seed); thấp hơn Item-kNN ${S.e4_bootstrap.hybrid_vs_knn.ndcg.relative.replace("−", "")} nhưng giải thích được`,
    `p95 ${S.e9.p95_ms} ms với ${S.e9.users} và ${S.e9.max_users_p95_ms} ms với ${S.e9.max_users} người dùng đồng thời, không có lỗi; mục tiêu ${S.e9.target_ms} ms`,
    `Luôn đủ N gợi ý: ${S.e4.fallback_rate} truy vấn dùng dự phòng; mã lạ được bỏ qua; ${S.e4.oov_rate} lượt mua ngoài tập hỗ trợ`,
  ];
  answers.forEach((a, i) => {
    const y = 1.5 + i * 1.03;
    badge(s, X0, y + 0.1, 0.66, `RQ${i + 1}`, C.accent1, 13);
    text(s, a, { x: X0 + 0.95, y, w: CW - 0.95, h: 0.86, fontSize: 17, valign: "middle" });
  });
}
{
  const s = newSlide({
    title: "Hạn chế và hướng phát triển", speaker: DECK.speakers.cong, seconds: 35,
    notes: `Khóa luận còn một số hạn chế: ngưỡng support chung làm độ bao phủ thấp; mô hình chỉ dùng giỏ hiện tại, chưa dùng lịch sử mua lặp lại; đánh giá ngoại tuyến trên dữ liệu Mỹ năm 2017 và chưa thử A/B; hệ thống chạy trên một máy. Hướng phát triển tương ứng là support thích nghi theo từng sản phẩm hoặc luật đa cấp theo quầy, ngành hàng; kết hợp Item-kNN để xếp hạng và luật để giải thích; cá nhân hóa bằng tần suất mua lặp lại; triển khai trên đám mây và thử nghiệm với dữ liệu bán lẻ Việt Nam.`,
  });
  const w = (CW - 0.3) / 2;
  const cols = [
    ["Hạn chế", C.accent2, [
      `Ngưỡng support chung: độ bao phủ ${S.e4.hybrid.coverage}, bỏ sót sản phẩm đuôi dài`,
      "Chỉ dùng giỏ hiện tại, chưa dùng lịch sử mua lặp lại của khách",
      "Đánh giá ngoại tuyến trên dữ liệu Mỹ năm 2017; chưa thử A/B",
      "Chạy trên một máy; kho luật được khai phá lại toàn bộ",
    ]],
    ["Hướng phát triển", C.accent1, [
      "Support thích nghi theo sản phẩm, luật đa cấp theo quầy và ngành hàng",
      "Kết hợp Item-kNN với luật: kNN xếp hạng, luật giải thích",
      "Cá nhân hóa bằng tần suất mua lặp lại (TIFU-KNN)",
      "Triển khai đám mây, thử trên dữ liệu bán lẻ Việt Nam, đánh giá A/B",
    ]],
  ];
  cols.forEach(([head, color, items], i) => {
    const x = X0 + i * (w + 0.3);
    panel(s, x, 1.5, w, 4.75);
    text(s, head, { x: x + 0.35, y: 1.75, w: w - 0.7, h: 0.5, fontSize: 24, bold: true, color, fontFace: HEAD });
    bullets(s, items, { x: x + 0.35, y: 2.5, w: w - 0.7, h: 3.6, fontSize: 18, gap: 18 });
  });
}
{
  const s = newSlide({
    master: "TITLE_DARK", title: "Cảm ơn quý thầy cô đã lắng nghe", speaker: "Cả nhóm", seconds: 10,
    notes: `Phần trình bày của nhóm em đến đây là kết thúc. Nhóm em xin cảm ơn quý thầy cô đã lắng nghe và rất mong nhận được câu hỏi, góp ý của Hội đồng.`,
  });
  text(s, "Nhóm rất mong nhận được câu hỏi và góp ý của Hội đồng", { x: 0.8, y: 4.3, w: 7.1, h: 0.8, fontSize: 20, color: P.accent3 });
  text(s, [{ text: `${META.students.map((x) => x.name_title).join(" · ")}`, options: { breakLine: true } }, t(`Mã nguồn: ${DECK.repo}`)],
    { x: 0.8, y: 5.6, w: 7.4, h: 0.9, fontSize: 15, color: C.background1, paraSpaceAfter: 4 });
  screenshot(s, "explain_dialog.png", 8.35, 1.75, 4.4, 3.06);
}

// ======================================================================
section("Dự phòng");
{
  const bt = S.e4_bootstrap;
  const s = newSlide({
    title: "Vì sao dùng luật khi Item-kNN cao hơn?", speaker: "Slide dự phòng, dùng khi Hội đồng hỏi", seconds: 0, backup: true,
    notes: `Câu hỏi dự kiến: vì sao Luật + lai có NDCG@10 bằng ${S.e4.hybrid.ndcg10}, thấp hơn Item-kNN ${S.e4.knn.ndcg10}, mà nhóm vẫn dùng luật kết hợp? Trả lời theo ba ý. Một, Item-kNN dùng mọi cặp đồng xuất hiện, kể cả cặp hiếm không qua ngưỡng support, nên phủ rộng hơn: ${S.e4.knn.coverage} so với ${S.e4.hybrid.coverage}; nhưng điểm cosine khó giải thích trực quan cho khách hàng. Hai, Luật + lai vượt Top-Popular ${bt.hybrid_vs_toppop.ndcg.relative} NDCG@10, có ý nghĩa ở ${S.e7.n_significant}/${S.e7.n_seeds} seed, đồng thời mỗi gợi ý có lời giải thích tường minh "vì giỏ có X nên gợi ý Y" kèm support, confidence, lift, giúp khách tin tưởng và giúp nhà quản lý thiết kế combo, khuyến mãi. Ba, đây là cơ sở cho hướng phát triển kết hợp: Item-kNN xếp hạng để giữ chất lượng, luật giải thích những gợi ý có luật tương ứng.`,
  });
  const points = [
    ["Item-kNN phủ rộng nhưng khó giải thích", `Dùng mọi cặp đồng xuất hiện, kể cả cặp hiếm dưới ngưỡng support: độ bao phủ ${S.e4.knn.coverage} so với ${S.e4.hybrid.coverage}. Điểm cosine khó giải thích trực quan cho khách hàng.`],
    ["Luật + lai vượt Top-Popular và giải thích được", `+${bt.hybrid_vs_toppop.ndcg.relative} NDCG@10, có ý nghĩa ở ${S.e7.n_significant}/${S.e7.n_seeds} seed. Mỗi gợi ý kèm “Vì giỏ có X → gợi ý Y” với support, confidence, lift; hỗ trợ thiết kế combo, khuyến mãi.`],
    ["Cơ sở cho hướng kết hợp", "Item-kNN xếp hạng để giữ chất lượng, luật giải thích những gợi ý có luật tương ứng."],
  ];
  const w = (CW - 0.6) / 3;
  points.forEach(([head, body], i) => {
    const x = X0 + i * (w + 0.3);
    panel(s, x, 1.5, w, 4.3);
    text(s, `0${i + 1}`, { x: x + 0.3, y: 1.7, w: 1.2, h: 0.7, fontSize: 36, bold: true, color: C.accent1, fontFace: HEAD });
    text(s, head, { x: x + 0.3, y: 2.5, w: w - 0.6, h: 0.95, fontSize: 19, bold: true, color: C.text2 });
    text(s, body, { x: x + 0.3, y: 3.5, w: w - 0.6, h: 2.2, fontSize: 16 });
  });
  text(s, `NDCG@10: Luật + lai ${S.e4.hybrid.ndcg10} · Item-kNN ${S.e4.knn.ndcg10} · Top-Popular ${S.e4.toppop.ndcg10}`, { x: X0, y: 6.05, w: CW, h: 0.4, fontSize: 15, color: MUTED });
}

// ---------- Kich ban thuyet trinh ----------
function writeScript() {
  const talk = SCRIPT.filter((s) => !s.backup);
  const total = talk.reduce((acc, s) => acc + s.seconds, 0);
  const bySpeaker = {};
  talk.forEach((s) => { bySpeaker[s.speaker] = (bySpeaker[s.speaker] || 0) + s.seconds; });
  const mmss = (sec) => `${Math.floor(sec / 60)} phút ${String(sec % 60).padStart(2, "0")} giây`;
  const lines = [
    "# Kịch bản thuyết trình bảo vệ khóa luận",
    "",
    "<!-- Tệp này sinh tự động từ presentation/build_slides.js. Sửa lời thoại trong script rồi chạy lại npm run build. -->",
    "",
    `Bộ slide: ${SCRIPT.length} slide (${talk.length} slide trình bày và ${SCRIPT.length - talk.length} slide dự phòng). Tổng thời lượng dự kiến ${mmss(total)}, nằm trong khung 15–20 phút; phần demo chiếm khoảng 1 phút 30 giây.`,
    "",
    "| Người trình bày | Thời lượng |",
    "|---|---|",
    ...Object.entries(bySpeaker).map(([who, sec]) => `| ${who} | ${mmss(sec)} |`),
    "",
    "Lời thoại dưới đây cũng nằm trong phần ghi chú của từng slide (Notes) để xem ở chế độ Presenter View.",
    "",
  ];
  let section = null;
  SCRIPT.forEach((s) => {
    if (s.section !== section) { section = s.section; lines.push(`## ${section}`, ""); }
    const time = s.seconds ? `, khoảng ${s.seconds} giây` : "";
    lines.push(`### Slide ${s.no}. ${s.title}`, "", `*${s.speaker}${time}.*`, "", s.notes, "");
  });
  fs.mkdirSync(path.dirname(PATHS.script), { recursive: true });
  fs.writeFileSync(PATHS.script, lines.join("\n"), "utf8");
  return { total, bySpeaker };
}

(async () => {
  fs.mkdirSync(PATHS.outDir, { recursive: true });
  await pres.writeFile({ fileName: PATHS.pptx });
  await applyTheme(PATHS.pptx, THEME);
  const summary = writeScript();
  console.log(JSON.stringify({ pptx: PATHS.pptx, slides: SCRIPT.length, script: PATHS.script, ...summary }, null, 1));
})();
