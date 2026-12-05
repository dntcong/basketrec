// Loi co ma trang thai HTTP va the loi tra ve thong nhat {error: {code, message, details}}
export class HttpError extends Error {
  constructor(status, code, message, details = undefined) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

export function parseOrThrow(schema, input) {
  const result = schema.safeParse(input);
  if (!result.success) {
    const details = result.error.issues.map((issue) => ({ field: issue.path.join("."), message: issue.message }));
    throw new HttpError(422, "VALIDATION_ERROR", "Dữ liệu gửi lên không hợp lệ", details);
  }
  return result.data;
}

export function notFound(message) {
  return new HttpError(404, "NOT_FOUND", message);
}

// Than yeu cau co noi dung nhung khong phai JSON: bao 415 thay vi bao thieu truong
export function requireJsonBody(req, res, next) {
  if (req.is("application/json") === false) {
    next(new HttpError(415, "UNSUPPORTED_MEDIA_TYPE", "Thân yêu cầu phải là JSON"));
    return;
  }
  next();
}

// Loi 4xx do thu vien sinh ra (body-parser, express.static, router); ma khac trong khoang 4xx dung BAD_REQUEST
const CLIENT_ERRORS = {
  400: ["BAD_REQUEST", "Yêu cầu không hợp lệ"],
  403: ["FORBIDDEN", "Không có quyền truy cập tài nguyên này"],
  404: ["NOT_FOUND", "Không tìm thấy tài nguyên"],
  415: ["UNSUPPORTED_MEDIA_TYPE", "Kiểu nội dung hoặc kiểu nén của thân yêu cầu không được hỗ trợ"],
};

// Middleware cuoi cung: chuyen moi loi thanh JSON; loi doc than yeu cau JSON tra 400
export function errorHandler(err, req, res, next) {
  if (res.headersSent) {             // dang gui do thi khong doi duoc phan hoi; de Express dong ket noi
    next(err);
    return;
  }
  // Bo header ma bo xu ly truoc da dat (vi du Content-Type, Cache-Control cua tep anh) de phan hoi loi luon la JSON
  for (const name of res.getHeaderNames()) res.removeHeader(name);
  if (err instanceof HttpError) {
    res.status(err.status).json({ error: { code: err.code, message: err.message, details: err.details } });
    return;
  }
  if (err.type === "entity.parse.failed") {
    res.status(400).json({ error: { code: "INVALID_JSON", message: "Thân yêu cầu không phải JSON hợp lệ" } });
    return;
  }
  if (err.type === "entity.too.large") {
    res.status(413).json({ error: { code: "PAYLOAD_TOO_LARGE", message: "Thân yêu cầu quá lớn" } });
    return;
  }
  // Loi phia may khach: giu ma trang thai va header di kem (vi du Content-Range cua 416), khong ghi log
  const status = err.status ?? err.statusCode;
  if (Number.isInteger(status) && status >= 400 && status < 500) {
    const [code, message] = CLIENT_ERRORS[status] ?? CLIENT_ERRORS[400];
    if (err.headers) res.set(err.headers);
    res.status(status).json({ error: { code, message } });
    return;
  }
  console.error(err);
  res.status(500).json({ error: { code: "INTERNAL_ERROR", message: "Lỗi máy chủ" } });
}
