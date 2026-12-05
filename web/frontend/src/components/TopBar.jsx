// Thanh dau trang dung chung: nut menu (dien thoai), ten san pham, o tim kiem (cua hang), lien ket khu kia va nut gio
import { Link, useLocation, useSearchParams } from "react-router";
import { useCart } from "../hooks/useCart.jsx";
import { formatInt } from "../lib/format.js";
import { BrandMark } from "./BrandMark.jsx";
import { SearchForm } from "./SearchForm.jsx";

export function TopBar({ area, menuOpen, onMenu }) {
  const cart = useCart();
  const { pathname } = useLocation();
  const [params] = useSearchParams();
  const q = pathname === "/search" ? params.get("q") ?? "" : "";
  const isShop = area === "shop";

  return (
    <header className={`topbar is-${area}`}>
      <button type="button" className="text-btn menu-btn" onClick={onMenu} aria-expanded={menuOpen}>
        {isShop ? "Danh mục" : "Menu"}
      </button>
      <Link to={isShop ? "/" : "/admin/rules"} className="brand">
        <BrandMark />
        <span>BasketRec</span>
        {!isShop && <span className="brand-scope">Quản trị</span>}
      </Link>
      {isShop && <SearchForm key={q} initial={q} />}
      <div className="topbar-actions">
        {isShop ? (
          <>
            <Link to="/admin/rules" className="topbar-link">Quản trị</Link>
            <Link to="/cart" className="cart-button" aria-current={pathname === "/cart" ? "page" : undefined}
              aria-label={`Giỏ hàng, ${formatInt(cart.items.length)} sản phẩm`}>
              <span>Giỏ hàng</span>
              <span key={cart.units} className="badge num">{formatInt(cart.items.length)}</span>
            </Link>
          </>
        ) : (
          <Link to="/" className="topbar-link">Về cửa hàng</Link>
        )}
      </div>
    </header>
  );
}
