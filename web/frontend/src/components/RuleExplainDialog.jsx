// Hop thoai giai thich mot goi y theo luat: X -> Y cung support, confidence, lift (dinh dang kieu Viet Nam)
import { useEffect, useRef } from "react";
import { formatDecimal, formatInt, formatPercent } from "../lib/format.js";

export function RuleExplainDialog({ recommendation, nameOf, onClose }) {
  const ref = useRef(null);
  useEffect(() => {
    const dialog = ref.current;
    if (dialog && !dialog.open) dialog.showModal();
  }, []);

  const { evidence } = recommendation;
  const antecedent = evidence.antecedent.map(nameOf);
  const consequent = recommendation.name;
  const given = antecedent.join(" và ");

  return (
    <dialog ref={ref} className="dialog" aria-labelledby="explain-title" onClose={onClose}
      onClick={(event) => event.target === ref.current && ref.current.close()}>
      <div className="dialog-body">
        <h2 id="explain-title">Vì sao gợi ý {consequent}?</h2>
        <div className="rule-chain" aria-label={`Luật ${given} dẫn tới ${consequent}`}>
          <span className="rule-items">
            {antecedent.map((name) => <span key={name} className="rule-chip">{name}</span>)}
          </span>
          <span className="rule-arrow" aria-hidden="true">→</span>
          <span className="rule-chip is-consequent">{consequent}</span>
        </div>
        <dl className="kv">
          <div>
            <dt>Mua cùng nhau</dt>
            <dd><span className="num">{formatInt(evidence.support_count)} đơn</span>
              <small>{formatPercent(evidence.support, 2)} tổng số đơn (support)</small></dd>
          </div>
          <div>
            <dt>Confidence</dt>
            <dd><span className="num">{formatPercent(evidence.confidence, 1)}</span>
              <small>Trong các đơn có {given}, {formatPercent(evidence.confidence, 1)} có thêm {consequent}</small></dd>
          </div>
          <div>
            <dt>Lift</dt>
            <dd><span className="num">{formatDecimal(evidence.lift, 2)}</span>
              <small>Khả năng mua {consequent} cao gấp {formatDecimal(evidence.lift, 2)} lần mức trung bình</small></dd>
          </div>
        </dl>
        <form method="dialog" className="dialog-actions">
          <button type="submit" className="btn primary">Đóng</button>
        </form>
      </div>
    </dialog>
  );
}
