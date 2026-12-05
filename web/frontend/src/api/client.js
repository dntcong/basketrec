import { API_BASE } from "../config.js";

export class ApiError extends Error {
  constructor(status, body) {
    super(body?.error?.message ?? `HTTP ${status}`);
    this.status = status;
    this.code = body?.error?.code;
  }
}

async function request(path, { method = "GET", body, signal } = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    method,
    signal,
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(response.status, data);
  return data;
}

function query(params) {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== "") search.set(key, String(value));
  }
  const text = search.toString();
  return text ? `?${text}` : "";
}

export const api = {
  products: (params, signal) => request(`/products${query(params)}`, { signal }),
  popular: (limit, signal) => request(`/products/popular${query({ limit })}`, { signal }),
  departments: (signal) => request("/departments", { signal }),
  aisles: (departmentId, signal) => request(`/aisles${query({ department_id: departmentId })}`, { signal }),
  recommend: (cartItems, topN, signal) =>
    request("/recommend", { method: "POST", body: { cart_items: cartItems, top_n: topN }, signal }),
  rules: (params, signal) => request(`/rules${query(params)}`, { signal }),
  ruleGraph: (limit, signal) => request(`/rules/graph${query({ limit })}`, { signal }),
  configs: (signal) => request("/configs", { signal }),
  activateConfig: (configId) => request(`/configs/${encodeURIComponent(configId)}/activate`, { method: "POST" }),
  stats: (signal) => request("/stats", { signal }),
};
