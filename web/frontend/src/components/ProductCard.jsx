// The san pham: anh, ten, quay hang, so don da mua (du lieu khong co gia ban), nut them hoac bo chon so luong
import { useCart } from "../hooks/useCart.jsx";
import { formatInt } from "../lib/format.js";
import { ProductImage } from "./ProductImage.jsx";
import { QuantityStepper } from "./QuantityStepper.jsx";

export function popularityText(popularity) {
  return popularity > 0 ? `${formatInt(popularity)} đơn đã mua` : "Chưa có đơn nào";
}

export function ProductCard({ product }) {
  const cart = useCart();
  const inCart = cart.has(product.product_id);
  return (
    <article className="product-card">
      <ProductImage product={product} />
      <div className="product-body">
        <h3 className="product-name" title={product.name}>{product.name}</h3>
        <p className="product-meta">{product.aisle}</p>
        <p className="product-sold num">{popularityText(product.popularity)}</p>
      </div>
      {inCart ? (
        <QuantityStepper product={product} />
      ) : (
        <button type="button" className="btn buy" disabled={cart.isFull} onClick={() => cart.add(product)}
          aria-label={cart.isFull ? undefined : `Thêm ${product.name} vào giỏ`}>
          {cart.isFull ? "Giỏ đã đầy" : "Thêm vào giỏ"}
        </button>
      )}
    </article>
  );
}
