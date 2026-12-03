# syntax=docker/dockerfile:1
# Контекст сборки: web/ (нужен deploy/Caddyfile). Этап 1: сборка статики, этап 2: Caddy.

FROM node:22-alpine AS build
WORKDIR /src
COPY ui/package.json ui/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY ui/ ./
RUN npm run build

FROM caddy:2
COPY --from=build /src/dist /srv
COPY deploy/Caddyfile /etc/caddy/Caddyfile
