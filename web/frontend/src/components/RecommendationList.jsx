import { useState } from "react";
import { useCart } from "../hooks/useCart.jsx";
import { formatDecimal } from "../lib/format.js";
import { ProductImage } from "./ProductImage.jsx";
import { RuleExplainDialog } from "./RuleExplainDialog.jsx";
import { ErrorBlock } from "./States.jsx";

const SKELETON_ROWS = 5;

function statusLine(cartSize, data) {
  if (!data) return "";
  if (cartSize === 0) return "Giỏ đang trống - đây là các sản phẩm được mua nhiều nhất";
  if (data.fallback_used) return "Giỏ này chưa khớp luật nào - đang gợi ý sản phẩm phổ biến";
  const fromRules = data.recommendations.filter((r) => r.source === "rule").length;
  if (fromRules === data.recommendations.length) return `${fromRules} gợi ý theo luật kết hợp`;
  return `${fromRules} gợi ý theo luật kết hợp, còn lại là sản phẩm phổ biến`;
}

export function RecommendationList({ recs }) {
  const cart = useCart();
  const [explained, setExplained] = useState(null);
  const { data, status, basket } = recs;
  // Ten va dong trang thai lay tu gio da tao ra goi y: tien de cua luat luon nam trong gio do
  const names = new Map(basket.map((item) => [item.product_id, item.name]));
  const nameOf = (id) => names.get(id) ?? `Sản phẩm ${id}`;

  return (
    <section className="cart-section" aria-labelledby="recs-title" aria-busy={status === "loading" || status === "refreshing"}>
      <div className="section-head">
        <h2 id="recs-title">Thường được mua cùng</h2>
        {status === "refreshing" && <span className="stamp">Đang cập nhật</span>}
      </div>
      {data && <p className="section-note">{statusLine(basket.length, data)}</p>}
      {status === "error" && <ErrorBlock message="Không tải được gợi ý" onRetry={recs.retry} />}
      {status === "loading" && (
        <ul className="rec-list" aria-hidden="true">
          {Array.from({ length: SKELETON_ROWS }, (_, i) => (
            <li key={i} className="rec-row">
              <div className="rec-thumb skeleton" />
              <div className="rec-text"><div className="skeleton line" /><div className="skeleton line short" /></div>
            </li>
          ))}
        </ul>
      )}
      {data && (
        <ul className="rec-list">
          {data.recommendations.map((rec) => (
            <li key={rec.product_id} className={`rec-row${rec.source === "rule" ? " is-rule" : ""}`}>
              <ProductImage product={rec} className="rec-thumb" />
              <div className="rec-text">
                <span className="rec-name" title={rec.name}>{rec.name}</span>
                {rec.source === "rule" ? (
                  <>
                    <span className="rec-why">
                      <span className="pill pill-rule">Theo luật</span>
                      <span className="rec-lift num">lift {formatDecimal(rec.evidence.lift, 2)}</span>
                    </span>
                    <button type="button" className="text-btn rec-evidence" onClick={() => setExplained(rec)}
                      aria-label={`Vì sao gợi ý ${rec.name}`}>
                      Vì giỏ có <strong>{rec.evidence.antecedent.map(nameOf).join(" + ")}</strong>
                    </button>
                  </>
                ) : (
                  <span className="rec-why"><span className="pill">Phổ biến</span></span>
                )}
              </div>
              <button type="button" className="btn buy small" disabled={cart.isFull} onClick={() => cart.add(rec)}
                aria-label={`Thêm ${rec.name} vào giỏ`}>
                Thêm
              </button>
            </li>
          ))}
        </ul>
      )}
      {explained && <RuleExplainDialog recommendation={explained} nameOf={nameOf} onClose={() => setExplained(null)} />}
    </section>
  );
}
