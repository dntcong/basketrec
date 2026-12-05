// Quay video demo BasketRec (khong co tieng) bang Playwright, roi gan phu de tieng Viet bang ffmpeg.
// Can: BasketRec dang chay (docker compose), Microsoft Edge, ffmpeg trong PATH.
// Lenh: npm run demo. Bien moi truong: BASKETREC_URL (mac dinh http://127.0.0.1:8080),
// BROWSER_CHANNEL (mac dinh msedge), FFMPEG (mac dinh ffmpeg).
// Ket qua: build/Demo.mp4 (phu de in tren hinh) va build/Demo.srt (de nhom long tieng theo moc thoi gian).
// Phan canh va loi binh tuong ung nam o docs/defense/demo-script.md.

const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const { pathToFileURL } = require("url");
const YAML = require("yaml");
const { chromium } = require("playwright-core");

const ROOT = path.resolve(__dirname, "..");
const CONFIG = {
  baseUrl: (process.env.BASKETREC_URL ?? "http://127.0.0.1:8080").replace(/\/$/, ""),
  browserChannel: process.env.BROWSER_CHANNEL ?? "msedge",
  ffmpeg: process.env.FFMPEG ?? "ffmpeg",
  metadata: path.join(ROOT, "report", "src", "metadata.yaml"),
  results: path.join(ROOT, "experiments", "results"),
  notebook: path.join(ROOT, "experiments", "03_colab_reproduce.ipynb"),
  python: process.env.PYTHON ?? path.join(ROOT, ".venv", "Scripts", "python.exe"),
  notebookZoom: 1.25,
  notebookScrollMargin: 70, // chua khoang trong phia tren dong duoc cuon toi
  chartScroll: 260, // cuon tiep de thay hang bieu do HitRate va NDCG
  failureCase: "Mục tiêu toàn hàng đuôi dài",
  workDir: path.join(__dirname, "build", "demo"),
  video: path.join(__dirname, "build", "Demo.mp4"),
  subtitles: path.join(__dirname, "build", "Demo.srt"),
  viewport: { width: 1600, height: 900 },
  phone: { width: 390, height: 760 },
  output: { width: 1920, height: 1080, fps: 30, crf: 20 },
  caption: { font: "C:/Windows/Fonts/segoeui.ttf", size: 40, marginBottom: 56 },
  typingDelayMs: 90,
  pointerSteps: 18,
  searches: [
    { query: "raspberries", product: "Organic Raspberries" },
    { query: "hass avocado", product: "Organic Hass Avocado" },
  ],
  rulesFilter: { query: "bananas", minLift: "2" },
  configs: { serving: "fp_0.0005_0.01", previous: "fp_0.01_0.1" },
  swaggerTopN: 3,
  repo: "github.com/BeatBlue/shopping_cart-analysis",
  colors: { ground: "#1F4D3A", ink: "#FFFFFF", soft: "#EEF4F0", accent: "#C8641A" },
};

const META = YAML.parse(fs.readFileSync(CONFIG.metadata, "utf8"));
const S = JSON.parse(fs.readFileSync(path.join(CONFIG.results, "summary.json"), "utf8"));
const EDA = JSON.parse(fs.readFileSync(path.join(CONFIG.results, "eda_full.json"), "utf8"));
const api = (route, init) => fetch(`${CONFIG.baseUrl}/api/v1${route}`, init).then((res) => {
  if (!res.ok) throw new Error(`${route}: HTTP ${res.status}`);
  return res.json();
});
const sentenceCase = (s) => s.charAt(0) + s.slice(1).toLocaleLowerCase("vi");
const titleCase = (s) => s.toLocaleLowerCase("vi").replace(/(^|\s)(\p{L})/gu, (m, sp, ch) => sp + ch.toLocaleUpperCase("vi"));
const viInt = (n) => n.toLocaleString("vi-VN");
const viDecimal = (x, digits) => x.toFixed(digits).replace(".", ",");

