FROM node:22-alpine AS ui-builder
WORKDIR /ui
COPY dashboard/package.json dashboard/package-lock.json* ./
RUN npm install
COPY dashboard/ ./
RUN npm run build

FROM python:3.12-slim AS runtime
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY examples/ ./examples/
COPY db/ ./db/
COPY --from=ui-builder /ui/dist ./dashboard/dist
RUN pip install --no-cache-dir .
EXPOSE 8000
CMD ["agenteval", "serve", "--host", "0.0.0.0", "--port", "8000"]
