// Cot gio hang ben phai cua cua hang (man hinh rong): vai mon dau tien cua gio va khung goi y luon hien
import { Link } from "react-router";
import { MAX_CART_ITEMS, RAIL_CART_ROWS } from "../config.js";
import { useCart } from "../hooks/useCart.jsx";
import { useRecommendations } from "../hooks/useRecommendations.js";
import { formatInt } from "../lib/format.js";
import { CartLine } from "./CartLine.jsx";
import { RecommendationList } from "./RecommendationList.jsx";
import { EmptyBlock } from "./States.jsx";

export function CartRail() {
  const cart = useCart();
  const recs = useRecommendations(cart.items);
  const shown = cart.items.slice(0, RAIL_CART_ROWS);
  const hidden = cart.items.length - shown.length;

  return (
    <aside className="cart-rail" aria-label="Giỏ hàng">
      <section className="rail-section" aria-labelledby="cart-title">
        <div className="section-head">
          <h2 id="cart-title">Giỏ hàng <span className="count num">{cart.items.length}</span></h2>
          {cart.items.length > 0 && <button type="button" className="text-btn" onClick={cart.clear}>Xóa hết</button>}
        </div>
        {cart.isFull && <p className="section-note">Giỏ đã đạt tối đa {formatInt(MAX_CART_ITEMS)} sản phẩm</p>}
        {cart.items.length === 0 ? (
          <EmptyBlock>Thêm sản phẩm để xem những món thường được mua cùng</EmptyBlock>
        ) : (
          <>
            <ul className="cart-lines">
              {shown.map((item) => <CartLine key={item.product_id} item={item} />)}
            </ul>
            <Link to="/cart" className="card-link">
              {hidden > 0 ? `Xem cả giỏ (thêm ${formatInt(hidden)} sản phẩm)` : "Xem giỏ hàng"}
            </Link>
          </>
        )}
      </section>
      <RecommendationList recs={recs} />
    </aside>
  );
}