// ---------- con tro chuot gia (video cua trinh duyet khong ghi con tro that) ----------
function installCursor(color) {
  if (window.__demoCursor) return;
  window.__demoCursor = true;
  const install = () => {
    const dot = document.createElement("div");
    Object.assign(dot.style, {
      position: "fixed", left: "0", top: "0", width: "24px", height: "24px", margin: "-12px 0 0 -12px",
      borderRadius: "50%", background: "rgba(200, 100, 26, 0.28)", border: `3px solid ${color}`,
      pointerEvents: "none", zIndex: "2147483647", display: "none", transition: "transform 0.12s",
    });
    document.documentElement.appendChild(dot);
    document.addEventListener("mousemove", (e) => {
      // Hop thoai modal nam o lop tren cung, nen dua con tro vao trong hop thoai khi no dang mo
      const host = document.querySelector("dialog[open]") ?? document.documentElement;
      if (dot.parentNode !== host) host.appendChild(dot);
      dot.style.display = "block";
      dot.style.left = `${e.clientX}px`;
      dot.style.top = `${e.clientY}px`;
    }, true);
    document.addEventListener("mouseover", (e) => { if (e.target.tagName === "IFRAME") dot.style.display = "none"; }, true);
    document.addEventListener("mousedown", () => { dot.style.transform = "scale(0.7)"; }, true);
    document.addEventListener("mouseup", () => { dot.style.transform = ""; }, true);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", install);
  else install();
}

// ---------- thao tac co nhip cham de nguoi xem theo kip ----------
const pause = (page, ms) => page.waitForTimeout(ms);

async function pointAt(page, locator, { click = true } = {}) {
  await locator.scrollIntoViewIfNeeded();
  const box = await locator.boundingBox();
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2, { steps: CONFIG.pointerSteps });
  await pause(page, 300);
  if (click) await locator.click();
}

async function typeInto(page, locator, text) {
  await pointAt(page, locator);
  await locator.fill("");
  await locator.pressSequentially(text, { delay: CONFIG.typingDelayMs });
}

async function wheel(page, dy, steps = 6) {
  for (let i = 0; i < steps; i += 1) {
    await page.mouse.wheel(0, dy / steps);
    await pause(page, 60);
  }
}

// Cuon muot toi doan van ban trong notebook (ban HTML xuat bang nbconvert).
// Dong in ra xuat hien ca trong o code lan o ket qua; last = lay ban o ket qua.
async function scrollToText(page, text, { last = false } = {}) {
  const matches = page.getByText(text);
  const target = last ? matches.last() : matches.first();
  await target.evaluate((el) => el.scrollIntoView({ behavior: "smooth", block: "start" }));
  await pause(page, 1500);
  return target;
}

// Doi khung goi y cap nhat xong (giao dien gop thay doi trong 250 ms roi moi goi API)
async function waitForRecommendations(scope) {
  await scope.locator("section[aria-labelledby='recs-title'][aria-busy='false'] .rec-list").waitFor();
}

async function settleRecommendations(page, scope = page) {
  await pause(page, 600);
  await waitForRecommendations(scope);
}

// Man hinh tieu de co chuyen dong nhe: trang tinh khong sinh khung hinh moi nen video bi sai kich thuoc
function cardHtml(lines, seconds) {
  const c = CONFIG.colors;
  return `<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
    body { margin: 0; height: 100vh; display: grid; place-content: center; gap: 22px; padding: 0 120px;
      background: ${c.ground}; color: ${c.ink}; font-family: Calibri, sans-serif; text-align: center; }
    body > * { animation: rise 0.8s ease-out both; }
    body > :nth-child(n+3) { animation-delay: 0.3s; }
    h1 { margin: 0; font: 700 72px Cambria, serif; letter-spacing: 0.5px; }
    h2 { margin: 0; font: 400 34px Cambria, serif; color: ${c.soft}; }
    p { margin: 0; font-size: 26px; color: ${c.soft}; }
    .rule { height: 4px; margin: 6px auto; background: ${c.accent}; border-radius: 2px; animation: grow ${seconds}s linear both; }
    .stats { display: grid; grid-template-columns: repeat(4, 260px); gap: 20px; justify-content: center; margin: 12px 0; }
    .stats div { padding: 22px 12px; border-radius: 12px; background: rgb(255 255 255 / 0.08); }
    .stats b { display: block; font: 700 44px Cambria, serif; color: ${c.ink}; }
    .stats span { font-size: 22px; color: ${c.soft}; }
    @keyframes rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
    @keyframes grow { from { width: 40px; } to { width: 240px; } }
  </style></head><body>${lines}</body></html>`;
}

