import { useSearchParams } from "react-router";
import { api } from "../api/client.js";
import { Pager, ProductGrid } from "../components/ProductGrid.jsx";
import { useApi } from "../hooks/useApi.js";
import { formatInt } from "../lib/format.js";

export function SearchPage() {
  const [params, setParams] = useSearchParams();
  const q = (params.get("q") ?? "").trim();
  const page = Number(params.get("page")) || 1;
  const results = useApi((signal) => api.products({ q, page }, signal), [q, page]);

  return (
    <>
      <div className="title-row">
        <div>
          <h1>Kết quả cho “{q}”</h1>
          <p className="subtitle">
            {results.data ? `${formatInt(results.data.total)} sản phẩm khớp tên` : "Đang tìm"}
          </p>
        </div>
      </div>
      <ProductGrid status={results.status} items={results.data?.items ?? null} onRetry={results.retry}
        emptyText="Không có sản phẩm nào khớp tên này" />
      {results.data && (
        <Pager page={page} pageSize={results.data.page_size} total={results.data.total}
          onPage={(next) => setParams({ q, page: String(next) })} />
      )}
    </>
  );
}
