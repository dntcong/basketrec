// Thanh trai cua khu quan tri: tra cuu luat, chon cau hinh luat, tai lieu API
import { Link, useLocation } from "react-router";
import { DOCS_URL } from "../config.js";

const ITEMS = [
  { to: "/admin/rules", label: "Luật kết hợp" },
  { to: "/admin/configs", label: "Cấu hình luật" },
];

export function AdminNav({ onNavigate }) {
  const { pathname } = useLocation();
  return (
    <>
      <nav className="nav" aria-label="Quản trị">
        {ITEMS.map((item) => (
          <Link key={item.to} to={item.to} className="nav-item" aria-current={pathname === item.to ? "page" : undefined}
            onClick={onNavigate}>
            {item.label}
          </Link>
        ))}
        <a className="nav-item" href={DOCS_URL} target="_blank" rel="noreferrer">Tài liệu API</a>
      </nav>
      <div className="bottom">
        <Link to="/" className="nav-item" onClick={onNavigate}>Về cửa hàng</Link>
      </div>
    </>
  );
}
