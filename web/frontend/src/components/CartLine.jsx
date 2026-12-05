// Mot dong trong gio: anh, ten, quay hang, bo chon so luong, nut bo. Ban "full" o trang Gio hang co them so don.
import { ProductImage } from "./ProductImage.jsx";
import { popularityText } from "./ProductCard.jsx";
import { QuantityStepper } from "./QuantityStepper.jsx";

export function CartLine({ item, full = false, onRemove }) {
  return (
    <li className={`cart-line${full ? " is-full" : ""}`}>
      <ProductImage product={item} className="cart-thumb" />
      <div className="cart-line-text">
        <span className="cart-name" title={item.name}>{item.name}</span>
        <span className="cart-meta">{full ? `${item.aisle} · ${popularityText(item.popularity)}` : item.aisle}</span>
      </div>
      <QuantityStepper product={item} className="small" />
      {full && (
        <button type="button" className="text-btn cart-remove" onClick={() => onRemove(item.product_id)}
          aria-label={`Xóa ${item.name} khỏi giỏ`}>
          Xóa
        </button>
      )}
    </li>
  );
}
