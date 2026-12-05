import { formatInt } from "../lib/format.js";
import { ProductCard } from "./ProductCard.jsx";
import { EmptyBlock, ErrorBlock } from "./States.jsx";

const SKELETON_COUNT = 8;

export function ProductGrid({ status, items, onRetry, emptyText }) {
  if (status === "loading") {
    return (
      <div className="product-grid" aria-busy="true" aria-label="Đang tải sản phẩm">
        {Array.from({ length: SKELETON_COUNT }, (_, i) => (
          <div key={i} className="product-card">
            <div className="product-image skeleton" />
            <div className="product-body">
              <div className="skeleton line" />
              <div className="skeleton line short" />
            </div>
          </div>
        ))}
      </div>
    );
  }
  if (status === "error" && !items) return <ErrorBlock message="Không tải được danh sách sản phẩm" onRetry={onRetry} />;
  if (!items?.length) return <EmptyBlock>{emptyText}</EmptyBlock>;
  return (
    <div className="product-grid" aria-busy={status === "refreshing"}>
      {items.map((product) => <ProductCard key={product.product_id} product={product} />)}
    </div>
  );
}

export function Pager({ page, pageSize, total, onPage }) {
  if (total <= pageSize) return null;      // mot trang: so luong da co o dong phu de
  const first = (page - 1) * pageSize + 1;
  const last = Math.min(page * pageSize, total);
  return (
    <div className="pager">
      <span className="num">{formatInt(first)}-{formatInt(last)} / {formatInt(total)} sản phẩm</span>
      <div className="pager-actions">
        <button type="button" className="btn" disabled={page <= 1} onClick={() => onPage(page - 1)}>Trang trước</button>
        <button type="button" className="btn" disabled={last >= total} onClick={() => onPage(page + 1)}>Trang sau</button>
      </div>
    </div>
  );
}
