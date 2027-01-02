import DOMPurify from "dompurify";

const TAG_RE = /<\/?[a-z][\s\S]*>/i;

// HTML из редактора проходит через санитайзер;
// обычный текст (старые записи) экранируется и получает переносы строк
export function renderHtml(text) {
  if (!text) return "";
  const s = String(text);
  if (!TAG_RE.test(s)) {
    const esc = s.replace(
      /[&<>"]/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c],
    );
    return esc.replace(/\r?\n/g, "<br>");
  }
  return DOMPurify.sanitize(s);
}
