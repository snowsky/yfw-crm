# Build context must be the crm/ root (set in docker-compose.yml).
#
# node_modules is installed at /workspace/ui/ (the common parent of
# ui/standalone/src/ and ui/pages/) so TypeScript's upward node_modules
# search finds React from both locations.
#
# Final layout:
#   /workspace/ui/
#     node_modules/
#     standalone/   ← Vite root: vite.config.ts, tsconfig.json, index.html, src/
#     pages/        ← shared CRM page components
#     api.ts        ← shared CRM API client
#
# ── Stage 1: build ────────────────────────────────────────────────────────────
FROM node:20-alpine AS builder

WORKDIR /workspace/ui
COPY ui/standalone/package.json ui/standalone/package-lock.json* ./
RUN npm install

COPY ui/standalone/src            ./standalone/src
COPY ui/standalone/vite.config.ts ./standalone/
COPY ui/standalone/tsconfig.json  ./standalone/
COPY ui/standalone/index.html     ./standalone/
COPY ui/pages                     ./pages
COPY ui/api.ts                    ./api.ts

WORKDIR /workspace/ui/standalone
RUN npx tsc --noEmit && npx vite build

# ── Stage 2: serve with nginx ──────────────────────────────────────────────────
FROM nginx:alpine

COPY --from=builder /workspace/ui/standalone/dist /usr/share/nginx/html
COPY ui/standalone/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
