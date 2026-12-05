Code: Ví dụ yêu cầu và phản hồi thật của API gợi ý (cấu hình fp_0.0005_0.01; số thực được làm tròn, các trường lặp lại ở phần tử thứ hai và thứ ba được rút gọn bằng "...") {#code:api-example}
```json
POST /api/v1/recommend
{ "cart_items": [47209, 27966], "top_n": 3 }

200 OK
{
  "recommendations": [
    { "product_id": 13176, "name": "Bag of Organic Bananas",
      "aisle_id": 24, "aisle": "fresh fruits",
      "department_id": 4, "department": "Rau củ quả", "department_en": "produce",
      "popularity": 9340, "in_vocab": true,
      "image_url": "/images/products/13176.webp",
      "score": 5.414, "source": "rule",
      "evidence": { "antecedent": [27966, 47209], "consequent": [13176],
                    "support_count": 275, "support": 0.0034,
                    "confidence": 0.4111, "lift": 3.521 } },
    { "product_id": 21137, "name": "Organic Strawberries", "...": "...",
      "score": 3.783, "source": "rule",
      "evidence": { "antecedent": [27966], "consequent": [21137],
                    "support_count": 841, "confidence": 0.2463, "lift": 2.926, "...": "..." } },
    { "product_id": 21903, "name": "Organic Baby Spinach", "...": "...",
      "score": 2.050, "source": "rule", "evidence": { "...": "..." } }
  ],
  "fallback_used": false,
  "config_id": "fp_0.0005_0.01",
  "unknown_items": [],
  "latency_ms": 0.75
}
```
