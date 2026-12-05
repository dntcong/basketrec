import { Router } from "express";
import { z } from "zod";
import { parseOrThrow } from "../validation.js";

// Thu tu sap xep: tieu chi chinh giam dan, hoa thi xet cac tieu chi con lai roi rule_id
const COMPARATORS = {
  lift: (a, b) => b.lift - a.lift || b.supportCount - a.supportCount || b.confidence - a.confidence || a.ruleId - b.ruleId,
  confidence: (a, b) => b.confidence - a.confidence || b.lift - a.lift || b.supportCount - a.supportCount || a.ruleId - b.ruleId,
  support: (a, b) => b.supportCount - a.supportCount || b.lift - a.lift || b.confidence - a.confidence || a.ruleId - b.ruleId,
};

export function rulesRouter({ state, catalog, config }) {
  const router = Router();
  const listQuery = z.object({
    sort: z.enum(Object.keys(COMPARATORS)).default("lift"),
    min_lift: z.coerce.number().min(0).optional(),
    min_confidence: z.coerce.number().min(0).max(1).optional(),
    q: z.string().trim().max(config.maxQueryLength).optional(),
    page: z.coerce.number().int().positive().default(1),
  });
  const graphQuery = z.object({
    limit: z.coerce.number().int().positive().max(config.maxGraphEdges).default(config.defaultGraphEdges),
  });

  const product = (id) => {
    const item = catalog.get(id);
    return { product_id: id, name: item ? item.name : String(id) };
  };

  router.get("/rules", (req, res) => {
    const query = parseOrThrow(listQuery, req.query);
    let rules = state.model.rules;
    if (query.min_lift !== undefined) rules = rules.filter((r) => r.lift >= query.min_lift);
    if (query.min_confidence !== undefined) rules = rules.filter((r) => r.confidence >= query.min_confidence);
    if (query.q) {
      const ids = catalog.idsByName(query.q);
      rules = rules.filter((r) => ids.has(r.consequent) || r.antecedent.some((a) => ids.has(a)));
    }
    const sorted = [...rules].sort(COMPARATORS[query.sort]);
    const start = (query.page - 1) * config.pageSize;
    res.json({
      config_id: state.model.configId,
      total: sorted.length,
      page: query.page,
      page_size: config.pageSize,
      items: sorted.slice(start, start + config.pageSize).map((r) => ({
        rule_id: r.ruleId,
        antecedent: r.antecedent.map(product),
        consequent: product(r.consequent),
        support_count: r.supportCount,
        support: r.support,
        confidence: r.confidence,
        lift: r.lift,
      })),
    });
  });

  // Do thi cap san pham tu cac luat mot tien de co lift cao nhat
  router.get("/rules/graph", (req, res) => {
    const { limit } = parseOrThrow(graphQuery, req.query);
    const top = state.model.rules.filter((r) => r.antecedent.length === 1).sort(COMPARATORS.lift).slice(0, limit);
    const nodeIds = [...new Set(top.flatMap((r) => [r.antecedent[0], r.consequent]))];
    res.json({
      config_id: state.model.configId,
      nodes: nodeIds.map((id) => {
        const item = catalog.get(id);
        return { id, name: item ? item.name : String(id), department: item ? item.department : "", image_url: item?.image_url ?? null };
      }),
      edges: top.map((r) => ({
        rule_id: r.ruleId,
        source: r.antecedent[0],
        target: r.consequent,
        lift: r.lift,
        confidence: r.confidence,
        support_count: r.supportCount,
      })),
    });
  });

  return router;
}