function phoneHtml(src) {
  const c = CONFIG.colors;
  const { width, height } = CONFIG.phone;
  return `<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
    body { margin: 0; height: 100vh; background: ${c.ground}; display: flex; justify-content: center; padding-top: 24px; box-sizing: border-box; }
    .phone { padding: 12px; border-radius: 36px; background: #0E1A15; box-shadow: 0 18px 48px rgb(0 0 0 / 0.35); height: fit-content; }
    iframe { display: block; width: ${width}px; height: ${height}px; border: 0; border-radius: 24px; background: #fff; }
  </style></head><body><div class="phone"><iframe src="${src}" title="BasketRec trên điện thoại"></iframe></div></body></html>`;
}

// ---------- cac canh ----------
function buildScenes(facts) {
  const { previous, serving } = CONFIG.configs;
  return [
    {
      caption: () => "BasketRec - Demo hệ thống gợi ý sản phẩm bằng luật kết hợp", seconds: 7,
      run: async (page, scene) => {
        const [a, b] = META.students.map((s) => s.name_title);
        await page.setContent(cardHtml(`<h1>BasketRec</h1><div class="rule"></div>
          <h2>${sentenceCase(META.title_vi)}</h2>
          <p>${sentenceCase(META.thesis_label_vi)} · Đề tài 37 · ${a}, ${b}</p>
          <p>GVHD: ${titleCase(META.supervisor_vi).replace("Ts.", "TS.")}</p>`, scene.seconds));
      },
    },
    {
      caption: () => `Dữ liệu Instacart: ${viInt(EDA.n_orders)} đơn hàng, ${viInt(EDA.n_products)} sản phẩm; kiểm thử trên ${S.e4.n_test_queries} truy vấn`,
      seconds: 16,
      run: async (page, scene) => {
        await page.setContent(cardHtml(`<h2>Bài toán: từ giỏ hàng hiện tại, gợi ý 10 sản phẩm nên mua thêm, mỗi gợi ý kèm luật giải thích</h2>
          <div class="rule"></div>
          <div class="stats">
            <div><b>${viInt(EDA.n_orders)}</b><span>đơn hàng Instacart</span></div>
            <div><b>${viInt(EDA.n_users)}</b><span>khách hàng</span></div>
            <div><b>${viInt(EDA.n_products)}</b><span>sản phẩm</span></div>
            <div><b>${S.e4.n_test_queries}</b><span>truy vấn kiểm thử</span></div>
          </div>
          <p>Mẫu nghiên cứu: ${S.data.n_dev} đơn để khai phá luật, ${S.data.n_test} đơn để kiểm thử; mỗi giỏ kiểm thử che 20% sản phẩm làm đáp án</p>`, scene.seconds));
      },
    },
    {
      caption: () => "Notebook tái lập Bảng 4.10: so sánh với Random, Top-Popular, Item-kNN", seconds: 15,
      run: async (page) => {
        await page.goto(facts.notebookUrl);
        await page.addStyleTag({ content: `body { zoom: ${CONFIG.notebookZoom}; } * { scroll-margin-top: ${CONFIG.notebookScrollMargin}px; }` });
        await pause(page, 800);
        await scrollToText(page, "Phần A. Kiểm chứng các bảng kết quả chính");
        await pause(page, 1500);
        const line = await scrollToText(page, "Tính lại từ", { last: true });
        await pointAt(page, line, { click: false });
      },
    },
    {
      caption: () => `Luật + lai vượt Top-Popular ${S.e4_bootstrap.hybrid_vs_toppop.ndcg.relative} NDCG@10, khác biệt có ý nghĩa thống kê`, seconds: 15,
      run: async (page) => {
        const line = await scrollToText(page, "Khớp toàn bộ Bảng 4.11", { last: true });
        await pointAt(page, line, { click: false });
        await pause(page, 4000);
        const ceiling = await scrollToText(page, "Trần Precision@10 trung bình", { last: true });
        await pointAt(page, ceiling, { click: false });
        await pause(page, 1500);
        await wheel(page, CONFIG.chartScroll, 6);
      },
    },
    {
      caption: () => "Trường hợp sai: mục tiêu thuộc hàng đuôi dài, không có luật nào được kích hoạt (Bảng 4.20)", seconds: 16,
      run: async (page) => {
        await scrollToText(page, "Tái hiện Bảng 4.20");
        await pause(page, 1500);
        const failure = await scrollToText(page, CONFIG.failureCase);
        await pointAt(page, failure, { click: false });
      },
    },
    {
      caption: () => "Giỏ trống: hệ thống gợi ý sản phẩm bán chạy nhất", seconds: 12,
      run: async (page) => {
        await page.goto(`${CONFIG.baseUrl}/`);
        await waitForRecommendations(page);
        await pointAt(page, page.locator(".rec-row").first(), { click: false });
        await pause(page, 1500);
        await pointAt(page, page.locator(".rec-row").nth(4), { click: false });
      },
    },
    ...CONFIG.searches.map((item, i) => ({
      caption: () => (i === 0
        ? `Thêm sản phẩm thứ nhất: ${item.product}`
        : `Thêm ${item.product}: ${facts.ruleCountAfterAdd} gợi ý đến từ luật`),
      seconds: i === 0 ? 14 : 16,
      run: async (page) => {
        await typeInto(page, page.locator("#search-input"), item.query);
        await page.keyboard.press("Enter");
        const add = page.locator(".product-grid").getByRole("button", { name: `Thêm ${item.product} vào giỏ` });
        await add.waitFor();
        await pause(page, 600);
        await pointAt(page, add);
        await settleRecommendations(page);
        if (i === CONFIG.searches.length - 1) facts.ruleCountAfterAdd = await page.locator(".rec-row.is-rule").count();
        await pointAt(page, page.locator(".rec-row").first(), { click: false });
        await pause(page, 1200);
        await pointAt(page, page.locator(".rec-row").nth(3), { click: false });
      },
    })),
    {
      caption: () => {
        const e = facts.top.evidence;
        return `Mỗi gợi ý kèm luật giải thích: ${viInt(e.support_count)} đơn, confidence ${viDecimal(e.confidence * 100, 1)}%, lift ${viDecimal(e.lift, 2)}`;
      },
      seconds: 18,
      run: async (page) => {
        await pointAt(page, page.getByRole("button", { name: `Vì sao gợi ý ${facts.top.name}` }));
        const dialog = page.locator("dialog[open]");
        await dialog.waitFor();
        for (const term of ["Mua cùng nhau", "Confidence", "Lift"]) {
          await pointAt(page, dialog.locator("dt", { hasText: term }), { click: false });
          await pause(page, 2800);
        }
        await pause(page, 3000);
        await pointAt(page, dialog.getByRole("button", { name: "Đóng" }));
      },
    },
    {
      caption: () => "Thêm nhanh gợi ý vào giỏ, danh sách gợi ý tự cập nhật", seconds: 12,
      run: async (page) => {
        await pointAt(page, page.locator(".rec-list").getByRole("button", { name: `Thêm ${facts.top.name} vào giỏ` }));
        await settleRecommendations(page);
        await pointAt(page, page.locator(".rec-row").first(), { click: false });
      },
    },
    {
      caption: () => "Trang giỏ hàng: đổi số lượng, xóa từng món", seconds: 14,
      run: async (page) => {
        await pointAt(page, page.locator("header").getByRole("link", { name: /Giỏ hàng/ }));
        const more = page.getByRole("button", { name: `Tăng số lượng ${CONFIG.searches[1].product}` }).first();
        await more.waitFor();
        await pause(page, 800);
        await pointAt(page, more);
        await pause(page, 700);
        await pointAt(page, more);
        await pause(page, 1000);
        // Bo mon vua them de gio tro lai dung gio hang dung tren slide cho canh doi cau hinh
        await pointAt(page, page.getByRole("button", { name: `Xóa ${facts.top.name} khỏi giỏ` }));
      },
    },
    {
      caption: () => `Tra cứu ${viInt(facts.servingRules)} luật theo tên sản phẩm, lift, confidence`, seconds: 22,
      run: async (page) => {
        await pointAt(page, page.locator("header").getByRole("link", { name: "Quản trị" }));
        await page.locator("#rule-search").waitFor();
        await pause(page, 1200);
        await typeInto(page, page.locator("#rule-search"), CONFIG.rulesFilter.query);
        await typeInto(page, page.locator("#rule-min-lift"), CONFIG.rulesFilter.minLift);
        await pointAt(page, page.getByRole("button", { name: "Lọc" }));
        await pause(page, 1500);
        await pointAt(page, page.getByRole("group", { name: "Sắp xếp theo" }).getByRole("button", { name: "Confidence" }));
        await pause(page, 1800);
        await wheel(page, 700, 8);
      },
    },
    {
      caption: () => "Chuyển cấu hình ngay, không cần khởi động lại", seconds: 14,
      run: async (page) => {
        await pointAt(page, page.getByRole("link", { name: "Cấu hình luật" }));
        const region = page.getByRole("region", { name: previous, exact: true });
        await region.waitFor();
        await pause(page, 1200);
        await pointAt(page, region.locator("dl"), { click: false });
        await pause(page, 1200);
        await pointAt(page, region.getByRole("button", { name: "Dùng cấu hình này" }));
        await page.getByRole("status").filter({ hasText: previous }).waitFor();
        await pointAt(page, page.getByRole("status"), { click: false });
      },
    },
    {
      caption: () => `Cấu hình cũ: cùng giỏ hàng chỉ còn ${facts.previousRuleCount} gợi ý theo luật`, seconds: 14,
      run: async (page) => {
        await pointAt(page, page.getByRole("link", { name: "Xem gợi ý trong cửa hàng" }));
        await settleRecommendations(page);
        facts.previousRuleCount = await page.locator(".rec-row.is-rule").count();
        const rows = page.locator(".rec-row");
        for (let i = 0; i < Math.min(5, await rows.count()); i += 1) {
          await pointAt(page, rows.nth(i), { click: false });
          await pause(page, 500);
        }
      },
    },
    {
      caption: () => `Quay lại cấu hình mặc định ${viInt(facts.servingRules)} luật`, seconds: 9,
      run: async (page) => {
        await page.goto(`${CONFIG.baseUrl}/admin/configs`);
        const region = page.getByRole("region", { name: serving, exact: true });
        await region.waitFor();
        await pointAt(page, region.getByRole("button", { name: "Dùng cấu hình này" }));
        await page.getByRole("status").filter({ hasText: serving }).waitFor();
        await pointAt(page, page.getByRole("status"), { click: false });
      },
    },
    {
      caption: () => "API có tài liệu Swagger; mỗi gợi ý trả về kèm luật bằng chứng", seconds: 24,
      run: async (page) => {
        await page.goto(`${CONFIG.baseUrl}/api/docs/`);
        const op = page.locator(".opblock-post").filter({ hasText: "/recommend" }).first();
        await op.waitFor();
        await pause(page, 800);
        await pointAt(page, op.locator(".opblock-summary"));
        await pointAt(page, op.getByRole("button", { name: "Try it out" }));
        const body = op.locator("textarea.body-param__text");
        await body.waitFor();
        await typeInto(page, body, JSON.stringify({ cart_items: facts.cartIds, top_n: CONFIG.swaggerTopN }));
        await pointAt(page, op.getByRole("button", { name: "Execute" }));
        const response = op.locator(".live-responses-table .highlight-code").first();
        await response.waitFor();
        await pause(page, 800);
        await pointAt(page, response, { click: false });
        await wheel(page, 600, 8);
        await pause(page, 1500);
        await wheel(page, 400, 6);
      },
    },
    {
      caption: () => "Giao diện dùng được trên điện thoại", seconds: 16,
      run: async (page) => {
        // Cung nguon goc voi ung dung de iframe dung chung gio hang trong localStorage
        await page.goto(`${CONFIG.baseUrl}/`);
        await page.setContent(phoneHtml(`${CONFIG.baseUrl}/`));
        const app = page.frameLocator("iframe");
        await app.locator(".product-grid .product-card").first().waitFor();
        await pause(page, 1200);
        await pointAt(page, page.locator("iframe"), { click: false });
        await wheel(page, 500, 8);
        await pause(page, 800);
        await pointAt(page, app.locator("header").getByRole("link", { name: /Giỏ hàng/ }));
        await waitForRecommendations(app);
        await pause(page, 1000);
        await wheel(page, 700, 10);
      },
    },
    {
      caption: () => `Mã nguồn, notebook và hướng dẫn: ${CONFIG.repo}`, seconds: 8,
      run: async (page, scene) => {
        await page.setContent(cardHtml(`<h1>BasketRec</h1><div class="rule"></div>
          <h2>${CONFIG.repo}</h2>
          <p>Mã nguồn, notebook tái lập, kho luật và hướng dẫn sử dụng</p>`, scene.seconds));
      },
    },
  ];
}

