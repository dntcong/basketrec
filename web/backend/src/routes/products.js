import { Router } from "express";
import { z } from "zod";
import { notFound, parseOrThrow } from "../validation.js";

const positiveId = z.coerce.number().int().positive();

export function productsRouter({ catalog, state, config }) {
  const router = Router();
  const searchQuery = z.object({
    q: z.string().trim().max(config.maxQueryLength).optional(),
    department_id: positiveId.optional(),
    aisle_id: positiveId.optional(),
    page: positiveId.default(1),
  });
  const popularQuery = z.object({ limit: positiveId.max(config.maxTopN).default(config.defaultTopN) });
  const aisleQuery = z.object({ department_id: positiveId.optional() });

  router.get("/products", (req, res) => {
    const query = parseOrThrow(searchQuery, req.query);
    res.json(catalog.search({ q: query.q, departmentId: query.department_id, aisleId: query.aisle_id, page: query.page }));
  });

  router.get("/products/popular", (req, res) => {
    const { limit } = parseOrThrow(popularQuery, req.query);
    res.json({ config_id: state.model.configId, items: catalog.popular(state.model.configId, limit) });
  });

  router.get("/products/:id", (req, res) => {
    const id = parseOrThrow(positiveId, req.params.id);
    const product = catalog.get(id);
    if (!product) throw notFound(`Không có sản phẩm ${id}`);
    res.json(product);
  });

  router.get("/departments", (req, res) => {
    res.json({ items: catalog.departments() });
  });

  router.get("/aisles", (req, res) => {
    const query = parseOrThrow(aisleQuery, req.query);
    res.json({ items: catalog.aisles(query.department_id) });
  });

  return router;
}
