import { useSearchParams } from "react-router";
import { api } from "../api/client.js";
import { Pager, ProductGrid } from "../components/ProductGrid.jsx";
import { POPULAR_LIMIT } from "../config.js";
import { useApi } from "../hooks/useApi.js";
import { formatInt } from "../lib/format.js";

export function HomePage({ departments }) {
  const [params, setParams] = useSearchParams();
  const departmentId = Number(params.get("department")) || null;
  const page = Number(params.get("page")) || 1;
  const department = departments.find((d) => d.department_id === departmentId);

  const products = useApi(
    (signal) => (departmentId
      ? api.products({ department_id: departmentId, page }, signal)
      : api.popular(POPULAR_LIMIT, signal)),
    [departmentId, page],
  );
  const items = products.data?.items ?? null;

  return (
    <>
      <div className="title-row">
        <div>
          <h1>{department ? department.name : "Sản phẩm bán chạy"}</h1>
          <p className="subtitle">
            {department
              ? `${formatInt(department.n_products)} sản phẩm, xếp theo số đơn đã mua`
              : `${formatInt(POPULAR_LIMIT)} sản phẩm có nhiều đơn mua nhất`}
          </p>
        </div>
      </div>
      <ProductGrid status={products.status} items={items} onRetry={products.retry}
        emptyText="Ngành hàng này chưa có sản phẩm" />
      {departmentId && products.data && (
        <Pager page={page} pageSize={products.data.page_size} total={products.data.total}
          onPage={(next) => setParams({ department: String(departmentId), page: String(next) })} />
      )}
    </>
  );
}
