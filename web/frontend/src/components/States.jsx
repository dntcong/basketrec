// Trang thai loi va trang thai rong dung chung: giu khung cua khoi, mot cau ngan, nut thu lai neu can
export function ErrorBlock({ message, onRetry }) {
  return (
    <div className="state-block" role="alert">
      <span>{message}</span>
      {onRetry && <button type="button" className="text-btn" onClick={onRetry}>Thử lại</button>}
    </div>
  );
}

export function EmptyBlock({ children }) {
  return <p className="empty">{children}</p>;
}
