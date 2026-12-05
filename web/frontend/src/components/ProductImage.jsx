// Anh san pham (anh rieng hoac anh quay hang); khong co anh thi la mot o mau trung tinh mang ten quay
export function ProductImage({ product, className = "" }) {
  if (!product.image_url) {
    return <div className={`product-image is-empty ${className}`} aria-hidden="true">{product.aisle}</div>;
  }
  return (
    <img className={`product-image ${className}`} src={product.image_url} alt="" loading="lazy" decoding="async"
      width="320" height="320" />
  );
}
