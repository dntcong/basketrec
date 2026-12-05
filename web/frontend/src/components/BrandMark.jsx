// Dau nhan dien: hai tap muc giao nhau (X va Y), vong ben phai mang mau cua luat
export function BrandMark({ size = 22 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 22 22" aria-hidden="true" focusable="false">
      <circle cx="8" cy="11" r="6.25" fill="none" stroke="var(--text)" strokeWidth="1.8" />
      <circle cx="14" cy="11" r="6.25" fill="none" stroke="var(--rule-hue)" strokeWidth="1.8" />
    </svg>
  );
}
