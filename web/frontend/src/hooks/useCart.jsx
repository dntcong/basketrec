// Gio hang dung chung cho moi trang, luu trong localStorage cua trinh duyet. Moi mon co so luong;
// API goi y chi nhan danh sach ma san pham khac nhau, so luong khong anh huong toi goi y.
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { CART_STORAGE_KEY, MAX_CART_ITEMS, MAX_QUANTITY } from "../config.js";

const CartContext = createContext(null);
const KEPT_FIELDS = ["product_id", "name", "aisle", "department", "image_url", "in_vocab", "popularity"];

const clampQuantity = (value) => Math.min(MAX_QUANTITY, Math.max(1, Number.isInteger(value) ? value : 1));

function readStored() {
  try {
    const parsed = JSON.parse(localStorage.getItem(CART_STORAGE_KEY) ?? "[]");
    return Array.isArray(parsed)
      ? parsed.filter((item) => Number.isInteger(item?.product_id))
        .slice(0, MAX_CART_ITEMS)
        .map((item) => ({ ...item, quantity: clampQuantity(item.quantity) }))   // gio luu tu ban cu chua co so luong
      : [];
  } catch {
    return [];
  }
}

export function CartProvider({ children }) {
  const [items, setItems] = useState(readStored);

  useEffect(() => {
    try {
      localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(items));
    } catch {
      // trinh duyet chan luu tru: gio van dung duoc trong phien hien tai
    }
  }, [items]);

  // Gio toi da MAX_CART_ITEMS mon khac nhau, bang gioi han cua API goi y
  const add = useCallback((product) => {
    setItems((current) => (current.length >= MAX_CART_ITEMS || current.some((item) => item.product_id === product.product_id)
      ? current
      : [...current, { ...Object.fromEntries(KEPT_FIELDS.map((key) => [key, product[key]])), quantity: 1 }]));
  }, []);
  const remove = useCallback((productId) => {
    setItems((current) => current.filter((item) => item.product_id !== productId));
  }, []);
  // So luong duoi 1 thi bo mon khoi gio
  const setQuantity = useCallback((productId, quantity) => {
    setItems((current) => (quantity < 1
      ? current.filter((item) => item.product_id !== productId)
      : current.map((item) => (item.product_id === productId ? { ...item, quantity: clampQuantity(quantity) } : item))));
  }, []);
  const clear = useCallback(() => setItems([]), []);

  const value = useMemo(() => {
    const quantities = new Map(items.map((item) => [item.product_id, item.quantity]));
    return {
      items,
      ids: new Set(quantities.keys()),
      units: items.reduce((sum, item) => sum + item.quantity, 0),
      isFull: items.length >= MAX_CART_ITEMS,
      add, remove, setQuantity, clear,
      has: (productId) => quantities.has(productId),
      quantityOf: (productId) => quantities.get(productId) ?? 0,
    };
  }, [items, add, remove, setQuantity, clear]);

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart() {
  const context = useContext(CartContext);
  if (!context) throw new Error("useCart phải nằm trong CartProvider");
  return context;
}
