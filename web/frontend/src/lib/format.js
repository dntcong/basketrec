// Dinh dang so kieu Viet Nam (dau cham phan nghin, dau phay thap phan); gia tri thieu hien dau gach
import { LOCALE } from "../config.js";

const formatters = new Map();

function formatter(digits) {
  if (!formatters.has(digits)) {
    formatters.set(digits, new Intl.NumberFormat(LOCALE, { minimumFractionDigits: digits, maximumFractionDigits: digits }));
  }
  return formatters.get(digits);
}

const missing = (value) => value === null || value === undefined || Number.isNaN(value);

export const formatInt = (value) => (missing(value) ? "-" : formatter(0).format(value));
export const formatDecimal = (value, digits = 2) => (missing(value) ? "-" : formatter(digits).format(value));
export const formatPercent = (value, digits = 1) => (missing(value) ? "-" : `${formatter(digits).format(value * 100)}%`);
