// Thanh trai cua cua hang: San pham ban chay, roi cac nganh hang chia theo nhom trong DEPARTMENT_GROUPS
import { Link, useLocation, useSearchParams } from "react-router";
import { DEPARTMENT_GROUPS } from "../config.js";

function groupDepartments(departments) {
  const byKey = new Map(departments.map((d) => [d.name_en, d]));
  const groups = DEPARTMENT_GROUPS.map((group) => ({
    label: group.label,
    items: group.departments.map((key) => byKey.get(key)).filter(Boolean),
  }));
  const placed = new Set(groups.flatMap((group) => group.items.map((d) => d.department_id)));
  groups[groups.length - 1].items.push(...departments.filter((d) => !placed.has(d.department_id)));
  return groups.filter((group) => group.items.length > 0);
}

export function CategoryNav({ departments, onNavigate }) {
  const { pathname } = useLocation();
  const [params] = useSearchParams();
  const activeDepartment = pathname === "/" ? Number(params.get("department")) || null : null;
  const current = (active) => (active ? "page" : undefined);

  return (
    <>
      <nav className="nav" aria-label="Cửa hàng">
        <Link to="/" className="nav-item" aria-current={current(pathname === "/" && !activeDepartment)} onClick={onNavigate}>
          Sản phẩm bán chạy
        </Link>
      </nav>
      {groupDepartments(departments).map((group, index) => (
        <nav key={group.label} className="nav nav-group" aria-labelledby={`nav-group-${index}`}>
          <p className="group-label" id={`nav-group-${index}`}>{group.label}</p>
          {group.items.map((d) => (
            <Link key={d.department_id} to={`/?department=${d.department_id}`} className="nav-item"
              aria-current={current(activeDepartment === d.department_id)} onClick={onNavigate}>
              <span className="nav-label">{d.name}</span>
            </Link>
          ))}
        </nav>
      ))}
      <div className="bottom">
        <Link to="/credits" className="nav-item" aria-current={current(pathname === "/credits")} onClick={onNavigate}>
          Nguồn ảnh
        </Link>
        {/* tren dien thoai thanh dau trang khong con cho cho lien ket Quan tri */}
        <Link to="/admin/rules" className="nav-item phone-only" onClick={onNavigate}>Quản trị</Link>
      </div>
    </>
  );
}
