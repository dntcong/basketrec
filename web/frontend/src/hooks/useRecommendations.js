// Goi /recommend moi khi gio doi (cho 250 ms de gop cac thay doi lien tiep); giu ket qua cu trong luc tai lai.
// Ket qua di kem gio da tao ra no (basket) de nhan "Vi gio co ..." van dung khi gio vua doi;
// goi loi thi bo ket qua cu vi no khong con khop voi gio hien tai.
import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client.js";
import { RECOMMEND_DEBOUNCE_MS, RECOMMEND_TOP_N } from "../config.js";

export function useRecommendations(cartItems) {
  const [state, setState] = useState({ status: "loading", data: null, basket: [], error: null });
  const [attempt, setAttempt] = useState(0);
  const key = cartItems.map((item) => item.product_id).join(",");

  useEffect(() => {
    const controller = new AbortController();
    const basket = cartItems;              // gio cua lan render lam key doi, ung voi yeu cau nay
    setState((current) => ({ ...current, status: current.data ? "refreshing" : "loading", error: null }));
    const timer = setTimeout(() => {
      api.recommend(basket.map((item) => item.product_id), RECOMMEND_TOP_N, controller.signal)
        .then((data) => setState({ status: "ready", data, basket, error: null }))
        .catch((error) => {
          if (error.name !== "AbortError") setState({ status: "error", data: null, basket: [], error });
        });
    }, RECOMMEND_DEBOUNCE_MS);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, attempt]);

  const retry = useCallback(() => setAttempt((n) => n + 1), []);
  // Lan render ngay sau khi gio doi (truoc khi effect chay) da coi ket qua cu la dang cap nhat
  const basketKey = state.basket.map((item) => item.product_id).join(",");
  const status = state.status === "ready" && basketKey !== key ? "refreshing" : state.status;
  return { ...state, status, retry };
}
