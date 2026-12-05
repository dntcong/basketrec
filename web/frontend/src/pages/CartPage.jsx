// Trang Gio hang: toan bo mon trong gio ben trai, goi y "Thuong duoc mua cung" ben phai.
// Khi gio rong, goi y chi la hang ban chay nen thay bang luoi san pham ban chay de bat dau mua ngay.
import { Link } from "react-router";
import { api } from "../api/client.js";
import { CartLine } from "../components/CartLine.jsx";
import { ProductGrid } from "../components/ProductGrid.jsx";
import { RecommendationList } from "../components/RecommendationList.jsx";
import { EMPTY_CART_POPULAR_LIMIT, MAX_CART_ITEMS } from "../config.js";
import { useApi } from "../hooks/useApi.js";
import { useCart } from "../hooks/useCart.jsx";
import { useRecommendations } from "../hooks/useRecommendations.js";
import { formatInt } from "../lib/format.js";

function FilledCart({ cart }) {
  const recs = useRecommendations(cart.items);
  return (
    <div className="cart-page">
      <section className="cart-page-items" aria-labelledby="cart-title">
        <h2 id="cart-title" className="visually-hidden">Sản phẩm trong giỏ <span className="count num">{cart.items.length}</span></h2>
        {cart.isFull && <p className="section-note">Giỏ đã đạt tối đa {formatInt(MAX_CART_ITEMS)} sản phẩm</p>}
        <ul className="cart-lines">
          {cart.items.map((item) => <CartLine key={item.product_id} item={item} full onRemove={cart.remove} />)}
        </ul>
      </section>
      <RecommendationList recs={recs} />
    </div>
  );
}

function EmptyCart() {
  const popular = useApi((signal) => api.popular(EMPTY_CART_POPULAR_LIMIT, signal), []);
  return (
    <section className="cart-suggest" aria-labelledby="suggest-title">
      <div className="section-head">
        <h2 id="suggest-title">Sản phẩm bán chạy</h2>
        <Link to="/" className="card-link">Xem tất cả</Link>
      </div>
      <ProductGrid status={popular.status} items={popular.data?.items ?? null} onRetry={popular.retry}
        emptyText="Chưa có sản phẩm nào" />
    </section>
  );
}

export function CartPage() {
  const cart = useCart();
  const count = cart.items.length;

  return (
    <>
      <div className="title-row">
        <div>
          <h1>Giỏ hàng</h1>
          <p className="subtitle">
            {count > 0 ? `${formatInt(count)} sản phẩm, ${formatInt(cart.units)} món` : "Giỏ hàng đang trống"}
          </p>
        </div>
        {count > 0 && <button type="button" className="text-btn" onClick={cart.clear}>Xóa hết</button>}
      </div>
      {count > 0 ? <FilledCart cart={cart} /> : <EmptyCart />}
    </>
  );
}
