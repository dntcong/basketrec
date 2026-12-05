# BasketRec: mot container chay API Express va phuc vu giao dien React da build, doc kho luat SQLite chi doc.
# Anh nen ghim dung phien ban Node.js de build lai tren may khac cho cung ket qua.

# Giai doan 1: build giao dien React bang Vite
FROM node:24.22.2-bookworm-slim AS frontend
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# Giai doan 2: cai thu vien backend; trinh bien dich chi o day phong khi better-sqlite3 khong co ban dung san
FROM node:24.22.2-bookworm-slim AS backend
RUN apt-get update \
  && apt-get install -y --no-install-recommends python3 make g++ \
  && rm -rf /var/lib/apt/lists/*
WORKDIR /build/backend
COPY backend/package.json backend/package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund

# Giai doan 3: anh chay gon, khong co trinh bien dich
FROM node:24.22.2-bookworm-slim
ENV NODE_ENV=production \
    PORT=8080 \
    DB_PATH=/app/data/basketrec.db \
    IMAGES_DIR=/app/data/images \
    STATIC_DIR=/app/frontend/dist
WORKDIR /app
COPY --from=backend /build/backend/node_modules backend/node_modules
COPY backend/package.json backend/openapi.yaml backend/
COPY backend/src backend/src
COPY --from=frontend /build/frontend/dist frontend/dist
COPY data/basketrec.db data/basketrec.db
COPY data/images data/images
USER node
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD ["node", "backend/src/healthcheck.js"]
CMD ["node", "backend/src/server.js"]
