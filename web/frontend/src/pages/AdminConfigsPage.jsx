import { useState } from "react";
import { Link } from "react-router";
import { api } from "../api/client.js";
import { ErrorBlock } from "../components/States.jsx";
import { useApi } from "../hooks/useApi.js";
import { formatInt } from "../lib/format.js";

const SCORING_LABEL = {
  conf: "confidence",
  lift: "lift",
  conf_lift: "confidence × lift",
  weighted_max: "max w(r)",
  weighted_sum: "Σ w(r)",
  noisy_or: "noisy-OR",
};
const ALGORITHM_LABEL = { apriori: "Apriori", fpgrowth: "FP-Growth", eclat: "ECLAT" };
const decimal = (value) => String(value).replace(".", ",");

export function AdminConfigsPage() {
  const configs = useApi((signal) => api.configs(signal), []);
  const [pending, setPending] = useState(null);
  const [message, setMessage] = useState(null);

  async function activate(configId) {
    setPending(configId);
    setMessage(null);
    try {
      const result = await api.activateConfig(configId);
      setMessage({ kind: "done", text: `Đã chuyển sang ${result.active_config}. Gợi ý trong giỏ hàng dùng ${formatInt(result.n_rules)} luật của cấu hình này.` });
      configs.retry();
    } catch {
      setMessage({ kind: "error", text: `Không chuyển được sang ${configId}. Vui lòng thử lại.` });
    } finally {
      setPending(null);
    }
  }

  const data = configs.data;
  return (
    <div className="settings">
      <div className="title-row">
        <div>
          <h1>Cấu hình luật</h1>
          <p className="subtitle">
            {data ? <>Đang dùng <strong>{data.active_config}</strong> - <Link to="/">Xem gợi ý trong cửa hàng</Link></> : "Đang tải"}
          </p>
        </div>
      </div>
      {message && <p className={`notice${message.kind === "error" ? " is-error" : ""}`} role="status">{message.text}</p>}
      {configs.status === "error" && !data && <ErrorBlock message="Không tải được danh sách cấu hình" onRetry={configs.retry} />}
      {data?.items.map((config) => (
        <section key={config.config_id} className="settings-row" aria-labelledby={`config-${config.config_id}`}>
          <div className="settings-label">
            <h2 id={`config-${config.config_id}`}>{config.config_id}</h2>
            <p>{config.description}</p>
          </div>
          <div className="settings-panel">
            <dl className="kv compact">
              <div><dt>Thuật toán</dt><dd>{ALGORITHM_LABEL[config.algorithm] ?? config.algorithm}</dd></div>
              <div><dt>min_support</dt><dd className="num">{decimal(config.min_support)}</dd></div>
              <div><dt>min_confidence</dt><dd className="num">{decimal(config.min_confidence)}</dd></div>
              <div><dt>Hàm điểm</dt><dd>{SCORING_LABEL[config.scoring] ?? config.scoring}</dd></div>
              <div><dt>Số luật</dt><dd className="num">{formatInt(config.n_rules)}</dd></div>
              <div><dt>Dữ liệu khai phá</dt><dd className="num">{formatInt(config.n_transactions)} đơn, {formatInt(config.vocab_size)} sản phẩm</dd></div>
            </dl>
            <div className="settings-actions">
              {config.active ? (
                <span className="pill pill-positive">Đang dùng</span>
              ) : (
                <button type="button" className="btn primary" disabled={pending !== null}
                  onClick={() => activate(config.config_id)}>
                  {pending === config.config_id ? "Đang chuyển" : "Dùng cấu hình này"}
                </button>
              )}
              {config.is_default && <span className="meta">Mặc định khi khởi động</span>}
            </div>
          </div>
        </section>
      ))}
    </div>
  );
}
