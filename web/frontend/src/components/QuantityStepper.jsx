// Bo chon so luong (- so luong +). O so luong 1, nut tru bo mon khoi gio.
import { MAX_QUANTITY } from "../config.js";
import { useCart } from "../hooks/useCart.jsx";

export function QuantityStepper({ product, className = "" }) {
  const cart = useCart();
  const quantity = cart.quantityOf(product.product_id);
  const set = (next) => cart.setQuantity(product.product_id, next);
  return (
    <div className={`stepper ${className}`} role="group" aria-label={`Số lượng ${product.name}`}>
      <button type="button" onClick={() => set(quantity - 1)}
        aria-label={quantity === 1 ? `Bỏ ${product.name} khỏi giỏ` : `Giảm số lượng ${product.name}`}>
        <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8h9" /></svg>
      </button>
      <span className="num" aria-live="polite">{quantity}</span>
      <button type="button" onClick={() => set(quantity + 1)} disabled={quantity >= MAX_QUANTITY}
        aria-label={`Tăng số lượng ${product.name}`}>
        <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8h9M8 3.5v9" /></svg>
      </button>
    </div>
  );
}
