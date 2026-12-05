import { createApp } from "./app.js";
import { loadConfig } from "./config.js";
import { openDatabase } from "./db.js";

const config = loadConfig();
const db = openDatabase(config.dbPath);
const app = createApp({ config, db });
const server = app.listen(config.port, () => {
  console.log(`BasketRec đang chạy tại http://localhost:${config.port} (CSDL: ${config.dbPath})`);
});

// Dung gon khi Docker gui tin hieu dung
for (const signal of ["SIGINT", "SIGTERM"]) {
  process.on(signal, () => {
    server.close(() => {
      db.close();
      process.exit(0);
    });
  });
}
