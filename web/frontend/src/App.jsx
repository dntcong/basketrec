// Hai khu cua ung dung: cua hang (danh muc trai, gio phai) va quan tri (luat, cau hinh). Ca hai dung chung
// mot khung chu L mau nhat (thanh dau trang + thanh trai) quanh mot tam trang chua noi dung.
import { useEffect, useState } from "react";
import { Link, Outlet, Route, Routes, useLocation } from "react-router";
import { api } from "./api/client.js";
import { AdminNav } from "./components/AdminNav.jsx";
import { CartRail } from "./components/CartRail.jsx";
import { CategoryNav } from "./components/CategoryNav.jsx";
import { TopBar } from "./components/TopBar.jsx";
import { AdminConfigsPage } from "./pages/AdminConfigsPage.jsx";
import { AdminRulesPage } from "./pages/AdminRulesPage.jsx";
import { CartPage } from "./pages/CartPage.jsx";
import { CreditsPage } from "./pages/CreditsPage.jsx";
import { HomePage } from "./pages/HomePage.jsx";
import { SearchPage } from "./pages/SearchPage.jsx";

function NotFoundPage() {
  return (
    <div className="title-row">
      <div>
        <h1>Không tìm thấy trang</h1>
        <p className="subtitle"><Link to="/">Về cửa hàng</Link></p>
      </div>
    </div>
  );
}

// Khung chung: thanh dau trang, thanh trai (tren dien thoai thanh tam phu toan man hinh), tam noi dung
function Shell({ area, nav, rail = null }) {
  const location = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  useEffect(() => setMenuOpen(false), [location.pathname, location.search]);

  return (
    <div className={`app is-${area}`}>
      <TopBar area={area} menuOpen={menuOpen} onMenu={() => setMenuOpen(true)} />
      <aside className={`sidebar${menuOpen ? " open" : ""}`} aria-label={area === "shop" ? "Danh mục sản phẩm" : "Quản trị"}>
        <button type="button" className="text-btn sheet-close" onClick={() => setMenuOpen(false)}>Đóng</button>
        {nav(() => setMenuOpen(false))}
      </aside>
      <main className={`sheet${rail ? " has-rail" : ""}`}>
        <div className="sheet-main"><Outlet /></div>
        {rail}
      </main>
    </div>
  );
}

function ShopLayout({ departments }) {
  const { pathname } = useLocation();
  return (
    <Shell area="shop" nav={(close) => <CategoryNav departments={departments} onNavigate={close} />}
      rail={pathname === "/cart" ? null : <CartRail />} />
  );
}

export default function App() {
  const [departments, setDepartments] = useState([]);

  useEffect(() => {
    const controller = new AbortController();
    api.departments(controller.signal).then((data) => setDepartments(data.items)).catch(() => setDepartments([]));
    return () => controller.abort();
  }, []);

  return (
    <Routes>
      <Route element={<Shell area="admin" nav={(close) => <AdminNav onNavigate={close} />} />}>
        <Route path="/admin/rules" element={<AdminRulesPage />} />
        <Route path="/admin/configs" element={<AdminConfigsPage />} />
      </Route>
      <Route element={<ShopLayout departments={departments} />}>
        <Route path="/" element={<HomePage departments={departments} />} />
        <Route path="/search" element={<SearchPage />} />
        <Route path="/cart" element={<CartPage />} />
        <Route path="/credits" element={<CreditsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
