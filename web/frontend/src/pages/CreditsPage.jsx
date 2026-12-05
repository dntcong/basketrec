// Nguon anh: ten tac pham, tac gia, giay phep va lien ket goc cua tung anh (yeu cau cua giay phep CC BY, CC BY-SA).
// Moi muc trong credits.json deu co license_url (kiem tra bang fetch_images.py --check).
import { useApi } from "../hooks/useApi.js";
import { formatInt } from "../lib/format.js";
import { ErrorBlock } from "../components/States.jsx";
import { CREDITS_URL } from "../config.js";

const LICENSE_LABEL = { cc0: "CC0", pdm: "Phạm vi công cộng", by: "CC BY", "by-sa": "CC BY-SA" };

async function loadCredits(signal) {
  const response = await fetch(CREDITS_URL, { signal });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

function CreditList({ title, entries }) {
  return (
    <section className="panel credits" aria-labelledby={`credits-${title}`}>
      <header>
        <h2 id={`credits-${title}`}>{title}</h2>
        <span className="meta num">{formatInt(entries.length)} ảnh</span>
      </header>
      <ul className="credit-list">
        {entries.map(([key, credit]) => (
          <li key={key}>
            <span className="credit-name">{credit.name}</span>
            <span className="credit-source">
              <a href={credit.landing_url} target="_blank" rel="noreferrer">{credit.title || "Ảnh gốc"}</a>
              {credit.creator ? `, ${credit.creator}` : ""}, {credit.source},{" "}
              <a href={credit.license_url} target="_blank" rel="noreferrer">
                {LICENSE_LABEL[credit.license] ?? credit.license}{credit.license_version ? ` ${credit.license_version}` : ""}
              </a>
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function CreditsPage() {
  const credits = useApi((signal) => loadCredits(signal), []);
  return (
    <>
      <div className="title-row">
        <div>
          <h1>Nguồn ảnh</h1>
          <p className="subtitle">Ảnh minh họa lấy từ kho ảnh mở, dùng theo giấy phép ghi bên cạnh</p>
        </div>
      </div>
      {credits.status === "error" && <ErrorBlock message="Không tải được danh sách nguồn ảnh" onRetry={credits.retry} />}
      {credits.data && (
        <div className="credits-layout">
          <CreditList title="Sản phẩm" entries={Object.entries(credits.data.products ?? {})} />
          <CreditList title="Quầy hàng" entries={Object.entries(credits.data.aisles ?? {})} />
        </div>
      )}
    </>
  );
}
