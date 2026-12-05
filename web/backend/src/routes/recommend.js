import { Router } from "express";
import { z } from "zod";
import { recommend } from "../ranker.js";
import { parseOrThrow, requireJsonBody } from "../validation.js";

function evidenceOf(rule) {
  return {
    antecedent: rule.antecedent,
    consequent: [rule.consequent],
    support_count: rule.supportCount,
    support: rule.support,
    confidence: rule.confidence,
    lift: rule.lift,
  };
}

export function recommendRouter({ state, catalog, config, knownIds }) {
  const router = Router();
  const requestBody = z.object({
    cart_items: z.array(z.number().int().positive()).max(config.maxCartItems),
    top_n: z.number().int().positive().max(config.maxTopN).optional(),
  });

  router.post("/recommend", requireJsonBody, (req, res) => {
    const started = process.hrtime.bigint();
    const input = parseOrThrow(requestBody, req.body ?? {});
    const unique = [...new Set(input.cart_items)];
    const cart = unique.filter((id) => knownIds.has(id));
    const { model } = state;
    const { items, fallbackUsed } = recommend({
      cart,
      topN: input.top_n ?? config.defaultTopN,
      index: model.index,
      popular: model.popular,
      scoring: model.scoring,
    });
    const recommendations = items.map((item) => ({
      ...catalog.get(item.productId),
      score: item.score,
      source: item.source,
      evidence: item.rule ? evidenceOf(item.rule) : null,
    }));
    res.json({
      recommendations,
      fallback_used: fallbackUsed,
      config_id: model.configId,
      unknown_items: unique.filter((id) => !knownIds.has(id)),
      latency_ms: Number(process.hrtime.bigint() - started) / 1e6,
    });
  });

  return router;
}