// ---------- phu de ----------
function srtTime(seconds) {
  const ms = Math.round(seconds * 1000);
  const pad = (n, w = 2) => String(n).padStart(w, "0");
  return `${pad(Math.floor(ms / 3600000))}:${pad(Math.floor(ms / 60000) % 60)}:${pad(Math.floor(ms / 1000) % 60)},${pad(ms % 1000, 3)}`;
}

function burnCaptions(rawVideo, timeline) {
  const esc = (p) => p.replace(/\\/g, "/").replace(/:/g, "\\:");
  const { width, height, fps, crf } = CONFIG.output;
  const { font, size, marginBottom } = CONFIG.caption;
  const filters = [`fps=${fps}`, `scale=${width}:${height}:flags=lanczos`];
  timeline.forEach((item, i) => {
    const file = `caption_${String(i + 1).padStart(2, "0")}.txt`;
    fs.writeFileSync(path.join(CONFIG.workDir, file), item.text, "utf8");
    filters.push(`drawtext=fontfile='${esc(font)}':textfile=${file}:expansion=none:fontsize=${size}:fontcolor=white`
      + `:box=1:boxcolor=black@0.62:boxborderw=18:x=(w-text_w)/2:y=h-text_h-${marginBottom}`
      + `:enable='between(t,${item.start.toFixed(2)},${item.end.toFixed(2)})'`);
  });
  execFileSync(CONFIG.ffmpeg, [
    "-y", "-loglevel", "error", "-i", rawVideo, "-vf", filters.join(","),
    "-c:v", "libx264", "-preset", "slow", "-crf", String(crf), "-pix_fmt", "yuv420p", "-an",
    "-movflags", "+faststart", CONFIG.video,
  ], { cwd: CONFIG.workDir, stdio: "inherit" });
}

