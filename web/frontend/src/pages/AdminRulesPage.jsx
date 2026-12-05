import { useState } from "react";
import { Link, useSearchParams } from "react-router";
import { api } from "../api/client.js";
import { RuleNetwork } from "../components/RuleNetwork.jsx";
import { ErrorBlock } from "../components/States.jsx";
import { MAX_QUERY_LENGTH, NETWORK_EDGES } from "../config.js";
import { useApi } from "../hooks/useApi.js";
import { formatDecimal, formatInt, formatPercent } from "../lib/format.js";

const SORTS = [
  { id: "lift", label: "Lift" },
  { id: "confidence", label: "Confidence" },
  { id: "support", label: "Số đơn" },
];

export function AdminRulesPage() {
  const [params, setParams] = useSearchParams();
  const sort = params.get("sort") ?? "lift";
  const q = params.get("q") ?? "";
  const minLift = params.get("min_lift") ?? "";
  const page = Number(params.get("page")) || 1;
  const [text, setText] = useState(q);
  const [liftText, setLiftText] = useState(minLift);

  const rules = useApi((signal) => api.rules({ sort, q, min_lift: minLift, page }, signal), [sort, q, minLift, page]);
  const graph = useApi((signal) => api.ruleGraph(NETWORK_EDGES, signal), []);
  const update = (changes) => {
    const next = { sort, q, min_lift: minLift, page: "1", ...changes };
    setParams(Object.fromEntries(Object.entries(next).filter(([, v]) => v !== "" && v !== null)));
  };
  const data = rules.data;
  const first = data ? (data.page - 1) * data.page_size + 1 : 0;
  const last = data ? Math.min(data.page * data.page_size, data.total) : 0;

  return (
    <>
      <div className="title-row">
        <div>
          <h1>Luật kết hợp</h1>
          <p className="subtitle">
            {data ? <>Cấu hình <strong>{data.config_id}</strong> đang phục vụ gợi ý - <Link to="/admin/configs">Đổi cấu hình</Link></> : "Đang tải"}
          </p>
        </div>
      </div>

      <form className="filters" onSubmit={(event) => { event.preventDefault(); update({ q: text.trim(), min_lift: liftText.trim() }); }}>
        <label className="visually-hidden" htmlFor="rule-search">Tìm theo tên sản phẩm</label>
        <input id="rule-search" type="search" className="input" placeholder="Tìm theo tên sản phẩm" value={text}
          maxLength={MAX_QUERY_LENGTH} onChange={(event) => setText(event.target.value)} />
        <label className="inline-field" htmlFor="rule-min-lift">
          <span>Lift từ</span>
          <input id="rule-min-lift" type="number" min="0" step="0.1" className="input input-short" value={liftText}
            onChange={(event) => setLiftText(event.target.value)} />
        </label>
        <button type="submit" className="btn">Lọc</button>
        <span className="spacer" />
        <div className="segmented" role="group" aria-label="Sắp xếp theo">
          {SORTS.map((option) => (
            <button key={option.id} type="button" aria-pressed={sort === option.id} onClick={() => update({ sort: option.id })}>
              {option.label}
            </button>
          ))}
        </div>
      </form>

      <div className="rules-layout">
        <section className="panel" aria-labelledby="rules-table-title">
          <header>
            <h2 id="rules-table-title">Danh sách luật</h2>
            {data && <span className="meta num">{formatInt(first)}-{formatInt(last)} / {formatInt(data.total)} luật</span>}
          </header>
          {rules.status === "error" && !data && <ErrorBlock message="Không tải được danh sách luật" onRetry={rules.retry} />}
          {rules.status === "loading" && <div className="skeleton table-skeleton" aria-label="Đang tải" />}
          {data && data.items.length === 0 && <p className="empty">Không có luật nào khớp bộ lọc</p>}
          {data && data.items.length > 0 && (
            <div className="table-wrap">
              <table className="table rules-table">
                <thead>
                  <tr>
                    <th scope="col">Tiền đề</th>
                    <th scope="col">Hệ quả</th>
                    <th scope="col" className="num">Số đơn</th>
                    <th scope="col" className="num">Confidence</th>
                    <th scope="col" className="num">Lift</th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((rule) => (
                    <tr key={rule.rule_id}>
                      <td>{rule.antecedent.map((p) => p.name).join(" + ")}</td>
                      <td>{rule.consequent.name}</td>
                      <td className="num">{formatInt(rule.support_count)}</td>
                      <td className="num">{formatPercent(rule.confidence, 1)}</td>
                      <td className="num">{formatDecimal(rule.lift, 2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {data && data.total > data.page_size && (
            <div className="pager">
              <span />
              <div className="pager-actions">
                <button type="button" className="btn" disabled={page <= 1} onClick={() => update({ page: String(page - 1) })}>Trang trước</button>
                <button type="button" className="btn" disabled={last >= data.total} onClick={() => update({ page: String(page + 1) })}>Trang sau</button>
              </div>
            </div>
          )}
        </section>

        <section className="panel" aria-labelledby="network-title">
          <header>
            <h2 id="network-title">Mạng luật có lift cao nhất</h2>
            {graph.data && <span className="meta num">{formatInt(graph.data.edges.length)} luật một tiền đề</span>}
          </header>
          {graph.status === "error" && <ErrorBlock message="Không tải được đồ thị luật" onRetry={graph.retry} />}
          {graph.status === "loading" && <div className="skeleton network-skeleton" aria-label="Đang tải" />}
          {graph.data && <RuleNetwork graph={graph.data} />}
          <p className="section-note">Mũi tên đi từ tiền đề tới hệ quả; nét càng đậm, lift càng cao</p>
        </section>
      </div>
    </>
  );
}
