import { Router } from "express";
import { z } from "zod";
import { notFound, parseOrThrow } from "../validation.js";

// Kich hoat cau hinh chi giu trong bo nho cua tien trinh; khoi dong lai thi quay ve cau hinh is_default
export function configsRouter({ db, state, getModel }) {
  const router = Router();
  const listStatement = db.prepare(
    `SELECT config_id, algorithm, min_support, min_confidence, max_len, vocab_size, n_transactions, scoring, n_rules,
            is_default, description, created_at
     FROM mining_configs ORDER BY is_default DESC, config_id`,
  );
  const configId = z.string().trim().min(1).max(100);

  router.get("/configs", (req, res) => {
    res.json({
      active_config: state.model.configId,
      items: listStatement.all().map((row) => ({
        ...row,
        is_default: row.is_default === 1,
        active: row.config_id === state.model.configId,
      })),
    });
  });

  router.post("/configs/:id/activate", (req, res) => {
    const id = parseOrThrow(configId, req.params.id);
    const model = getModel(id);
    if (!model) throw notFound(`Không có cấu hình ${id}`);
    state.model = model;
    res.json({ active_config: model.configId, n_rules: model.rules.length, scoring: model.scoring });
  });

  return router;
}