async function main() {
  fs.mkdirSync(CONFIG.workDir, { recursive: true });
  for (const name of fs.readdirSync(CONFIG.workDir)) fs.rmSync(path.join(CONFIG.workDir, name), { recursive: true, force: true });

  // Notebook 03 da chay san, giu nguyen output; xuat HTML de quay canh notebook
  execFileSync(CONFIG.python, ["-m", "nbconvert", "--to", "html", "--output", "notebook03",
    "--output-dir", CONFIG.workDir, CONFIG.notebook], { stdio: "inherit" });

  // So lieu cho phu de lay tu dich vu dang chay, khong ghi tay
  const facts = { notebookUrl: pathToFileURL(path.join(CONFIG.workDir, "notebook03.html")).href };
  const configs = await api("/configs");
  facts.servingRules = configs.items.find((c) => c.config_id === CONFIG.configs.serving).n_rules;
  await api(`/configs/${CONFIG.configs.serving}/activate`, { method: "POST" });
  facts.cartIds = [];
  for (const item of CONFIG.searches) {
    const found = await api(`/products?q=${encodeURIComponent(item.query)}&limit=5`);
    facts.cartIds.push(found.items.find((p) => p.name === item.product).product_id);
  }
  const recs = await api("/recommend", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ cart_items: facts.cartIds, top_n: 10 }),
  });
  facts.top = recs.recommendations[0];

  const browser = await chromium.launch({ channel: CONFIG.browserChannel });
  const context = await browser.newContext({
    viewport: CONFIG.viewport, locale: "vi-VN",
    recordVideo: { dir: CONFIG.workDir, size: CONFIG.viewport },
  });
  await context.addInitScript(installCursor, CONFIG.colors.accent);
  const page = await context.newPage();
  const t0 = Date.now();
  const timeline = [];
  try {
    for (const scene of buildScenes(facts)) {
      const start = (Date.now() - t0) / 1000;
      await scene.run(page, scene);
      const left = scene.seconds * 1000 - (Date.now() - t0 - start * 1000);
      if (left > 0) await pause(page, left);
      timeline.push({ scene, start, end: (Date.now() - t0) / 1000 });
    }
  } finally {
    await context.close();
    await browser.close();
    await api(`/configs/${CONFIG.configs.serving}/activate`, { method: "POST" });
  }
  const rawVideo = await page.video().path();

  const items = timeline.map(({ scene, start, end }) => ({ text: scene.caption(), start, end }));
  fs.writeFileSync(CONFIG.subtitles, items.map((it, i) =>
    `${i + 1}\n${srtTime(it.start)} --> ${srtTime(it.end)}\n${it.text}\n`).join("\n"), "utf8");
  burnCaptions(rawVideo, items);

  console.table(items.map((it, i) => ({ canh: i + 1, bat_dau: srtTime(it.start), ket_thuc: srtTime(it.end), phu_de: it.text })));
  console.log(`Video: ${CONFIG.video}\nPhu de: ${CONFIG.subtitles}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
