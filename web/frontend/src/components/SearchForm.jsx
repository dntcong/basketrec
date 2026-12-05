// O tim kiem tren thanh dau trang. Ten san pham trong du lieu la tieng Anh nen vi du goi y bang tieng Anh.
import { useState } from "react";
import { useNavigate } from "react-router";
import { MAX_QUERY_LENGTH } from "../config.js";

export function SearchForm({ initial = "" }) {
  const [text, setText] = useState(initial);
  const navigate = useNavigate();
  return (
    <form role="search" className="search-form" onSubmit={(event) => {
      event.preventDefault();
      const q = text.trim();
      if (q) navigate(`/search?q=${encodeURIComponent(q)}`);
    }}>
      <label className="visually-hidden" htmlFor="search-input">Tìm sản phẩm</label>
      <input id="search-input" type="search" className="input" placeholder="Tìm sản phẩm, ví dụ: banana, yogurt"
        value={text} maxLength={MAX_QUERY_LENGTH} onChange={(event) => setText(event.target.value)} />
      <button type="submit" className="btn primary">Tìm</button>
    </form>
  );
}
