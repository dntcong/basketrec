// Tai du lieu tu API theo cac tham so; huy yeu cau cu khi tham so doi; giu du lieu cu trong luc tai lai,
// goi loi thi bo du lieu cu vi no khong con khop voi tham so moi
import { useCallback, useEffect, useState } from "react";

export function useApi(fetcher, deps) {
  const [state, setState] = useState({ status: "loading", data: null, error: null });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setState((current) => ({ ...current, status: current.data ? "refreshing" : "loading", error: null }));
    fetcher(controller.signal)
      .then((data) => setState({ status: "ready", data, error: null }))
      .catch((error) => {
        if (error.name !== "AbortError") setState({ status: "error", data: null, error });
      });
    return () => controller.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, attempt]);

  const retry = useCallback(() => setAttempt((n) => n + 1), []);
  return { ...state, retry };
}
