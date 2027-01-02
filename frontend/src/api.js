import axios from "axios";

const IS_APP = !!window.Capacitor;
const BASE = IS_APP ? "https://dachnikapp.ru/api" : "/api";
export const API_ORIGIN = IS_APP ? "https://dachnikapp.ru" : "";
export const api = axios.create({ baseURL: BASE });

export function logout() {
  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
  window.dispatchEvent(new Event("auth-lost"));
}

export async function login(username, password) {
  const { data } = await axios.post(`${BASE}/token/pair`, {
    username,
    password,
  });
  localStorage.setItem("access", data.access);
  localStorage.setItem("refresh", data.refresh);
}

export const errText = (e) =>
  e?.response?.data?.detail?.toString() || e?.message || "Ошибка";

api.interceptors.request.use((cfg) => {
  const t = localStorage.getItem("access");
  if (t) cfg.headers.Authorization = `Bearer ${t}`;
  return cfg;
});

let refreshing = null;

api.interceptors.response.use(
  (r) => r,
  async (err) => {
    const orig = err.config;
    const refresh = localStorage.getItem("refresh");
    if (err.response?.status === 401 && refresh && orig && !orig._retry) {
      orig._retry = true;
      try {
        refreshing ??= axios
          .post(`${BASE}/token/refresh`, { refresh })
          .finally(() => {
            refreshing = null;
          });
        const { data } = await refreshing;
        localStorage.setItem("access", data.access);
        if (data.refresh) localStorage.setItem("refresh", data.refresh);
        orig.headers.Authorization = `Bearer ${data.access}`;
        return api(orig);
      } catch (e) {
        logout();
      }
    }
    throw err;
  },
);
