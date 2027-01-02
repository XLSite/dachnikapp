const pad = (n) => String(n).padStart(2, "0");

export const ymd = (d) =>
  `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;

export const ru = (iso) => (iso ? iso.split("-").reverse().join(".") : "");

export function inDays(n) {
  const d = new Date();
  d.setDate(d.getDate() + n);
  return ymd(d);
}
import { API_ORIGIN } from "./api";

export const mediaUrl = (u) =>
  !u ? null : u.startsWith("http") ? u : API_ORIGIN + u;
