// Cau hinh giao dien. Goc API doi duoc bang bien moi truong VITE_API_BASE luc build.
export const API_BASE = import.meta.env.VITE_API_BASE ?? "/api/v1";
export const DOCS_URL = import.meta.env.VITE_DOCS_URL ?? "/api/docs/";
export const CREDITS_URL = import.meta.env.VITE_CREDITS_URL ?? "/images/credits.json";

export const RECOMMEND_TOP_N = 10;
export const RECOMMEND_DEBOUNCE_MS = 250;   // chan goi API don dap khi gio doi lien tuc
export const POPULAR_LIMIT = 24;
export const EMPTY_CART_POPULAR_LIMIT = 12; // so san pham ban chay o trang Gio hang khi gio rong (chia het cho 2, 3, 4, 6 cot)
export const NETWORK_EDGES = 40;
export const CART_STORAGE_KEY = "basketrec.cart.v1";
export const MAX_CART_ITEMS = 100;          // khop maxCartItems cua backend (web/backend/src/config.js)
export const MAX_QUERY_LENGTH = 100;        // khop maxQueryLength cua backend
export const MAX_QUANTITY = 99;             // so luong toi da cua mot mon trong gio
export const RAIL_CART_ROWS = 4;            // so dong gio hang hien o cot phai, phan con lai xem o trang Gio hang
export const LOCALE = "vi-VN";

// Nhom nganh hang o thanh trai, theo khoa tieng Anh cua bo du lieu (name_en). Trong moi nhom, nganh hang
// xep theo ty le luot mua giam dan (Hinh 4.4); nganh hang moi khong co trong bang nay roi vao nhom cuoi.
export const DEPARTMENT_GROUPS = [
  { label: "Thực phẩm tươi", departments: ["produce", "dairy eggs", "frozen", "bakery", "deli", "meat seafood"] },
  { label: "Thực phẩm khô", departments: ["pantry", "canned goods", "dry goods pasta", "breakfast", "international", "bulk"] },
  { label: "Đồ uống và ăn vặt", departments: ["snacks", "beverages", "alcohol"] },
  { label: "Gia đình", departments: ["household", "personal care", "babies", "pets"] },
  { label: "Ngành hàng khác", departments: ["missing", "other"] },
];
