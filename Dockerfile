FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend .
ENV NG_CLI_ANALYTICS=false
RUN --mount=type=secret,id=ca --mount=type=tmpfs,target=/ui/node_modules --mount=type=tmpfs,target=/root/.npm if [ -f /run/secrets/ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/ca; fi; npm ci && npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend backend
COPY sample-data/vendas.csv sample-data/vendas.csv
COPY --from=ui /ui/dist/frontend/browser frontend/dist/frontend/browser
RUN --mount=type=secret,id=ca if [ -f /run/secrets/ca ]; then export PIP_CERT=/run/secrets/ca; fi; chmod -R a+rX /app && pip install --no-compile --no-cache-dir -r backend/runtime.txt
USER 10001:10001
EXPOSE 4200
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:4200/api/v1/health')"
CMD ["uvicorn","backend.main:app","--host","0.0.0.0","--port","4200","--no-proxy-headers","--no-access-log"]
