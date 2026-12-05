import { Router } from "express";

export function systemRouter({ db, state }) {
  const router = Router();
  const counts = db.prepare(
    `SELECT (SELECT COUNT(*) FROM products) AS n_products,
            (SELECT COUNT(*) FROM products WHERE in_vocab = 1) AS n_vocab,
            (SELECT COUNT(*) FROM mining_configs) AS n_configs`,
  ).get();

  router.get("/health", (req, res) => {
    res.json({ status: "ok", active_config: state.model.configId });
  });

  router.get("/stats", (req, res) => {
    res.json({
      active_config: state.model.configId,
      scoring: state.model.scoring,
      n_rules: state.model.rules.length,
      ...counts,
    });
  });

  return router;
}
