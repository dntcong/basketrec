// Kiem tra suc khoe cho HEALTHCHECK cua Docker: cong va tien to API lay tu cung cau hinh voi may chu
import { DEFAULTS } from "./config.js";

const port = process.env.PORT ?? DEFAULTS.port;
fetch(`http://localhost:${port}${DEFAULTS.apiPrefix}/health`)
  .then((res) => process.exit(res.ok ? 0 : 1))
  .catch(() => process.exit(1));
